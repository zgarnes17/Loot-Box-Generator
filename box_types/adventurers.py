BOX_TYPE = {
    "key": "adventurers",
    "name": "Adventurer's Box",
    # Adds these items on top of normal loot
    "bonus_items": [
        "Rope (50 ft)",
        "Healer’s Kit",
        "Potion of Healing",
        "Antitoxin",
        "Grappling Hook",
        "Explorer’s Map (local region)",
        "Climber’s Kit",
        "Torch Bundle (10)",
    ],
    "bonus_roll": "1d2",  # 1–2 bonus items
    # Modifiers (optional)
    "rarity_bias": {  # adds/subtracts weight for each rarity
        "common": +10,
        "uncommon": +5,
        "rare": 0,
        "very rare": 0,
        "legendary": 0,
    },
    "coin_multiplier": 1.0,
}