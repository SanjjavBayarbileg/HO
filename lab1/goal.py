import math

GRID_SIZE = 5
    
treasures = [(0,2),(1,1),(3,0),(3,3)]  # treasure positions
goal = (4,4)

# Goal-Based Agent
class GoalAgent:
    def __init__(self, position, goal):
        self.position = position
        self.goal = goal

    def act(self):
        x, y = self.position
        gx, gy = self.goal
        if x < gx:
            x += 1
        elif x > gx:
            x -= 1
        elif y < gy:
            y += 1
        elif y > gy:
            y -= 1
        self.position = (x, y)
        return self.position