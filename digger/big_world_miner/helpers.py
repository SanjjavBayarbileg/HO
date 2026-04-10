from collections import deque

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
