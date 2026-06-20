from models import HerbInfo, HerbType, HerbTrait, WeatherType, MoonPhase, PotionRecipe, PotionType, VillagerRequest

# ============= HERB DEFINITIONS =============
HERBS_DATA = [
    HerbInfo(
        id="moonmint",
        name="Moonmint",
        type=HerbType.MOONMINT,
        traits=[HerbTrait.CALMING, HerbTrait.LUMINOUS],
        growth_time_minutes=3,  # 3 minutes for MVP testing
        prefers_weather=WeatherType.CLEAR,
        prefers_moon=MoonPhase.FULL,
        description="A silvery herb that glows softly under moonlight. Brings calm to troubled minds.",
        rarity="common"
    ),
    HerbInfo(
        id="glowleaf",
        name="Glowleaf",
        type=HerbType.GLOWLEAF,
        traits=[HerbTrait.LUMINOUS, HerbTrait.SOOTHING],
        growth_time_minutes=5,
        prefers_weather=WeatherType.CLEAR,
        prefers_moon=MoonPhase.FULL,
        description="Leaves that shimmer with inner light. Used in potions that brighten the spirit.",
        rarity="common"
    ),
    HerbInfo(
        id="ember_blossom",
        name="Ember Blossom",
        type=HerbType.EMBER_BLOSSOM,
        traits=[HerbTrait.HEAT, HerbTrait.MEMORY],
        growth_time_minutes=7,
        prefers_weather=WeatherType.CLEAR,
        prefers_moon=None,
        description="Warm petals that retain heat long after picking. Awakens dormant memories.",
        rarity="uncommon"
    ),
    HerbInfo(
        id="rain_moss",
        name="Rain Moss",
        type=HerbType.RAIN_MOSS,
        traits=[HerbTrait.SOOTHING, HerbTrait.CALMING],
        growth_time_minutes=4,
        prefers_weather=WeatherType.RAIN,
        prefers_moon=None,
        description="Soft moss that thrives in rain. Its touch is like a gentle lullaby.",
        rarity="common"
    ),
    HerbInfo(
        id="silverroot",
        name="Silverroot",
        type=HerbType.SILVERROOT,
        traits=[HerbTrait.MEMORY, HerbTrait.LUMINOUS],
        growth_time_minutes=8,
        prefers_weather=WeatherType.RAIN,
        prefers_moon=MoonPhase.NEW,
        description="Ancient roots that remember every season. Helps restore forgotten thoughts.",
        rarity="rare"
    ),
    HerbInfo(
        id="dream_moss",
        name="Dream Moss",
        type=HerbType.DREAM_MOSS,
        traits=[HerbTrait.DREAM, HerbTrait.CALMING],
        growth_time_minutes=6,
        prefers_weather=WeatherType.RAIN,
        prefers_moon=MoonPhase.FULL,
        description="Ethereal moss that grows in moonlit rain. Brings peaceful dreams.",
        rarity="uncommon"
    ),
]

# ============= POTION RECIPES =============
POTION_RECIPES = [
    PotionRecipe(
        potion_type=PotionType.SLEEP_POTION,
        name="Sleep Potion",
        ingredients=[HerbType.MOONMINT, HerbType.RAIN_MOSS],
        description="A gentle remedy for insomnia. Brings deep, restful sleep."
    ),
    PotionRecipe(
        potion_type=PotionType.CALM_ELIXIR,
        name="Calm Elixir",
        ingredients=[HerbType.MOONMINT, HerbType.GLOWLEAF],
        description="Soothes anxiety and racing thoughts. Like a warm hug in a bottle."
    ),
    PotionRecipe(
        potion_type=PotionType.MEMORY_TONIC,
        name="Memory Tonic",
        ingredients=[HerbType.EMBER_BLOSSOM, HerbType.SILVERROOT],
        description="Sharpens the mind and recalls forgotten moments."
    ),
    PotionRecipe(
        potion_type=PotionType.DREAM_BREW,
        name="Dream Brew",
        ingredients=[HerbType.DREAM_MOSS, HerbType.MOONMINT],
        description="Encourages vivid, pleasant dreams. Popular with artists."
    ),
    PotionRecipe(
        potion_type=PotionType.GLOW_SERUM,
        name="Glow Serum",
        ingredients=[HerbType.GLOWLEAF, HerbType.SILVERROOT],
        description="Brings inner radiance and confidence."
    ),
    PotionRecipe(
        potion_type=PotionType.WARMTH_DRAUGHT,
        name="Warmth Draught",
        ingredients=[HerbType.EMBER_BLOSSOM, HerbType.RAIN_MOSS],
        description="Fills the heart with warmth on cold, lonely nights."
    ),
    PotionRecipe(
        potion_type=PotionType.PEACE_PHILTRE,
        name="Peace Philtre",
        ingredients=[HerbType.RAIN_MOSS, HerbType.DREAM_MOSS],
        description="Brings profound peace and acceptance."
    ),
    PotionRecipe(
        potion_type=PotionType.FOCUS_ESSENCE,
        name="Focus Essence",
        ingredients=[HerbType.EMBER_BLOSSOM, HerbType.GLOWLEAF],
        description="Clears the mind fog and sharpens concentration."
    ),
    PotionRecipe(
        potion_type=PotionType.JOY_NECTAR,
        name="Joy Nectar",
        ingredients=[HerbType.GLOWLEAF, HerbType.DREAM_MOSS],
        description="Lifts spirits and brings gentle happiness."
    ),
    PotionRecipe(
        potion_type=PotionType.HOPE_INFUSION,
        name="Hope Infusion",
        ingredients=[HerbType.MOONMINT, HerbType.SILVERROOT],
        description="Restores hope to weary hearts."
    ),
]

# ============= VILLAGER DATA =============
VILLAGERS_DATA = [
    {
        "id": "clara",
        "name": "Clara the Weaver",
        "ailments": [
            {"ailment": "insomnia", "potion": PotionType.SLEEP_POTION, "dialogue": "I haven't slept well in weeks... my mind won't rest."},
            {"ailment": "anxiety", "potion": PotionType.CALM_ELIXIR, "dialogue": "My worries feel overwhelming lately."},
        ]
    },
    {
        "id": "marcus",
        "name": "Marcus the Scholar",
        "ailments": [
            {"ailment": "memory loss", "potion": PotionType.MEMORY_TONIC, "dialogue": "I can't remember where I placed my research notes..."},
            {"ailment": "lack of focus", "potion": PotionType.FOCUS_ESSENCE, "dialogue": "My mind wanders too much. I can't concentrate."},
        ]
    },
    {
        "id": "luna",
        "name": "Luna the Artist",
        "ailments": [
            {"ailment": "creative block", "potion": PotionType.DREAM_BREW, "dialogue": "My imagination feels... empty. I need inspiration."},
            {"ailment": "sadness", "potion": PotionType.JOY_NECTAR, "dialogue": "Everything feels gray today."},
        ]
    },
    {
        "id": "elder_iris",
        "name": "Elder Iris",
        "ailments": [
            {"ailment": "weariness", "potion": PotionType.HOPE_INFUSION, "dialogue": "These old bones are tired... but my heart is more so."},
            {"ailment": "cold", "potion": PotionType.WARMTH_DRAUGHT, "dialogue": "The chill has settled deep in my bones."},
        ]
    },
    {
        "id": "thomas",
        "name": "Thomas the Baker",
        "ailments": [
            {"ailment": "stress", "potion": PotionType.CALM_ELIXIR, "dialogue": "The bakery demands never stop... I need peace."},
            {"ailment": "insomnia", "potion": PotionType.SLEEP_POTION, "dialogue": "I wake at 3am every night, worrying about tomorrow."},
        ]
    },
    {
        "id": "sophia",
        "name": "Sophia the Gardener",
        "ailments": [
            {"ailment": "inner darkness", "potion": PotionType.GLOW_SERUM, "dialogue": "I feel like my light has dimmed."},
            {"ailment": "restlessness", "potion": PotionType.PEACE_PHILTRE, "dialogue": "I can't find peace within myself."},
        ]
    },
    {
        "id": "oliver",
        "name": "Oliver the Merchant",
        "ailments": [
            {"ailment": "worry", "potion": PotionType.PEACE_PHILTRE, "dialogue": "My worries about trade routes keep me up at night."},
            {"ailment": "fatigue", "potion": PotionType.FOCUS_ESSENCE, "dialogue": "I'm so tired, but I must stay sharp."},
        ]
    },
    {
        "id": "emma",
        "name": "Emma the Musician",
        "ailments": [
            {"ailment": "nightmares", "potion": PotionType.DREAM_BREW, "dialogue": "My dreams have turned dark... I need gentle ones."},
            {"ailment": "melancholy", "potion": PotionType.JOY_NECTAR, "dialogue": "The music in my heart has gone quiet."},
        ]
    },
]
