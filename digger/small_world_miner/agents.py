from helpers import manhattan


class HumanMinerAgent:
    def choose_action(self):
        return input("Move (UP/DOWN/LEFT/RIGHT/STAY): ").strip().upper()


class SmartMinerAgent:
    def choose_action(self, world):
        best_action = "STAY"
        best_score = float("-inf")

        for action, nxt in world.valid_moves(world.miner_pos):
            score = 0

            # Treasure руу ойртох
            score -= manhattan(nxt, world.treasure_pos) * 3

            # Monster-оос холдох
            score += manhattan(nxt, world.monster_pos) * 2

            # Treasure дээр очвол өндөр оноо
            if nxt == world.treasure_pos:
                score += 100

            # Monster дээр очихоос зайлсхийх
            if nxt == world.monster_pos:
                score -= 1000

            if score > best_score:
                best_score = score
                best_action = action

        return best_action


class MonsterAgent:
    def choose_next_position(self, world):
        best_pos = world.monster_pos
        best_dist = manhattan(world.monster_pos, world.miner_pos)

        for _, nxt in world.valid_moves(world.monster_pos):
            dist = manhattan(nxt, world.miner_pos)
            if dist < best_dist:
                best_dist = dist
                best_pos = nxt

        return best_pos