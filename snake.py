#!/usr/bin/env python3
"""
Snake Game — Pantheon Edition
Built by Hephaestus, god of the forge.

Single-file implementation of the full snake mechanics spec.
No external dependencies beyond Python 3.8+ stdlib.
"""

import curses
import random
import signal
import time
from enum import Enum, auto

# ── Constants ─────────────────────────────────────────────────────────
UP    = ( 0, -1)
DOWN  = ( 0,  1)
LEFT  = (-1,  0)
RIGHT = ( 1,  0)

DIRECTION_KEYS = {
    'w': UP, 'W': UP,
    's': DOWN, 'S': DOWN,
    'a': LEFT, 'A': LEFT,
    'd': RIGHT, 'D': RIGHT,
}

TICK_MS = 150       # milliseconds per tick (configurable, min 50)
GRID_WIDTH  = 20    # configurable, min 8
GRID_HEIGHT = 20    # configurable, min 8

HEAD_CHAR = 'O'
BODY_CHAR = 'o'
FOOD_CHAR = '*'
WALL_CHAR = '#'
EMPTY_CHAR = ' '

# ── State Machine ─────────────────────────────────────────────────────

class GameState(Enum):
    IDLE     = auto()
    RUNNING  = auto()
    PAUSED   = auto()
    GAMEOVER = auto()
    WIN      = auto()
    EXIT     = auto()


# ── Engine ────────────────────────────────────────────────────────────

class SnakeGame:
    """Core game engine — all logic, no rendering or input."""

    def __init__(self, grid_width=GRID_WIDTH, grid_height=GRID_HEIGHT,
                 tick_ms=TICK_MS):
        if grid_width < 8 or grid_height < 8:
            raise ValueError("Grid dimensions must be at least 8")
        if tick_ms < 50:
            raise ValueError("TICK_MS must be at least 50")
        self.grid_width  = grid_width
        self.grid_height = grid_height
        self.tick_ms     = tick_ms
        self.state       = GameState.IDLE
        self.snake_body  = []
        self.direction   = RIGHT
        self.score       = 0
        self.food_position = None

    # ── initialization / restart ──────────────────────────────────

    def init_game(self):
        """Reset everything and start a new game."""
        head_x = self.grid_width // 2
        head_y = self.grid_height // 2
        self.snake_body = [
            (head_x,     head_y),
            (head_x - 1, head_y),
            (head_x - 2, head_y),
        ]
        self.direction  = RIGHT
        self.score      = 0
        self._spawn_food()
        self.state = GameState.RUNNING

    def restart(self):
        """Restart from GAMEOVER or WIN without reinitializing curses."""
        self.init_game()

    # ── food ───────────────────────────────────────────────────────

    def _spawn_food(self):
        """Place a single food item at a random unoccupied cell.
           Returns False if board is full (win condition)."""
        occupied = set(self.snake_body)
        candidates = [
            (x, y)
            for x in range(self.grid_width)
            for y in range(self.grid_height)
            if (x, y) not in occupied
        ]
        if not candidates:
            self.food_position = None
            return False
        self.food_position = random.choice(candidates)
        return True

    # ── direction input ────────────────────────────────────────────

    def set_direction(self, new_dir):
        """Set the direction for the next tick.
           Reversal of current direction is silently ignored.
           Same direction is a no-op (not illegal)."""
        if (new_dir[0] == -self.direction[0] and
            new_dir[1] == -self.direction[1]):
            return  # reversal, ignored
        self.direction = new_dir

    # ── tick ───────────────────────────────────────────────────────

    def tick(self):
        """Advance the game by one tick. Must be in RUNNING state."""
        if self.state != GameState.RUNNING:
            return

        head      = self.snake_body[0]
        new_head  = (head[0] + self.direction[0],
                     head[1] + self.direction[1])

        # 3.1 Wall collision
        if (new_head[0] < 0 or new_head[0] >= self.grid_width or
            new_head[1] < 0 or new_head[1] >= self.grid_height):
            self.state = GameState.GAMEOVER
            return

        # 3.2 Self collision (with tail-removal edge case)
        tail_will_remove = (new_head != self.food_position)
        future_body = self.snake_body[:-1] if tail_will_remove else self.snake_body
        if new_head in future_body:
            self.state = GameState.GAMEOVER
            return

        # Move
        self.snake_body.insert(0, new_head)

        if new_head == self.food_position:
            self.score += 10
            if not self._spawn_food():
                # Board full — exceptional win
                self.state = GameState.WIN
                return
        else:
            self.snake_body.pop()

    # ── state transitions ──────────────────────────────────────────

    def pause(self):
        if self.state == GameState.RUNNING:
            self.state = GameState.PAUSED

    def unpause(self):
        if self.state == GameState.PAUSED:
            self.state = GameState.RUNNING

    # ── grid query ─────────────────────────────────────────────────

    def get_grid_state(self):
        """Return { (x,y): char } dict for rendering."""
        grid = {}
        for i, pos in enumerate(self.snake_body):
            grid[pos] = HEAD_CHAR if i == 0 else BODY_CHAR
        if self.food_position is not None:
            grid[self.food_position] = FOOD_CHAR
        return grid


# ── Rendering ─────────────────────────────────────────────────────────

def center_text(stdscr, y, text, max_x=None):
    """Draw text centered horizontally on row y."""
    if max_x is None:
        max_x = curses.COLS
    x = max(0, (max_x - len(text)) // 2)
    try:
        stdscr.addstr(y, x, text)
    except curses.error:
        pass  # terminal too small — gracefully clip


def render(stdscr, game, offset_y, offset_x):
    """Render the full game screen based on current GameState."""
    stdscr.clear()
    max_y, max_x = stdscr.getmaxyx()

    state = game.state
    grid_w = game.grid_width
    grid_h = game.grid_height

    top_border_y    = offset_y + 1
    bottom_border_y = offset_y + 2 + grid_h
    footer_y        = offset_y + 3 + grid_h

    def draw_at(y, x, ch):
        try:
            if 0 <= y < max_y and 0 <= x < max_x:
                stdscr.addch(y, x, ch)
        except curses.error:
            pass

    # ── IDLE: title screen ────────────────────────────────────────
    if state == GameState.IDLE:
        title = "SNAKE"
        subtitle = "Pantheon Edition — Hephaestus"
        row = max(0, (max_y - 8) // 2)
        center_text(stdscr, row,     title, max_x)
        center_text(stdscr, row + 1, "=" * len(title), max_x)
        center_text(stdscr, row + 2, subtitle, max_x)
        center_text(stdscr, row + 4, "Press any arrow or WASD to start", max_x)
        center_text(stdscr, row + 5, "q — quit", max_x)
        stdscr.refresh()
        return

    # ── score header ──────────────────────────────────────────────
    score_text = f"Score: {game.score}"
    center_text(stdscr, offset_y, score_text, max_x)

    # ── top border ────────────────────────────────────────────────
    border_row = WALL_CHAR * (grid_w + 2)
    try:
        stdscr.addstr(top_border_y, offset_x, border_row)
    except curses.error:
        pass

    # ── grid rows ─────────────────────────────────────────────────
    grid_data = game.get_grid_state()
    for gy in range(grid_h):
        screen_y = offset_y + 2 + gy
        if not (0 <= screen_y < max_y):
            continue
        # left wall
        draw_at(screen_y, offset_x, WALL_CHAR)
        # cells
        for gx in range(grid_w):
            screen_x = offset_x + 1 + gx
            ch = grid_data.get((gx, gy), EMPTY_CHAR)
            draw_at(screen_y, screen_x, ch)
        # right wall
        draw_at(screen_y, offset_x + 1 + grid_w, WALL_CHAR)

    # ── bottom border ─────────────────────────────────────────────
    try:
        stdscr.addstr(bottom_border_y, offset_x, border_row)
    except curses.error:
        pass

    # ── footer ────────────────────────────────────────────────────
    try:
        stdscr.addstr(footer_y, offset_x,
                      "WASD / arrows: move   p: pause   q: quit")
    except curses.error:
        pass

    # ── overlays ──────────────────────────────────────────────────
    if state == GameState.PAUSED:
        center_text(stdscr, max_y // 2, "═══ PAUSED ═══", max_x)
        center_text(stdscr, max_y // 2 + 1, "Press P to resume", max_x)

    elif state == GameState.GAMEOVER:
        center_text(stdscr, max_y // 2 - 1,
                    f"═══ GAME OVER ═══", max_x)
        center_text(stdscr, max_y // 2,
                    f"Score: {game.score}", max_x)
        center_text(stdscr, max_y // 2 + 2,
                    "R — restart   Q — quit", max_x)

    elif state == GameState.WIN:
        center_text(stdscr, max_y // 2 - 1,
                    f"═══ YOU WIN! ═══", max_x)
        center_text(stdscr, max_y // 2,
                    f"Score: {game.score}", max_x)
        center_text(stdscr, max_y // 2 + 2,
                    "R — restart   Q — quit", max_x)

    stdscr.refresh()


# ── Input ─────────────────────────────────────────────────────────────

def map_key(key):
    """Map a curses keycode to a game action or direction.
       Returns ('dir', (dx,dy)), ('pause',), ('quit',), ('restart',),
                ('start',), or None."""
    # Arrow keys
    if key == curses.KEY_UP:    return ('dir', UP)
    if key == curses.KEY_DOWN:  return ('dir', DOWN)
    if key == curses.KEY_LEFT:  return ('dir', LEFT)
    if key == curses.KEY_RIGHT: return ('dir', RIGHT)

    # Printable chars
    if 0 <= key < 256:
        ch = chr(key)
        if ch in DIRECTION_KEYS:   return ('dir', DIRECTION_KEYS[ch])
        if ch in ('p', 'P'):       return ('pause',)
        if ch in ('q', 'Q'):       return ('quit',)
        if ch in ('r', 'R'):       return ('restart',)
        # Enter or space can also start
        if ch in ('\n', '\r', ' '):
            return ('start',)

    return None


# ── Main ──────────────────────────────────────────────────────────────

_SIGINT_FLAG = False


def _sigint_handler(signum, frame):
    global _SIGINT_FLAG
    _SIGINT_FLAG = True


def main(stdscr):
    global _SIGINT_FLAG

    signal.signal(signal.SIGINT, _sigint_handler)

    # Setup curses
    curses.curs_set(0)          # hide cursor
    stdscr.nodelay(True)        # non-blocking input
    stdscr.timeout(0)

    game = SnakeGame()

    # Calculate layout offsets to center the grid on screen
    grid_w = game.grid_width
    grid_h = game.grid_height

    # Total drawing area: score(1) + top_border(1) + grid(h) + bottom(1) + footer(2) = h + 5
    total_h = grid_h + 5
    total_w = grid_w + 2

    max_y, max_x = stdscr.getmaxyx()

    offset_y = max(0, (max_y - total_h) // 2)
    offset_x = max(0, (max_x - total_w) // 2)

    # ── Main Loop ─────────────────────────────────────────────────
    while True:
        if _SIGINT_FLAG:
            break

        tick_start = time.monotonic()

        # — Input phase —
        key = stdscr.getch()
        action = map_key(key) if key != -1 else None

        if action:
            act_type = action[0]

            if act_type == 'quit':
                break  # EXIT

            elif game.state == GameState.IDLE:
                if act_type in ('start', 'dir'):
                    game.init_game()

            elif game.state == GameState.RUNNING:
                if act_type == 'dir':
                    game.set_direction(action[1])
                elif act_type == 'pause':
                    game.pause()

            elif game.state == GameState.PAUSED:
                if act_type == 'pause':
                    game.unpause()

            elif game.state in (GameState.GAMEOVER, GameState.WIN):
                if act_type == 'restart':
                    game.restart()

        # — Update phase (RUNNING only) —
        if game.state == GameState.RUNNING:
            game.tick()

        # — Render phase —
        render(stdscr, game, offset_y, offset_x)

        # — Frame pacing —
        elapsed = (time.monotonic() - tick_start) * 1000
        sleep_ms = max(0, game.tick_ms - elapsed)
        time.sleep(sleep_ms / 1000)


# ── Entry Point ───────────────────────────────────────────────────────

if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except curses.error as e:
        print(f"Cannot initialize terminal: {e}")
        print("This game requires a terminal that supports curses.")
        print("Try running in a real terminal (xterm, gnome-terminal, etc.).")
        raise SystemExit(1)
