from fastapi import FastAPI, APIRouter, HTTPException, Depends
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Optional
import random

from models import (
    UserRegister, UserLogin, TokenResponse, User, Garden, GardenPlot,
    InventoryItem, Potion, VillagerRequest, GameStateResponse,
    PlantHerbRequest, HarvestRequest, BrewPotionRequest, FulfillRequestRequest,
    WeatherType, MoonPhase, HerbType, PotionType, PotionRecipe
)
from auth import get_password_hash, verify_password, create_access_token, get_current_user
from game_data import HERBS_DATA, POTION_RECIPES, VILLAGERS_DATA

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============= HELPER FUNCTIONS =============

async def initialize_player_data(user_id: str):
    """Initialize garden, inventory, and game data for new player"""
    # Create garden with 6 empty plots
    garden = Garden(
        user_id=user_id,
        plots=[GardenPlot(plot_id=i, herb_type=None) for i in range(6)],
        max_plots=6
    )
    await db.gardens.insert_one(garden.dict())
    
    # Give starter herbs
    starter_inventory = [
        InventoryItem(herb_type=HerbType.MOONMINT, quantity=3),
        InventoryItem(herb_type=HerbType.GLOWLEAF, quantity=2),
    ]
    for item in starter_inventory:
        await db.inventory.insert_one({"user_id": user_id, **item.dict()})
    
    # Initialize empty potion storage
    await db.potions.insert_one({"user_id": user_id, "potions": []})
    
    # Initialize discovered recipes (none at start)
    await db.recipes.insert_one({"user_id": user_id, "discovered": []})
    
    # Generate first villager request
    await generate_villager_request(user_id)

async def generate_villager_request(user_id: str):
    """Generate a random villager request"""
    villager = random.choice(VILLAGERS_DATA)
    ailment_data = random.choice(villager["ailments"])
    
    request = VillagerRequest(
        villager_id=villager["id"],
        villager_name=villager["name"],
        ailment=ailment_data["ailment"],
        requested_potion=ailment_data["potion"],
        reward_coins=random.randint(20, 50),
        reward_reputation=random.randint(5, 15),
        dialogue=ailment_data["dialogue"],
        completed=False
    )
    
    await db.villager_requests.insert_one({"user_id": user_id, **request.dict()})

def find_matching_recipe(ingredients: List[HerbType]) -> Optional[PotionRecipe]:
    """Find a potion recipe that matches the given ingredients"""
    sorted_ingredients = sorted(ingredients)
    for recipe in POTION_RECIPES:
        sorted_recipe = sorted(recipe.ingredients)
        if sorted_ingredients == sorted_recipe:
            return recipe
    return None

# ============= AUTH ROUTES =============

@api_router.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserRegister):
    # Check if user exists
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user_id = f"user_{datetime.utcnow().timestamp()}"
    password_hash = get_password_hash(user_data.password)
    
    user = User(
        user_id=user_id,
        email=user_data.email,
        username=user_data.username,
        password_hash=password_hash
    )
    
    await db.users.insert_one(user.dict())
    
    # Initialize player data
    await initialize_player_data(user_id)
    
    # Create token
    access_token = create_access_token(data={"sub": user_id})
    
    return TokenResponse(
        access_token=access_token,
        user_id=user_id,
        username=user_data.username
    )

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(user_data: UserLogin):
    user_doc = await db.users.find_one({"email": user_data.email})
    if not user_doc:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not verify_password(user_data.password, user_doc["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": user_doc["user_id"]})
    
    return TokenResponse(
        access_token=access_token,
        user_id=user_doc["user_id"],
        username=user_doc["username"]
    )

# ============= GAME STATE ROUTES =============

@api_router.get("/game/state", response_model=GameStateResponse)
async def get_game_state(user_id: str = Depends(get_current_user)):
    # Get user data
    user_doc = await db.users.find_one({"user_id": user_id})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update weather/time cycle (every 10 minutes for MVP)
    now = datetime.utcnow()
    last_change = user_doc.get("last_weather_change", now)
    if (now - last_change).total_seconds() > 600:  # 10 minutes
        # Random weather change
        user_doc["current_weather"] = random.choice([WeatherType.CLEAR, WeatherType.RAIN])
        user_doc["current_moon"] = random.choice([MoonPhase.NEW, MoonPhase.FULL])
        user_doc["last_weather_change"] = now
        await db.users.update_one({"user_id": user_id}, {"$set": user_doc})
    
    # Get garden
    garden_doc = await db.gardens.find_one({"user_id": user_id})
    
    # Check plot readiness
    for plot in garden_doc["plots"]:
        if plot["herb_type"] and plot["ready_at"]:
            ready_time = plot["ready_at"]
            if isinstance(ready_time, str):
                ready_time = datetime.fromisoformat(ready_time.replace('Z', '+00:00'))
            if now >= ready_time:
                plot["is_ready"] = True
    
    garden = Garden(**garden_doc)
    
    # Get inventory
    inventory_docs = await db.inventory.find({"user_id": user_id}).to_list(100)
    inventory = [InventoryItem(**doc) for doc in inventory_docs]
    
    # Get potions
    potions_doc = await db.potions.find_one({"user_id": user_id})
    potions = [Potion(**p) for p in potions_doc.get("potions", [])] if potions_doc else []
    
    # Get discovered recipes
    recipes_doc = await db.recipes.find_one({"user_id": user_id})
    discovered_recipe_types = recipes_doc.get("discovered", []) if recipes_doc else []
    discovered_recipes = [r for r in POTION_RECIPES if r.potion_type in discovered_recipe_types]
    
    # Get active villager requests
    requests_docs = await db.villager_requests.find({"user_id": user_id, "completed": False}).to_list(100)
    active_requests = [VillagerRequest(**doc) for doc in requests_docs]
    
    return GameStateResponse(
        user={
            "user_id": user_doc["user_id"],
            "username": user_doc["username"],
            "coins": user_doc["coins"],
            "reputation": user_doc["reputation"],
            "current_weather": user_doc.get("current_weather", "clear"),
            "current_moon": user_doc.get("current_moon", "new"),
            "time_of_day": user_doc.get("time_of_day", "day")
        },
        garden=garden,
        inventory=inventory,
        potions=potions,
        discovered_recipes=discovered_recipes,
        active_requests=active_requests,
        all_herbs=HERBS_DATA
    )

# ============= GARDEN ROUTES =============

@api_router.post("/garden/plant")
async def plant_herb(request: PlantHerbRequest, user_id: str = Depends(get_current_user)):
    # Check inventory
    inventory_item = await db.inventory.find_one({"user_id": user_id, "herb_type": request.herb_type})
    if not inventory_item or inventory_item["quantity"] < 1:
        raise HTTPException(status_code=400, detail="Not enough herbs in inventory")
    
    # Get garden
    garden_doc = await db.gardens.find_one({"user_id": user_id})
    
    # Find the plot
    plot_found = False
    for plot in garden_doc["plots"]:
        if plot["plot_id"] == request.plot_id:
            if plot["herb_type"]:
                raise HTTPException(status_code=400, detail="Plot already occupied")
            
            # Get herb data
            herb_data = next((h for h in HERBS_DATA if h.type == request.herb_type), None)
            if not herb_data:
                raise HTTPException(status_code=400, detail="Invalid herb type")
            
            # Plant the herb
            now = datetime.utcnow()
            ready_at = now + timedelta(minutes=herb_data.growth_time_minutes)
            
            plot["herb_type"] = request.herb_type
            plot["planted_at"] = now
            plot["ready_at"] = ready_at
            plot["is_ready"] = False
            plot_found = True
            break
    
    if not plot_found:
        raise HTTPException(status_code=400, detail="Invalid plot ID")
    
    # Update garden
    await db.gardens.update_one({"user_id": user_id}, {"$set": {"plots": garden_doc["plots"]}})
    
    # Update inventory
    new_quantity = inventory_item["quantity"] - 1
    if new_quantity == 0:
        await db.inventory.delete_one({"user_id": user_id, "herb_type": request.herb_type})
    else:
        await db.inventory.update_one(
            {"user_id": user_id, "herb_type": request.herb_type},
            {"$set": {"quantity": new_quantity}}
        )
    
    return {"success": True, "message": "Herb planted successfully", "ready_at": ready_at.isoformat()}

@api_router.post("/garden/harvest")
async def harvest_herb(request: HarvestRequest, user_id: str = Depends(get_current_user)):
    garden_doc = await db.gardens.find_one({"user_id": user_id})
    
    plot_found = False
    harvested_herb = None
    
    for plot in garden_doc["plots"]:
        if plot["plot_id"] == request.plot_id:
            if not plot["herb_type"]:
                raise HTTPException(status_code=400, detail="Plot is empty")
            
            ready_at = plot["ready_at"]
            if isinstance(ready_at, str):
                ready_at = datetime.fromisoformat(ready_at.replace('Z', '+00:00'))
            
            if datetime.utcnow() < ready_at:
                raise HTTPException(status_code=400, detail="Herb not ready yet")
            
            harvested_herb = plot["herb_type"]
            
            # Clear plot
            plot["herb_type"] = None
            plot["planted_at"] = None
            plot["ready_at"] = None
            plot["is_ready"] = False
            plot_found = True
            break
    
    if not plot_found:
        raise HTTPException(status_code=400, detail="Invalid plot ID")
    
    # Update garden
    await db.gardens.update_one({"user_id": user_id}, {"$set": {"plots": garden_doc["plots"]}})
    
    # Add to inventory
    inventory_item = await db.inventory.find_one({"user_id": user_id, "herb_type": harvested_herb})
    if inventory_item:
        await db.inventory.update_one(
            {"user_id": user_id, "herb_type": harvested_herb},
            {"$inc": {"quantity": 1}}
        )
    else:
        await db.inventory.insert_one({"user_id": user_id, "herb_type": harvested_herb, "quantity": 1})
    
    return {"success": True, "message": "Herb harvested", "herb": harvested_herb}

# ============= BREWING ROUTES =============

@api_router.post("/brew/potion")
async def brew_potion(request: BrewPotionRequest, user_id: str = Depends(get_current_user)):
    if len(request.ingredients) != 2:
        raise HTTPException(status_code=400, detail="Must use exactly 2 ingredients")
    
    # Check inventory for ingredients
    for herb_type in request.ingredients:
        inventory_item = await db.inventory.find_one({"user_id": user_id, "herb_type": herb_type})
        if not inventory_item or inventory_item["quantity"] < 1:
            raise HTTPException(status_code=400, detail=f"Not enough {herb_type} in inventory")
    
    # Find matching recipe
    recipe = find_matching_recipe(request.ingredients)
    
    if recipe:
        # Valid recipe discovered!
        recipes_doc = await db.recipes.find_one({"user_id": user_id})
        discovered = recipes_doc.get("discovered", []) if recipes_doc else []
        
        newly_discovered = False
        if recipe.potion_type not in discovered:
            discovered.append(recipe.potion_type)
            await db.recipes.update_one(
                {"user_id": user_id},
                {"$set": {"discovered": discovered}},
                upsert=True
            )
            newly_discovered = True
        
        # Remove ingredients from inventory
        for herb_type in request.ingredients:
            inventory_item = await db.inventory.find_one({"user_id": user_id, "herb_type": herb_type})
            new_quantity = inventory_item["quantity"] - 1
            if new_quantity == 0:
                await db.inventory.delete_one({"user_id": user_id, "herb_type": herb_type})
            else:
                await db.inventory.update_one(
                    {"user_id": user_id, "herb_type": herb_type},
                    {"$set": {"quantity": new_quantity}}
                )
        
        # Add potion to inventory
        potions_doc = await db.potions.find_one({"user_id": user_id})
        potions_list = potions_doc.get("potions", []) if potions_doc else []
        
        # Check if potion already exists
        potion_found = False
        for potion in potions_list:
            if potion["potion_type"] == recipe.potion_type:
                potion["quantity"] += 1
                potion_found = True
                break
        
        if not potion_found:
            potions_list.append({
                "potion_type": recipe.potion_type,
                "name": recipe.name,
                "quantity": 1
            })
        
        await db.potions.update_one(
            {"user_id": user_id},
            {"$set": {"potions": potions_list}},
            upsert=True
        )
        
        return {
            "success": True,
            "potion": recipe.potion_type,
            "name": recipe.name,
            "newly_discovered": newly_discovered
        }
    else:
        # Invalid combination - still consume ingredients
        for herb_type in request.ingredients:
            inventory_item = await db.inventory.find_one({"user_id": user_id, "herb_type": herb_type})
            new_quantity = inventory_item["quantity"] - 1
            if new_quantity == 0:
                await db.inventory.delete_one({"user_id": user_id, "herb_type": herb_type})
            else:
                await db.inventory.update_one(
                    {"user_id": user_id, "herb_type": herb_type},
                    {"$set": {"quantity": new_quantity}}
                )
        
        return {"success": False, "message": "No potion recipe found for these ingredients"}

# ============= VILLAGER ROUTES =============

@api_router.post("/villagers/fulfill")
async def fulfill_request(request: FulfillRequestRequest, user_id: str = Depends(get_current_user)):
    # Find the request
    villager_request = await db.villager_requests.find_one({
        "user_id": user_id,
        "villager_id": request.villager_id,
        "completed": False
    })
    
    if not villager_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if villager_request["requested_potion"] != request.potion_type:
        raise HTTPException(status_code=400, detail="Wrong potion type")
    
    # Check if player has the potion
    potions_doc = await db.potions.find_one({"user_id": user_id})
    potions_list = potions_doc.get("potions", []) if potions_doc else []
    
    potion_found = False
    for potion in potions_list:
        if potion["potion_type"] == request.potion_type and potion["quantity"] > 0:
            potion["quantity"] -= 1
            potion_found = True
            break
    
    if not potion_found:
        raise HTTPException(status_code=400, detail="You don't have this potion")
    
    # Update potions
    potions_list = [p for p in potions_list if p["quantity"] > 0]
    await db.potions.update_one(
        {"user_id": user_id},
        {"$set": {"potions": potions_list}}
    )
    
    # Mark request as completed
    await db.villager_requests.update_one(
        {"user_id": user_id, "villager_id": request.villager_id, "completed": False},
        {"$set": {"completed": True}}
    )
    
    # Award rewards
    user_doc = await db.users.find_one({"user_id": user_id})
    new_coins = user_doc["coins"] + villager_request["reward_coins"]
    new_reputation = user_doc["reputation"] + villager_request["reward_reputation"]
    
    await db.users.update_one(
        {"user_id": user_id},
        {"$set": {"coins": new_coins, "reputation": new_reputation}}
    )
    
    # Generate new request
    await generate_villager_request(user_id)
    
    return {
        "success": True,
        "coins_earned": villager_request["reward_coins"],
        "reputation_earned": villager_request["reward_reputation"],
        "total_coins": new_coins,
        "total_reputation": new_reputation
    }

# ============= INFO ROUTES =============

@api_router.get("/herbs")
async def get_all_herbs():
    return {"herbs": [h.dict() for h in HERBS_DATA]}

@api_router.get("/recipes")
async def get_all_recipes():
    return {"recipes": [r.dict() for r in POTION_RECIPES]}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
