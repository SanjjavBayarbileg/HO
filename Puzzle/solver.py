import heapq
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple

from puzzle import Board, Puzzle
from settings import GOAL_STATE, GRID_SIZE


@dataclass
class Solution:
    states: List[Board]
    actions: List[str]


def manhattan_distance(state: Board) -> int:
    total_distance = 0

    for current_index, value in enumerate(state):
        if value == 0:
            continue

        goal_index = value - 1
        current_row, current_col = divmod(current_index, GRID_SIZE)
        goal_row, goal_col = divmod(goal_index, GRID_SIZE)

        total_distance += abs(current_row - goal_row) + abs(current_col - goal_col)

    return total_distance


def reconstruct_solution(
    came_from: Dict[Board, Optional[Tuple[Board, str]]],
    end_state: Board,
) -> Solution:
    states: List[Board] = []
    actions: List[str] = []

    current: Optional[Board] = end_state

    while current is not None:
        states.append(current)
        parent_info = came_from[current]

        if parent_info is None:
            break

        parent_state, action = parent_info
        actions.append(action)
        current = parent_state

    states.reverse()
    actions.reverse()

    return Solution(states=states, actions=actions)


def solve_astar(start_state: Board) -> Solution:
    if start_state == GOAL_STATE:
        return Solution(states=[start_state], actions=[])

    open_heap: List[Tuple[int, int, Board]] = []
    g_score: Dict[Board, int] = {start_state: 0}
    came_from: Dict[Board, Optional[Tuple[Board, str]]] = {start_state: None}
    visited: Set[Board] = set()

    start_h = manhattan_distance(start_state)
    heapq.heappush(open_heap, (start_h, 0, start_state))
# A* search
    while open_heap:
        _, current_g, current_state = heapq.heappop(open_heap)

        if current_state in visited:
            continue

        visited.add(current_state)

        if current_state == GOAL_STATE:
            return reconstruct_solution(came_from, current_state)

        puzzle = Puzzle(current_state)
# Hajuudhaa shalgana
        for action in puzzle.get_possible_actions():
            neighbor_state = puzzle.next_state(action)

            if neighbor_state is None:
                continue

            tentative_g = current_g + 1

            if neighbor_state in visited:
                continue

            previous_best = g_score.get(neighbor_state)
            if previous_best is None or tentative_g < previous_best:
                g_score[neighbor_state] = tentative_g
                came_from[neighbor_state] = (current_state, action)

                h = manhattan_distance(neighbor_state)
                f = tentative_g + h
                heapq.heappush(open_heap, (f, tentative_g, neighbor_state))

    return Solution(states=[start_state], actions=[])