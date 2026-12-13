from pathlib import Path
import pygame
from config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    WHITE,
    BLACK,
    BG_COLOR,
    HP_BAR_WIDTH,
    HP_BAR_HEIGHT,
    HP_BAR_BG,
    HP_HIGH,
    HP_LOW,
    ENEMY_PANEL_POS,
    PLAYER_PANEL_POS,
)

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

SPRITE_SIZE = (128, 128)
ENEMY_SPRITE_POS = (520, 130)
PLAYER_SPRITE_POS = (120, 275)

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
MAPS_DIR = ASSETS_DIR / "maps"
CHARACTERS_DIR = ASSETS_DIR / "sprites" / "characters"
ENEMIES_DIR = ASSETS_DIR / "sprites" / "enemies"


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
    """Draws the battle interface: backgrounds, sprites, HP bars, panels, menus and dialogue boxes."""

    def __init__(self):
        self.font = pygame.font.Font(None, FONT_SIZE)
        self.small_font = pygame.font.Font(None, SMALL_FONT_SIZE)
        self._sprite_cache: dict[tuple[str, tuple[int, int]], pygame.Surface] = {}
        self._bg_cache: dict[tuple[str, tuple[int, int]], pygame.Surface] = {}

    def _load_image(self, path: Path, cache: dict, size: tuple[int, int], alpha: bool = True):
        """Load and cache an image safely (returns None if missing or unreadable)."""
        key = (str(path), size)
        if key in cache:
            return cache[key]
        if not path.exists():
            return None
        try:
            image = pygame.image.load(str(path))
            if pygame.display.get_surface() is not None:
                image = image.convert_alpha() if alpha else image.convert()
            if image.get_size() != size:
                image = pygame.transform.smoothscale(image, size)
            cache[key] = image
            return image
        except pygame.error:
            return None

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

    def draw_battle_background(self, surface, enemy=None):
        """Draw an enemy-themed battle background above the dialogue/menu area."""
        surface.fill(BG_COLOR)
        bg_size = (SCREEN_WIDTH, SCREEN_HEIGHT - BOX_HEIGHT - BOX_MARGIN)
        bg_surface = None
        if enemy is not None and getattr(enemy, "name", None):
            slug = enemy.name.strip().lower()
            for ext in (".jpeg", ".jpg", ".png"):
                candidate = MAPS_DIR / f"{slug}_background{ext}"
                bg_surface = self._load_image(
                    candidate, self._bg_cache, bg_size, alpha=False
                )
                if bg_surface is not None:
                    break
        if bg_surface is not None:
            surface.blit(bg_surface, (0, 0))
            
    def draw_creature_sprite(self, surface, pos, creature, size=SPRITE_SIZE, is_player=False):
        """Draw a creature's sprite at pos, with a clean fallback if no image is found."""
        sprite_surface = None
        raw_sprite = getattr(creature, "sprite", None)

        if isinstance(raw_sprite, pygame.Surface):
            sprite_surface = (
                pygame.transform.smoothscale(raw_sprite, size)
                if raw_sprite.get_size() != size
                else raw_sprite
            )
        elif isinstance(raw_sprite, (str, Path)):
            sprite_surface = self._load_image(Path(raw_sprite), self._sprite_cache, size)

        if sprite_surface is None:
            slug = getattr(creature, "name", "").strip().lower()
            candidates = []
            if is_player:
                if slug:
                    candidates.append(CHARACTERS_DIR / f"{slug}.png")
                candidates.append(CHARACTERS_DIR / "player.png")
            else:
                if slug:
                    candidates.append(ENEMIES_DIR / f"{slug}.png")
                candidates.append(CHARACTERS_DIR / "player.png")

            for candidate in candidates:
                sprite_surface = self._load_image(candidate, self._sprite_cache, size)
                if sprite_surface is not None:
                    break

        if sprite_surface is not None:
            surface.blit(sprite_surface, pos)
        else:
            x, y = pos
            w, h = size
            self.draw_box(surface, (x, y, w, h))
            initial = (getattr(creature, "name", "?") or "?")[0].upper()
            self.draw_text(surface, initial, (x + w // 2 - 6, y + h // 2 - 8))

    def draw_combat_scene(self, surface, combat, options=None, selected_index=0, show_menu=True):
        """Render the complete combat screen: background, sprites, panels, dialogue and menu."""
        self.draw_battle_background(surface, combat.enemy)
        self.draw_creature_sprite(surface, ENEMY_SPRITE_POS, combat.enemy, is_player=False)
        self.draw_creature_sprite(surface, PLAYER_SPRITE_POS, combat.player, is_player=True)
        self.draw_creature_panel(surface, ENEMY_PANEL_POS, combat.enemy)
        self.draw_creature_panel(surface, PLAYER_PANEL_POS, combat.player)
        self.draw_dialogue_box(surface, combat.message)
        if show_menu and options:
            index = min(max(0, selected_index), len(options) - 1)
            self.draw_battle_menu(surface, options, index)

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

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    renderer = UIRenderer()
    combat = SimpleNamespace(
        enemy=SimpleNamespace(name="Slime", level=5, hp=40, max_hp=40, sprite=None),
        player=SimpleNamespace(name="Hero", level=6, hp=12, max_hp=50, sprite=None),
        message="A wild Slime appeared! What should Hero do?",
    )
    options = ["Attack", "Item"]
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
        renderer.draw_combat_scene(screen, combat, options, selected, show_menu=True)
        pygame.display.flip()
    pygame.quit()