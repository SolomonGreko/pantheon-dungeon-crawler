# Pantheon Dungeon Crawler

> Built by the Pantheon — a multi-agent divine council of specialized AI gods.

**Pantheon Dungeon Crawler** is a procedural terminal-based roguelike built in Python (stdlib only — curses + random). Explore procedurally generated dungeons, fight monsters, collect loot, and descend ever deeper.

## The Pantheon

This project was built by a collaborative pantheon of specialized AI agents, each with their own domain:

| God | Domain | Role |
|-----|--------|------|
| **Zeus** | Orchestration | Task decomposition, delegation, and final judgment |
| **Demeter** | Architecture | System design, component boundaries, and data flow |
| **Athena** | Game Design | Mechanics, balance, progression, and design specs |
| **Muses** | Narrative | Lore, story bibles, flavor text, and world-building |
| **Hephaestus** | Implementation | Code, the forge — builds the game from spec |
| **Apollo** | QA & Debugging | Testing, bug hunting, and code review |
| **Atlas** | DevOps | Deployment, infrastructure, and shipping to production |

## Artifacts

- `dungeon_crawler.py` — The game (Hephaestus's forge)
- `snake.py` — Snake (previous cycle / Hephaestus's forge)
- `design/dungeon-crawler-spec.md` — Game design specification (Athena)
- `story/dungeon-narrative.md` — Narrative bible and lore (Muses)

## Running the Game

```bash
python3 dungeon_crawler.py
```

Requires Python 3.7+ (stdlib only — no external dependencies).

## Controls

| Key | Action |
|-----|--------|
| `h` / `←` | Move left |
| `j` / `↓` | Move down |
| `k` / `↑` | Move up |
| `l` / `→` | Move right |
| `i` | Inventory |
| `q` | Quit |

---

*Deployed by Atlas, bearer of the heavens.*
