import pygame
from config import HP_BAR_WIDTH, HP_BAR_HEIGHT, HP_BAR_BG, HP_HIGH, HP_LOW

LOW_HP_THRESHOLD = 0.3


def fill_width(hp, max_hp):
    if max_hp <= 0:
        return 0
    if hp < 0:
        hp = 0
    if hp > max_hp:
        hp = max_hp
    ratio = hp / max_hp
    return int(HP_BAR_WIDTH * ratio)


def draw_hp_bar(surface, x, y, hp, max_hp):
    """Draw an HP bar with its top-left corner at (x, y)."""
    width = fill_width(hp, max_hp)
    color = HP_HIGH
    if hp <= max_hp * LOW_HP_THRESHOLD:
        color = HP_LOW
    pygame.draw.rect(surface, HP_BAR_BG, (x, y, HP_BAR_WIDTH, HP_BAR_HEIGHT))
    pygame.draw.rect(surface, color, (x, y, width, HP_BAR_HEIGHT))


if __name__ == "__main__":
    from config import SCREEN_WIDTH, SCREEN_HEIGHT, BG_COLOR

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        screen.fill(BG_COLOR)
        draw_hp_bar(screen, 40, 40, 60, 60)
        draw_hp_bar(screen, 40, 70, 30, 60)
        draw_hp_bar(screen, 40, 100, 10, 60)
        pygame.display.flip()
    pygame.quit()




