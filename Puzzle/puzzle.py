import random
from typing import List, Optional, Tuple

from settings import GOAL_STATE, GRID_SIZE

Board = Tuple[int, ...]


class Puzzle:
    def __init__(self, state: Optional[Board] = None) -> None:
        self.state: Board = state if state is not None else GOAL_STATE

    def reset(self) -> None:
        self.state = GOAL_STATE

    def copy(self) -> "Puzzle":
        return Puzzle(self.state)

    def is_goal(self) -> bool:
        return self.state == GOAL_STATE

    def find_empty(self) -> int:
        return self.state.index(0)

    def get_possible_actions(self) -> List[str]:
        empty_index = self.find_empty()
        row, col = divmod(empty_index, GRID_SIZE)

        actions: List[str] = []

        if row > 0:
            actions.append("UP")
        if row < GRID_SIZE - 1:
            actions.append("DOWN")
        if col > 0:
            actions.append("LEFT")
        if col < GRID_SIZE - 1:
            actions.append("RIGHT")

        return actions

    def move(self, action: str) -> bool:
        empty_index = self.find_empty()
        row, col = divmod(empty_index, GRID_SIZE)

        target_index: Optional[int] = None

        if action == "UP" and row > 0:
            target_index = empty_index - GRID_SIZE
        elif action == "DOWN" and row < GRID_SIZE - 1:
            target_index = empty_index + GRID_SIZE
        elif action == "LEFT" and col > 0:
            target_index = empty_index - 1
        elif action == "RIGHT" and col < GRID_SIZE - 1:
            target_index = empty_index + 1

        if target_index is None:
            return False

        board = list(self.state)
        board[empty_index], board[target_index] = board[target_index], board[empty_index]
        self.state = tuple(board)
        return True

    def next_state(self, action: str) -> Optional[Board]:
        temp = self.copy()
        if temp.move(action):
            return temp.state
        return None

    def shuffle(self, steps: int) -> None:
        self.reset()
        last_action: Optional[str] = None

        opposite_action = {
            "UP": "DOWN",
            "DOWN": "UP",
            "LEFT": "RIGHT",
            "RIGHT": "LEFT",
        }

        for _ in range(steps):
            actions = self.get_possible_actions()

            if last_action is not None:
                reverse = opposite_action[last_action]
                if reverse in actions and len(actions) > 1:
                    actions.remove(reverse)

            chosen_action = random.choice(actions)
            self.move(chosen_action)
            last_action = chosen_action