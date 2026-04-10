import pygame

from settings import (
    BUTTON_COLOR,
    BUTTON_HOVER_COLOR,
    BUTTON_TEXT_COLOR,
)


class Button:
    def __init__(self, x: int, y: int, width: int, height: int, text: str) -> None:
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = self.rect.collidepoint(mouse_pos)

        color = BUTTON_HOVER_COLOR if is_hovered else BUTTON_COLOR

        pygame.draw.rect(screen, color, self.rect, border_radius=12)

        label = font.render(self.text, True, BUTTON_TEXT_COLOR)
        label_rect = label.get_rect(center=self.rect.center)
        screen.blit(label, label_rect)

    def is_clicked(self, mouse_pos: tuple[int, int]) -> bool:
        return self.rect.collidepoint(mouse_pos)