# Procedural Dungeon Crawler — Design Specification

**Version**: 1.0.0
**Author**: Athena (game_design)
**Task**: b2f7d972-4005-49db-aeb3-4613a0ffffe9
**Domain**: game_design
**Phase**: foundations

---

## Table of Contents

1. [Data Model](#1-data-model)
2. [Combat System](#2-combat-system)
3. [Enemy Types & Bestiary](#3-enemy-types--bestiary)
4. [Room & Floor Generation](#4-room--floor-generation)
5. [Items & Loot System](#5-items--loot-system)
6. [Progression & Difficulty Scaling](#6-progression--difficulty-scaling)
7. [Permadeath & Scoring](#7-permadeath--scoring)
8. [Game Loop & State Machine](#8-game-loop--state-machine)
9. [Enemy AI](#9-enemy-ai)
10. [Rendering Specification](#10-rendering-specification)
11. [Input Specification](#11-input-specification)
12. [Balance Curves & Tuning](#12-balance-curves--tuning)
13. [Edge Cases Summary](#13-edge-cases-summary)
14. [Deliverable Constraints](#14-deliverable-constraints)

---

## 1. Data Model

### 1.1 Coordinate System

- Origin `(0, 0)` is top-left corner of the current room.
- X increases rightward; Y increases downward.
- All coordinates are zero-indexed integers.

### 1.2 Room Grid

```
ROOM_WIDTH  : int = 15   # configurable, minimum 10
ROOM_HEIGHT : int = 10   # configurable, minimum 8
```

- The playable area per room is `0 <= x < ROOM_WIDTH` and `0 <= y < ROOM_HEIGHT`.
- Each cell is: `EMPTY`, `PLAYER`, `ENEMY`, `ITEM`, `STAIRS`, `WALL`.
- Walls occupy the perimeter: `x = -1`, `x = ROOM_WIDTH`, `y = -1`, `y = ROOM_HEIGHT` (rendered as border, not stored in grid).
- Only one entity per cell. If spawn would collide, resolve with a retry (Section 4).

### 1.3 Player Stats

```python
player = {
    "max_hp":     int,     # starts at 100
    "hp":         int,     # current HP, 0 <= hp <= max_hp
    "base_atk":   int,     # starts at 10
    "base_def":   int,     # starts at 5
    "weapon":     Item | None,  # equipped weapon; adds to atk
    "armor":      Item | None,  # equipped armor; adds to def
    "inventory":  list[Item],   # max 8 slots (not counting equipped)
    "floor":      int,     # current floor number (starts at 1)
    "rooms_cleared": int,  # rooms cleared on current floor
}
```

- `weapon` occupies slot 0 (not in inventory count).
- `armor` occupies slot 1 (not in inventory count).
- Inventory: 8 general slots for potions, spare items, keys, etc.
- Inventory full: cannot pick up new items. Player sees message: "Inventory full."

### 1.4 Enemy Stats

```python
enemy = {
    "type":       str,     # "goblin", "skeleton", "boss"
    "max_hp":     int,
    "hp":         int,
    "atk":        int,
    "def":        int,
    "xp_reward":  int,     # XP or score value on kill
    "x":          int,     # position in room
    "y":          int,
    "behavior":   str,     # "aggressive", "cautious", "boss_pattern"
}
```

### 1.5 Item Model

```python
item = {
    "id":         str,     # unique name: "health_potion", "iron_sword", etc.
    "category":   str,     # "consumable", "weapon", "armor"
    "rarity":     str,     # "common", "uncommon", "rare"
    "effect":     str,     # "heal", "atk_boost", "def_boost"
    "value":      int,     # effect magnitude (e.g., heal 25 HP, +5 ATK)
    "symbol":     str,     # display character
    "description": str,
}
```

### 1.6 Floor Model

```python
floor = {
    "number":           int,     # 1-indexed
    "total_rooms":      int,     # 5 + floor (capped at 12)
    "rooms":            list[Room],
    "enemy_pool":       list[str],  # types available on this floor
    "boss_room_index":  int | None,  # index of boss room (always last room)
}
```

### 1.7 Room Model

```python
room = {
    "type":       str,     # "empty", "enemy", "loot", "stairs", "boss"
    "entities":   list[Entity],  # enemies and items present
    "cleared":    bool,
    "x":          int,     # position in floor map (for future mini-map)
    "y":          int,
}
```

### 1.8 Game State Machine

```
┌──────────┐     start      ┌──────────┐
│  IDLE    │ ──────────────> │ EXPLORE  │
└──────────┘                 └─────┬────┘
     ^                             │
     │  restart                    │ enter combat
     │                             v
     │                        ┌──────────┐
     │                        │  COMBAT  │
     │                        └─────┬────┘
     │                             │
     │              victory ───────┼────── defeat
     │                │           │         │
     │                v           │         v
     │           ┌──────────┐     │   ┌──────────┐
     │           │  LOOT    │     │   │  DEAD    │
     │           └────┬─────┘     │   └────┬─────┘
     │                │           │        │
     │  exit room ────┘           │        │ permadeath
     │  (or stairs)              │        v
     │                ┌──────────┐│  ┌──────────┐
     │                │ FLOOR    ││  │ GAMEOVER │
     │                │ TRANSITION││ └──────────┘
     │                └────┬─────┘│
     │                     │      │
     │  no more floors     │      │
     │                     v      │
     │                ┌──────────────┐
     └────────────────│   VICTORY    │
                      └──────────────┘

COMBAT state is entered when the player moves into a cell adjacent to an enemy,
or when an enemy enters an adjacent cell (if AI moves enemies).
Transition: EXPLORE -> COMBAT (enemy adjacent), COMBAT -> EXPLORE (enemy dead),
COMBAT -> DEAD (player HP <= 0), COMBAT -> LOOT (enemy dead, has drops).
LOOT -> EXPLORE (item taken/ignored).
EXPLORE -> FLOOR_TRANSITION (stairs reached).
FLOOR_TRANSITION -> EXPLORE (next floor generated).
DEAD -> GAMEOVER (permadeath, no continue).
```

---

## 2. Combat System

### 2.1 Turn Order

- **Player always goes first** (initiative advantage).
- Combat is strictly turn-based: Player Action → Enemy Action → Player Action → ...
- If multiple enemies are in the room, they act sequentially in spawn order.
- Combat ends when all enemies are dead (victory) or player HP reaches 0 (death).

### 2.2 Player Actions (per turn)

During combat, the player chooses ONE action:

| Action   | Effect                                                         |
|----------|----------------------------------------------------------------|
| Attack   | Roll to hit enemy, deal damage on success                      |
| Defend   | +50% DEF for one turn (stacks multiplicatively with armor)     |
| Use Item | Consume a potion/usable from inventory (free action + attack)  |
| Flee     | Attempt escape (see 2.10)                                      |

- **Use Item** is a bonus action: the player may use ONE consumable AND attack/defend in the same turn.
- Equipping/swapping weapons or armor costs one full turn (no attack that turn).

### 2.3 Hit Chance Formula

```
hit_chance = clamp(80 + (player_effective_atk - enemy_def) * 2, 10, 95)
```

- Base 80% hit chance when ATK == enemy DEF.
- Each point of ATK above enemy DEF: +2% hit chance.
- Each point of ATK below enemy DEF: -2% hit chance.
- **Floor**: 10% minimum hit chance (you never miss entirely).
- **Ceiling**: 95% maximum hit chance (always a 5% miss chance).
- Roll: `random.randint(1, 100) <= hit_chance` → hit.

**Design rationale**: The 80% base keeps early combat fast. The 10% floor prevents endless whiff fests. The 95% ceiling preserves tension.

### 2.4 Damage Formula

```
raw_damage = player_effective_atk * (random.uniform(0.85, 1.15))
mitigation = enemy_def * 0.6
final_damage = max(1, round(raw_damage - mitigation))
```

- Player effective ATK: `base_atk + weapon_value` (weapon adds flat ATK).
- Enemy effective ATK: `enemy.atk`.
- Damage variance: ±15% around ATK value (keeps combat from being deterministic).
- Mitigation: enemy DEF reduces damage by 60% of its value.
- **Minimum damage**: 1 HP (even if DEF exceeds ATK, you always deal at least 1 on a hit).
- Integer rounding: `round()` to nearest integer.

**Critical Hit**:

```
crit_chance = 10%  # flat, not affected by stats
if random.randint(1, 100) <= 10:
    final_damage = final_damage * 2
    display "[CRITICAL HIT!]"
```

- Critical hits deal double damage. Applied AFTER mitigation and min-damage floor.
- Critical hit applies to the hit roll, not a separate roll. If the attack misses, no crit.

### 2.5 Enemy Damage to Player

```
raw_damage = enemy.atk * (random.uniform(0.85, 1.15))
mitigation = player_effective_def * 0.6
final_damage = max(1, round(raw_damage - mitigation))
```

- Player effective DEF: `base_def + armor_value`.
- If player uses **Defend** action: `player_effective_def *= 1.5` for that turn only.
- Enemies never crit (design choice: crits are a player-only mechanic to reward engagement).

### 2.6 Defend Action

- Player declares Defend instead of attacking.
- Effect: `player_effective_def *= 1.5` for the NEXT enemy attack only (one turn).
- Player still takes enemy attacks that turn but with boosted DEF.
- Defend does not carry over to subsequent turns.
- Intended use: tank a boss hit while waiting for a potion cooldown, or survive when low HP.

### 2.7 Use Item (in combat)

- Player may use ONE consumable item per turn as a bonus action.
- Item is consumed (removed from inventory) immediately.
- The player may still attack or defend on the same turn after using the item.
- Edge case: if inventory is empty, "Use Item" option is grayed out / not offered.
- Cannot equip weapons/armor as a bonus action — that costs a full turn.

### 2.8 Combat Resolution

**Victory:**
- All enemies in room dead.
- Player gains score (see Section 7).
- Room marked `cleared = True`.
- Loot drops on the floor (if enemy had drops).
- Transition to LOOT state (pick up items), then back to EXPLORE.

**Defeat:**
- Player `hp <= 0`.
- Permadeath triggered (Section 7).
- Transition: COMBAT → DEAD → GAMEOVER.

### 2.9 Combat Example

```
Player:  HP=100, ATK=12 (base 10 + iron_sword +2), DEF=7 (base 5 + leather_armor +2)
Goblin:  HP=25,  ATK=8,  DEF=3

Turn 1 — Player attacks:
  hit_chance = clamp(80 + (12-3)*2, 10, 95) = clamp(98, 10, 95) = 95%
  Roll 73 → HIT
  raw = 12 * 1.07 = 12.84
  mit = 3 * 0.6 = 1.8
  damage = round(12.84 - 1.8) = 11
  Goblin HP: 25 → 14

Turn 1 — Goblin attacks:
  raw = 8 * 0.92 = 7.36
  mit = 7 * 0.6 = 4.2
  damage = round(7.36 - 4.2) = 3
  Player HP: 100 → 97

Turn 2 — Player attacks:
  hit_chance = 95%
  Roll 95 → HIT (right at the cap!)
  Crit? Roll 4 → CRITICAL HIT!
  damage = 11 * 2 = 22
  Goblin HP: 14 → -8 → DEAD
```

### 2.10 Flee Mechanic

```
flee_chance = 50 + (player_rooms_cleared_on_floor * 5)  # capped at 85%
```

- Flee costs one full turn. If flee fails, enemy gets a free attack.
- Fleeing returns to EXPLORE state; the room remains uncleared.
- Re-entering the room: enemies are reset to original positions (no partial damage carries over — design simplification).
- Boss rooms: flee chance is 0%. "You cannot flee from the boss!"
- Flee chance improves as you clear more rooms (represents learning the floor layout).

---

## 3. Enemy Types & Bestiary

### 3.1 Goblin

| Stat      | Value                | Scaling per floor |
|-----------|----------------------|--------------------|
| HP        | 20 + floor * 5       | +5 HP/floor       |
| ATK       | 6 + floor * 2        | +2 ATK/floor      |
| DEF       | 2 + floor            | +1 DEF/floor      |
| XP/Score  | 50 + floor * 10      | +10 score/floor   |
| Behavior  | aggressive           | always attacks    |
| Symbol    | `g`                  |                    |

- **Description**: Weak, fast, low HP. The tutorial enemy.
- **AI**: Always attacks. No special behavior.
- **Available from**: Floor 1 onwards.
- **Loot drop chance**: 40% common consumable, 10% uncommon item.

### 3.2 Skeleton

| Stat      | Value                | Scaling per floor |
|-----------|----------------------|--------------------|
| HP        | 35 + floor * 7       | +7 HP/floor       |
| ATK       | 9 + floor * 3        | +3 ATK/floor      |
| DEF       | 5 + floor * 2        | +2 DEF/floor      |
| XP/Score  | 80 + floor * 15      | +15 score/floor   |
| Behavior  | cautious             | see Section 9     |
| Symbol    | `s`                  |                    |

- **Description**: Tougher, higher DEF. Hits harder than goblins.
- **AI**: Cautious — may defend if HP < 50% (Section 9).
- **Available from**: Floor 2 onwards.
- **Loot drop chance**: 30% common, 20% uncommon, 5% rare.

### 3.3 Boss

| Stat       | Value                          | Scaling per floor |
|------------|--------------------------------|--------------------|
| HP         | 80 + floor * 20               | +20 HP/floor      |
| ATK        | 12 + floor * 4                | +4 ATK/floor      |
| DEF        | 6 + floor * 3                 | +3 DEF/floor      |
| XP/Score   | 300 + floor * 50              | +50 score/floor   |
| Behavior   | boss_pattern                   | see Section 9     |
| Symbol     | `B`                            |                    |

- **Description**: One boss per floor. Always in the last room (stairs room).
- **AI**: Phase-based — aggressive above 50% HP, enraged below 50% HP (Section 9).
- **Loot**: 100% guaranteed drop — one uncommon OR rare item, plus one common consumable.
- **Special**: Boss room cannot be fled. Boss drops the **floor key** (thematic — unlocks stairs).

### 3.4 Enemy Distribution Per Room

| Room Type        | Enemies                | Count                     |
|------------------|------------------------|---------------------------|
| Empty            | None                   | 0                         |
| Enemy (easy)     | 1–2 goblins            | random.randint(1, 2)      |
| Enemy (medium)   | 1 goblin + 1 skeleton  | 2                         |
| Enemy (hard)     | 2 skeletons            | 2                         |
| Boss             | 1 boss                 | 1                         |

- Enemy room difficulty is randomly chosen per floor, weighted:
  - Floors 1–2: 60% easy, 30% medium, 10% hard.
  - Floors 3–5: 30% easy, 40% medium, 30% hard.
  - Floors 6+: 10% easy, 40% medium, 50% hard.

### 3.5 Enemy Spawn Positions

- Enemies spawn at least 4 cells away from the player's spawn position (center of room).
- If no valid spawn cell exists (tiny room, many enemies): place at farthest available cell.
- Enemies do not move between rooms — they are room-bound.

---

## 4. Room & Floor Generation

### 4.1 Floor Layout

```
total_rooms = 5 + floor_number   # capped at 12
```

- Floor 1: 6 rooms. Floor 5: 10 rooms. Floor 10+: 12 rooms.
- Rooms are linear (no branching — simplification for terminal UI).
- Player progresses left-to-right through rooms.
- Room 0: entrance (empty or loot). Last room: boss + stairs.

### 4.2 Room Type Distribution (per floor, excluding first and last)

```
empty_rooms  = max(1, total_rooms // 4)           # ~25% empty
enemy_rooms  = total_rooms - empty_rooms - 2       # remaining are enemy/loot
loot_rooms   = max(1, total_rooms // 5)            # ~20% loot, carved from enemy pool
```

- First room: always empty (safe entry).
- Last room: always boss + stairs.
- Remaining rooms: shuffled distribution of empty, enemy, and loot.

### 4.3 Room Generation Algorithm

```
def generate_floor(floor_number):
    total = 5 + floor_number
    empty = max(1, total // 4)
    loot  = max(1, total // 5)
    enemy = total - empty - loot - 2  # -2 for first and last

    rooms = []
    rooms.append(Room("empty"))   # room 0: safe entry

    # Fill middle rooms
    types = ["empty"] * empty + ["enemy"] * enemy + ["loot"] * loot
    random.shuffle(types)
    for t in types:
        rooms.append(Room(t))

    rooms.append(Room("boss"))    # last room: boss fight + stairs

    # Populate enemy rooms
    for room in rooms:
        if room.type == "enemy":
            room.entities = spawn_enemies(floor_number)
        elif room.type == "boss":
            room.entities = [spawn_boss(floor_number)]
        elif room.type == "loot":
            room.entities = [spawn_loot_item(floor_number)]

    return Floor(number=floor_number, rooms=rooms)
```

### 4.4 Room Transitions

- Rooms are connected by doors (left exit / right entrance).
- Player moves between rooms by walking into the left or right edge of the room.
- Room transitions are instantaneous (no loading screen).
- Cleared rooms remain cleared. Re-entering a cleared room shows it empty (enemies don't respawn).
- Loot rooms: items persist on the floor until picked up or floor exited.

### 4.5 Stairs

- Stairs appear in the boss room AFTER the boss is defeated.
- Taking stairs: advances to next floor. Current floor is discarded.
- No backtracking to previous floors.
- Symbol: `>` (stairs down).
- Prompt: "Take the stairs to Floor N+1? [Y/n]"

### 4.6 Player Spawn Position

- Player spawns at center of each room on entry:
  ```
  player.x = ROOM_WIDTH // 2
  player.y = ROOM_HEIGHT // 2
  ```
- If center is occupied (should not happen on fresh generation): scan outward in a spiral for the nearest empty cell.

---

## 5. Items & Loot System

### 5.1 Item Catalog

#### Consumables

| ID                | Name             | Rarity   | Effect    | Value | Symbol | Description                     |
|-------------------|------------------|----------|-----------|-------|--------|---------------------------------|
| health_potion     | Health Potion    | common   | heal      | 25    | `!`    | Restores 25 HP                  |
| large_potion      | Large Potion     | uncommon | heal      | 50    | `!`    | Restores 50 HP                  |
| elixir            | Elixir           | rare     | heal      | 100   | `!`    | Full HP restore                 |
| strength_tonic    | Strength Tonic   | uncommon | atk_boost | +3    | `+`    | +3 ATK for current floor        |
| iron_skin         | Iron Skin Tonic  | uncommon | def_boost | +3    | `+`    | +3 DEF for current floor        |

#### Weapons

| ID                | Name             | Rarity   | Effect    | Value | Symbol | Description                     |
|-------------------|------------------|----------|-----------|-------|--------|---------------------------------|
| rusty_sword       | Rusty Sword      | common   | atk_boost | +2    | `/`    | +2 ATK (starting weapon)        |
| iron_sword        | Iron Sword       | uncommon | atk_boost | +5    | `/`    | +5 ATK                          |
| steel_blade       | Steel Blade      | rare     | atk_boost | +8    | `/`    | +8 ATK                          |
| dragon_blade      | Dragon Blade     | rare     | atk_boost | +12   | `/`    | +12 ATK                         |

#### Armor

| ID                | Name             | Rarity   | Effect    | Value | Symbol | Description                     |
|-------------------|------------------|----------|-----------|-------|--------|---------------------------------|
| cloth_armor       | Cloth Armor      | common   | def_boost | +2    | `[`    | +2 DEF                          |
| leather_armor     | Leather Armor    | uncommon | def_boost | +5    | `[`    | +5 DEF                          |
| chainmail         | Chainmail        | rare     | def_boost | +8    | `[`    | +8 DEF                          |
| plate_armor       | Plate Armor      | rare     | def_boost | +12   | `[`    | +12 DEF                         |

### 5.2 Equipping Rules

- Player may equip ONE weapon and ONE armor at a time.
- Equipping a new weapon/armor:
  - Old item goes back to inventory (if space available).
  - If inventory is full: prompt "Inventory full. Drop old [item]? [Y/n]". Dropped items are lost.
- Equipping costs one full turn in combat (no attack that turn).
- Outside combat: equipping is instant (no turn cost).
- Starting loadout: `rusty_sword` (weapon slot), `cloth_armor` (armor slot), 1x `health_potion` in inventory.

### 5.3 Loot Drop Tables

#### Enemy Loot

| Enemy Type | Common (40%)  | Uncommon (20%)   | Rare (5%)      | No Drop (35%) |
|------------|---------------|------------------|----------------|---------------|
| Goblin     | health_potion | large_potion     | elixir         | 35%           |
| Skeleton   | health_potion | iron_sword OR leather_armor OR strength_tonic | steel_blade OR chainmail | 35% (uncommon is 30% for skeletons) |

- Skeleton uncommon drop rate: 30% (not 20%).
- Roll order: first check rare (5%), then uncommon (20%/30%), then common (40%). If all fail, no drop.
- Boss: always drops 1 uncommon-or-rare item + 1 common consumable.

#### Loot Room Items

| Floor Range | Common (60%)  | Uncommon (30%) | Rare (10%)  |
|-------------|---------------|----------------|-------------|
| 1–2         | health_potion, rusty_sword, cloth_armor | large_potion, iron_sword, leather_armor | elixir, steel_blade |
| 3–5         | health_potion, large_potion | iron_sword, leather_armor, strength_tonic | elixir, steel_blade, chainmail |
| 6+          | large_potion | iron_sword, leather_armor, strength_tonic, iron_skin | elixir, dragon_blade, plate_armor |

### 5.4 Item Pickup

- Player moves onto item cell → auto-pickup prompt:
  - Consumable: "Pick up [item]? [Y/n]" → adds to inventory if space.
  - Weapon/Armor: "Pick up [item]? [Y]es / [N]o / [E]quip" → E equips immediately (old goes to inventory or is dropped).
- Inventory full: "Inventory full. Drop something? [list slots] [1-8] or [N]o."
- Items despawn when the floor is exited (no carrying items between floors via the floor — only what's in inventory/equipped).
- Picking up an item that's the same type as current equipment but worse: warn "This is worse than your current [slot]."

### 5.5 Consumable Usage Outside Combat

- Player can use consumables from inventory while in EXPLORE state.
- Command: `use [item_name]` or `u` to open use menu.
- Healing above max_hp: capped at max_hp. Excess is wasted. Warn: "You are at full HP. Use anyway? [y/N]"

---

## 6. Progression & Difficulty Scaling

### 6.1 Floor Scaling Formula

All enemy stats scale linearly with floor number:

```
enemy_hp  = base_hp  + floor * hp_per_floor
enemy_atk = base_atk + floor * atk_per_floor
enemy_def = base_def + floor * def_per_floor
```

Base values and per-floor increments are defined in the Bestiary (Section 3).

### 6.2 Expected Encounters Per Floor

| Floor | Rooms | Enemy Rooms (avg) | Goblins | Skeletons | Boss |
|-------|-------|--------------------|---------|-----------|------|
| 1     | 6     | 2.6                | 3–5     | 0         | 1    |
| 2     | 7     | 3.0                | 2–4     | 1–2       | 1    |
| 3     | 8     | 3.4                | 2–4     | 2–4       | 1    |
| 4     | 9     | 3.8                | 1–3     | 3–6       | 1    |
| 5     | 10    | 4.2                | 1–3     | 4–7       | 1    |
| 6     | 11    | 4.6                | 1–3     | 5–8       | 1    |
| 7+    | 12    | 5.0                | 1–3     | 6–10      | 1    |

### 6.3 Average Damage Per Turn (Player vs Enemies)

Assuming player has gear appropriate for their floor:

| Floor | Player ATK (est.) | Avg Enemy DEF | Avg Player Damage/Hit | Enemy ATK | Player DEF (est.) | Avg Enemy Damage/Hit |
|-------|--------------------|----------------|------------------------|-----------|--------------------|-----------------------|
| 1     | 12 (+2 sword)      | 3              | ~10                    | 8         | 7 (+2 armor)       | ~2                    |
| 3     | 15 (+5 sword)      | 8              | ~9                     | 15        | 10 (+5 armor)      | ~6                    |
| 5     | 18 (+8 sword)      | 12             | ~8                     | 21        | 13 (+8 armor)      | ~9                    |
| 7     | 20 (+8 sword)      | 16             | ~6                     | 27        | 15 (+10 armor)     | ~13                   |
| 10    | 22 (+12 sword)     | 22             | ~4                     | 36        | 17 (+12 armor)     | ~19                   |

### 6.4 Healing Economy

- Player finds ~1.5 healing items per floor (from loot rooms + enemy drops).
- Average healing per floor: ~50–60 HP (mix of small/large potions).
- Player HP pool: 100 max (does not increase — gear improves mitigation).
- Healing must be rationed. Optimal play: lose < 30 HP per floor on average.
- Boss fights consume ~40–60 HP on floors 1–3, ~70–100 HP on floors 4+.
- **Tension point**: by floor 5–7, damage scaling outpaces healing availability. Player must leverage gear upgrades and tactical defend/item use.

### 6.5 Difficulty Ramp Summary

- **Floors 1–2**: Tutorial. Goblin-only. Forgiving damage. Learn combat loop.
- **Floors 3–5**: Skeletons introduced. Need to manage potions. Bosses become threatening.
- **Floors 6–8**: Enemy stats outpace starting gear. Must have found upgrades. Defend action becomes essential.
- **Floors 9+**: Hard mode. Every fight is dangerous. Resource management critical. Permadeath likely.

### 6.6 Win Condition (Endless Mode Alternative)

- The dungeon has no set final floor — it's endless.
- Player can keep descending until death.
- Score is the primary metric of success.
- **Optional milestone**: floor 10 boss drops "Crown of the Depths" — a cosmetic win that grants bonus score. The dungeon continues.

---

## 7. Permadeath & Scoring

### 7.1 Death Conditions

Player dies when:
- `hp <= 0` at any point (combat, trap — no traps in v1, but reserved).
- No revive, no continues, no checkpoint reloading.

### 7.2 On Death

```
┌────────────────────────────────────────┐
│            YOU HAVE DIED                │
│                                         │
│   Final Score: 2,450                    │
│   Floors Cleared: 4                     │
│   Enemies Slain: 23                     │
│   Rooms Cleared: 28                     │
│   Bosses Defeated: 3                    │
│                                         │
│   Rank: Dungeon Delver                  │
│                                         │
│   Press R to restart, Q to quit         │
└────────────────────────────────────────┘
```

### 7.3 Score Formula

```
score = (enemies_killed * 50)
      + (bosses_defeated * 300)
      + (floors_cleared * 200)
      + (rooms_cleared * 25)
      + (items_collected * 10)
      + (max_floor_reached * 100)
```

- `enemies_killed`: cumulative count of goblins + skeletons killed.
- `bosses_defeated`: cumulative count of bosses killed.
- `floors_cleared`: floors where the player reached the stairs AND took them (dying on floor N does not count floor N as cleared).
- `rooms_cleared`: total rooms marked cleared across all floors.
- `items_collected`: total items picked up (including equipped, excluding starting items).
- `max_floor_reached`: highest floor number the player reached (even if they died on it).

**Partial floor credit**: dying on floor 5 counts `max_floor_reached = 5` but `floors_cleared = 4` (since they didn't take the stairs).

### 7.4 Score Ranks

| Score Range | Rank Title           |
|-------------|----------------------|
| 0 – 499     | Dungeon Novice       |
| 500 – 999   | Goblin Slayer        |
| 1,000 – 1,999 | Skeleton Bane      |
| 2,000 – 3,999 | Dungeon Delver     |
| 4,000 – 6,999 | Deep Explorer      |
| 7,000 – 9,999 | Abyss Walker       |
| 10,000+     | Legend of the Depths|

### 7.5 Restart

- Restart resets ALL state: new player, floor 1, starting gear, score = 0.
- No carryover. Pure permadeath.
- Previous run's score is displayed on restart screen as "Previous Run: X (Rank)".

---

## 8. Game Loop & State Machine

### 8.1 Main Loop Pseudocode

```
def game_loop():
    init_state()
    state = IDLE
    render_title_screen()

    while state != EXIT:
        key = poll_input()

        if state == IDLE:
            if key in ['enter', ' ']:
                init_new_game()
                state = EXPLORE

        elif state == EXPLORE:
            result = handle_explore_input(key)
            if result == "enter_combat":
                state = COMBAT
            elif result == "loot_room":
                state = LOOT
            elif result == "floor_transition":
                state = FLOOR_TRANSITION
            elif result == "quit":
                state = EXIT
            render_room()

        elif state == COMBAT:
            if current_enemy is None:
                state = EXPLORE  # no enemies left
            else:
                result = handle_combat_input(key)
                if result == "player_dead":
                    state = DEAD
                elif result == "enemies_dead":
                    drop_loot()
                    state = LOOT
            render_combat()

        elif state == LOOT:
            result = handle_loot_input(key)
            if result == "done":
                state = EXPLORE
            render_loot()

        elif state == FLOOR_TRANSITION:
            generate_next_floor()
            state = EXPLORE
            render_room()

        elif state == DEAD:
            render_death_screen(score)
            if key == 'r':
                init_new_game()
                state = EXPLORE
            elif key == 'q':
                state = EXIT

    cleanup()
```

### 8.2 Handle Explore Input

```
def handle_explore_input(key):
    dx, dy = direction_from_key(key)
    if dx == dy == 0:
        if key == 'i': open_inventory()
        if key == 'u': open_use_menu()
        if key == 'e': open_equip_menu()
        if key == 'q': return "quit"
        return None

    new_x = player.x + dx
    new_y = player.y + dy

    # Wall check
    if is_wall(new_x, new_y):
        return None

    # Door check (room transition)
    if new_x < 0:                      # left door
        if current_room_index > 0:
            transition_to_room(current_room_index - 1)
        return None
    if new_x >= ROOM_WIDTH:            # right door
        if current_room_index < len(floor.rooms) - 1:
            transition_to_room(current_room_index + 1)
        return None

    # Entity check
    entity = room.entity_at(new_x, new_y)
    if entity is None:
        player.x, player.y = new_x, new_y
        return None
    elif entity.type == "enemy":
        # Move adjacent to enemy triggers combat
        player.x, player.y = new_x, new_y  # move into adjacent cell (or onto enemy cell)
        start_combat(entity)
        return "enter_combat"
    elif entity.type == "item":
        player.x, player.y = new_x, new_y
        pickup_item(entity)
        return None
    elif entity.type == "stairs":
        if boss_defeated:
            return "floor_transition"
        else:
            show_message("Defeat the boss first!")
            return None
```

### 8.3 Combat Turn Resolution

```
def combat_turn(player_action):
    # 1. Resolve player bonus action (use item)
    if player_action.use_item:
        consume_item(player_action.item)
        apply_item_effect()

    # 2. Resolve player main action
    if player_action.type == "attack":
        if roll_hit(player, current_enemy):
            damage = calc_damage(player, current_enemy)
            current_enemy.hp -= damage
            if current_enemy.hp <= 0:
                kill_enemy(current_enemy)
                if all_enemies_dead():
                    return "victory"
    elif player_action.type == "defend":
        player.is_defending = True

    # 3. Resolve enemy turns
    for enemy in room.enemies:
        if enemy.hp > 0:
            if enemy.behavior == "aggressive":
                enemy_attack(enemy, player)
            elif enemy.behavior == "cautious":
                enemy_cautious_ai(enemy, player)
            elif enemy.behavior == "boss_pattern":
                enemy_boss_ai(enemy, player)

    # 4. Clear defend flag (lasts one turn)
    player.is_defending = False

    # 5. Check player death
    if player.hp <= 0:
        return "player_dead"

    return "continue"
```

---

## 9. Enemy AI

### 9.1 Aggressive AI (Goblin)

- Always attacks. No decision-making.
- Target: player.
- Simple: `enemy_attack(enemy, player)` every turn.

### 9.2 Cautious AI (Skeleton)

```
def enemy_cautious_ai(enemy, player):
    if enemy.hp < enemy.max_hp * 0.5:
        # Below 50% HP: 40% chance to defend
        if random.random() < 0.4:
            enemy.is_defending = True  # +50% DEF for one turn
            return
    enemy_attack(enemy, player)
```

- Defend bonus: same as player defend — 50% DEF for one enemy turn.
- Does not defend two turns in a row (cooldown flag).

### 9.3 Boss AI

```
def enemy_boss_ai(enemy, player):
    if enemy.hp < enemy.max_hp * 0.5:
        # Enrage phase: ATK boosted by 50%, always attacks
        if not enemy.is_enraged:
            enemy.is_enraged = True
            enemy.atk = int(enemy.atk * 1.5)
            show_message("The boss ENRAGES! ATK increased!")
        enemy_attack(enemy, player)
    else:
        # Normal phase: 70% attack, 30% defend
        if random.random() < 0.3:
            enemy.is_defending = True
        else:
            enemy_attack(enemy, player)
```

- Boss enrage triggers ONCE when HP crosses below 50%.
- ATK boost is permanent for the rest of the fight.
- Enrage message displayed prominently: "The boss lets out a terrible roar!"

### 9.4 Enemy Targeting

- All enemies target the player. No enemy-vs-enemy combat.
- Multiple enemies: each attacks player in spawn order.

---

## 10. Rendering Specification

### 10.1 Characters

| Entity            | Char | Notes                         |
|-------------------|------|-------------------------------|
| Player            | `@`  |                               |
| Goblin            | `g`  |                               |
| Skeleton          | `s`  |                               |
| Boss              | `B`  |                               |
| Health Potion     | `!`  | Any consumable                |
| Weapon            | `/`  | Any weapon                    |
| Armor             | `[`  | Any armor                     |
| Stairs            | `>`  | Appears after boss defeat     |
| Wall              | `#`  | Room perimeter                |
| Empty cell        | `.`  | Floor (uses `.` not space for visibility) |
| Door (left/right) | `+`  | On the wall, left and right   |

### 10.2 HUD Layout

```
┌──────────────────────────────────────────────┐
│ Floor: 3  |  HP: 78/100  |  Score: 1,250     │
│ ATK: 15   |  DEF: 10     |  Room: 4/8         │
├──────────────────────────────────────────────┤
│ #################                             │
│ #....g..........#   ← room grid               │
│ #.......@.......#                             │
│ #............s..#                             │
│ #..............!#                             │
│ #################                             │
├──────────────────────────────────────────────┤
│ [WASD] Move  [i] Inventory  [u] Use  [e] Eqp │
│ [q] Quit  [h] Help                           │
└──────────────────────────────────────────────┘
```

- Top bar: always visible. Shows floor, HP (with color: green > 50%, yellow 25–50%, red < 25%), ATK, DEF, score, room progress.
- Middle: room grid with walls.
- Bottom bar: contextual controls.
- Message area: 2 lines below the grid for combat log, pickup messages, etc.

### 10.3 Combat Screen

Same as explore, but with a dedicated combat log:

```
┌──────────────────────────────────────────────┐
│ Floor: 3  |  HP: 78/100  |  Score: 1,250     │
├──────────────────────────────────────────────┤
│ Combat: Goblin (HP: 14/25)                    │
│                                               │
│ [A]ttack  [D]efend  [U]se Item  [F]lee       │
├──────────────────────────────────────────────┤
│ > You attack Goblin for 11 damage!            │
│ > Goblin attacks you for 3 damage!            │
│ > You CRIT Goblin for 22 damage! Goblin dies! │
└──────────────────────────────────────────────┘
```

- Enemy HP bar shown: `[████████░░] 14/25` (ASCII progress bar).
- Combat log scrolls (last 6 messages visible).

### 10.4 Inventory Screen

```
┌──────────────────────────────────────────────┐
│ INVENTORY (5/8 slots)                        │
│                                               │
│ [W] Iron Sword     +5 ATK  (equipped)        │
│ [A] Leather Armor  +5 DEF  (equipped)        │
│                                               │
│ [1] Health Potion  Restore 25 HP              │
│ [2] Large Potion   Restore 50 HP              │
│ [3] Strength Tonic +3 ATK (floor)             │
│ [4] (empty)                                   │
│ [5] (empty)                                   │
│ [6] Steel Blade    +8 ATK                     │
│ [7] (empty)                                   │
│ [8] (empty)                                   │
│                                               │
│ [E]quip item  [U]se item  [D]rop item  [C]lose│
└──────────────────────────────────────────────┘
```

- Equipped items shown at top (W = weapon slot, A = armor slot).
- Inventory items numbered 1–8.
- Context actions at bottom.

### 10.5 Color Scheme

- Player `@`: bright white or cyan.
- Goblin `g`: green.
- Skeleton `s`: yellow.
- Boss `B`: red (bold).
- Potions `!`: magenta.
- Weapons `/`: bright yellow.
- Armor `[`: bright blue.
- Stairs `>`: bright white.
- HP bar: green (>50%), yellow (25-50%), red (<25%).
- Wall `#`: dark gray.
- Floor `.`: dark gray.

---

## 11. Input Specification

### 11.1 Movement (EXPLORE state)

| Action    | Keys                       |
|-----------|----------------------------|
| Move Up   | `w`, `W`, `UP` arrow       |
| Move Down | `s`, `S`, `DOWN` arrow     |
| Move Left | `a`, `A`, `LEFT` arrow     |
| Move Right| `d`, `D`, `RIGHT` arrow    |

### 11.2 Actions (EXPLORE state)

| Action          | Keys         |
|-----------------|--------------|
| Open Inventory  | `i`, `I`     |
| Use Item        | `u`, `U`     |
| Equip Item      | `e`, `E`     |
| Help            | `h`, `H`, `?`|
| Quit            | `q`, `Q`     |

### 11.3 Combat Actions

| Action   | Keys         |
|----------|--------------|
| Attack   | `a`, `A`     |
| Defend   | `d`, `D`     |
| Use Item | `u`, `U`     |
| Flee     | `f`, `F`     |

### 11.4 Global

| Action   | Keys                |
|----------|---------------------|
| Quit     | `q`, `Q`, `Ctrl+C`  |
| Confirm  | `y`, `Y`, `Enter`   |
| Deny     | `n`, `N`, `Esc`     |

### 11.5 Input Handling Rules

- Input is buffered per tick. Only the most recent valid key per game loop iteration is processed.
- Holding a movement key does not queue multiple moves (one move per tick).
- `Ctrl+C` triggers immediate EXIT from any state.
- Invalid keys are silently ignored.

---

## 12. Balance Curves & Tuning

### 12.1 Player Stat Progression (Expected)

| Floor | Expected ATK | Expected DEF | Expected Weapon | Expected Armor |
|-------|-------------|-------------|-----------------|----------------|
| 1     | 12 (+2)     | 7 (+2)      | Rusty Sword     | Cloth Armor    |
| 2     | 12 (+2)     | 7–10 (+5)   | Rusty Sword     | Cloth/Leather  |
| 3     | 15 (+5)     | 10–12 (+5-7)| Iron Sword      | Leather Armor  |
| 4–5   | 15–18 (+5-8)| 12–15 (+7-10)| Iron/S Steel   | Leather/Chain  |
| 6–7   | 18–20 (+8-10)| 15–17 (+10-12)| Steel Blade   | Chainmail      |
| 8–9   | 20–22 (+10-12)| 17–22 (+12-17)| Steel/Dragon  | Chain/Plate    |
| 10+   | 22 (+12)    | 22+ (+17+)   | Dragon Blade   | Plate Armor    |

### 12.2 Damage-to-HP Ratio

Key metric: how many hits does it take to kill an enemy, and them to kill you?

| Floor | Goblin hits to kill | Skeleton hits to kill | Boss hits to kill | Player hits to die (goblin) |
|-------|---------------------|------------------------|--------------------|------------------------------|
| 1     | 2–3                 | —                      | 7–8               | 13–17                        |
| 3     | 2–3                 | 3–4                    | 7–9               | 7–10                         |
| 5     | 2–3                 | 3–5                    | 8–10              | 5–7                          |
| 7     | 3–4                 | 4–6                    | 9–12              | 4–5                          |
| 10    | 4–5                 | 5–7                    | 12–16             | 3–4                          |

### 12.3 Tunable Constants

All the following should be extracted as named constants for easy tuning:

```python
# Combat
BASE_HIT_CHANCE     = 80
HIT_SCALING         = 2     # per (ATK - DEF) difference
MIN_HIT_CHANCE      = 10
MAX_HIT_CHANCE      = 95
CRIT_CHANCE         = 10    # percent
CRIT_MULTIPLIER     = 2
DAMAGE_VARIANCE     = 0.15  # ±15%
DEF_MITIGATION      = 0.6   # 60% of DEF reduces damage
MIN_DAMAGE          = 1
DEFEND_MULTIPLIER   = 1.5

# Room generation
ROOM_WIDTH          = 15
ROOM_HEIGHT         = 10
ROOMS_BASE          = 5     # base rooms per floor
ROOMS_CAP           = 12
ENEMY_SPAWN_DISTANCE = 4    # min cells from player

# Flee
FLEE_BASE_CHANCE    = 50
FLEE_PER_ROOM       = 5
FLEE_CAP            = 85

# Loot
INVENTORY_SIZE      = 8
DROP_COMMON         = 40    # percent
DROP_UNCOMMON       = 20    # percent (30 for skeleton)
DROP_RARE           = 5     # percent
SKELETON_UNCOMMON   = 30    # percent

# Scoring
SCORE_ENEMY_KILL    = 50
SCORE_BOSS_KILL     = 300
SCORE_FLOOR_CLEAR   = 200
SCORE_ROOM_CLEAR    = 25
SCORE_ITEM_COLLECT  = 10
SCORE_MAX_FLOOR     = 100

# Player
PLAYER_START_HP     = 100
PLAYER_START_ATK    = 10
PLAYER_START_DEF    = 5
PLAYER_START_ITEMS  = ["health_potion"]
```

---

## 13. Edge Cases Summary

| Scenario                                    | Expected Behavior                                              |
|---------------------------------------------|----------------------------------------------------------------|
| Player attacks dead enemy                   | Skip — combat loop advances to next enemy or ends              |
| Player tries to move onto wall              | No movement. Nothing happens                                   |
| Player tries to move through door without clearing room | Movement succeeds (doors are always traversable)    |
| Player enters boss room before clearing others | Combat starts immediately. No warning                      |
| Boss room, player tries to flee             | "You cannot flee from the boss!" Flee action wasted            |
| Inventory full, enemy drops item            | Item appears on floor. Player can swap/drop to make room       |
| Player equips weapon with full inventory    | Prompt to drop old weapon or cancel                            |
| Use potion at full HP                       | Warn player, allow if confirmed. Excess healing wasted         |
| All enemies dead, player at 1 HP, no potions | Player survives. Can proceed. Tension!                         |
| Stairs reached without killing boss         | "Defeat the boss first!" Stairs not usable                     |
| Player dies mid-combat from enemy counter   | Permadeath. Score calculated with partial credit               |
| Floor generates with zero loot rooms        | Possible on small floors. Accept — player must survive on drops|
| Boss drops item, inventory full             | Item stays on floor. Player must manage inventory              |
| Player uses strength tonic then equips weapon | Tonic boost and weapon ATK stack additively                  |
| Skeleton defends two turns in a row         | Prevented by cooldown flag (cannot defend consecutively)       |
| Boss enrages at exactly 50% HP              | Enrage triggers. "at exactly 50%" counts as "below 50%"? No — use `<= max_hp * 0.5`. Enrage at 50% or below |
| Player presses flee with no enemies         | Invalid action — flee only available in combat with enemies    |
| Player spams pickup key on item             | Single pickup. No double-pickup exploit                        |
| Screen dimensions too small                 | Minimum terminal size: 80x24. Check at startup, refuse if smaller |
| Multiple enemies of same type in one room   | Each tracked independently (separate HP, position)             |
| Player HP exactly 0                         | Death. `<= 0` check triggers permadeath                        |
| Boss floor, player clears all other rooms first | Standard. Boss room is last. Player can clear in any order |
| Re-entering cleared room                    | Enemies don't respawn. Room shown empty. Loot persists if unpicked |

---

## 14. Deliverable Constraints

- **Single Python file** — all game logic in one `.py` file.
- **No external dependencies** beyond Python standard library (`curses`, `random`, `json`, `math`).
- **Entry point**: `if __name__ == "__main__": main()`.
- **Shebang**: `#!/usr/bin/env python3`.
- **Python version**: 3.8+ (no `match` statements; use `if/elif`).
- **Terminal rendering**: Use Python `curses` for real-time TUI.
- **Save system**: Optional — JSON save file to `~/.dungeon_crawler_save.json`. Single slot. Autosave on floor transition.
- **Config**: All tunable constants in a `CONFIG` dict at the top of the file for easy adjustment.

---

## Appendix A: Quick Reference Card

| Concept            | Formula / Value                                                |
|--------------------|----------------------------------------------------------------|
| Hit Chance         | `clamp(80 + (ATK - DEF) * 2, 10, 95)`%                        |
| Damage             | `max(1, round(ATK * rand(0.85,1.15) - DEF * 0.6))`           |
| Crit               | 10% chance, ×2 damage                                          |
| Defend             | +50% DEF for one turn                                          |
| Flee               | `min(50 + rooms_cleared * 5, 85)`%                             |
| Score              | kills*50 + bosses*300 + floors*200 + rooms*25 + items*10 + max_floor*100 |
| Rooms per floor    | `min(5 + floor, 12)`                                          |
| Inventory size     | 8 slots + weapon + armor                                       |
| Player start       | 100 HP, 10 ATK, 5 DEF, Rusty Sword, Cloth Armor, 1 Health Pot |
| Death              | Permadeath. Score displayed. Restart resets all.               |

---

## Appendix B: Floor 1 Walkthrough (Design Validation)

**Floor 1**: 6 rooms. Room 0: empty entry. Rooms 1-4: shuffled (empty, enemy, enemy, loot). Room 5: boss + stairs.

**Expected flow**:
1. Room 0 (empty): Player orients. Moves right.
2. Room 1 (enemy, easy): 1 goblin. Player attacks (hit ~95%, ~10 dmg). Goblin dies in 2-3 hits. Takes ~2-6 damage. Room cleared.
3. Room 2 (enemy, easy): 2 goblins. Player kills first in 2-3 hits, takes ~4-12 damage from both. May use health potion. Room cleared.
4. Room 3 (loot): Finds health potion or cloth armor. Heals or upgrades.
5. Room 4 (empty): Breather room.
6. Room 5 (boss): Boss has 100 HP, 16 ATK, 9 DEF. Player with ~90 HP, 12 ATK, 7 DEF. Boss fight takes ~8-10 player hits. Boss deals ~5-7 damage per hit. Player wins with ~30-50 HP remaining. Loot drops. Stairs appear.

**Total**: ~15-20 turns, ~5-8 minutes gameplay. Score ~500-700 (Rank: Goblin Slayer or Skeleton Bane).
