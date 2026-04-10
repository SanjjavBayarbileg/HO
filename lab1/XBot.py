import math

class TicTacToe:
    def __init__(self, size=5, win_length=4):
        self.size = size
        self.win_length = win_length
        self.board = [[" " for _ in range(size)] for _ in range(size)]
        self.current_player = "X"
        self.moves_played = 0
        self.bot_symbol = "O"
        self.human_symbol = "X"

    def print_board(self):
        print("\n   " + "   ".join(str(i) for i in range(self.size)))
        for i in range(self.size):
            print("   " + "---+" * (self.size - 1) + "---")
            print(f"{i}  " + " | ".join(self.board[i]))
        print()

    def is_valid_move(self, row, col):
        return (
            0 <= row < self.size and
            0 <= col < self.size and
            self.board[row][col] == " "
        )

    def make_move(self, row, col):
        if not self.is_valid_move(row, col):
            return False
        self.board[row][col] = self.current_player
        self.moves_played += 1
        return True

    def switch_player(self):
        self.current_player = "O" if self.current_player == "X" else "X"

    def is_draw(self):
        return self.moves_played == self.size * self.size

    def check_winner(self, row, col):
        player = self.board[row][col]
        if player == " ":
            return False

        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for dr, dc in directions:
            count = 1

            r, c = row + dr, col + dc
            while 0 <= r < self.size and 0 <= c < self.size and self.board[r][c] == player:
                count += 1
                r += dr
                c += dc

            r, c = row - dr, col - dc
            while 0 <= r < self.size and 0 <= c < self.size and self.board[r][c] == player:
                count += 1
                r -= dr
                c -= dc

            if count >= self.win_length:
                return True

        return False

    def has_any_neighbor(self, row, col, distance=1):
        for dr in range(-distance, distance + 1):
            for dc in range(-distance, distance + 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.size and 0 <= nc < self.size:
                    if self.board[nr][nc] != " ":
                        return True
        return False

    def get_candidate_moves(self):
        candidates = []

        if self.moves_played == 0:
            center = self.size // 2
            return [(center, center)]

        for r in range(self.size):
            for c in range(self.size):
                if self.board[r][c] == " " and self.has_any_neighbor(r, c, distance=1):
                    candidates.append((r, c))

        if not candidates:
            for r in range(self.size):
                for c in range(self.size):
                    if self.board[r][c] == " ":
                        candidates.append((r, c))

        return candidates

    def evaluate_window(self, window, player):
        opponent = self.human_symbol if player == self.bot_symbol else self.bot_symbol

        player_count = window.count(player)
        opponent_count = window.count(opponent)
        empty_count = window.count(" ")

        if player_count > 0 and opponent_count > 0:
            return 0

        if player_count == self.win_length:
            return 100000
        if player_count == self.win_length - 1 and empty_count == 1:
            return 5000
        if player_count == self.win_length - 2 and empty_count == 2:
            return 500
        if player_count == self.win_length - 3 and empty_count == 3:
            return 50

        if opponent_count == self.win_length:
            return -100000
        if opponent_count == self.win_length - 1 and empty_count == 1:
            return -6000
        if opponent_count == self.win_length - 2 and empty_count == 2:
            return -700
        if opponent_count == self.win_length - 3 and empty_count == 3:
            return -70

        return 0

    def evaluate_board(self):
        score = 0

        for r in range(self.size):
            for c in range(self.size - self.win_length + 1):
                window = [self.board[r][c + i] for i in range(self.win_length)]
                score += self.evaluate_window(window, self.bot_symbol)

        for c in range(self.size):
            for r in range(self.size - self.win_length + 1):
                window = [self.board[r + i][c] for i in range(self.win_length)]
                score += self.evaluate_window(window, self.bot_symbol)

        for r in range(self.size - self.win_length + 1):
            for c in range(self.size - self.win_length + 1):
                window = [self.board[r + i][c + i] for i in range(self.win_length)]
                score += self.evaluate_window(window, self.bot_symbol)

        for r in range(self.size - self.win_length + 1):
            for c in range(self.win_length - 1, self.size):
                window = [self.board[r + i][c - i] for i in range(self.win_length)]
                score += self.evaluate_window(window, self.bot_symbol)

        center = self.size // 2
        for r in range(self.size):
            for c in range(self.size):
                if self.board[r][c] == self.bot_symbol:
                    score += max(0, 3 - (abs(r - center) + abs(c - center)))
                elif self.board[r][c] == self.human_symbol:
                    score -= max(0, 3 - (abs(r - center) + abs(c - center)))

        return score

    def is_winning_move(self, row, col, player):
        self.board[row][col] = player
        won = self.check_winner(row, col)
        self.board[row][col] = " "
        return won

    def find_immediate_move(self, player):
        for row, col in self.get_candidate_moves():
            if self.is_winning_move(row, col, player):
                return (row, col)
        return None

    def minimax(self, depth, alpha, beta, maximizing_player, last_move=None):
        if last_move is not None:
            lr, lc = last_move
            if self.check_winner(lr, lc):
                if self.board[lr][lc] == self.bot_symbol:
                    return 1000000 + depth
                else:
                    return -1000000 - depth

        if self.is_draw():
            return 0

        if depth == 0:
            return self.evaluate_board()

        candidate_moves = self.get_candidate_moves()

        if maximizing_player:
            max_eval = -math.inf
            for row, col in candidate_moves:
                self.board[row][col] = self.bot_symbol
                self.moves_played += 1

                eval_score = self.minimax(depth - 1, alpha, beta, False, (row, col))

                self.board[row][col] = " "
                self.moves_played -= 1

                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = math.inf
            for row, col in candidate_moves:
                self.board[row][col] = self.human_symbol
                self.moves_played += 1

                eval_score = self.minimax(depth - 1, alpha, beta, True, (row, col))

                self.board[row][col] = " "
                self.moves_played -= 1

                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            return min_eval

    def bot_move(self):
        winning_move = self.find_immediate_move(self.bot_symbol)
        if winning_move:
            return winning_move

        blocking_move = self.find_immediate_move(self.human_symbol)
        if blocking_move:
            return blocking_move

        best_score = -math.inf
        best_move = None

        depth = 3 if self.size <= 5 else 2

        for row, col in self.get_candidate_moves():
            self.board[row][col] = self.bot_symbol
            self.moves_played += 1

            score = self.minimax(depth - 1, -math.inf, math.inf, False, (row, col))

            self.board[row][col] = " "
            self.moves_played -= 1

            if score > best_score:
                best_score = score
                best_move = (row, col)

        return best_move

    def play(self):
        print("=== XO тоглоом (PVE) ===")
        print(f"Хэмжээ: {self.size}x{self.size}")
        print("X = Хүн, O = Бот\n")

        while True:
            self.print_board()

            if self.current_player == self.bot_symbol:
                row, col = self.bot_move()
                print(f"Ботын нүүдэл: {row}, {col}")
            else:
                print(f"Тоглогч {self.current_player}")
                try:
                    row = int(input("Мөр: "))
                    col = int(input("Багана: "))
                except ValueError:
                    print("Алдаа! Тоо оруулна уу.")
                    continue

            if not self.make_move(row, col):
                print("Буруу нүүдэл!")
                continue

            if self.check_winner(row, col):
                self.print_board()
                print(f"{self.current_player} хожлоо!")
                break

            if self.is_draw():
                self.print_board()
                print("Тэнцлээ!")
                break

            self.switch_player()


if __name__ == "__main__":
    size = int(input("Хэмжээ (5,7...): "))
    win_length = int(input("Хэд дараалбал хожих вэ: "))

    game = TicTacToe(size, win_length)
    game.play()