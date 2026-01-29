import random
from dataclasses import dataclass
from typing import List, Tuple, Dict
import tkinter as tk
from tkinter import ttk, messagebox
from Items.common import COMMON_ITEMS
from Items.uncommon import UNCOMMON_ITEMS
from Items.rare import RARE_ITEMS
from Items.very_rare import VERY_RARE_ITEMS
from Items.legendary import LEGENDARY_ITEMS
from Items.gems import GEMS
from Items.quirks import QUIRKS
from Items.art import ART_OBJECTS
from box_types.adventurers import BOX_TYPE as ADVENTURERS_BOX
from box_types.lucky_ass_bitch import BOX_TYPE as LUCKY_ASS_BITCH_BOX
from pathlib import Path

BASE_DIR = Path(__file__).parent

CHEST_IMAGES = {
    "bronze": {
        "closed": BASE_DIR / "assets" / "bronze_closed.png",
        "open":   BASE_DIR / "assets" / "bronze_open.png",
    },
    "silver": {
        "closed": BASE_DIR / "assets" / "silver_closed.png",
        "open":   BASE_DIR / "assets" / "silver_open.png",
    },
    "gold": {
        "closed": BASE_DIR / "assets" / "gold_closed.png",
        "open":   BASE_DIR / "assets" / "gold_open.png",
    },
    "platinum": {
        "closed": BASE_DIR / "assets" / "platinum_closed.png",
        "open":   BASE_DIR / "assets" / "platinum_open.png",
    },
    "legendary": {
        "closed": BASE_DIR / "assets" / "legendary_closed.png",
        "open":   BASE_DIR / "assets" / "legendary_open.png",
    },
    "celestial": {
        "closed": BASE_DIR / "assets" / "celestial_closed.png",
        "open":   BASE_DIR / "assets" / "celestial_open.png",
    },
}

SHAKE_PROFILE = {
    "bronze":    {"loops": 1, "delay": 35, "amp": 6},
    "silver":    {"loops": 2, "delay": 33, "amp": 7},
    "gold":      {"loops": 3, "delay": 30, "amp": 8},
    "platinum":  {"loops": 6, "delay": 28, "amp": 9},
    "legendary": {"loops": 8, "delay": 26, "amp": 10},
    "celestial": {"loops": 10, "delay": 24, "amp": 12},
}
# ----------------------------
# Dice + helpers
# ----------------------------

def roll(dice: str) -> int:
    s = dice.lower().replace(" ", "")
    if "d" not in s:
        raise ValueError("Dice must include 'd' (e.g., '2d6+1').")

    n_str, rest = s.split("d", 1)
    n = int(n_str) if n_str else 1

    mod = 0
    if "+" in rest:
        m_str, mod_str = rest.split("+", 1)
        mod = int(mod_str)
    elif "-" in rest:
        m_str, mod_str = rest.split("-", 1)
        mod = -int(mod_str)
    else:
        m_str = rest

    m = int(m_str)
    if n <= 0 or m <= 0:
        raise ValueError("Dice counts and sides must be positive.")

    return sum(random.randint(1, m) for _ in range(n)) + mod


def roll_with_multiplier(expr: str) -> int:
    s = expr.replace(" ", "")
    if "*" in s:
        dice_part, mult_part = s.split("*", 1)
        return roll(dice_part) * int(mult_part)
    return roll(s)


def weighted_choice(weighted_items: List[Tuple[str, int]]) -> str:
    values = [v for v, w in weighted_items]
    weights = [w for v, w in weighted_items]
    return random.choices(values, weights=weights, k=1)[0]


# ----------------------------
# Loot data
# ----------------------------

ITEMS_BY_RARITY = {
    "common": COMMON_ITEMS,
    "uncommon": UNCOMMON_ITEMS,
    "rare": RARE_ITEMS,
    "very rare": VERY_RARE_ITEMS,
    "legendary": LEGENDARY_ITEMS,
}

BOX_TYPES = {
    ADVENTURERS_BOX["key"]: ADVENTURERS_BOX,
    LUCKY_ASS_BITCH_BOX["key"]: LUCKY_ASS_BITCH_BOX,
}

@dataclass
class LootBoxTier:
    name: str
    rarity_weights: List[Tuple[str, int]]
    coins: Dict[str, str]
    gem_roll: str
    art_roll: str
    extra_magic_roll: str


TIERS: Dict[str, LootBoxTier] = {
    "bronze": LootBoxTier(
        name="Bronze",
        rarity_weights=[("common", 75), ("uncommon", 20), ("rare", 5), ("very rare", 0), ("legendary", 0)],
        coins={"cp": "6d6*10", "sp": "4d6*10", "gp": "2d6*5"},
        gem_roll="1d2-1",
        art_roll="1d2-1",
        extra_magic_roll="1d2-1",
    ),
    "silver": LootBoxTier(
        name="Silver",
        rarity_weights=[("common", 50), ("uncommon", 35), ("rare", 15), ("very rare", 0), ("legendary", 0)],
        coins={"sp": "6d6*10", "gp": "4d6*10"},
        gem_roll="1d3-1",
        art_roll="1d3-1",
        extra_magic_roll="1d3-1",
    ),
    "gold": LootBoxTier(
        name="Gold",
        rarity_weights=[("common", 30), ("uncommon", 40), ("rare", 20), ("very rare", 10), ("legendary", 0)],
        coins={"gp": "6d6*10", "pp": "2d6*10"},
        gem_roll="1d3",
        art_roll="1d2",
        extra_magic_roll="1d2",
    ),
    "platinum": LootBoxTier(
        name="Platinum",
        rarity_weights=[("common", 10), ("uncommon", 35), ("rare", 30), ("very rare", 20), ("legendary", 5)],
        coins={"gp": "8d6*10", "pp": "4d6*10"},
        gem_roll="1d4",
        art_roll="1d3",
        extra_magic_roll="1d3",
    ),
    "legendary": LootBoxTier(
        name="Legendary",
        rarity_weights=[("common", 0), ("uncommon", 20), ("rare", 35), ("very rare", 30), ("legendary", 15)],
        coins={"gp": "10d6*10", "pp": "6d6*10"},
        gem_roll="1d4+1",
        art_roll="1d3+1",
        extra_magic_roll="1d3+1",
    ),
    "celestial": LootBoxTier(
        name="Celestial",
        rarity_weights=[("common", 0), ("uncommon", 0), ("rare", 25), ("very rare", 40), ("legendary", 35)],
        coins={"pp": "10d6*10"},
        gem_roll="2d4",
        art_roll="1d4+1",
        extra_magic_roll="1d4+1",
    ),
}

TIER_BADGES = {
    "bronze": "🟤",
    "silver": "⚪",
    "gold": "🟡",
    "platinum": "🔷",
    "legendary": "🔥",
    "celestial": "✨",
}


# ----------------------------
# Loot generation
# ----------------------------

def generate_loot_box(tier_key: str, box_type_key: str) -> Dict:
    tier = TIERS[tier_key]

    box_type = BOX_TYPES.get(box_type_key)
    if not box_type:
        raise ValueError(f"Unknown box type '{box_type_key}'. Available: {', '.join(BOX_TYPES.keys())}")

    biased_weights = []
    bias = box_type.get("rarity_bias", {})

    for rarity, weight in tier.rarity_weights:
        new_w = max(0, weight + int(bias.get(rarity, 0)))
        biased_weights.append((rarity, new_w))

    # If all weights became 0 by mistake, fall back to original
    if sum(w for _, w in biased_weights) == 0:
        biased_weights = tier.rarity_weights

    main_rarity = weighted_choice(biased_weights)
    main_item = random.choice(ITEMS_BY_RARITY[main_rarity])

    coin_mult = float(box_type.get("coin_multiplier", 1.0))

    coins_out = {}
    for denom, dice_expr in tier.coins.items():
        amt = roll_with_multiplier(dice_expr)
        amt = int(round(amt * coin_mult))
        if amt > 0:
            coins_out[denom] = amt

    gems_n = max(0, roll(tier.gem_roll))
    art_n = max(0, roll(tier.art_roll))
    extra_n = max(0, roll(tier.extra_magic_roll))

    gems = [random.choice(GEMS) for _ in range(gems_n)]
    art = [random.choice(ART_OBJECTS) for _ in range(art_n)]

    extras = []
    for _ in range(extra_n):
        r = weighted_choice(tier.rarity_weights)
        extras.append(f"{random.choice(ITEMS_BY_RARITY[r])} ({r})")

    quirk = random.choice(QUIRKS)

    bonus_items = []
    bonus_roll = box_type.get("bonus_roll")
    bonus_pool = box_type.get("bonus_items", [])

    if bonus_roll and bonus_pool:
        bonus_n = max(0, roll(bonus_roll))
        bonus_items = [random.choice(bonus_pool) for _ in range(bonus_n)]

    return {
        "tier_key": tier_key,
        "tier": tier.name,
        "coins": coins_out,
        "main_magic_item": f"{main_item} ({main_rarity})",
        "extra_magic_items": extras,
        "gems": gems,
        "art_objects": art,
        "flavor_quirk": quirk,
        "box_type_key": box_type_key,
        "box_type": box_type["name"],
        "bonus_items": bonus_items,
    }


def format_loot(loot: Dict) -> str:
    lines = []
    lines.append(f"=== {loot['tier']} {loot.get('box_type', 'Unknown')} ===")
    lines.append("-" * 28)
    lines.append(f"Main Magic Item: {loot['main_magic_item']}")
    lines.append(f"Flavor: {loot['flavor_quirk']}")
    lines.append("")

    if loot["coins"]:
        coin_str = ", ".join(f"{v} {k}" for k, v in loot["coins"].items())
        lines.append(f"Coins: {coin_str}")
    else:
        lines.append("Coins: (none)")

    if loot["gems"]:
        lines.append("\nGems:")
        lines.extend(f"  - {g}" for g in loot["gems"])

    if loot["art_objects"]:
        lines.append("\nArt Objects:")
        lines.extend(f"  - {a}" for a in loot["art_objects"])

    if loot["extra_magic_items"]:
        lines.append("\nExtra Magic Items:")
        lines.extend(f"  - {x}" for x in loot["extra_magic_items"])

    if loot.get("bonus_items"):
        lines.append("\nBonus Items:")
        lines.extend(f"  - {b}" for b in loot["bonus_items"])

    return "\n".join(lines)


# ----------------------------
# Opening window (animated chest)
# ----------------------------

def open_loot_window(parent: tk.Tk, loot: Dict):
    tier_key = loot["tier_key"]

    # --- sanity check: files exist ---
    closed_path = CHEST_IMAGES[tier_key]["closed"]
    open_path = CHEST_IMAGES[tier_key]["open"]
    if not closed_path.exists():
        raise FileNotFoundError(f"Missing image: {closed_path}")
    if not open_path.exists():
        raise FileNotFoundError(f"Missing image: {open_path}")

    w = tk.Toplevel(parent)
    w.title(f"{loot['tier']} - {loot.get('box_type', '')}")
    w.geometry("820x620")
    w.minsize(720, 560)
    w.transient(parent)

    header = ttk.Frame(w, padding=12)
    header.pack(fill="x")

    ttk.Label(header, text=loot["tier"], font=("Segoe UI", 16, "bold")).pack(side="left")
    status = ttk.Label(header, text="Click OPEN to reveal!")
    status.pack(side="right")

    ttk.Label(
        header,
        text=loot.get("box_type", ""),
        font=("Segoe UI", 16, "bold"),
    ).pack(anchor="w")

    # --- image area ---
    img_frame = ttk.Frame(w, padding=(12, 8))
    img_frame.pack(fill="x")

    # Load both images up front so swapping is instant
    chest_closed_img = tk.PhotoImage(file=str(closed_path))
    chest_open_img = tk.PhotoImage(file=str(open_path))

    # Use a normal tk.Label (easier to move for "shake")
    chest_label = tk.Label(img_frame, image=chest_closed_img, bd=0)
    chest_label.image = chest_closed_img  # keep reference!
    chest_label.pack()

    # --- output area ---
    out_frame = ttk.Frame(w, padding=(12, 0, 12, 12))
    out_frame.pack(fill="both", expand=True)

    output = tk.Text(out_frame, wrap="word", height=12)
    output.pack(fill="both", expand=True)
    output.insert("1.0", "Ready to open...\n")
    output.configure(state="disabled")

    btns = ttk.Frame(w, padding=(12, 0, 12, 12))
    btns.pack(fill="x")

    opened = {"done": False}
    anim = {"running": False}

    def set_output(text: str):
        output.configure(state="normal")
        output.delete("1.0", "end")
        output.insert("1.0", text)
        output.configure(state="disabled")

    def reveal():
        # swap to open image
        chest_label.configure(image=chest_open_img)
        chest_label.image = chest_open_img  # keep reference!
        status.configure(text="Revealed!")
        set_output(format_loot(loot))
        opened["done"] = True
        anim["running"] = False

    def shake_then_open():
        if anim["running"]:
            return
        anim["running"] = True
        status.configure(text="Opening...")

        # Switch to "place" temporarily for movement
        chest_label.pack_forget()
        chest_label.place(relx=0.5, rely=0.0, anchor="n")  # top center

        profile = SHAKE_PROFILE.get(tier_key, {"loops": 2, "delay": 35, "amp": 6})
        loops = profile["loops"]
        delay_ms = profile["delay"]
        amp = profile["amp"]

        base = [0, -1, 1, -2, 2, -2, 2, -1, 1, 0]
        offsets = []
        for _ in range(loops):
            offsets.extend([x * amp for x in base])

        def step(i: int):
            if i >= len(offsets):
                reveal_pause = 120 + (loops * 60)  # longer pause for higher tiers
                w.after(reveal_pause, reveal)
                return
            chest_label.place_configure(x=offsets[i])
            w.after(delay_ms, lambda: step(i + 1))

        step(0)

    def on_open():
        if opened["done"]:
            return
        set_output("✨ The chest creaks... magic spills out... ✨\n")
        shake_then_open()

    def on_copy():
        if not opened["done"]:
            messagebox.showinfo("Not yet", "Open the box first!")
            return
        w.clipboard_clear()
        w.clipboard_append(format_loot(loot))
        messagebox.showinfo("Copied", "Loot copied to clipboard!")

    ttk.Button(btns, text="OPEN", command=on_open).pack(side="left")
    ttk.Button(btns, text="Copy Loot", command=on_copy).pack(side="left", padx=8)
    ttk.Button(btns, text="Close", command=w.destroy).pack(side="right")


# ----------------------------
# Main window (tier buttons)
# ----------------------------

def run_gui():
    root = tk.Tk()
    root.title("D&D Loot Box Generator")
    root.geometry("900x560")
    root.minsize(820, 520)

    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure("App.TFrame", background="#141414")
    style.configure("Panel.TFrame", background="#1d1d1d")
    style.configure("Title.TLabel", background="#141414", foreground="white", font=("Segoe UI", 18, "bold"))
    style.configure("Text.TLabel", background="#141414", foreground="#d7d7d7")
    style.configure("Small.TLabel", background="#141414", foreground="#aaaaaa", font=("Segoe UI", 10))

    TIER_COLORS = {
        "bronze":   "#b87333",
        "silver":   "#c0c0c0",
        "gold":     "#d4af37",
        "platinum": "#7aaed6",
        "legendary":"#ff6a2a",
        "celestial":"#b58cff",
    }

    # If you already defined TIER_ICONS globally, remove this block
    TIER_ICONS = {
        "bronze": "🟤",
        "silver": "⚪",
        "gold": "🟡",
        "platinum": "🔷",
        "legendary": "🔥",
        "celestial": "✨",
    }

    for tier_key, hex_color in TIER_COLORS.items():
        style_name = f"{tier_key}.TButton"
        style.configure(
            style_name,
            background=hex_color,
            foreground="black",
            padding=(10, 8),
            font=("Segoe UI", 10, "bold"),
        )
        style.map(style_name, background=[("active", hex_color), ("pressed", hex_color)])

    main = ttk.Frame(root, style="App.TFrame")
    main.pack(fill="both", expand=True)

    left_panel = ttk.Frame(main, style="Panel.TFrame", padding=12)
    left_panel.pack(side="left", fill="y")

    ttk.Label(left_panel, text="Loot Tiers", style="Text.TLabel", font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 10))

    for tier_key, tier in TIERS.items():
        ttk.Button(
            left_panel,
            text=f"{TIER_ICONS[tier_key]}  {tier.name}",
            style=f"{tier_key}.TButton",
            command=lambda t=tier_key: on_tier_click(
                root,
                t,
                display_to_key.get(type_var.get(), default_key)  # ✅ safe fallback
            ),
        ).pack(fill="x", pady=6)

    right_panel = ttk.Frame(main, style="App.TFrame", padding=16)
    right_panel.pack(side="right", fill="both", expand=True)

    ttk.Label(right_panel, text="Loot Box Generator", style="Title.TLabel").pack(anchor="nw")
    ttk.Label(
        right_panel,
        text="Click a tier on the left to generate loot and play the open animation.",
        style="Text.TLabel",
        wraplength=560,
        justify="left",
    ).pack(anchor="nw", pady=(12, 0))

    ttk.Label(
        right_panel,
        text="Tip: Legendary/Celestial tiers can be campaign-changing.",
        style="Small.TLabel",
        wraplength=560,
        justify="left",
    ).pack(anchor="nw", pady=(10, 0))

    # --- Box Type selector (dropdown) ---
    default_key = "adventurers"

    # dropdown shows display names, so the variable must hold a display name
    type_var = tk.StringVar(value=BOX_TYPES[default_key]["name"])

    type_dropdown = ttk.Combobox(
        right_panel,
        textvariable=type_var,
        state="readonly",
        values=[BOX_TYPES[k]["name"] for k in BOX_TYPES],  # display names
        width=30,
    )
    type_dropdown.pack(anchor="nw")

    display_to_key = {BOX_TYPES[k]["name"]: k for k in BOX_TYPES}

    root.mainloop()


def on_tier_click(root: tk.Tk, tier_key: str, box_type_key: str):
    try:
        loot = generate_loot_box(tier_key, box_type_key)
        open_loot_window(root, loot)
    except Exception as e:
        messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    run_gui()