from config import GRID_H, GRID_W


def draw_world(world):
    print("-" * 20)
    for r in range(GRID_H):
        row = []
        for c in range(GRID_W):
            pos = (r, c)

            if pos == world.miner_pos and pos == world.monster_pos:
                cell = "X"   # мөргөлдсөн
            elif pos == world.miner_pos:
                cell = "M"   # Miner
            elif pos == world.monster_pos:
                cell = "O"   # mOnster
            elif pos == world.treasure_pos:
                cell = "T"   # Treasure
            elif pos in world.blocks:
                cell = "#"   # Block
            else:
                cell = "."

            row.append(cell)
        print(" ".join(row))
    print("-" * 20)