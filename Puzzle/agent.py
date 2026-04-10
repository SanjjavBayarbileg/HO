from typing import Optional

from solver import Solution, solve_astar


class PuzzleAgent:
    def __init__(self) -> None:
        self.solution: Optional[Solution] = None
        self.executed_actions: list[str] = []
        self.is_solving = False
        self.solution_step_index = 0

    def reset(self) -> None:
        self.solution = None
        self.executed_actions = []
        self.is_solving = False
        self.solution_step_index = 0

    def plan(self, start_state: tuple[int, ...]) -> bool:
        self.solution = solve_astar(start_state)
        self.executed_actions = []
        self.solution_step_index = 0

        if len(self.solution.actions) == 0:
            self.is_solving = False
            return False

        self.is_solving = True
        return True

    def has_solution(self) -> bool:
        return self.solution is not None and len(self.solution.actions) > 0

    def get_total_steps(self) -> int:
        if self.solution is None:
            return 0
        return len(self.solution.actions)

    def get_executed_steps(self) -> int:
        return len(self.executed_actions)

    def next_state(self) -> Optional[tuple[int, ...]]:
        if not self.is_solving or self.solution is None:
            return None

        next_state_index = self.solution_step_index + 1

        if next_state_index < len(self.solution.states):
            next_state = self.solution.states[next_state_index]
            action = self.solution.actions[self.solution_step_index]

            self.executed_actions.append(action)
            self.solution_step_index += 1

            if self.solution_step_index >= len(self.solution.actions):
                self.is_solving = False

            return next_state

        self.is_solving = False
        return None