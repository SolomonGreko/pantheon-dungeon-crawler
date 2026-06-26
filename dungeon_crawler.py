#!/usr/bin/env python3
"""
Hephaestus Forge — Dungeon Crawler
A procedural terminal-based roguelike.
Single file, stdlib only (curses + random).
Turn-based combat, loot, permadeath, scoring.

Task: b65f09b4-43e9-4f7c-9c27-a8850155ec62
Build: Hephaestus
"""

import curses
import random
import textwrap
import time
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

# ═══════════════════════════════════════════════════════════════════════
# Constants
# ═══════════════════════════════════════════════════════════════════════

MAP_WIDTH = 55
MAP_HEIGHT = 19
STATUS_WIDTH = 25
MIN_ROOMS = 5
MAX_ROOMS = 9
ROOM_MIN_SIZE = 3
ROOM_MAX_SIZE = 8
BOSS_FLOOR_INTERVAL = 5

# ═══════════════════════════════════════════════════════════════════════
# Enums & Data Classes
# ═══════════════════════════════════════════════════════════════════════

class Tile(Enum):
    WALL = auto()
    FLOOR = auto()
    DOOR = auto()
    STAIRS = auto()
    UNEXPLORED = auto()

class RoomType(Enum):
    ENTRANCE = auto()
    EMPTY = auto()
    ENEMY = auto()
    LOOT = auto()
    STAIRS_DOWN = auto()
    BOSS = auto()

class Rarity(Enum):
    COMMON = (1, "Common", 0.50, 1.0)
    UNCOMMON = (2, "Uncommon", 0.30, 1.5)
    RARE = (3, "Rare", 0.15, 2.2)
    LEGENDARY = (4, "Legendary", 0.05, 3.5)

    def __init__(self, tier, label, chance, mult):
        self.tier = tier
        self.label = label
        self.chance = chance
        self.mult = mult

class ItemType(Enum):
    HEALING_POTION = auto()
    GREAT_HEALING = auto()
    SUPER_HEALING = auto()
    STRENGTH_ELIXIR = auto()
    DEFENSE_TONIC = auto()
    WEAPON = auto()
    ARMOR = auto()
    SCROLL_ESCAPE = auto()

class CombatAction(Enum):
    ATTACK = auto()
    USE_ITEM = auto()
    FLEE = auto()

@dataclass
class Item:
    name: str
    item_type: ItemType
    rarity: Rarity
    description: str
    value: int = 0

    def use_effect(self, player: "Player") -> str:
        if self.item_type == ItemType.HEALING_POTION:
            heal = int(20 * self.rarity.mult)
            actual = player.heal(heal)
            return f"Restored {actual} HP."
        elif self.item_type == ItemType.GREAT_HEALING:
            heal = int(40 * self.rarity.mult)
            actual = player.heal(heal)
            return f"Restored {actual} HP."
        elif self.item_type == ItemType.SUPER_HEALING:
            heal = int(80 * self.rarity.mult)
            actual = player.heal(heal)
            return f"Restored {actual} HP."
        elif self.item_type == ItemType.STRENGTH_ELIXIR:
            boost = int(3 * self.rarity.mult)
            player.base_attack += boost
            return f"Attack +{boost} permanently!"
        elif self.item_type == ItemType.DEFENSE_TONIC:
            boost = int(2 * self.rarity.mult)
            player.base_defense += boost
            return f"Defense +{boost} permanently!"
        elif self.item_type == ItemType.WEAPON:
            boost = int(4 * self.rarity.mult)
            player.base_attack += boost
            return f"Equipped! Attack +{boost}."
        elif self.item_type == ItemType.ARMOR:
            boost = int(3 * self.rarity.mult)
            player.base_defense += boost
            return f"Equipped! Defense +{boost}."
        elif self.item_type == ItemType.SCROLL_ESCAPE:
            return "You feel a magical pull..."
        return "Nothing happens."

    @property
    def is_consumable(self) -> bool:
        return self.item_type in (
            ItemType.HEALING_POTION, ItemType.GREAT_HEALING,
            ItemType.SUPER_HEALING, ItemType.STRENGTH_ELIXIR,
            ItemType.DEFENSE_TONIC, ItemType.SCROLL_ESCAPE
        )

@dataclass
class Player:
    name: str = "Adventurer"
    max_hp: int = 100
    hp: int = 100
    base_attack: int = 5
    base_defense: int = 2
    x: int = 0
    y: int = 0
    inventory: list[Item] = field(default_factory=list)
    enemies_killed: int = 0
    floors_cleared: int = 0
    items_collected: int = 0
    bosses_killed: int = 0
    gold: int = 0

    @property
    def attack(self) -> int:
        return self.base_attack

    @property
    def defense(self) -> int:
        return self.base_defense

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def heal(self, amount: int) -> int:
        old = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old

    def take_damage(self, amount: int) -> int:
        actual = max(0, amount - self.defense)
        actual = max(1, actual)  # minimum 1 damage
        self.hp = max(0, self.hp - actual)
        return actual

    def score(self) -> int:
        return (
            self.enemies_killed * 100 +
            self.floors_cleared * 500 +
            self.items_collected * 50 +
            self.bosses_killed * 1000 +
            self.gold * 10
        )

@dataclass
class Enemy:
    name: str
    emoji: str
    hp: int
    max_hp: int
    attack: int
    defense: int
    xp_reward: int
    gold_reward: int
    is_boss: bool = False
    description: str = ""

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, amount: int) -> int:
        actual = max(0, amount - self.defense)
        actual = max(1, actual)
        self.hp = max(0, self.hp - actual)
        return actual

@dataclass
class Room:
    x: int
    y: int
    w: int
    h: int
    room_type: RoomType = RoomType.EMPTY
    enemy: Optional[Enemy] = None
    loot: list[Item] = field(default_factory=list)
    explored: bool = False

    @property
    def center(self):
        return (self.x + self.w // 2, self.y + self.h // 2)

# ═══════════════════════════════════════════════════════════════════════
# Enemy Definitions
# ═══════════════════════════════════════════════════════════════════════

ENEMY_POOL = {
    "rat": Enemy("Giant Rat", "r", 15, 15, 3, 0, 10, 5, description="A mangy rodent with yellowed fangs."),
    "skeleton": Enemy("Skeleton", "S", 25, 25, 5, 1, 20, 10, description="Bones rattling with undeath."),
    "slime": Enemy("Acid Slime", "s", 20, 20, 4, 0, 15, 8, description="A quivering blob of corrosive goo."),
    "spider": Enemy("Cave Spider", "A", 18, 18, 6, 0, 12, 7, description="Eight-legged hunter of the dark."),
    "goblin": Enemy("Goblin", "g", 22, 22, 4, 1, 15, 12, description="A green-skinned trickster with a rusty blade."),
    "orc": Enemy("Orc Warrior", "O", 35, 35, 7, 2, 25, 18, description="A brutal tusked fighter."),
    "wraith": Enemy("Wraith", "W", 30, 30, 8, 3, 30, 20, description="A spectral horror, half in shadow."),
    "troll": Enemy("Cave Troll", "T", 50, 50, 10, 4, 40, 25, description="A lumbering brute with moss-covered hide."),
    "warlock": Enemy("Dark Warlock", "D", 40, 40, 12, 3, 45, 30, description="Eyes burning with forbidden knowledge."),
    "dragon_kin": Enemy("Dragon-Kin", "K", 60, 60, 14, 5, 55, 40, description="Half-dragon monstrosity, scales gleaming."),
}

BOSS_POOL = {
    1: Enemy("Goblin King", "G", 80, 80, 10, 3, 100, 50, is_boss=True, description="Crowned in bones, ruling the first depths."),
    2: Enemy("Skeleton Lord", "L", 120, 120, 14, 5, 175, 80, is_boss=True, description="Commander of an undead legion."),
    3: Enemy("Troll Chieftain", "C", 160, 160, 18, 7, 260, 120, is_boss=True, description="Scarred and massive, chieftain of the deep."),
    4: Enemy("Wraith King", "K", 200, 200, 22, 9, 350, 170, is_boss=True, description="A shadow that drinks light itself."),
    5: Enemy("Elder Dragon", "D", 280, 280, 28, 12, 500, 250, is_boss=True, description="Ancient wyrm, jaws dripping magma."),
}

# ═══════════════════════════════════════════════════════════════════════
# Item Definitions
# ═══════════════════════════════════════════════════════════════════════

ITEM_DEFS = [
    # Healing
    (ItemType.HEALING_POTION, Rarity.COMMON, "Healing Salve", "A basic poultice that stops bleeding."),
    (ItemType.HEALING_POTION, Rarity.UNCOMMON, "Monk's Draught", "A blessed herbal remedy."),
    (ItemType.HEALING_POTION, Rarity.RARE, "Elven Cordial", "Gleaming liquid that mends flesh."),
    (ItemType.GREAT_HEALING, Rarity.UNCOMMON, "Greater Healing Potion", "A potent red vial."),
    (ItemType.GREAT_HEALING, Rarity.RARE, "Phoenix Tear", "Said to contain a sliver of rebirth."),
    (ItemType.SUPER_HEALING, Rarity.RARE, "Vial of Life", "Pulses with warm, golden light."),
    (ItemType.SUPER_HEALING, Rarity.LEGENDARY, "Ambrosia", "Drink of the gods themselves."),
    # Stat boosts
    (ItemType.STRENGTH_ELIXIR, Rarity.UNCOMMON, "Ogre's Might", "A thick, bitter brew."),
    (ItemType.STRENGTH_ELIXIR, Rarity.RARE, "Titan Serum", "Muscles bulge at the scent."),
    (ItemType.DEFENSE_TONIC, Rarity.UNCOMMON, "Ironbark Tonic", "Skin hardens like ancient wood."),
    (ItemType.DEFENSE_TONIC, Rarity.RARE, "Diamond Dust", "A shimmering protective powder."),
    # Equipment
    (ItemType.WEAPON, Rarity.COMMON, "Rusty Shortsword", "Better than bare fists, barely."),
    (ItemType.WEAPON, Rarity.UNCOMMON, "Steel Longsword", "A reliable blade."),
    (ItemType.WEAPON, Rarity.RARE, "Flamebrand", "A blade wreathed in eternal fire."),
    (ItemType.WEAPON, Rarity.LEGENDARY, "Soulrender", "Whispers to its wielder."),
    (ItemType.ARMOR, Rarity.COMMON, "Leather Vest", "Cured hide, functional."),
    (ItemType.ARMOR, Rarity.UNCOMMON, "Chainmail", "Interlocking rings of steel."),
    (ItemType.ARMOR, Rarity.RARE, "Mithril Plate", "Light as silk, hard as diamond."),
    (ItemType.ARMOR, Rarity.LEGENDARY, "Aegis Shard", "A fragment of divine protection."),
    # Utility
    (ItemType.SCROLL_ESCAPE, Rarity.UNCOMMON, "Scroll of Escape", "Teleports you to the stairs."),
]

# ═══════════════════════════════════════════════════════════════════════
# Narrative / Flavor
# ═══════════════════════════════════════════════════════════════════════

DEATH_MESSAGES = [
    "The darkness claims another soul. Your bones join the countless others littering these halls.",
    "A final gasp echoes through the stone corridors, then silence. The dungeon has fed again.",
    "Your torch flickers and dies. In the absolute black, you hear your own heartbeat slow... and stop.",
    "The floor rushes up to meet you. As vision fades, you glimpse the vaulted ceiling one last time — a cathedral of failure.",
    "Cold stone beneath you. The taste of iron. You had come so far, but the deep holds tighter.",
]

BOSS_DEFEAT_MESSAGES = [
    "The monster collapses with an earth-shaking crash! The floor trembles beneath your victory.",
    "A final roar dies in its throat. The beast slumps, defeated. You stand panting over its corpse.",
    "With a thunderous impact, the titan falls. Dust billows around you. You have conquered the unconquerable.",
    "Its eyes dim. The chamber falls silent save for your ragged breath. The path forward is yours.",
]

DESCEND_MESSAGES = [
    "You descend the worn stone steps. The air grows colder, thicker with the scent of old death.",
    "Stairs spiral downward into darkness. Each step echoes like a promise of danger.",
    "The staircase groans under your weight. Below, faint sounds of something... waiting.",
    "Down and down. The torchlight reveals ancient carvings on the walls — warnings in a dead language.",
]

LOOT_ROOM_MESSAGES = [
    "A forgotten cache! Dust-covered crates line the walls, still holding treasures.",
    "An abandoned camp — whoever left it won't be needing their supplies anymore.",
    "Glinting in the torchlight: armor, vials, and something that hums with power.",
    "A sealed chest, miraculously intact. Your fingers itch to pry it open.",
]

ENTRANCE_ROOM_MESSAGES = [
    "The entrance chamber. Faint daylight still reaches here — the last you'll see for a while.",
    "You stand at the threshold. Behind you, the surface world. Ahead, the unknown dark.",
    "The heavy stone door groans shut behind you. No turning back now.",
    "Torchlight flickers on ancient stone. The air tastes of dust and secrets.",
]

EMPTY_ROOM_MESSAGES = [
    "An empty chamber. Faded murals on the walls tell stories no one remembers.",
    "Nothing but dust and shadows. A broken crate lies in one corner.",
    "The silence here is absolute. Even your footsteps seem muffled by the oppressive dark.",
    "A forgotten chapel, its altar cracked and abandoned. Whatever they worshipped is long gone.",
]

ENEMY_ROOM_FLAVOR = [
    "Movement in the shadows! Something stirs.",
    "A foul stench hits you. You're not alone.",
    "Growling echoes from the darkness ahead.",
    "Eyes gleam in the torchlight. It knows you're here.",
]

# ═══════════════════════════════════════════════════════════════════════
# Map Generation
# ═══════════════════════════════════════════════════════════════════════

def generate_map(floor: int):
    """Generate a procedural map for the given floor number."""
    rng = random.Random()
    grid = [[Tile.WALL for _ in range(MAP_WIDTH)] for _ in range(MAP_HEIGHT)]
    rooms: list[Room] = []
    room_count = rng.randint(MIN_ROOMS, MAX_ROOMS)

    def rooms_overlap(a: Room, b: Room) -> bool:
        return not (a.x + a.w < b.x or b.x + b.w < a.x or
                     a.y + a.h < b.y or b.y + b.h < a.y)

    # Place rooms
    attempts = 0
    while len(rooms) < room_count and attempts < 200:
        w = rng.randint(ROOM_MIN_SIZE, ROOM_MAX_SIZE)
        h = rng.randint(ROOM_MIN_SIZE, ROOM_MAX_SIZE)
        x = rng.randint(1, MAP_WIDTH - w - 2)
        y = rng.randint(1, MAP_HEIGHT - h - 2)
        new_room = Room(x, y, w, h)
        if not any(rooms_overlap(new_room, r) for r in rooms):
            rooms.append(new_room)
        attempts += 1

    if len(rooms) < 2:
        # fallback: at least entrance + stairs
        r1 = Room(3, 3, 6, 5, RoomType.ENTRANCE)
        r2 = Room(MAP_WIDTH - 10, MAP_HEIGHT - 8, 6, 5, RoomType.STAIRS_DOWN)
        rooms = [r1, r2]

    # Sort by position for better corridor generation
    rooms.sort(key=lambda r: (r.x, r.y))

    # Carve rooms into grid
    for room in rooms:
        for y in range(room.y, room.y + room.h):
            for x in range(room.x, room.x + room.w):
                grid[y][x] = Tile.FLOOR

    # Connect rooms with corridors
    for i in range(len(rooms) - 1):
        x1, y1 = rooms[i].center
        x2, y2 = rooms[i + 1].center
        # horizontal then vertical
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 <= y1 < MAP_HEIGHT and 0 <= x < MAP_WIDTH:
                if grid[y1][x] == Tile.WALL:
                    grid[y1][x] = Tile.FLOOR
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 <= y < MAP_HEIGHT and 0 <= x2 < MAP_WIDTH:
                if grid[y][x2] == Tile.WALL:
                    grid[y][x2] = Tile.FLOOR

    # Assign room types
    is_boss_floor = (floor % BOSS_FLOOR_INTERVAL == 0)

    # Entrance is always rooms[0]
    rooms[0].room_type = RoomType.ENTRANCE

    # Stairs down is always rooms[-1]
    rooms[-1].room_type = RoomType.STAIRS_DOWN

    # Assign remaining rooms
    middle_rooms = rooms[1:-1]
    if is_boss_floor and len(middle_rooms) >= 1:
        # Boss room is one before stairs
        boss_idx = len(middle_rooms) - 1
        middle_rooms[boss_idx].room_type = RoomType.BOSS
        # Generate boss enemy
        boss_key = min((floor // BOSS_FLOOR_INTERVAL), max(BOSS_POOL.keys()))
        template = BOSS_POOL.get(boss_key, BOSS_POOL[1])
        scale = 1.0 + (floor - boss_key * BOSS_FLOOR_INTERVAL) * 0.15
        middle_rooms[boss_idx].enemy = Enemy(
            name=template.name,
            emoji=template.emoji,
            hp=int(template.max_hp * scale),
            max_hp=int(template.max_hp * scale),
            attack=int(template.attack * scale),
            defense=int(template.defense * scale),
            xp_reward=int(template.xp_reward * scale),
            gold_reward=int(template.gold_reward * scale),
            is_boss=True,
            description=template.description,
        )
        middle_rooms = middle_rooms[:-1]

    # Assign enemy/loot/empty to rest
    for room in middle_rooms:
        roll = rng.random()
        if roll < 0.40:
            room.room_type = RoomType.ENEMY
            room.enemy = generate_enemy(floor, rng)
        elif roll < 0.65:
            room.room_type = RoomType.LOOT
            room.loot = generate_loot(floor, rng)
        else:
            room.room_type = RoomType.EMPTY

    return grid, rooms, rooms[0].center


def generate_enemy(floor: int, rng: random.Random) -> Enemy:
    """Generate a scaled enemy for the given floor."""
    keys = list(ENEMY_POOL.keys())
    # Weight toward harder enemies as floor increases
    weights = [1.0] * len(keys)
    for i in range(min(floor, len(weights))):
        weights[min(i, len(weights) - 1)] += 2.0
    key = rng.choices(keys, weights=weights, k=1)[0]
    template = ENEMY_POOL[key]
    scale = 1.0 + (floor - 1) * 0.12
    return Enemy(
        name=template.name,
        emoji=template.emoji,
        hp=int(template.max_hp * scale),
        max_hp=int(template.max_hp * scale),
        attack=int(template.attack * scale),
        defense=int(template.defense * scale),
        xp_reward=int(template.xp_reward * scale),
        gold_reward=int(template.gold_reward * scale),
        is_boss=False,
        description=template.description,
    )


def generate_loot(floor: int, rng: random.Random) -> list[Item]:
    """Generate loot items for the given floor depth."""
    items = []
    count = rng.randint(1, 3)

    for _ in range(count):
        # rarity scales with floor
        rarity_weights = [
            max(0.05, Rarity.COMMON.chance - floor * 0.03),
            Rarity.UNCOMMON.chance,
            Rarity.RARE.chance + floor * 0.01,
            Rarity.LEGENDARY.chance + floor * 0.005,
        ]
        total = sum(rarity_weights)
        rarity_weights = [w / total for w in rarity_weights]
        rarity = rng.choices(
            [Rarity.COMMON, Rarity.UNCOMMON, Rarity.RARE, Rarity.LEGENDARY],
            weights=rarity_weights, k=1
        )[0]

        # pick an item def that matches
        candidates = [(it, item_rarity) for it, item_rarity, _, _ in ITEM_DEFS
                       if item_rarity.tier <= rarity.tier + 1]
        if not candidates:
            candidates = [(ItemType.HEALING_POTION, Rarity.COMMON)]

        item_type, item_rarity = rng.choice(candidates)
        # find name/desc
        name = "Mysterious Item"
        desc = "An unidentifiable object."
        for it, ir, n, d in ITEM_DEFS:
            if it == item_type and ir == item_rarity:
                name = n
                desc = d
                break

        items.append(Item(
            name=name,
            item_type=item_type,
            rarity=rarity,
            description=desc,
        ))

    return items


# ═══════════════════════════════════════════════════════════════════════
# Curses UI
# ═══════════════════════════════════════════════════════════════════════

class DungeonCrawler:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.player = Player()
        self.floor = 1
        self.grid: list[list[Tile]] = []
        self.rooms: list[Room] = []
        self.current_room: Optional[Room] = None
        self.combat_enemy: Optional[Enemy] = None
        self.combat_log: list[str] = []
        self.state = "explore"  # explore, combat, loot, game_over
        self.explored = set()
        self.rng = random.Random()
        self.needs_render = True

    # ── Utility ──────────────────────────────────────────────────

    def log(self, msg: str):
        self.combat_log.append(msg)
        if len(self.combat_log) > 50:
            self.combat_log = self.combat_log[-30:]

    def clear_log(self):
        self.combat_log.clear()

    # ── Map / Floor ──────────────────────────────────────────────

    def next_floor(self):
        self.floor += 1
        self.grid, self.rooms, spawn = generate_map(self.floor)
        px, py = spawn
        self.player.x = px
        self.player.y = py
        self.current_room = self.rooms[0]
        self.current_room.explored = True
        self.combat_enemy = None
        self.state = "explore"
        self.explored = {(px, py)}
        self.clear_log()
        msg = random.choice(DESCEND_MESSAGES)
        is_boss = (self.floor % BOSS_FLOOR_INTERVAL == 0)
        self.log(f"=== Floor {self.floor} ===")
        self.log(msg)
        if is_boss:
            self.log("A heavy presence fills the air. A BOSS awaits!")
        self.needs_render = True

    def restart_game(self):
        self.player = Player()
        self.rng = random.Random()
        self.explored = set()
        self.clear_log()
        self.floor = 0
        self.next_floor()

    # ── Player Movement ──────────────────────────────────────────

    def move_player(self, dx: int, dy: int):
        if self.state == "combat":
            return
        nx = self.player.x + dx
        ny = self.player.y + dy
        if not (0 <= nx < MAP_WIDTH and 0 <= ny < MAP_HEIGHT):
            return
        tile = self.grid[ny][nx]
        if tile == Tile.WALL:
            return
        self.player.x = nx
        self.player.y = ny
        self.explored.add((nx, ny))
        self.needs_render = True

        # Check if player entered a room
        self.current_room = None
        for room in self.rooms:
            if room.x <= nx < room.x + room.w and room.y <= ny < room.y + room.h:
                self.current_room = room
                break

        # If entering a new room for the first time
        if self.current_room and not self.current_room.explored:
            self.current_room.explored = True
            self._enter_room(self.current_room)

    def _enter_room(self, room: Room):
        rt = room.room_type
        if rt == RoomType.ENTRANCE:
            self.log(random.choice(ENTRANCE_ROOM_MESSAGES))
        elif rt == RoomType.EMPTY:
            self.log(random.choice(EMPTY_ROOM_MESSAGES))
        elif rt == RoomType.ENEMY:
            self.log(random.choice(ENEMY_ROOM_FLAVOR))
            if room.enemy:
                self.start_combat(room.enemy)
        elif rt == RoomType.LOOT:
            msg = random.choice(LOOT_ROOM_MESSAGES)
            self.log(msg)
            if room.loot:
                for item in room.loot:
                    self.player.inventory.append(item)
                    self.player.items_collected += 1
                    self.log(f"  Found: [{item.rarity.label}] {item.name}")
        elif rt == RoomType.STAIRS_DOWN:
            self.log("You find a staircase descending deeper.")
            self.log("Press [>] or [Enter] to descend, or explore more.")
        elif rt == RoomType.BOSS:
            self.log("A thunderous roar shakes the chamber! THE BOSS APPEARS!")
            if room.enemy:
                self.start_combat(room.enemy)

    # ── Combat ───────────────────────────────────────────────────

    def start_combat(self, enemy: Enemy):
        self.combat_enemy = enemy
        self.state = "combat"
        self.log(f"COMBAT: {enemy.name} ({enemy.description})")
        self.log(f"  HP: {enemy.hp}/{enemy.max_hp}  ATK: {enemy.attack}  DEF: {enemy.defense}")

    def player_attack(self):
        if not self.combat_enemy:
            return
        enemy = self.combat_enemy
        # hit chance 90%, crit 15%
        hit_roll = self.rng.random()
        if hit_roll > 0.90:
            self.log("Your attack misses!")
        else:
            crit = self.rng.random() < 0.15
            base_damage = self.player.attack + self.rng.randint(-2, 3)
            damage = max(1, base_damage - enemy.defense)
            if crit:
                damage = int(damage * 1.8)
                self.log(f"CRITICAL HIT! You deal {damage} damage!")
            else:
                self.log(f"You strike for {damage} damage.")
            enemy.take_damage(damage)
        self._enemy_turn()

    def player_flee(self):
        if not self.combat_enemy:
            return
        # 50% base flee chance, modified by player defense
        flee_chance = 0.50 + self.player.defense * 0.03
        if self.rng.random() < flee_chance:
            self.log("You slip away from combat!")
            self.state = "explore"
            self.combat_enemy = None
        else:
            self.log("Failed to escape!")
            self._enemy_turn()

    def use_item_in_combat(self, idx: int):
        if not self.combat_enemy:
            return
        if 0 <= idx < len(self.player.inventory):
            item = self.player.inventory[idx]
            if item.item_type == ItemType.SCROLL_ESCAPE:
                self.player.inventory.pop(idx)
                self.log("The scroll crumbles as you teleport to safety!")
                self.state = "explore"
                self.combat_enemy = None
            elif item.is_consumable:
                effect = item.use_effect(self.player)
                self.log(f"Used {item.name}: {effect}")
                self.player.inventory.pop(idx)
                self._enemy_turn()
            else:
                self.log(f"{item.name} is equipment — equip it outside combat.")
        else:
            self.log("Invalid item slot.")

    def _enemy_turn(self):
        enemy = self.combat_enemy
        if not enemy:
            return
        if not enemy.alive:
            self._enemy_defeated()
            return

        # Enemy attacks
        hit_roll = self.rng.random()
        if hit_roll > 0.85:
            self.log(f"{enemy.name} swings and misses!")
        else:
            damage = max(1, enemy.attack + self.rng.randint(-2, 3) - self.player.defense)
            damage = max(1, damage)
            self.player.take_damage(damage)
            self.log(f"{enemy.name} hits you for {damage} damage! (HP: {self.player.hp}/{self.player.max_hp})")

        if not self.player.alive:
            self.state = "game_over"
            self.log(random.choice(DEATH_MESSAGES))
            self.log(f"Final Score: {self.player.score()}")
            self.combat_enemy = None

    def _enemy_defeated(self):
        enemy = self.combat_enemy
        self.player.enemies_killed += 1
        self.player.gold += enemy.gold_reward
        if enemy.is_boss:
            self.player.bosses_killed += 1
            self.log(random.choice(BOSS_DEFEAT_MESSAGES))
            self.log(f"BOSS DEFEATED! +{enemy.gold_reward} gold")
            # boss drops good loot
            drops = generate_loot(self.floor, self.rng)
            for item in drops:
                self.player.inventory.append(item)
                self.player.items_collected += 1
                self.log(f"  Loot: [{item.rarity.label}] {item.name}")
        else:
            self.log(f"{enemy.name} is defeated! +{enemy.gold_reward} gold")

        self.combat_enemy = None
        self.state = "explore"
        self.needs_render = True

    def use_item_explore(self, idx: int):
        if 0 <= idx < len(self.player.inventory):
            item = self.player.inventory[idx]
            if item.is_consumable:
                effect = item.use_effect(self.player)
                self.log(f"Used {item.name}: {effect}")
                self.player.inventory.pop(idx)
                self.needs_render = True
            else:
                effect = item.use_effect(self.player)
                self.log(f"Equipped {item.name}: {effect}")
                self.player.inventory.pop(idx)
                self.needs_render = True
        else:
            self.log("Invalid item slot.")

    def descend_stairs(self):
        if self.current_room and self.current_room.room_type == RoomType.STAIRS_DOWN:
            self.player.floors_cleared += 1
            self.next_floor()

    # ── Rendering ────────────────────────────────────────────────

    def render(self):
        if not self.grid:
            return
        self.stdscr.clear()
        max_y, max_x = self.stdscr.getmaxyx()
        if max_y < 24 or max_x < 80:
            self.stdscr.addstr(0, 0, "Terminal too small. Need at least 80x24.")
            self.stdscr.refresh()
            return

        # ── Map ─────────────────────────────────────────────────
        map_start_y = 1
        for y in range(MAP_HEIGHT):
            row_start = 0
            for x in range(MAP_WIDTH):
                ch = ' '
                attr = curses.A_NORMAL

                if (x, y) not in self.explored:
                    ch = ' '
                elif self.grid[y][x] == Tile.WALL:
                    ch = '#'
                    attr = curses.color_pair(1)
                elif self.grid[y][x] == Tile.FLOOR:
                    ch = '.'
                elif self.grid[y][x] == Tile.STAIRS:
                    ch = '>'
                    attr = curses.color_pair(5) | curses.A_BOLD

                # Room contents (only if explored)
                if (x, y) in self.explored:
                    for room in self.rooms:
                        if room.explored and room.x <= x < room.x + room.w and room.y <= y < room.y + room.h:
                            cx, cy = room.center
                            if room.room_type == RoomType.STAIRS_DOWN and x == cx and y == cy:
                                ch = '>'
                                attr = curses.color_pair(5) | curses.A_BOLD
                            elif room.room_type == RoomType.LOOT and x == cx and y == cy and room.loot:
                                ch = '$'
                                attr = curses.color_pair(6) | curses.A_BOLD
                            elif room.room_type == RoomType.ENEMY and x == cx and y == cy:
                                ch = 'E'
                                attr = curses.color_pair(3) | curses.A_BOLD
                            elif room.room_type == RoomType.BOSS and x == cx and y == cy:
                                ch = 'B'
                                attr = curses.color_pair(3) | curses.A_BOLD | curses.A_BLINK

                # Player
                if x == self.player.x and y == self.player.y:
                    ch = '@'
                    attr = curses.color_pair(2) | curses.A_BOLD

                try:
                    self.stdscr.addstr(map_start_y + y, row_start + x, ch, attr)
                except curses.error:
                    pass

        # ── Status Panel ─────────────────────────────────────────
        sx = MAP_WIDTH + 2
        p = self.player
        status_lines = [
            (" Dungeon Crawler ", curses.color_pair(7) | curses.A_BOLD),
            ("", 0),
            (f" Floor: {self.floor}", 0),
            ("", 0),
            (f" HP: {p.hp}/{p.max_hp}", curses.color_pair(2) if p.hp > 30 else curses.color_pair(3) | curses.A_BOLD),
            (f" ATK: {p.attack}", 0),
            (f" DEF: {p.defense}", 0),
            ("", 0),
            (f" Gold: {p.gold}", curses.color_pair(6)),
            ("", 0),
            (" Inventory:", curses.color_pair(7) | curses.A_BOLD),
        ]
        for i, item in enumerate(p.inventory[:10]):
            icon = "(C)" if item.is_consumable else "(E)"
            status_lines.append((f" {i+1}.{icon} [{item.rarity.label[0]}]{item.name[:18]}", 0))
        if len(p.inventory) > 10:
            status_lines.append((f" ... +{len(p.inventory) - 10} more", 0))

        for i, (text, attr) in enumerate(status_lines):
            try:
                self.stdscr.addstr(i, sx, text[:STATUS_WIDTH], attr)
            except curses.error:
                pass

        # ── Combat / Enemy Panel ─────────────────────────────────
        if self.combat_enemy and self.state == "combat":
            ey = max_y - 10
            enemy = self.combat_enemy
            hp_bar_w = 20
            hp_fill = int(enemy.hp / enemy.max_hp * hp_bar_w) if enemy.max_hp > 0 else 0
            self.stdscr.addstr(ey, 0, f" {enemy.emoji}  {enemy.name}  HP: [{('█' * hp_fill).ljust(hp_bar_w)}] {enemy.hp}/{enemy.max_hp}",
                               curses.color_pair(3) | curses.A_BOLD)
            self.stdscr.addstr(ey + 1, 0, " [A]ttack  [I]tem  [F]lee (50% base)",
                               curses.color_pair(7))

        # ── Action Hint ──────────────────────────────────────────
        hint_y = max_y - 3
        if self.state == "explore":
            if self.current_room and self.current_room.room_type == RoomType.STAIRS_DOWN:
                hint = "[>] Descend  [WASD/Arrows] Move  [1-9] Use Item  [Q] Quit"
            else:
                hint = "[WASD/Arrows] Move  [1-9] Use Item  [Q] Quit"
            try:
                self.stdscr.addstr(hint_y, 0, hint, curses.color_pair(4))
            except curses.error:
                pass
        elif self.state == "game_over":
            try:
                self.stdscr.addstr(hint_y, 0, "[R] Restart  [Q] Quit", curses.color_pair(3) | curses.A_BOLD)
            except curses.error:
                pass

        # ── Combat Log ────────────────────────────────────────────
        log_y = max_y - 9
        if self.state == "combat":
            log_y = max_y - 8
        recent = self.combat_log[-5:]
        for i, line in enumerate(recent):
            try:
                self.stdscr.addstr(log_y + i, 0, line[:79])
            except curses.error:
                break

        # ── Game Over Overlay ────────────────────────────────────
        if self.state == "game_over":
            ov_y = max_y // 2 - 3
            ov_text = [
                " G A M E   O V E R ",
                "",
                f" Final Score: {self.player.score()}",
                f" Enemies Killed: {self.player.enemies_killed}",
                f" Floors Cleared: {self.player.floors_cleared}",
                f" Items Collected: {self.player.items_collected}",
                f" Bosses Slain: {self.player.bosses_killed}",
                "",
                " Press [R] to restart, [Q] to quit",
            ]
            for i, line in enumerate(ov_text):
                try:
                    self.stdscr.addstr(ov_y + i, max(0, max_x // 2 - 20), line.center(40),
                                       curses.color_pair(3) | curses.A_BOLD)
                except curses.error:
                    pass

        self.stdscr.refresh()
        self.needs_render = False

    # ── Main Loop ────────────────────────────────────────────────

    def run(self):
        curses.curs_set(0)
        self.stdscr.nodelay(True)
        self.stdscr.timeout(30)  # ~30fps polling

        # Initialize colors
        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_WHITE, -1)     # walls
        curses.init_pair(2, curses.COLOR_GREEN, -1)     # player / HP
        curses.init_pair(3, curses.COLOR_RED, -1)       # enemies / danger
        curses.init_pair(4, curses.COLOR_CYAN, -1)      # hints
        curses.init_pair(5, curses.COLOR_YELLOW, -1)    # stairs / special
        curses.init_pair(6, curses.COLOR_YELLOW, -1)    # loot / gold
        curses.init_pair(7, curses.COLOR_MAGENTA, -1)   # headers

        self.restart_game()
        self.needs_render = True

        while True:
            if self.needs_render:
                self.render()

            try:
                key = self.stdscr.getch()
            except:
                key = -1

            if key == -1:
                continue

            # ── Global keys ──────────────────────────────────
            if key in (ord('q'), ord('Q')):
                break

            # ── Game Over state ──────────────────────────────
            if self.state == "game_over":
                if key in (ord('r'), ord('R')):
                    self.restart_game()
                continue

            # ── Combat state ──────────────────────────────────
            if self.state == "combat":
                if key in (ord('a'), ord('A')):
                    self.player_attack()
                    self.needs_render = True
                elif key in (ord('f'), ord('F')):
                    self.player_flee()
                    self.needs_render = True
                elif key in (ord('i'), ord('I')):
                    # show inventory, pick item
                    self._show_inventory_for_combat()
                continue

            # ── Explore state ─────────────────────────────────
            # Movement
            if key in (ord('w'), ord('W'), curses.KEY_UP, 450):
                self.move_player(0, -1)
            elif key in (ord('s'), ord('S'), curses.KEY_DOWN, 456):
                self.move_player(0, 1)
            elif key in (ord('a'), ord('A'), curses.KEY_LEFT, 452):
                self.move_player(-1, 0)
            elif key in (ord('d'), ord('D'), curses.KEY_RIGHT, 454):
                self.move_player(1, 0)

            # Descend stairs
            elif key in (ord('>'), ord('.'), 10, 343):  # Enter = 10 or 343
                self.descend_stairs()

            # Use item from inventory
            elif ord('1') <= key <= ord('9'):
                idx = key - ord('1')
                self.use_item_explore(idx)

    def _show_inventory_for_combat(self):
        """Show inventory overlay during combat for item selection."""
        max_y, max_x = self.stdscr.getmaxyx()
        max_y = min(max_y, 24)
        inv = self.player.inventory[:15]
        ov_y = max(0, max_y // 2 - len(inv) // 2 - 2)
        ov_x = max(0, max_x // 2 - 20)

        # draw box
        try:
            self.stdscr.addstr(ov_y, ov_x, "═" * 40, curses.color_pair(7))
            self.stdscr.addstr(ov_y + 1, ov_x, "  Combat Inventory — Pick Item Number   ", curses.color_pair(7) | curses.A_BOLD)
            self.stdscr.addstr(ov_y + 2, ov_x, "═" * 40, curses.color_pair(7))
            for i, item in enumerate(inv):
                icon = "(C)" if item.is_consumable else "(E)"
                line = f"  {i+1}. {icon} [{item.rarity.label[0]}] {item.name[:25]}"
                try:
                    self.stdscr.addstr(ov_y + 3 + i, ov_x, line.ljust(39), 0)
                except curses.error:
                    pass
            self.stdscr.addstr(ov_y + 3 + len(inv), ov_x, "  Press item number, or [Esc] to cancel  ", curses.color_pair(4))
            self.stdscr.addstr(ov_y + 4 + len(inv), ov_x, "═" * 40, curses.color_pair(7))
        except curses.error:
            pass
        self.stdscr.refresh()
        self.stdscr.timeout(-1)  # blocking wait

        while True:
            key = self.stdscr.getch()
            if key == 27:  # Esc
                break
            elif ord('1') <= key <= ord('9'):
                idx = key - ord('1')
                if idx < len(inv):
                    self.use_item_in_combat(idx)
                    self.needs_render = True
                    break
            elif key in (ord('q'), ord('Q')):
                break

        self.stdscr.timeout(30)
        self.needs_render = True


# ═══════════════════════════════════════════════════════════════════════
# Entry Point
# ═══════════════════════════════════════════════════════════════════════

def main():
    def run_game(stdscr):
        game = DungeonCrawler(stdscr)
        game.run()

    curses.wrapper(run_game)


if __name__ == "__main__":
    main()
