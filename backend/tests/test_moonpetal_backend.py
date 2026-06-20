"""
Backend tests for Moonpetal Apothecary game MVP.
Covers: auth (register/login), game state, garden (plant/harvest), brewing,
villager fulfillment, herbs and recipes info endpoints.
"""
import os
import time
import uuid
import pytest
import requests
from pymongo import MongoClient

# Test credentials per /app/memory/test_credentials.md
TEST_EMAIL_BASE = "test@moonpetal.com"
TEST_PASSWORD = "test123"
TEST_USERNAME = "TestPlayer"


# ---------- Helpers ----------

def _unique_email():
    return f"TEST_{uuid.uuid4().hex[:8]}@moonpetal.com"


def _auth_headers(token):
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


@pytest.fixture(scope="session")
def mongo():
    """Used to cleanup TEST_ users & seed test fixture."""
    client = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))
    db = client[os.environ.get("DB_NAME", "test_database")]
    yield db
    # Cleanup any TEST_ users at end of session
    test_users = list(db.users.find({"email": {"$regex": "^TEST_"}}))
    test_user_ids = [u["user_id"] for u in test_users]
    if test_user_ids:
        db.users.delete_many({"user_id": {"$in": test_user_ids}})
        db.gardens.delete_many({"user_id": {"$in": test_user_ids}})
        db.inventory.delete_many({"user_id": {"$in": test_user_ids}})
        db.potions.delete_many({"user_id": {"$in": test_user_ids}})
        db.recipes.delete_many({"user_id": {"$in": test_user_ids}})
        db.villager_requests.delete_many({"user_id": {"$in": test_user_ids}})
    client.close()


@pytest.fixture(scope="session")
def fresh_user(base_url, api_client, mongo):
    """Register a fresh unique user and return token + user_id."""
    email = _unique_email()
    payload = {"email": email, "password": TEST_PASSWORD, "username": TEST_USERNAME}
    r = api_client.post(f"{base_url}/api/auth/register", json=payload)
    assert r.status_code == 200, f"register failed: {r.status_code} {r.text}"
    data = r.json()
    yield {"email": email, "password": TEST_PASSWORD, "token": data["access_token"], "user_id": data["user_id"]}


# ---------- Info endpoints ----------

class TestInfoEndpoints:
    def test_get_herbs_returns_six(self, base_url, api_client):
        r = api_client.get(f"{base_url}/api/herbs")
        assert r.status_code == 200
        data = r.json()
        assert "herbs" in data
        assert len(data["herbs"]) == 6
        ids = {h["id"] for h in data["herbs"]}
        assert ids == {"moonmint", "glowleaf", "ember_blossom", "rain_moss", "silverroot", "dream_moss"}

    def test_get_recipes_returns_ten(self, base_url, api_client):
        r = api_client.get(f"{base_url}/api/recipes")
        assert r.status_code == 200
        data = r.json()
        assert "recipes" in data
        assert len(data["recipes"]) == 10
        # Check a known recipe exists
        calm = next((x for x in data["recipes"] if x["potion_type"] == "calm_elixir"), None)
        assert calm is not None
        assert set(calm["ingredients"]) == {"moonmint", "glowleaf"}


# ---------- Auth ----------

class TestAuth:
    def test_register_new_user(self, base_url, api_client):
        email = _unique_email()
        r = api_client.post(f"{base_url}/api/auth/register",
                            json={"email": email, "password": TEST_PASSWORD, "username": "RegUser"})
        assert r.status_code == 200, r.text
        data = r.json()
        assert "access_token" in data and data["access_token"]
        assert data["user_id"].startswith("user_")
        assert data["username"] == "RegUser"
        assert data["token_type"] == "bearer"

    def test_register_duplicate_email_rejected(self, base_url, api_client, fresh_user):
        r = api_client.post(f"{base_url}/api/auth/register",
                            json={"email": fresh_user["email"], "password": "abc123", "username": "Dup"})
        assert r.status_code == 400
        assert "already" in r.json().get("detail", "").lower()

    def test_login_valid(self, base_url, api_client, fresh_user):
        r = api_client.post(f"{base_url}/api/auth/login",
                            json={"email": fresh_user["email"], "password": fresh_user["password"]})
        assert r.status_code == 200, r.text
        assert r.json()["user_id"] == fresh_user["user_id"]
        assert r.json()["access_token"]

    def test_login_invalid_password(self, base_url, api_client, fresh_user):
        r = api_client.post(f"{base_url}/api/auth/login",
                            json={"email": fresh_user["email"], "password": "wrongpw"})
        assert r.status_code == 401

    def test_login_unknown_email(self, base_url, api_client):
        r = api_client.post(f"{base_url}/api/auth/login",
                            json={"email": "TEST_nobody@moonpetal.com", "password": "x"})
        assert r.status_code == 401

    def test_game_state_requires_auth(self, base_url, api_client):
        r = api_client.get(f"{base_url}/api/game/state")
        # Bearer scheme returns 403 when missing creds (HTTPBearer auto_error default)
        assert r.status_code in (401, 403)


# ---------- Game state initialization ----------

class TestGameStateInit:
    def test_initial_game_state_for_new_user(self, base_url, api_client, fresh_user):
        r = api_client.get(f"{base_url}/api/game/state", headers=_auth_headers(fresh_user["token"]))
        assert r.status_code == 200, r.text
        data = r.json()

        # user
        assert data["user"]["coins"] == 100
        assert data["user"]["reputation"] == 0
        assert data["user"]["user_id"] == fresh_user["user_id"]

        # garden
        assert len(data["garden"]["plots"]) == 6
        assert data["garden"]["max_plots"] == 6
        for plot in data["garden"]["plots"]:
            assert plot["herb_type"] is None

        # inventory: 3 moonmint + 2 glowleaf
        inv = {item["herb_type"]: item["quantity"] for item in data["inventory"]}
        assert inv.get("moonmint") == 3
        assert inv.get("glowleaf") == 2

        # potions empty, no recipes discovered
        assert data["potions"] == []
        assert data["discovered_recipes"] == []

        # active villager requests
        assert len(data["active_requests"]) >= 1
        req = data["active_requests"][0]
        assert "villager_id" in req and "requested_potion" in req

        # all herbs (6)
        assert len(data["all_herbs"]) == 6


# ---------- Garden flows ----------

class TestGardenPlant:
    def test_plant_moonmint_in_plot_0(self, base_url, api_client, fresh_user):
        h = _auth_headers(fresh_user["token"])
        r = api_client.post(f"{base_url}/api/garden/plant",
                            json={"plot_id": 0, "herb_type": "moonmint"}, headers=h)
        assert r.status_code == 200, r.text
        assert r.json()["success"] is True
        assert "ready_at" in r.json()

        # Verify state: plot 0 occupied, inventory moonmint=2
        state = api_client.get(f"{base_url}/api/game/state", headers=h).json()
        plot0 = next(p for p in state["garden"]["plots"] if p["plot_id"] == 0)
        assert plot0["herb_type"] == "moonmint"
        assert plot0["ready_at"] is not None
        inv = {i["herb_type"]: i["quantity"] for i in state["inventory"]}
        assert inv.get("moonmint") == 2

    def test_plant_in_occupied_plot_rejected(self, base_url, api_client, fresh_user):
        h = _auth_headers(fresh_user["token"])
        r = api_client.post(f"{base_url}/api/garden/plant",
                            json={"plot_id": 0, "herb_type": "moonmint"}, headers=h)
        assert r.status_code == 400
        assert "occupied" in r.json().get("detail", "").lower()

    def test_plant_without_inventory_rejected(self, base_url, api_client, fresh_user):
        h = _auth_headers(fresh_user["token"])
        r = api_client.post(f"{base_url}/api/garden/plant",
                            json={"plot_id": 1, "herb_type": "silverroot"}, headers=h)
        assert r.status_code == 400

    def test_harvest_not_ready_rejected(self, base_url, api_client, fresh_user):
        h = _auth_headers(fresh_user["token"])
        r = api_client.post(f"{base_url}/api/garden/harvest",
                            json={"plot_id": 0}, headers=h)
        assert r.status_code == 400
        assert "not ready" in r.json().get("detail", "").lower()

    def test_harvest_empty_plot_rejected(self, base_url, api_client, fresh_user):
        h = _auth_headers(fresh_user["token"])
        r = api_client.post(f"{base_url}/api/garden/harvest",
                            json={"plot_id": 5}, headers=h)
        assert r.status_code == 400

    def test_harvest_ready_succeeds(self, base_url, api_client, fresh_user, mongo):
        """Force the planted plot in plot_0 ready_at to past and harvest."""
        h = _auth_headers(fresh_user["token"])
        # Force ready by manipulating Mongo (test shortcut, avoids 3-min wait)
        from datetime import datetime, timedelta
        garden = mongo.gardens.find_one({"user_id": fresh_user["user_id"]})
        for plot in garden["plots"]:
            if plot["plot_id"] == 0:
                plot["ready_at"] = datetime.utcnow() - timedelta(seconds=10)
                plot["is_ready"] = True
        mongo.gardens.update_one({"user_id": fresh_user["user_id"]}, {"$set": {"plots": garden["plots"]}})

        r = api_client.post(f"{base_url}/api/garden/harvest",
                            json={"plot_id": 0}, headers=h)
        assert r.status_code == 200, r.text
        assert r.json()["success"] is True
        assert r.json()["herb"] == "moonmint"

        # Inventory should now have moonmint == 3 again (started 3, planted -> 2, harvested -> 3)
        state = api_client.get(f"{base_url}/api/game/state", headers=h).json()
        inv = {i["herb_type"]: i["quantity"] for i in state["inventory"]}
        assert inv.get("moonmint") == 3
        plot0 = next(p for p in state["garden"]["plots"] if p["plot_id"] == 0)
        assert plot0["herb_type"] is None


# ---------- Brewing ----------

class TestBrewing:
    def test_brew_calm_elixir_success(self, base_url, api_client, fresh_user):
        """moonmint + glowleaf = calm_elixir. New user has 3 moonmint + 2 glowleaf."""
        h = _auth_headers(fresh_user["token"])
        # Snapshot inventory first
        state = api_client.get(f"{base_url}/api/game/state", headers=h).json()
        inv_before = {i["herb_type"]: i["quantity"] for i in state["inventory"]}

        r = api_client.post(f"{base_url}/api/brew/potion",
                            json={"ingredients": ["moonmint", "glowleaf"]}, headers=h)
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["success"] is True
        assert body["potion"] == "calm_elixir"
        assert body["name"] == "Calm Elixir"
        assert body["newly_discovered"] is True

        # Verify inventory consumed and potion added, recipe discovered
        state = api_client.get(f"{base_url}/api/game/state", headers=h).json()
        inv_after = {i["herb_type"]: i["quantity"] for i in state["inventory"]}
        assert inv_after.get("moonmint", 0) == inv_before.get("moonmint", 0) - 1
        assert inv_after.get("glowleaf", 0) == inv_before.get("glowleaf", 0) - 1

        potions = {p["potion_type"]: p["quantity"] for p in state["potions"]}
        assert potions.get("calm_elixir") == 1

        discovered = {r["potion_type"] for r in state["discovered_recipes"]}
        assert "calm_elixir" in discovered

    def test_brew_invalid_combo_consumes_ingredients(self, base_url, api_client, fresh_user):
        """ember_blossom + glowleaf = focus_essence is valid; pick definitely invalid combo.
        moonmint + moonmint is not a recipe (no recipe with both moonmint). Use moonmint+moonmint? need 2 quantity.
        We'll use moonmint + dream_moss which IS not a recipe. Actually dream_moss+moonmint = dream_brew (valid).
        Safer invalid: we don't have ember_blossom or others in inventory. So craft by injecting via mongo.
        Better: test with insufficient inventory -> 400.
        """
        h = _auth_headers(fresh_user["token"])
        r = api_client.post(f"{base_url}/api/brew/potion",
                            json={"ingredients": ["ember_blossom", "silverroot"]}, headers=h)
        # No inventory of ember_blossom -> 400
        assert r.status_code == 400

    def test_brew_wrong_ingredient_count_rejected(self, base_url, api_client, fresh_user):
        h = _auth_headers(fresh_user["token"])
        r = api_client.post(f"{base_url}/api/brew/potion",
                            json={"ingredients": ["moonmint"]}, headers=h)
        assert r.status_code == 400

    def test_brew_invalid_recipe_combo_consumes(self, base_url, api_client, fresh_user, mongo):
        """Seed extra herbs so we can attempt a non-recipe pair.
        Non-recipe pair: moonmint+ember_blossom (not in POTION_RECIPES).
        """
        h = _auth_headers(fresh_user["token"])
        # Seed 1 moonmint + 1 ember_blossom directly via mongo
        mongo.inventory.update_one(
            {"user_id": fresh_user["user_id"], "herb_type": "moonmint"},
            {"$inc": {"quantity": 1}}, upsert=True,
        )
        mongo.inventory.update_one(
            {"user_id": fresh_user["user_id"], "herb_type": "ember_blossom"},
            {"$inc": {"quantity": 1}}, upsert=True,
        )

        state_before = api_client.get(f"{base_url}/api/game/state", headers=h).json()
        inv_before = {i["herb_type"]: i["quantity"] for i in state_before["inventory"]}

        r = api_client.post(f"{base_url}/api/brew/potion",
                            json={"ingredients": ["moonmint", "ember_blossom"]}, headers=h)
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["success"] is False

        # Ingredients still consumed
        state_after = api_client.get(f"{base_url}/api/game/state", headers=h).json()
        inv_after = {i["herb_type"]: i["quantity"] for i in state_after["inventory"]}
        assert inv_after.get("moonmint", 0) == inv_before.get("moonmint", 0) - 1
        assert inv_after.get("ember_blossom", 0) == inv_before.get("ember_blossom", 0) - 1


# ---------- Villager fulfillment ----------

class TestVillagerFulfill:
    def test_fulfill_wrong_potion_rejected(self, base_url, api_client, fresh_user):
        h = _auth_headers(fresh_user["token"])
        state = api_client.get(f"{base_url}/api/game/state", headers=h).json()
        req = state["active_requests"][0]
        wrong_potion = "hope_infusion" if req["requested_potion"] != "hope_infusion" else "joy_nectar"
        r = api_client.post(f"{base_url}/api/villagers/fulfill",
                            json={"villager_id": req["villager_id"], "potion_type": wrong_potion}, headers=h)
        assert r.status_code == 400
        assert "wrong potion" in r.json().get("detail", "").lower()

    def test_fulfill_request_not_found(self, base_url, api_client, fresh_user):
        h = _auth_headers(fresh_user["token"])
        r = api_client.post(f"{base_url}/api/villagers/fulfill",
                            json={"villager_id": "no_such_villager_xyz", "potion_type": "calm_elixir"}, headers=h)
        assert r.status_code == 404

    def test_fulfill_correct_potion_rewards(self, base_url, api_client, fresh_user, mongo):
        """Force a known villager request and ensure player has the right potion."""
        h = _auth_headers(fresh_user["token"])
        # Replace active villager request with a deterministic one requesting calm_elixir
        mongo.villager_requests.delete_many({"user_id": fresh_user["user_id"]})
        mongo.villager_requests.insert_one({
            "user_id": fresh_user["user_id"],
            "villager_id": "clara",
            "villager_name": "Clara the Weaver",
            "ailment": "anxiety",
            "requested_potion": "calm_elixir",
            "reward_coins": 30,
            "reward_reputation": 10,
            "dialogue": "test",
            "completed": False,
        })

        # Ensure user has a calm_elixir potion (brew one if needed)
        state = api_client.get(f"{base_url}/api/game/state", headers=h).json()
        potions = {p["potion_type"]: p["quantity"] for p in state["potions"]}
        if potions.get("calm_elixir", 0) < 1:
            # seed potion directly
            mongo.potions.update_one(
                {"user_id": fresh_user["user_id"]},
                {"$set": {"potions": [{"potion_type": "calm_elixir", "name": "Calm Elixir", "quantity": 1}]}},
                upsert=True,
            )

        coins_before = state["user"]["coins"]
        rep_before = state["user"]["reputation"]

        r = api_client.post(f"{base_url}/api/villagers/fulfill",
                            json={"villager_id": "clara", "potion_type": "calm_elixir"}, headers=h)
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["success"] is True
        assert body["coins_earned"] == 30
        assert body["reputation_earned"] == 10
        assert body["total_coins"] == coins_before + 30
        assert body["total_reputation"] == rep_before + 10

        # Verify persistence: state reflects new coins/rep and a new request exists
        state_after = api_client.get(f"{base_url}/api/game/state", headers=h).json()
        assert state_after["user"]["coins"] == coins_before + 30
        assert state_after["user"]["reputation"] == rep_before + 10
        assert len(state_after["active_requests"]) >= 1
