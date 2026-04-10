class TicTacToe:
    def __init__(self, size=5, win_length=4):
        self.size = size
        self.win_length = win_length
        self.board = [[" " for _ in range(size)] for _ in range(size)]
        self.current_player = "X"
        self.moves_played = 0

    def print_board(self):
        print("\n   " + "   ".join(str(i) for i in range(self.size)))
        for i in range(self.size):
            print("   " + "---+" * (self.size - 1) + "---")
            print(f"{i}  " + " | ".join(self.board[i]))
        print()

    def is_valid_move(self, row, col):
        return 0 <= row < self.size and 0 <= col < self.size and self.board[row][col] == " "

    def make_move(self, row, col):
        if not self.is_valid_move(row, col):
            return False
        self.board[row][col] = self.current_player
        self.moves_played += 1
        return True

    def switch_player(self):
        self.current_player = "O" if self.current_player == "X" else "X"
#Ur dun shalgah
    def is_draw(self):
        return self.moves_played == self.size * self.size

    def check_winner(self, row, col):
        player = self.board[row][col]
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for dr, dc in directions:
            count = 1
#Shalgaad, buruu baival butsaadag /boddog heseg/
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

    def has_neighbor(self, row, col):
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.size and 0 <= nc < self.size and self.board[nr][nc] != " ":
                    return True
        return False

    def all_empty_cells(self):
        cells = []
        for r in range(self.size):
            for c in range(self.size):
                if self.board[r][c] == " ":
                    cells.append((r, c))
        return cells

    def is_winning_move(self, row, col, player):
        self.board[row][col] = player
        won = self.check_winner(row, col)
        self.board[row][col] = " "
        return won

    def bot_move(self):
        empty = self.all_empty_cells()

        # 1. Бот шууд хожих боломж
        for r, c in empty:
            if self.is_winning_move(r, c, "O"):
                return r, c

        # 2. Хүний шууд хожих нүүдлийг хаах
        for r, c in empty:
            if self.is_winning_move(r, c, "X"):
                return r, c

        # 3. Төвд ойр бөгөөд хөрштэй нүд сонгох
        center = self.size 
        best = None
        best_score = 10**9

        for r, c in empty:
            if self.moves_played == 0 or self.has_neighbor(r, c):
                score = abs(r - center) + abs(c - center)
                if score < best_score:
                    best_score = score
                    best = (r, c)

        if best:
            return best

        # 4. Сүүлчийн fallback
        return empty[0]

    def play(self):
        print("=== XO тоглоом (PVE) ===")
        print(f"Хэмжээ: {self.size}x{self.size}")
        print("X = Хүн, O = Бот\n")

        while True:
            self.print_board()

            if self.current_player == "O":
                row, col = self.bot_move()
                print(f"Ботын нүүдэл: {row}, {col}")
            else:
                print("Тоглогч X")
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