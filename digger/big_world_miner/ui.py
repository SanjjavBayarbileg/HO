import pygame

from config import (
    GRID_W, GRID_H, CELL_SIZE, PANEL_WIDTH, WIDTH, HEIGHT, FPS,
    GAME_TIME_LIMIT_MS, TILES_PER_SECOND, MOVE_INTERVAL_MS,
    MONSTER_SPAWN_MS, BG_COLOR, PANEL_COLOR, GRID_LINE, DIRT_COLOR,
    DIRT_DOT_COLOR, TUNNEL_COLOR, MINER_COLOR, MONSTER_COLOR,
    TREASURE_COLOR, TEXT_COLOR, BUTTON_COLOR, BUTTON_HOVER, INFO_BOX,
    TREASURE_COUNT
)
from world import World
from agents import HumanMinerAgent, SmartMinerAgent
from helpers import bfs_path


class Button:
    def __init__(self, x, y, w, h, text):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text

    def draw(self, screen, font, mouse_pos):
        color = BUTTON_HOVER if self.rect.collidepoint(mouse_pos) else BUTTON_COLOR
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        label = font.render(self.text, True, TEXT_COLOR)
        screen.blit(label, label.get_rect(center=self.rect.center))

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


class GameUI:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Miner vs Monster")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 22)
        self.small_font = pygame.font.SysFont("arial", 17)
        self.big_font = pygame.font.SysFont("arial", 28, bold=True)

        self.world = World()
        self.human_agent = HumanMinerAgent()
        self.smart_agent = SmartMinerAgent()
        self.miner_mode = "HUMAN"
        self.pending_human_action = None

        self.last_miner_move_time = 0
        self.last_monster_move_time = 0
        self.last_spawn_time = 0
        self.game_start_time = 0

        base_x = GRID_W * CELL_SIZE + 18
        self.btn_human = Button(base_x, 50, 250, 42, "Miner: Human")
        self.btn_ai = Button(base_x, 102, 250, 42, "Miner: AI")
        self.btn_reset = Button(base_x, 154, 250, 42, "Reset Game")

    def reset_game(self):
        self.world.reset_all()
        now = pygame.time.get_ticks()
        self.last_miner_move_time = now
        self.last_monster_move_time = now
        self.last_spawn_time = now
        self.game_start_time = now
        self.pending_human_action = None

    def run(self):
        self.reset_game()
        running = True

        while running:
            now = pygame.time.get_ticks()
            mouse_pos = pygame.mouse.get_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif self.btn_human.is_clicked(event):
                    self.miner_mode = "HUMAN"
                    self.world.message = "Human miner selected."

                elif self.btn_ai.is_clicked(event):
                    self.miner_mode = "AI"
                    self.world.message = "AI miner selected."

                elif self.btn_reset.is_clicked(event):
                    self.reset_game()

                elif event.type == pygame.KEYDOWN and not self.world.game_over and self.miner_mode == "HUMAN":
                    action = self.human_agent.choose_action_from_key(event.key, pygame)
                    if action:
                        self.pending_human_action = action

            if not self.world.game_over and self.miner_mode == "HUMAN":
                if self.pending_human_action and now - self.last_miner_move_time >= MOVE_INTERVAL_MS:
                    self.world.move_miner(self.pending_human_action)
                    self.pending_human_action = None
                    self.last_miner_move_time = now

            if not self.world.game_over and self.miner_mode == "AI":
                if now - self.last_miner_move_time >= MOVE_INTERVAL_MS:
                    action = self.smart_agent.choose_action(self.world)
                    self.world.move_miner(action)
                    self.last_miner_move_time = now

            if not self.world.game_over and now - self.last_monster_move_time >= MOVE_INTERVAL_MS:
                self.world.move_monsters(bfs_path)
                self.last_monster_move_time = now

            if not self.world.game_over and now - self.last_spawn_time >= MONSTER_SPAWN_MS:
                self.world.spawn_extra_monster()
                self.last_spawn_time = now

            if not self.world.game_over and now - self.game_start_time >= GAME_TIME_LIMIT_MS:
                self.world.timeout()

            self.draw(mouse_pos, now)
            self.clock.tick(FPS)

        pygame.quit()

    def draw(self, mouse_pos, now):
        self.screen.fill(BG_COLOR)
        self.draw_grid()
        self.draw_entities()
        self.draw_panel(mouse_pos, now)
        pygame.display.flip()

    def draw_grid(self):
        for r in range(GRID_H):
            for c in range(GRID_W):
                x = c * CELL_SIZE
                y = r * CELL_SIZE
                rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

                if self.world.dirt[r][c]:
                    pygame.draw.rect(self.screen, DIRT_COLOR, rect)
                    for dx in (8, 19, 30):
                        for dy in (10, 24, 32):
                            pygame.draw.circle(self.screen, DIRT_DOT_COLOR, (x + dx, y + dy), 2)
                else:
                    pygame.draw.rect(self.screen, TUNNEL_COLOR, rect)

                pygame.draw.rect(self.screen, GRID_LINE, rect, 1)

                pos = (r, c)
                if pos in self.world.treasures:
                    cx, cy = rect.center
                    pygame.draw.circle(self.screen, TREASURE_COLOR, (cx, cy), 7)
                    pygame.draw.circle(self.screen, (255, 245, 170), (cx - 2, cy - 2), 3)

    def draw_entities(self):
        mr, mc = self.world.miner_pos
        mx = mc * CELL_SIZE
        my = mr * CELL_SIZE
        miner_rect = pygame.Rect(mx + 7, my + 7, CELL_SIZE - 14, CELL_SIZE - 14)
        pygame.draw.ellipse(self.screen, MINER_COLOR, miner_rect)
        pygame.draw.rect(self.screen, (255, 220, 80), (mx + 11, my + 8, CELL_SIZE - 22, 8), border_radius=4)

        for rr, rc in self.world.monsters:
            x = rc * CELL_SIZE
            y = rr * CELL_SIZE
            monster_rect = pygame.Rect(x + 6, y + 6, CELL_SIZE - 12, CELL_SIZE - 12)
            pygame.draw.rect(self.screen, MONSTER_COLOR, monster_rect, border_radius=10)
            pygame.draw.circle(self.screen, (255, 255, 255), (x + 14, y + 15), 3)
            pygame.draw.circle(self.screen, (255, 255, 255), (x + 24, y + 15), 3)

    def draw_panel(self, mouse_pos, now):
        panel_x = GRID_W * CELL_SIZE
        panel_rect = pygame.Rect(panel_x, 0, PANEL_WIDTH, HEIGHT)
        pygame.draw.rect(self.screen, PANEL_COLOR, panel_rect)

        title = self.big_font.render("MINER GAME", True, TEXT_COLOR)
        self.screen.blit(title, (panel_x + 52, 12))

        self.btn_human.draw(self.screen, self.small_font, mouse_pos)
        self.btn_ai.draw(self.screen, self.small_font, mouse_pos)
        self.btn_reset.draw(self.screen, self.small_font, mouse_pos)

        remain_ms = max(0, GAME_TIME_LIMIT_MS - (now - self.game_start_time))
        remain_sec = remain_ms // 1000
        mins = remain_sec // 60
        secs = remain_sec % 60

        lines = [
            f"Mode: {self.miner_mode}",
            f"Lives: {self.world.lives}",
            f"Collected: {self.world.collected}/{TREASURE_COUNT}",
            f"Time left: {mins}:{secs:02d}",
            f"Speed: {TILES_PER_SECOND} tiles/sec",
            f"Miner spawn: {self.world.miner_start}",
            f"Monster spawn: {self.world.monster_start}",
            f"Monsters: {len(self.world.monsters)}",
            "",
            
        ]

        y = 215
        for line in lines:
            surf = self.small_font.render(line, True, TEXT_COLOR)
            self.screen.blit(surf, (panel_x + 16, y))
            y += 21

        msg_rect = pygame.Rect(panel_x + 14, HEIGHT - 112, PANEL_WIDTH - 28, 92)
        pygame.draw.rect(self.screen, INFO_BOX, msg_rect, border_radius=10)
        self.draw_wrapped_text(self.world.message, msg_rect.x + 10, msg_rect.y + 10, msg_rect.w - 20)

        if self.world.game_over:
            label = "MINER WINS" if self.world.win else "MINER LOSES"
            color = TREASURE_COLOR if self.world.win else MONSTER_COLOR
            surf = self.font.render(label, True, color)
            self.screen.blit(surf, (panel_x + 58, HEIGHT - 145))

    def draw_wrapped_text(self, text, x, y, width):
        words = text.split()
        line = ""
        line_y = y
        for word in words:
            test = word if not line else line + " " + word
            surf = self.small_font.render(test, True, TEXT_COLOR)
            if surf.get_width() <= width:
                line = test
            else:
                draw = self.small_font.render(line, True, TEXT_COLOR)
                self.screen.blit(draw, (x, line_y))
                line = word
                line_y += 20
        if line:
            draw = self.small_font.render(line, True, TEXT_COLOR)
            self.screen.blit(draw, (x, line_y))
