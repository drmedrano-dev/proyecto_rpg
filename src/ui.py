import pygame
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK,
                    HP_BAR_WIDTH, HP_BAR_HEIGHT, HP_BAR_BG, HP_HIGH, HP_LOW)

LOW_HP_THRESHOLD = 0.3
FONT_SIZE = 24
SMALL_FONT_SIZE = 20
PANEL_WIDTH = 220
PANEL_HEIGHT = 64
PADDING = 10
BORDER_WIDTH = 2
BOX_MARGIN = 20
BOX_HEIGHT = 140
MENU_WIDTH = 240
LINE_HEIGHT = 28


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


class UIRenderer:
    """Draws the battle interface: HP bars, creature panels, menus and dialogue boxes."""

    def __init__(self):
        self.font = pygame.font.Font(None, FONT_SIZE)
        self.small_font = pygame.font.Font(None, SMALL_FONT_SIZE)

    def draw_text(self, surface, text, pos, font=None, color=WHITE):
        """Draw text with its top-left corner at pos."""
        if font is None:
            font = self.font
        surface.blit(font.render(text, True, color), pos)

    def draw_box(self, surface, rect):
        """Draw a black box with a white border."""
        pygame.draw.rect(surface, BLACK, rect)
        pygame.draw.rect(surface, WHITE, rect, BORDER_WIDTH)

    def draw_hp_bar(self, surface, x, y, hp, max_hp):
        """Draw an HP bar (delegates to the module-level helper)."""
        draw_hp_bar(surface, x, y, hp, max_hp)

    def draw_creature_panel(self, surface, pos, creature):
        """Draw name, level and HP of a creature (needs name, level, hp, max_hp)."""
        x, y = pos
        self.draw_box(surface, (x, y, PANEL_WIDTH, PANEL_HEIGHT))
        self.draw_text(surface, creature.name, (x + PADDING, y + 8))
        self.draw_text(surface, f"Lv. {creature.level}", (x + PANEL_WIDTH - 70, y + 8))
        self.draw_hp_bar(surface, x + PADDING, y + 38, creature.hp, creature.max_hp)
        hp_text = f"{creature.hp}/{creature.max_hp}"
        self.draw_text(surface, hp_text, (x + PADDING + HP_BAR_WIDTH + 8, y + 36), self.small_font)

    def draw_battle_menu(self, surface, options, selected_index):
        """Draw the action menu (bottom right) and highlight the selected option."""
        x = SCREEN_WIDTH - BOX_MARGIN - MENU_WIDTH
        y = SCREEN_HEIGHT - BOX_MARGIN - BOX_HEIGHT
        self.draw_box(surface, (x, y, MENU_WIDTH, BOX_HEIGHT))
        for i, option in enumerate(options):
            if i == selected_index:
                text, color = "> " + option, HP_HIGH
            else:
                text, color = "  " + option, WHITE
            self.draw_text(surface, text, (x + 2 * PADDING, y + PADDING + i * LINE_HEIGHT), color=color)

    def draw_dialogue_box(self, surface, message):
        """Draw the message box (bottom left), wrapping long text into lines."""
        width = SCREEN_WIDTH - 3 * BOX_MARGIN - MENU_WIDTH
        x = BOX_MARGIN
        y = SCREEN_HEIGHT - BOX_MARGIN - BOX_HEIGHT
        self.draw_box(surface, (x, y, width, BOX_HEIGHT))
        for i, line in enumerate(self._wrap_text(message or "", width - 2 * PADDING)):
            self.draw_text(surface, line, (x + PADDING, y + PADDING + i * LINE_HEIGHT))

    def _wrap_text(self, text, max_width):
        """Split text into lines that fit in max_width pixels."""
        lines = []
        current = ""
        for word in text.split():
            candidate = (current + " " + word).strip()
            if self.font.size(candidate)[0] <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines


if __name__ == "__main__":
    from types import SimpleNamespace
    from config import BG_COLOR, ENEMY_PANEL_POS, PLAYER_PANEL_POS

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    renderer = UIRenderer()
    enemy = SimpleNamespace(name="Flamito", level=5, hp=40, max_hp=40)
    player = SimpleNamespace(name="Aquin", level=6, hp=12, max_hp=50)
    options = ["Attack", "Item", "Run"]
    selected = 0
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)
                elif event.key == pygame.K_UP:
                    selected = (selected - 1) % len(options)
        screen.fill(BG_COLOR)
        renderer.draw_creature_panel(screen, ENEMY_PANEL_POS, enemy)
        renderer.draw_creature_panel(screen, PLAYER_PANEL_POS, player)
        renderer.draw_dialogue_box(screen, "A wild Flamito appeared! What should Aquin do?")
        renderer.draw_battle_menu(screen, options, selected)
        pygame.display.flip()
    pygame.quit()