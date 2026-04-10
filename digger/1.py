import pygame
import random
from collections import deque

# =========================
# CONFIG
# =========================
GRID_W = 16
GRID_H = 16
CELL_SIZE = 38
PANEL_WIDTH = 290
WIDTH = GRID_W * CELL_SIZE + PANEL_WIDTH
HEIGHT = GRID_H * CELL_SIZE
FPS = 60

DIRT_RATIO = 0.75
TREASURE_COUNT = 10
GAME_TIME_LIMIT_MS = 90_000  # 1 min 30 sec
TILES_PER_SECOND = 4
MOVE_INTERVAL_MS = int(1000 / TILES_PER_SECOND)
MONSTER_SPAWN_MS = 15_000
MAX_LIVES = 3

BG_COLOR = (5, 5, 8)
PANEL_COLOR = (20, 24, 30)
GRID_LINE = (22, 34, 22)
DIRT_COLOR = (40, 130, 45)
DIRT_DOT_COLOR = (95, 185, 95)
TUNNEL_COLOR = (0, 0, 0)
MINER_COLOR = (70, 170, 255)
MONSTER_COLOR = (215, 70, 70)
TREASURE_COLOR = (255, 220, 70)
TEXT_COLOR = (240, 240, 240)
BUTTON_COLOR = (60, 70, 90)
BUTTON_HOVER = (90, 105, 130)
INFO_BOX = (40, 46, 58)

MINER_START = (0, 0)
MONSTER_START = (GRID_H - 1, GRID_W - 1)


# =========================
# HELPERS
# =========================
def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def bfs_path(world, start, goal, for_monster=True):
    queue = deque([start])
    came_from = {start: None}

    while queue:
        current = queue.popleft()
        if current == goal:
            break

        for nxt in world.neighbors(current):
            if nxt in came_from:
                continue
            if for_monster and world.is_dirt(nxt):
                continue
            came_from[nxt] = current
            queue.append(nxt)

    if goal not in came_from:
        return None

    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        cur = came_from[cur]
    path.reverse()
    return path


# =========================
# WORLD
# =========================
class World:
    def __init__(self):
        self.miner_start = MINER_START
        self.monster_start = MONSTER_START
        self.reset_all()

    def reset_all(self):
        self.game_over = False
        self.win = False
        self.message = "Collect all 10 treasures before time runs out."
        self.lives = MAX_LIVES
        self.collected = 0
        self.step_count = 0

        self.dirt = self._generate_dirt_map()
        self.treasures = self._generate_treasures()
        self._ensure_spawn_connection()
        self._ensure_treasures_reachable()
        self.reset_positions_only(initial=True)

    def reset_positions_only(self, initial=False):
        self.miner_pos = self.miner_start
        self.monsters = [self.monster_start]
        self.open_cell(self.miner_pos)
        self.open_cell(self.monsters[0])
        if not initial:
            self.message = f"Respawned. Lives left: {self.lives}"

    def _generate_dirt_map(self):
        grid = []
        for r in range(GRID_H):
            row = []
            for c in range(GRID_W):
                row.append(random.random() < DIRT_RATIO)
            grid.append(row)

        grid[self.miner_start[0]][self.miner_start[1]] = False
        grid[self.monster_start[0]][self.monster_start[1]] = False
        return grid

    def _generate_treasures(self):
        cells = [
            (r, c)
            for r in range(GRID_H)
            for c in range(GRID_W)
            if (r, c) not in (self.miner_start, self.monster_start) and self.dirt[r][c]
        ]
        random.shuffle(cells)
        return set(cells[:TREASURE_COUNT])

    def _ensure_spawn_connection(self):
        # Guaranteed tunnel path between opposite-corner spawns.
        r, c = self.miner_start
        tr, tc = self.monster_start
        self.dirt[r][c] = False

        while r != tr or c != tc:
            if r != tr and c != tc:
                if random.random() < 0.5:
                    r += 1
                else:
                    c += 1
            elif r != tr:
                r += 1
            elif c != tc:
                c += 1
            self.dirt[r][c] = False

    def _ensure_treasures_reachable(self):
        open_cells = [(r, c) for r in range(GRID_H) for c in range(GRID_W) if not self.dirt[r][c]]
        for treasure in list(self.treasures):
            if treasure in open_cells:
                continue
            anchor = min(open_cells, key=lambda p: manhattan(p, treasure))
            ar, ac = anchor
            tr, tc = treasure
            while ar != tr:
                ar += 1 if tr > ar else -1
                self.dirt[ar][ac] = False
            while ac != tc:
                ac += 1 if tc > ac else -1
                self.dirt[ar][ac] = False
            open_cells.append(treasure)

    def in_bounds(self, pos):
        r, c = pos
        return 0 <= r < GRID_H and 0 <= c < GRID_W

    def neighbors(self, pos):
        r, c = pos
        out = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nxt = (r + dr, c + dc)
            if self.in_bounds(nxt):
                out.append(nxt)
        return out

    def is_dirt(self, pos):
        r, c = pos
        return self.dirt[r][c]

    def open_cell(self, pos):
        r, c = pos
        self.dirt[r][c] = False

    def move_miner(self, action):
        if self.game_over:
            return

        r, c = self.miner_pos
        moves = {
            "UP": (r - 1, c),
            "DOWN": (r + 1, c),
            "LEFT": (r, c - 1),
            "RIGHT": (r, c + 1),
            "STAY": (r, c),
        }
        nxt = moves.get(action)
        if nxt is None or not self.in_bounds(nxt):
            return

        self.miner_pos = nxt
        self.open_cell(nxt)
        self.step_count += 1
        self.collect_treasure_if_present()
        self.check_collision_or_win()

    def move_monster(self):
        if self.game_over:
            return
        updated = []
        for monster_pos in self.monsters:
            path = bfs_path(self, monster_pos, self.miner_pos, for_monster=True)
            if path and len(path) >= 2:
                updated.append(path[1])
            else:
                updated.append(monster_pos)
        self.monsters = updated
        self.check_collision_or_win()

    def collect_treasure_if_present(self):
        if self.miner_pos in self.treasures:
            self.treasures.remove(self.miner_pos)
            self.collected += 1
            self.message = f"Treasure collected: {self.collected}/{TREASURE_COUNT}"

    def lose_life_or_end(self):
        self.lives -= 1
        if self.lives > 0:
            self.reset_positions_only(initial=False)
        else:
            self.game_over = True
            self.win = False
            self.message = "Monster caught the miner. No lives left."

    def check_collision_or_win(self):
        if any(self.miner_pos == monster_pos for monster_pos in self.monsters):
            self.lose_life_or_end()
            return

        if self.collected >= TREASURE_COUNT:
            self.game_over = True
            self.win = True
            self.message = "Miner collected all 10 treasures!"

    def timeout(self):
        self.game_over = True
        self.win = False
        self.message = "Time is up. Miner lost."


# =========================
# AGENTS
# =========================
class HumanMinerAgent:
    def choose_action_from_key(self, key):
        mapping = {
            pygame.K_UP: "UP",
            pygame.K_DOWN: "DOWN",
            pygame.K_LEFT: "LEFT",
            pygame.K_RIGHT: "RIGHT",
            pygame.K_SPACE: "STAY",
        }
        return mapping.get(key)


class SmartMinerAgent:
    def choose_action(self, world):
        candidates = self.valid_moves(world)
        if not candidates:
            return "STAY"

        nearest_treasure = None
        if world.treasures:
            nearest_treasure = min(world.treasures, key=lambda t: manhattan(world.miner_pos, t))

        best_action = "STAY"
        best_score = float("-inf")

        for action, pos in candidates:
            score = 0

            # strongly prefer going toward treasure
            if nearest_treasure is not None:
                current_dist = manhattan(world.miner_pos, nearest_treasure)
                next_dist = manhattan(pos, nearest_treasure)
                score += (current_dist - next_dist) * 40
                score -= next_dist * 6

            # avoid monsters, but don't freeze forever
            nearest_monster_dist = min((manhattan(pos, m) for m in world.monsters), default=99)
            score += nearest_monster_dist * 8
            if nearest_monster_dist <= 1:
                score -= 2000
            elif nearest_monster_dist == 2:
                score -= 300

            # reward digging and treasure pickup
            if pos in world.treasures:
                score += 2000
            if world.is_dirt(pos):
                score += 25
            if action == "STAY":
                score -= 80

            # predict immediate danger after monsters move
            future_risk = 0
            for monster_pos in world.monsters:
                path = bfs_path(world, monster_pos, pos, for_monster=True)
                if path and len(path) >= 2 and path[1] == pos:
                    future_risk += 500
            score -= future_risk

            if score > best_score:
                best_score = score
                best_action = action

        return best_action

    def valid_moves(self, world):
        r, c = world.miner_pos
        possible = [
            ("UP", (r - 1, c)),
            ("DOWN", (r + 1, c)),
            ("LEFT", (r, c - 1)),
            ("RIGHT", (r, c + 1)),
            ("STAY", (r, c)),
        ]
        return [(a, p) for a, p in possible if world.in_bounds(p)]


# =========================
# UI
# =========================
class Button:
    def __init__(self, x, y, w, h, text):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text

    def draw(self, screen, font, mouse_pos):
        color = BUTTON_HOVER if self.rect.collidepoint(mouse_pos) else BUTTON_COLOR
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        label = font.render(self.text, True, TEXT_COLOR)
        screen.blit(label, label.get_rect(center=self.rect.center))

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


class GameUI:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Miner vs Monster")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 22)
        self.small_font = pygame.font.SysFont("arial", 17)
        self.big_font = pygame.font.SysFont("arial", 28, bold=True)

        self.world = World()
        self.human_agent = HumanMinerAgent()
        self.smart_agent = SmartMinerAgent()
        self.miner_mode = "HUMAN"
        self.pending_human_action = None

        self.last_miner_move_time = 0
        self.last_monster_move_time = 0
        self.last_spawn_time = 0
        self.game_start_time = 0

        base_x = GRID_W * CELL_SIZE + 18
        self.btn_human = Button(base_x, 50, 250, 42, "Miner: Human")
        self.btn_ai = Button(base_x, 102, 250, 42, "Miner: AI")
        self.btn_reset = Button(base_x, 154, 250, 42, "Reset Game")

    def reset_game(self):
        self.world.reset_all()
        now = pygame.time.get_ticks()
        self.last_miner_move_time = now
        self.last_monster_move_time = now
        self.last_spawn_time = now
        self.game_start_time = now
        self.pending_human_action = None

    def run(self):
        self.reset_game()
        running = True

        while running:
            now = pygame.time.get_ticks()
            mouse_pos = pygame.mouse.get_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif self.btn_human.is_clicked(event):
                    self.miner_mode = "HUMAN"
                    self.world.message = "Human miner selected."
                elif self.btn_ai.is_clicked(event):
                    self.miner_mode = "AI"
                    self.world.message = "AI miner selected."
                elif self.btn_reset.is_clicked(event):
                    self.reset_game()

                elif event.type == pygame.KEYDOWN and not self.world.game_over and self.miner_mode == "HUMAN":
                    action = self.human_agent.choose_action_from_key(event.key)
                    if action:
                        self.pending_human_action = action

            if not self.world.game_over and self.miner_mode == "HUMAN":
                if self.pending_human_action and now - self.last_miner_move_time >= MOVE_INTERVAL_MS:
                    self.world.move_miner(self.pending_human_action)
                    self.pending_human_action = None
                    self.last_miner_move_time = now

            if not self.world.game_over and self.miner_mode == "AI":
                if now - self.last_miner_move_time >= MOVE_INTERVAL_MS:
                    action = self.smart_agent.choose_action(self.world)
                    self.world.move_miner(action)
                    self.last_miner_move_time = now

            if not self.world.game_over and now - self.last_monster_move_time >= MOVE_INTERVAL_MS:
                self.world.move_monster()
                self.last_monster_move_time = now

            if not self.world.game_over and now - self.last_spawn_time >= MONSTER_SPAWN_MS:
                self.spawn_extra_monster()
                self.last_spawn_time = now

            if not self.world.game_over and now - self.game_start_time >= GAME_TIME_LIMIT_MS:
                self.world.timeout()

            self.draw(mouse_pos, now)
            self.clock.tick(FPS)

        pygame.quit()

    def draw(self, mouse_pos, now):
        self.screen.fill(BG_COLOR)
        self.draw_grid()
        self.draw_entities()
        self.draw_panel(mouse_pos, now)
        pygame.display.flip()

    def draw_grid(self):
        for r in range(GRID_H):
            for c in range(GRID_W):
                x = c * CELL_SIZE
                y = r * CELL_SIZE
                rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

                if self.world.dirt[r][c]:
                    pygame.draw.rect(self.screen, DIRT_COLOR, rect)
                    for dx in (8, 19, 30):
                        for dy in (10, 24, 32):
                            pygame.draw.circle(self.screen, DIRT_DOT_COLOR, (x + dx, y + dy), 2)
                else:
                    pygame.draw.rect(self.screen, TUNNEL_COLOR, rect)
                pygame.draw.rect(self.screen, GRID_LINE, rect, 1)

                pos = (r, c)
                if pos in self.world.treasures:
                    cx, cy = rect.center
                    pygame.draw.circle(self.screen, TREASURE_COLOR, (cx, cy), 7)
                    pygame.draw.circle(self.screen, (255, 245, 170), (cx - 2, cy - 2), 3)

    def spawn_extra_monster(self):
        candidates = []
        for r in range(GRID_H - 1, max(-1, GRID_H - 4), -1):
            for c in range(GRID_W - 1, max(-1, GRID_W - 4), -1):
                pos = (r, c)
                if self.world.is_dirt(pos):
                    continue
                if pos == self.world.miner_pos or pos in self.world.monsters:
                    continue
                candidates.append(pos)
        if candidates:
            self.world.monsters.append(random.choice(candidates))
            self.world.message = f"A new monster spawned. Total: {len(self.world.monsters)}"

    def draw_entities(self):
        mr, mc = self.world.miner_pos
        mx = mc * CELL_SIZE
        my = mr * CELL_SIZE
        miner_rect = pygame.Rect(mx + 7, my + 7, CELL_SIZE - 14, CELL_SIZE - 14)
        pygame.draw.ellipse(self.screen, MINER_COLOR, miner_rect)
        pygame.draw.rect(self.screen, (255, 220, 80), (mx + 11, my + 8, CELL_SIZE - 22, 8), border_radius=4)

        for rr, rc in self.world.monsters:
            x = rc * CELL_SIZE
            y = rr * CELL_SIZE
            monster_rect = pygame.Rect(x + 6, y + 6, CELL_SIZE - 12, CELL_SIZE - 12)
            pygame.draw.rect(self.screen, MONSTER_COLOR, monster_rect, border_radius=10)
            pygame.draw.circle(self.screen, (255, 255, 255), (x + 14, y + 15), 3)
            pygame.draw.circle(self.screen, (255, 255, 255), (x + 24, y + 15), 3)

    def draw_panel(self, mouse_pos, now):
        panel_x = GRID_W * CELL_SIZE
        panel_rect = pygame.Rect(panel_x, 0, PANEL_WIDTH, HEIGHT)
        pygame.draw.rect(self.screen, PANEL_COLOR, panel_rect)

        title = self.big_font.render("MINER GAME", True, TEXT_COLOR)
        self.screen.blit(title, (panel_x + 52, 12))

        self.btn_human.draw(self.screen, self.small_font, mouse_pos)
        self.btn_ai.draw(self.screen, self.small_font, mouse_pos)
        self.btn_reset.draw(self.screen, self.small_font, mouse_pos)

        remain_ms = max(0, GAME_TIME_LIMIT_MS - (now - self.game_start_time))
        remain_sec = remain_ms // 1000
        mins = remain_sec // 60
        secs = remain_sec % 60

        lines = [
            f"Mode: {self.miner_mode}",
            f"Lives: {self.world.lives}",
            f"Collected: {self.world.collected}/{TREASURE_COUNT}",
            f"Time left: {mins}:{secs:02d}",
            f"Speed: {TILES_PER_SECOND} tiles/sec",
            f"Miner spawn: {self.world.miner_start}",
            f"Monster spawn: {self.world.monster_start}",
            f"Monsters: {len(self.world.monsters)}",
            "",
            "Rules:",
            "- 16x16 field",
            "- 75% random dirt",
            "- 10 treasures on dirt",
            "- Catch or timeout = lose",
            "- New monster every 15 sec",
            "- Respawn keeps dug tunnels",
            "- Collected treasure stays gone",
            "",
            "Controls:",
            "Arrow keys = move (human)",
            "Space = stay",
        ]

        y = 215
        for line in lines:
            surf = self.small_font.render(line, True, TEXT_COLOR)
            self.screen.blit(surf, (panel_x + 16, y))
            y += 21

        msg_rect = pygame.Rect(panel_x + 14, HEIGHT - 112, PANEL_WIDTH - 28, 92)
        pygame.draw.rect(self.screen, INFO_BOX, msg_rect, border_radius=10)
        self.draw_wrapped_text(self.world.message, msg_rect.x + 10, msg_rect.y + 10, msg_rect.w - 20)

        if self.world.game_over:
            label = "MINER WINS" if self.world.win else "MINER LOSES"
            color = TREASURE_COLOR if self.world.win else MONSTER_COLOR
            surf = self.font.render(label, True, color)
            self.screen.blit(surf, (panel_x + 58, HEIGHT - 145))

    def draw_wrapped_text(self, text, x, y, width):
        words = text.split()
        line = ""
        line_y = y
        for word in words:
            test = word if not line else line + " " + word
            surf = self.small_font.render(test, True, TEXT_COLOR)
            if surf.get_width() <= width:
                line = test
            else:
                draw = self.small_font.render(line, True, TEXT_COLOR)
                self.screen.blit(draw, (x, line_y))
                line = word
                line_y += 20
        if line:
            draw = self.small_font.render(line, True, TEXT_COLOR)
            self.screen.blit(draw, (x, line_y))


if __name__ == "__main__":
    GameUI().run()
