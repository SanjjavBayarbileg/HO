import pygame

from agent import PuzzleAgent
from button import Button
from puzzle import Puzzle
from settings import (
    AI_MOVE_DELAY_MS,
    BG_COLOR,
    BOARD_PIXEL_SIZE,
    BOARD_X,
    BOARD_Y,
    BUTTON_GAP,
    BUTTON_HEIGHT,
    BUTTON_WIDTH,
    CELL_SIZE,
    EMPTY_TILE_COLOR,
    FPS,
    GRID_LINE_COLOR,
    PANEL_COLOR,
    PANEL_X,
    PANEL_Y,
    SHUFFLE_STEPS,
    SUBTEXT_COLOR,
    SUCCESS_COLOR,
    TEXT_COLOR,
    TILE_COLOR,
    TITLE,
    WARNING_COLOR,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)


def load_font(size: int, bold: bool = False) -> pygame.font.Font:
    """
    Монгол кирилл дэмжих магадлал өндөр font-уудаас хайж ачаална.
    Систем бүр дээр өөр байж болох тул хэд хэдэн хувилбар шалгана.
    """
    candidates = [
        "Segoe UI",
        "Tahoma",
        "Arial Unicode MS",
        "Noto Sans",
        "DejaVu Sans",
        "Arial",
    ]

    for name in candidates:
        path = pygame.font.match_font(name, bold=bold)
        if path:
            return pygame.font.Font(path, size)

    return pygame.font.SysFont(None, size, bold=bold)


class PuzzleApp:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(TITLE)

        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()

        self.title_font = load_font(32, bold=True)
        self.board_font = load_font(42, bold=True)
        self.text_font = load_font(24)
        self.small_font = load_font(20)

        self.puzzle = Puzzle()
        self.agent = PuzzleAgent()
        self.last_move_time = 0

        self.status_text = "Shuffle хийгээд AI Solve дарна уу."
        self.status_color = SUBTEXT_COLOR

        self.shuffle_button = Button(
            PANEL_X,
            PANEL_Y + 10,
            BUTTON_WIDTH,
            BUTTON_HEIGHT,
            "Shuffle",
        )
        self.solve_button = Button(
            PANEL_X + BUTTON_WIDTH + BUTTON_GAP,
            PANEL_Y + 10,
            BUTTON_WIDTH,
            BUTTON_HEIGHT,
            "AI Solve",
        )

    def shuffle_board(self) -> None:
        self.puzzle.shuffle(SHUFFLE_STEPS)
        self.agent.reset()
        self.last_move_time = 0
        self.status_text = "Puzzle самарлаа."
        self.status_color = WARNING_COLOR

    def start_solving(self) -> None:
        if self.agent.is_solving:
            return

        if self.puzzle.is_goal():
            self.status_text = "Энэ puzzle аль хэдийн шийдэгдсэн байна."
            self.status_color = SUCCESS_COLOR
            return

        success = self.agent.plan(self.puzzle.state)

        if not success:
            self.status_text = "Шийдэл олдсонгүй."
            self.status_color = WARNING_COLOR
            return

        self.last_move_time = pygame.time.get_ticks()
        self.status_text = f"AI бодож эхэллээ. Нийт алхам: {self.agent.get_total_steps()}"
        self.status_color = TEXT_COLOR

    def update_solver_animation(self) -> None:
        if not self.agent.is_solving:
            return

        current_time = pygame.time.get_ticks()
        if current_time - self.last_move_time < AI_MOVE_DELAY_MS:
            return

        next_state = self.agent.next_state()

        if next_state is not None:
            self.puzzle.state = next_state
            self.last_move_time = current_time

        if not self.agent.is_solving and self.puzzle.is_goal():
            self.status_text = "AI puzzle-г амжилттай шийдлээ."
            self.status_color = SUCCESS_COLOR

    def draw_board(self) -> None:
        board_rect = pygame.Rect(BOARD_X, BOARD_Y, BOARD_PIXEL_SIZE, BOARD_PIXEL_SIZE)
        pygame.draw.rect(self.screen, PANEL_COLOR, board_rect, border_radius=10)

        for index, value in enumerate(self.puzzle.state):
            row, col = divmod(index, 3)
            x = BOARD_X + col * CELL_SIZE
            y = BOARD_Y + row * CELL_SIZE
            cell_rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

            if value == 0:
                pygame.draw.rect(self.screen, EMPTY_TILE_COLOR, cell_rect, border_radius=10)
            else:
                pygame.draw.rect(self.screen, TILE_COLOR, cell_rect, border_radius=10)
                label = self.board_font.render(str(value), True, (255, 255, 255))
                label_rect = label.get_rect(center=cell_rect.center)
                self.screen.blit(label, label_rect)

            pygame.draw.rect(self.screen, GRID_LINE_COLOR, cell_rect, width=2, border_radius=10)

    def draw_side_panel(self) -> None:
        panel_rect = pygame.Rect(PANEL_X - 20, PANEL_Y - 10, 430, 260)
        pygame.draw.rect(self.screen, PANEL_COLOR, panel_rect, border_radius=12)

        self.shuffle_button.draw(self.screen, self.text_font)
        self.solve_button.draw(self.screen, self.text_font)

        status_title = self.text_font.render("Төлөв", True, TEXT_COLOR)
        self.screen.blit(status_title, (PANEL_X, PANEL_Y + 90))

        status_value = self.small_font.render(self.status_text, True, self.status_color)
        self.screen.blit(status_value, (PANEL_X, PANEL_Y + 125))

        total_steps = self.agent.get_total_steps()
        executed_steps = self.agent.get_executed_steps()

        steps_text = self.text_font.render(
            f"Алхам: {executed_steps} / {total_steps}",
            True,
            TEXT_COLOR,
        )
        self.screen.blit(steps_text, (PANEL_X, PANEL_Y + 175))

    def draw_header(self) -> None:
        title = self.title_font.render("3x3 Puzzle AI Agent", True, TEXT_COLOR)
        self.screen.blit(title, (BOARD_X, 35))

        subtitle = self.small_font.render(
            "Puzzle 3x3",
            True,
            SUBTEXT_COLOR,
        )
        self.screen.blit(subtitle, (BOARD_X, 75))

    def draw(self) -> None:
        self.screen.fill(BG_COLOR)
        self.draw_header()
        self.draw_board()
        self.draw_side_panel()
        pygame.display.flip()

    def handle_mouse_click(self, mouse_pos: tuple[int, int]) -> None:
        if self.shuffle_button.is_clicked(mouse_pos):
            self.shuffle_board()
        elif self.solve_button.is_clicked(mouse_pos):
            self.start_solving()

    def run(self) -> None:
        running = True

        while running:
            self.clock.tick(FPS)
            self.update_solver_animation()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_mouse_click(pygame.mouse.get_pos())

            self.draw()

        pygame.quit()