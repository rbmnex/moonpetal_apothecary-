#====================================================================================================
# START - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================

# Communication Protocol between main agent and testing agent
# This file maintains testing data and state.

#====================================================================================================
# END - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================

user_problem_statement: "Build a cozy fantasy mobile game called Moonpetal Apothecary with herb growing, potion brewing, villager requests, and atmosphere systems."

backend:
  - task: "JWT Authentication (Register/Login)"
    implemented: true
    working: "NA"
    file: "/app/backend/server.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: true
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Implemented JWT-based auth with register and login endpoints. Uses bcrypt for password hashing."
  
  - task: "Game State API (/api/game/state)"
    implemented: true
    working: "NA"
    file: "/app/backend/server.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: true
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Returns full game state including user, garden, inventory, potions, recipes, requests, and herbs."
  
  - task: "Herb Planting & Harvesting"
    implemented: true
    working: "NA"
    file: "/app/backend/server.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: true
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Plant/harvest endpoints with growth timer logic (3-8 minutes per herb)."
  
  - task: "Potion Brewing System"
    implemented: true
    working: "NA"
    file: "/app/backend/server.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: true
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Brew potion endpoint with 10 recipes. Discovers new recipes on first successful brew."
  
  - task: "Villager Request System"
    implemented: true
    working: "NA"
    file: "/app/backend/server.py"
    stuck_count: 0
    priority: "medium"
    needs_retesting: true
    status_history:
        - working: "NA"
          agent: "main"
          comment: "8 villagers with rotating requests. Fulfill rewards coins + reputation, generates new request."

frontend:
  - task: "Auth Screens (Login/Register)"
    implemented: true
    working: "NA"
    file: "/app/frontend/app/(auth)/login.tsx"
    stuck_count: 0
    priority: "high"
    needs_retesting: true
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Cozy purple/dark themed auth screens with form validation."
  
  - task: "Garden Screen"
    implemented: true
    working: "NA"
    file: "/app/frontend/app/(tabs)/garden.tsx"
    stuck_count: 0
    priority: "high"
    needs_retesting: true
    status_history:
        - working: "NA"
          agent: "main"
          comment: "6-plot garden with planting modal, harvest mechanics, weather/moon indicators."
  
  - task: "Brewing Screen"
    implemented: true
    working: "NA"
    file: "/app/frontend/app/(tabs)/brewing.tsx"
    stuck_count: 0
    priority: "high"
    needs_retesting: true
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Interactive cauldron with 2-ingredient selection, recipe discovery, potion inventory."

metadata:
  created_by: "main_agent"
  version: "1.0"
  test_sequence: 0

test_plan:
  current_focus:
    - "JWT Authentication (Register/Login)"
    - "Game State API (/api/game/state)"
    - "Herb Planting & Harvesting"
    - "Potion Brewing System"
    - "Villager Request System"
  stuck_tasks: []
  test_all: false
  test_priority: "high_first"

agent_communication:
    - agent: "main"
      message: "Initial MVP implementation complete. Backend has full game logic with JWT auth, 6 herbs, 10 potion recipes, 8 villagers. Frontend has 4 tabs (Garden, Brewing, Villagers, Profile). Please test backend API endpoints first. Test credentials: test@moonpetal.com / test123"
