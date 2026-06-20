# Moonpetal Apothecary - Product Requirements Document

## Overview
A cozy fantasy mobile game where players run a magical moonlit apothecary, growing herbs and brewing potions to help villagers heal emotionally and physically.

## Tech Stack
- **Frontend**: Expo (React Native) with TypeScript
- **Backend**: FastAPI + Python
- **Database**: MongoDB
- **Auth**: JWT-based custom authentication
- **State Management**: Zustand
- **Theme**: Soft painted/illustrated cozy moonlit style (purple/dark gradient)

## MVP Features (Implemented)

### 1. Authentication System
- JWT-based register/login
- Cloud sync (game state persists across devices)
- AsyncStorage for token persistence

### 2. Herb Growing System ⭐ Priority
- 6 magical herbs: Moonmint, Glowleaf, Ember Blossom, Rain Moss, Silverroot, Dream Moss
- 6 garden plots per user
- Growth times: 3-8 minutes per herb (MVP testing)
- Plant herbs with environmental preferences (weather, moon phase)
- Real-time growth tracking with ready indicators

### 3. Potion Brewing System ⭐ Priority
- 10 potion recipes (Sleep Potion, Calm Elixir, Memory Tonic, etc.)
- Interactive cauldron with 2-ingredient selection
- Recipe discovery: experimenting with combinations
- Potion inventory tracking
- Each potion targets emotional/physical ailments

### 4. Atmosphere System ⭐ Priority
- Day/night cycle
- 2 weather types (clear/rain)
- 2 moon phases (new/full)
- Weather affects herb growth preferences
- Visual indicators in UI

### 5. Villager Request System
- 8 villagers with rotating requests
- Pre-written emotional dialogues
- Each villager has specific ailments needing specific potions
- Coin & reputation rewards
- New requests generated after fulfillment

### 6. Cozy UI/UX
- Purple/dark moonlit gradient theme
- Cozy iconography (leaves, flasks, moons)
- Smooth tab navigation (Garden, Brewing, Villagers, Profile)
- Pull-to-refresh on screens
- Animated touch feedback

## API Endpoints

### Authentication
- `POST /api/auth/register` - Create new account
- `POST /api/auth/login` - Login with email/password

### Game
- `GET /api/game/state` - Full game state
- `POST /api/garden/plant` - Plant herb in plot
- `POST /api/garden/harvest` - Harvest ready herb
- `POST /api/brew/potion` - Brew potion with 2 ingredients
- `POST /api/villagers/fulfill` - Fulfill villager request

### Info
- `GET /api/herbs` - All herb data
- `GET /api/recipes` - All potion recipes

## Database Collections
- `users` - User accounts with coins, reputation, weather state
- `gardens` - Per-user garden with 6 plots
- `inventory` - Herb inventory per user
- `potions` - Potion inventory per user
- `recipes` - Discovered recipes per user
- `villager_requests` - Active villager requests per user

## Future Enhancements (Post-MVP)
- Image generation for herbs/potions/villagers (Gemini Nano Banana)
- Apothecary upgrades (greenhouse, cauldrons, shelves)
- Light exploration mode (gather wild herbs at night)
- Familiar system (magical companions)
- More herbs, potions, and villagers
- Daily rewards and quest streaks
- Ambient sounds and music
- Tutorial/onboarding flow

## Testing
- Backend: 22/22 tests passed (`/app/backend/tests/test_moonpetal_backend.py`)
- Frontend: Manually verified all 4 tabs render correctly

## Test Credentials
- Email: demo@moonpetal.com
- Password: demo1234
