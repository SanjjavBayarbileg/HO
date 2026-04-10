from helpers import manhattan, bfs_path

class HumanMinerAgent:
    def choose_action_from_key(self, key, pygame_module):
        mapping = {
            pygame_module.K_UP: "UP",
            pygame_module.K_DOWN: "DOWN",
            pygame_module.K_LEFT: "LEFT",
            pygame_module.K_RIGHT: "RIGHT",
            pygame_module.K_SPACE: "STAY",
        }
        return mapping.get(key)

from helpers import manhattan, bfs_path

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

            # treasure руу ойртох
            if nearest_treasure is not None:
                current_dist = manhattan(world.miner_pos, nearest_treasure)
                next_dist = manhattan(pos, nearest_treasure)
                score += (current_dist - next_dist) * 40
                score -= next_dist * 6

            # monster-оос холдох
            nearest_monster_dist = min((manhattan(pos, m) for m in world.monsters), default=99)
            score += nearest_monster_dist * 8

            if nearest_monster_dist <= 1:
                score -= 2000
            elif nearest_monster_dist == 2:
                score -= 300

            # treasure авахыг урамшуулах
            if pos in world.treasures:
                score += 2000

            # хөрс ухахыг урамшуулах
            if world.is_dirt(pos):
                score += 25

            # зүгээр зогсохыг торгох
            if action == "STAY":
                score -= 80

            # monster дараагийн алхмаар барих эсэхийг тооцох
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
    
class MonsterAgent:
    def choose_next_position(self, world):
        path = bfs_path(world, world.monster_pos, world.miner_pos, for_monster=True)
        if path and len(path) >= 2:
            return path[1]
        return world.monster_pos