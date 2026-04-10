from config import GRID_W, GRID_H, MINER_START, MONSTER_START, TREASURE_POS, BLOCKS


class World:
    def __init__(self):
        self.reset()

    def reset(self):
        self.miner_pos = MINER_START
        self.monster_pos = MONSTER_START
        self.treasure_pos = TREASURE_POS
        self.blocks = set(BLOCKS)
        self.game_over = False
        self.win = False

    def in_bounds(self, pos):
        r, c = pos
        return 0 <= r < GRID_H and 0 <= c < GRID_W

    def is_blocked(self, pos):
        return pos in self.blocks

    def valid_moves(self, pos):
        r, c = pos
        candidates = [
            ("UP", (r - 1, c)),
            ("DOWN", (r + 1, c)),
            ("LEFT", (r, c - 1)),
            ("RIGHT", (r, c + 1)),
            ("STAY", (r, c)),
        ]

        result = []
        for action, nxt in candidates:
            if self.in_bounds(nxt) and not self.is_blocked(nxt):
                result.append((action, nxt))
        return result

    def move_miner(self, action):
        for act, nxt in self.valid_moves(self.miner_pos):
            if act == action:
                self.miner_pos = nxt
                break
        self.check_state()

    def move_monster(self, next_pos):
        if self.in_bounds(next_pos) and not self.is_blocked(next_pos):
            self.monster_pos = next_pos
        self.check_state()

    def check_state(self):
        if self.miner_pos == self.monster_pos:
            self.game_over = True
            self.win = False
        elif self.miner_pos == self.treasure_pos:
            self.game_over = True
            self.win = True