import time
import math

GRID_SIZE = 4
TIME_LIMIT = 30

class Agent:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def move(self, dx, dy):
        self.x = max(0, min(GRID_SIZE-1, self.x + dx))
        self.y = max(0, min(GRID_SIZE-1, self.y + dy))


def distance(a, b):
    return math.sqrt((a.x - b.x)**2 + (a.y - b.y)**2)


def print_grid(catcher, escaper):
    for i in range(GRID_SIZE):
        row = []
        for j in range(GRID_SIZE):
            if catcher.x == i and catcher.y == j:
                row.append("C")
            elif escaper.x == i and escaper.y == j:
                row.append("E")
            else:
                row.append(".")
        print(" ".join(row))
    print()


def move_catcher(catcher, escaper):
    dx = 0
    dy = 0

    if catcher.x < escaper.x:
        dx = 1
    elif catcher.x > escaper.x:
        dx = -1
    elif catcher.y < escaper.y:
        dy = 1
    elif catcher.y > escaper.y:
        dy = -1

    catcher.move(dx, dy)


def move_escaper(escaper, catcher):

    moves = [
        (1,0), (-1,0),
        (0,1), (0,-1),
        (0,0)
    ]

    best_move = (0,0)
    best_distance = -1

    for dx, dy in moves:

        new_x = max(0, min(GRID_SIZE-1, escaper.x + dx))
        new_y = max(0, min(GRID_SIZE-1, escaper.y + dy))

        temp = Agent(new_x, new_y)
        d = distance(temp, catcher)

        if d > best_distance:
            best_distance = d
            best_move = (dx, dy)

    escaper.move(best_move[0], best_move[1])


# spawn at opposite corners
catcher = Agent(0,0)
escaper = Agent(GRID_SIZE-1, GRID_SIZE-1)

start_time = time.time()

while True:

    print_grid(catcher, escaper)

    if catcher.x == escaper.x and catcher.y == escaper.y:
        print("Catcher wins!")
        break

    if time.time() - start_time >= TIME_LIMIT:
        print("Escaper survives 30 seconds!")
        break

    move_catcher(catcher, escaper)
    move_escaper(escaper, catcher)

    time.sleep(1)