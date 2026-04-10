import math

GRID_SIZE = 5

treasures = [(0,2),(1,1),(3,0),(3,3)]  # treasure positions
goal = (4,4)

# Utility-Based Agent
class UtilityAgent:
    def __init__(self, position, goal, treasures):
        self.position = position
        self.goal = goal
        self.treasures = treasures
        self.collected = []

    def utility(self, pos):
        # High utility for treasures, then closeness to goal
        x,y = pos
        u = 0
        if pos in self.treasures and pos not in self.collected:
            u += 10  # collect treasure
        gx,gy = self.goal
        u -= abs(gx-x) + abs(gy-y)  # Manhattan distance to goal
        return u

    def act(self):
        x, y = self.position
        moves = [(x+1,y),(x-1,y),(x,y+1),(x,y-1),(x,y)]  # right, left, down, up, stay
        # keep inside grid
        moves = [(i,j) for i,j in moves if 0 <= i < GRID_SIZE and 0 <= j < GRID_SIZE]

        best_move = max(moves, key=lambda m: self.utility(m))
        if best_move in self.treasures:
            self.collected.append(best_move)
        self.position = best_move
        return self.position