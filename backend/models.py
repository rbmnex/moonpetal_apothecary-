from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum

# ============= AUTH MODELS =============
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    username: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    username: str

# ============= GAME MODELS =============

class WeatherType(str, Enum):
    CLEAR = "clear"
    RAIN = "rain"

class MoonPhase(str, Enum):
    NEW = "new"
    FULL = "full"

class HerbType(str, Enum):
    MOONMINT = "moonmint"
    GLOWLEAF = "glowleaf"
    EMBER_BLOSSOM = "ember_blossom"
    RAIN_MOSS = "rain_moss"
    SILVERROOT = "silverroot"
    DREAM_MOSS = "dream_moss"

class HerbTrait(str, Enum):
    CALMING = "calming"
    LUMINOUS = "luminous"
    HEAT = "heat"
    SOOTHING = "soothing"
    MEMORY = "memory"
    DREAM = "dream"

class HerbInfo(BaseModel):
    id: str
    name: str
    type: HerbType
    traits: List[HerbTrait]
    growth_time_minutes: int
    prefers_weather: Optional[WeatherType] = None
    prefers_moon: Optional[MoonPhase] = None
    description: str
    rarity: str  # common, uncommon, rare
    image_base64: Optional[str] = None

class GardenPlot(BaseModel):
    plot_id: int
    herb_type: Optional[HerbType] = None
    planted_at: Optional[datetime] = None
    ready_at: Optional[datetime] = None
    is_ready: bool = False

class Garden(BaseModel):
    user_id: str
    plots: List[GardenPlot] = []
    max_plots: int = 6

class InventoryItem(BaseModel):
    herb_type: HerbType
    quantity: int

class PotionType(str, Enum):
    SLEEP_POTION = "sleep_potion"
    CALM_ELIXIR = "calm_elixir"
    MEMORY_TONIC = "memory_tonic"
    DREAM_BREW = "dream_brew"
    GLOW_SERUM = "glow_serum"
    WARMTH_DRAUGHT = "warmth_draught"
    PEACE_PHILTRE = "peace_philtre"
    FOCUS_ESSENCE = "focus_essence"
    JOY_NECTAR = "joy_nectar"
    HOPE_INFUSION = "hope_infusion"

class PotionRecipe(BaseModel):
    potion_type: PotionType
    name: str
    ingredients: List[HerbType]
    description: str
    discovered: bool = False

class Potion(BaseModel):
    potion_type: PotionType
    name: str
    quantity: int
    image_base64: Optional[str] = None

class VillagerRequest(BaseModel):
    villager_id: str
    villager_name: str
    ailment: str
    requested_potion: PotionType
    reward_coins: int
    reward_reputation: int
    dialogue: str
    completed: bool = False

class User(BaseModel):
    user_id: str
    email: str
    username: str
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    coins: int = 100
    reputation: int = 0
    current_weather: WeatherType = WeatherType.CLEAR
    current_moon: MoonPhase = MoonPhase.NEW
    last_weather_change: datetime = Field(default_factory=datetime.utcnow)
    time_of_day: str = "day"  # day, night

class PlayerData(BaseModel):
    user: User
    garden: Garden
    inventory: List[InventoryItem]
    potions: List[Potion]
    discovered_recipes: List[str]
    active_requests: List[VillagerRequest]

# ============= REQUEST/RESPONSE MODELS =============

class PlantHerbRequest(BaseModel):
    plot_id: int
    herb_type: HerbType

class HarvestRequest(BaseModel):
    plot_id: int

class BrewPotionRequest(BaseModel):
    ingredients: List[HerbType]

class FulfillRequestRequest(BaseModel):
    villager_id: str
    potion_type: PotionType

class GameStateResponse(BaseModel):
    user: Dict
    garden: Garden
    inventory: List[InventoryItem]
    potions: List[Potion]
    discovered_recipes: List[PotionRecipe]
    active_requests: List[VillagerRequest]
    all_herbs: List[HerbInfo]
