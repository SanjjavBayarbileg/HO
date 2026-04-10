import random
from config import (
    GRID_W, GRID_H, DIRT_RATIO, TREASURE_COUNT,
    MAX_LIVES, MINER_START, MONSTER_START
)
from helpers import manhattan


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
            else:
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

    def move_monsters(self, bfs_path):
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

    def spawn_extra_monster(self):
        candidates = []
        for r in range(GRID_H - 1, max(-1, GRID_H - 4), -1):
            for c in range(GRID_W - 1, max(-1, GRID_W - 4), -1):
                pos = (r, c)
                if self.is_dirt(pos):
                    continue
                if pos == self.miner_pos or pos in self.monsters:
                    continue
                candidates.append(pos)

        if candidates:
            self.monsters.append(random.choice(candidates))
            self.message = f"A new monster spawned. Total: {len(self.monsters)}"
