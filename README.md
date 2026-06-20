# 🌙 Moonpetal Apothecary

> A cozy fantasy mobile game where you run a magical moonlit apothecary, growing herbs and brewing potions to help villagers heal — body and soul.

Inspired by the warm, intelligent herbal atmosphere of fantasy anime, Moonpetal Apothecary is a relaxing, atmospheric experience designed for bedtime gamers, cozy game enthusiasts, and anyone who needs a quiet magical escape.

---

## ✨ Features

### 🌿 Herb Growing System
- 6 unique magical herbs: **Moonmint, Glowleaf, Ember Blossom, Rain Moss, Silverroot, Dream Moss**
- 6 garden plots with real-time growth timers (3–8 minutes)
- Each herb has environmental preferences (weather, moon phase) and emotional traits (calming, luminous, dream, etc.)

### 🧪 Potion Brewing System
- Interactive cauldron with 2-ingredient combination mechanics
- 10 hidden potion recipes to discover through experimentation
- Recipes target real emotions: insomnia, anxiety, creative block, sadness, weariness

### 👥 Villager Request System
- 8 villagers with rotating emotional requests
- Pre-written cozy dialogues that feel warm rather than dramatic
- Earn coins and reputation for helping the townsfolk

### 🌧️ Atmosphere System
- Day/night cycle with cozy moonlit visuals
- 2 weather types (clear / rain) that affect herb preferences
- 2 moon phases (new / full) influencing growth
- Purple/midnight gradient theme throughout

### 🎨 AI-Generated Art
- **24 dreamy illustrations** pre-generated via **Gemini Nano Banana** (`gemini-3.1-flash-image-preview`)
- Soft-painted watercolor style — herbs, potion bottles, and villager portraits
- Cached in MongoDB for instant load

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Expo (React Native) + TypeScript + Expo Router |
| **State** | Zustand |
| **Backend** | FastAPI + Python 3.11 |
| **Database** | MongoDB (Motor async driver) |
| **Auth** | JWT (bcrypt password hashing) |
| **AI Images** | Gemini Nano Banana via `emergentintegrations` |
| **Theme** | LinearGradient + soft painted aesthetic |

---

## 📁 Project Structure

```
app/
├── backend/
│   ├── server.py              # FastAPI app, all endpoints
│   ├── models.py              # Pydantic models (game entities)
│   ├── game_data.py           # 6 herbs + 10 recipes + 8 villagers
│   ├── auth.py                # JWT + bcrypt utilities
│   ├── image_service.py       # Gemini Nano Banana wrapper
│   ├── generate_assets.py     # One-time asset pre-generation
│   ├── tests/                 # Pytest suite (22 backend tests)
│   ├── requirements.txt
│   └── .env                   # MONGO_URL, EMERGENT_LLM_KEY, SECRET_KEY
│
└── frontend/
    ├── app/
    │   ├── _layout.tsx        # Root layout with auth routing
    │   ├── index.tsx          # Redirect based on auth state
    │   ├── (auth)/
    │   │   ├── login.tsx
    │   │   └── register.tsx
    │   └── (tabs)/
    │       ├── _layout.tsx    # Bottom tab navigation
    │       ├── garden.tsx     # Plant + harvest herbs
    │       ├── brewing.tsx    # Interactive cauldron
    │       ├── villagers.tsx  # Fulfill requests
    │       └── profile.tsx    # Stats + conditions + logout
    └── src/
        ├── api/client.ts      # Axios + auth interceptor
        ├── stores/
        │   ├── authStore.ts   # JWT + AsyncStorage
        │   └── gameStore.ts   # Full game state + asset images
        └── components/
            └── AssetImage.tsx # Base64 image with icon fallback
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+ with Yarn
- MongoDB (local or Atlas)
- An `EMERGENT_LLM_KEY` (for AI image generation)

### Backend Setup
```bash
cd backend
pip install -r requirements.txt

# Configure .env
echo 'MONGO_URL="mongodb://localhost:27017"' > .env
echo 'DB_NAME="moonpetal"' >> .env
echo 'EMERGENT_LLM_KEY=your_key_here' >> .env
echo 'SECRET_KEY="your-jwt-secret"' >> .env

# Start server
uvicorn server:app --reload --host 0.0.0.0 --port 8001
```

### Generate AI Assets (one-time)
```bash
cd backend
python generate_assets.py
```
This creates 24 illustrations and caches them in MongoDB. Subsequent calls are instant.

### Frontend Setup
```bash
cd frontend
yarn install
yarn start
```
Scan the Expo QR code with the Expo Go app on iOS/Android, or open in a simulator.

---

## 🎮 Gameplay Loop

1. **Register/login** → start with 100 coins, 3 Moonmint + 2 Glowleaf
2. **Plant herbs** in any of 6 garden plots
3. **Wait 3–8 minutes** for them to grow (weather and moon phase affect bonuses)
4. **Harvest** when ready — herbs go to inventory
5. **Brew potions** in the cauldron by combining 2 ingredients
6. **Discover recipes** — first successful combo unlocks a recipe permanently
7. **Help villagers** by giving them the potion they need → earn coins + reputation
8. **Repeat** with deeper combinations and rarer herbs

---

## 🔌 API Endpoints

### Authentication
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/auth/register` | Create account, returns JWT |
| POST | `/api/auth/login` | Login, returns JWT |

### Game
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/game/state` | Full game state (auth) |
| POST | `/api/garden/plant` | Plant herb in plot (auth) |
| POST | `/api/garden/harvest` | Harvest ready herb (auth) |
| POST | `/api/brew/potion` | Brew with 2 ingredients (auth) |
| POST | `/api/villagers/fulfill` | Fulfill villager request (auth) |

### Info & Assets
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/herbs` | All 6 herbs |
| GET | `/api/recipes` | All 10 potion recipes |
| GET | `/api/assets/bulk/{type}` | All images for `herb`/`potion`/`villager` |
| POST | `/api/assets/generate` | Generate single asset (admin) |

---

## 🧪 Testing

Run the backend test suite:
```bash
cd backend
pytest tests/ -v
```

Current status: **22/22 tests passing** ✅
- Auth (register, login, duplicates, invalid creds)
- Game state initialization
- Plant/harvest with all edge cases
- Brewing (valid recipes, invalid combos, missing inventory)
- Villager fulfillment (correct/wrong potion, unknown villager)
- Info endpoints

---

## 📊 MVP Scope (Implemented)

- ✅ 6 herbs with growth times + preferences
- ✅ 10 potion recipes
- ✅ 8 villagers with rotating requests
- ✅ 2 weather types (clear / rain)
- ✅ 2 moon phases (new / full)
- ✅ Cloud-synced player progress via JWT
- ✅ AI-generated dreamy illustrations
- ✅ 4 tabs: Garden, Brewing, Villagers, Profile

---

## 🔮 Roadmap

- Apothecary upgrades (greenhouse, faster cauldrons, decor shelves)
- Familiar system (cats, owls, fox spirits, mushroom creatures)
- Light exploration mode (gather wild herbs at night, lunar events)
- Ambient sound packs (rain, crackling fire, soft chimes)
- Cosmetic decor shop (cozy-friendly monetization)
- Recipe journal with discovery hints
- Seasonal events
- Tutorial onboarding flow

---

## 🎨 Design Philosophy

> *"Like drinking tea in a magical shop during rainfall."*

The game prioritizes:
- **Atmosphere over action** — no stress, no fail states
- **Discovery over instruction** — experiment to learn
- **Emotional warmth over drama** — villagers feel like real people who need quiet help
- **One-thumb interaction** — bedtime gaming friendly

Avoids:
- Aggressive monetization
- Energy systems / paywalls
- Combat or hardcore mechanics
- Cluttered UI

---

## 📜 License

This project is built as a personal/educational MVP. The art generated via Gemini Nano Banana is original to this game. All code is yours to adapt.

---

## 🌸 Credits

Built with the Emergent Labs platform — full-stack mobile development with E1 AI agent.
