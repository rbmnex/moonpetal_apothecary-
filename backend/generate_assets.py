#!/usr/bin/env python3
"""Pre-generate all herb, potion, and villager images via the API."""
import requests
import time
import sys

BASE_URL = "http://localhost:8001/api"

HERBS = ["moonmint", "glowleaf", "ember_blossom", "rain_moss", "silverroot", "dream_moss"]

POTIONS = [
    "sleep_potion", "calm_elixir", "memory_tonic", "dream_brew", "glow_serum",
    "warmth_draught", "peace_philtre", "focus_essence", "joy_nectar", "hope_infusion"
]

VILLAGERS = ["clara", "marcus", "luna", "elder_iris", "thomas", "sophia", "oliver", "emma"]


def generate(asset_type: str, asset_id: str) -> bool:
    try:
        r = requests.post(
            f"{BASE_URL}/assets/generate",
            json={"asset_type": asset_type, "asset_id": asset_id},
            timeout=120,
        )
        if r.status_code == 200:
            data = r.json()
            cached = data.get("cached", False)
            img = data.get("image_base64", "")
            size_kb = len(img) // 1024 if img else 0
            print(f"  ✓ {asset_type}/{asset_id} - {'cached' if cached else 'generated'} ({size_kb} KB)")
            return True
        else:
            print(f"  ✗ {asset_type}/{asset_id} - HTTP {r.status_code}: {r.text[:100]}")
            return False
    except Exception as e:
        print(f"  ✗ {asset_type}/{asset_id} - {str(e)[:100]}")
        return False


def main():
    print("=" * 60)
    print("Pre-generating Moonpetal Apothecary assets...")
    print("=" * 60)
    
    print(f"\n[Herbs] {len(HERBS)} items")
    for h in HERBS:
        generate("herb", h)
        time.sleep(1)
    
    print(f"\n[Potions] {len(POTIONS)} items")
    for p in POTIONS:
        generate("potion", p)
        time.sleep(1)
    
    print(f"\n[Villagers] {len(VILLAGERS)} items")
    for v in VILLAGERS:
        generate("villager", v)
        time.sleep(1)
    
    # Check final count
    r = requests.get(f"{BASE_URL}/assets/list/all")
    if r.status_code == 200:
        print(f"\n{'=' * 60}")
        print(f"Total cached assets: {r.json().get('count', 0)}")
        print("=" * 60)


if __name__ == "__main__":
    main()
