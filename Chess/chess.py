class EightQueensSolver:
    def __init__(self, n=8):
        self.n = n
        self.solutions = []

# Bodoh yronhii heseg
    def solve(self):
        board = [-1] * self.n  # board[row] = col
        self._backtrack(0, board)
        return self.solutions
    
# Tavij boloh eshiig uugeer shalgana
    def _is_safe(self, row, col, board):
        for prev_row in range(row):
            prev_col = board[prev_row]

            # нэг баганад байгаа эсэх
            if prev_col == col:
                return False

            # диагональ дээр байгаа эсэх
            if abs(prev_row - row) == abs(prev_col - col):
                return False

        return True
    
# Shalgaad, buruu baival butsaadag /boddog heseg/ 
    def _backtrack(self, row, board):
        if row == self.n:
            self.solutions.append(board[:])
            return

        for col in range(self.n):
            if self._is_safe(row, col, board):
                board[row] = col
                self._backtrack(row + 1, board)
                board[row] = -1
# Jishee hevelne
    def print_solution(self, solution):
        print(f"\n{self.n} бэрсний нэг шийдэл:\n")
        for row in range(self.n):
            line = []
            for col in range(self.n):
                if solution[row] == col:
                    line.append("Q")
                else:
                    line.append(".")
            print(" ".join(line))

    
solver = EightQueensSolver(8)
solutions = solver.solve()

print(f"Нийт шийдлийн тоо: {len(solutions)}")

if solutions:
    solver.print_solution(solutions[int(input("Үзэхийг хүссэн шийдлийн дугаар (0 - 91): "))])