"""World map rendering, movement, and exploration encounters."""

import pygame

from config import (
    TILE_SIZE,
    WHITE,
    BLACK,
    BG_COLOR,
    PLAYER_SPRITESHEET_PATH,
    PLAYER_FRAME_SIZE,
    PLAYER_ANIMATION_FRAME_DURATION,
    PLAYER_MOVE_DURATION,
)


FLOOR = 0
WALL = 1
ENCOUNTER = 2

TILESET_PATH = "assets/maps/tiles.png"

DIRECTION_ROWS = {
    "down": 0,
    "up": 1,
    "left": 2,
    "right": 3,
}

FALLBACK_TILE_COLORS = {
    FLOOR: (68, 112, 67),
    WALL: (57, 63, 74),
    ENCOUNTER: (34, 83, 43),
}


# The original map layout is preserved.
DEFAULT_MAP = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 1],
    [1, 0, 0, 1, 1, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1],
    [1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 2, 2, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]


class WorldMap:
    """Manage the exploration map while keeping movement grid-based."""

    def __init__(self, tiles=None, start_pos=(1, 1), player=None):
        source_map = DEFAULT_MAP if tiles is None else tiles
        self.tiles = [row[:] for row in source_map]
        self.rows = len(self.tiles)
        self.cols = len(self.tiles[0]) if self.rows else 0

        self.grid_x, self.grid_y = start_pos
        self.player = player
        self.status_message = "Explorando"
        self.encounter_triggered = False
        self._pending_encounter = False
        self._font = None

        self._facing = "down"
        self._animation_frame = 0
        self._is_moving = False

        self._visual_x = self.grid_x * TILE_SIZE
        self._visual_y = self.grid_y * TILE_SIZE
        self._move_start_x = self._visual_x
        self._move_start_y = self._visual_y
        self._move_target_x = self._visual_x
        self._move_target_y = self._visual_y
        self._move_started_at = 0

        self._move_duration = max(1, PLAYER_MOVE_DURATION)
        self._animation_frame_duration = max(1, PLAYER_ANIMATION_FRAME_DURATION)
        self._frame_size = PLAYER_FRAME_SIZE

        self._tileset = self._load_tileset()
        self._tile_source_rects = {
            FLOOR: pygame.Rect(0, 0, TILE_SIZE, TILE_SIZE),
            WALL: pygame.Rect(TILE_SIZE, 0, TILE_SIZE, TILE_SIZE),
            ENCOUNTER: pygame.Rect(TILE_SIZE * 2, 0, TILE_SIZE, TILE_SIZE),
        }
        self._player_frames = self._load_player_frames()

    def _load_tileset(self):
        """Load the three-tile image, falling back to colored tiles if absent."""
        try:
            image = pygame.image.load(TILESET_PATH)
            if pygame.display.get_surface() is not None:
                image = image.convert_alpha()

            required_width = TILE_SIZE * 3
            if image.get_width() < required_width or image.get_height() < TILE_SIZE:
                return None
            return image
        except (pygame.error, FileNotFoundError, OSError):
            return None

    def _load_player_frames(self):
        """Split the 4x4 player sheet into directional animation frames."""
        try:
            sheet = pygame.image.load(PLAYER_SPRITESHEET_PATH)
            if pygame.display.get_surface() is not None:
                sheet = sheet.convert_alpha()

            frame_size = self._frame_size
            if frame_size <= 0:
                return {}

            columns = sheet.get_width() // frame_size
            rows = sheet.get_height() // frame_size
            if columns < 4 or rows < 4:
                return {}

            frames = {}
            for direction, row in DIRECTION_ROWS.items():
                frames[direction] = []
                for column in range(4):
                    frame_rect = pygame.Rect(
                        column * frame_size,
                        row * frame_size,
                        frame_size,
                        frame_size,
                    )
                    frames[direction].append(sheet.subsurface(frame_rect).copy())
            return frames
        except (pygame.error, FileNotFoundError, OSError):
            return {}

    def _get_font(self):
        if self._font is None:
            if not pygame.font.get_init():
                pygame.font.init()
            self._font = pygame.font.SysFont(None, 22)
        return self._font

    def is_walkable(self, col, row):
        """Return whether a map coordinate can be entered."""
        if row < 0 or row >= self.rows:
            return False
        if col < 0 or col >= len(self.tiles[row]):
            return False
        return self.tiles[row][col] != WALL

    def consume_encounter(self):
        """Return and clear an encounter that has finished its movement step."""
        if not self.encounter_triggered:
            return False

        self.encounter_triggered = False
        return True

    def _direction_from_delta(self, dx, dy):
        if dx > 0:
            return "right"
        if dx < 0:
            return "left"
        if dy > 0:
            return "down"
        return "up"

    def move(self, dx, dy):
        """Start a one-tile movement without changing collision semantics."""
        if self._is_moving or abs(dx) + abs(dy) != 1:
            return False

        self._facing = self._direction_from_delta(dx, dy)
        target_x = self.grid_x + dx
        target_y = self.grid_y + dy

        if not self.is_walkable(target_x, target_y):
            self.status_message = "Camino bloqueado"
            return False

        self._move_start_x = self._visual_x
        self._move_start_y = self._visual_y
        self._move_target_x = target_x * TILE_SIZE
        self._move_target_y = target_y * TILE_SIZE
        self._move_started_at = pygame.time.get_ticks()
        self._is_moving = True
        self._animation_frame = 0

        # Grid coordinates update immediately for collision and encounter checks.
        self.grid_x = target_x
        self.grid_y = target_y
        self._pending_encounter = self.tiles[target_y][target_x] == ENCOUNTER
        self.status_message = "Moviéndote"
        return True

    def handle_events(self, events):
        """Handle one-tile movement from keyboard events."""
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in (pygame.K_UP, pygame.K_w):
                self.move(0, -1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.move(0, 1)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.move(-1, 0)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.move(1, 0)

    def update(self):
        """Update smooth movement and trigger encounters after the step ends."""
        if not self._is_moving:
            return

        now = pygame.time.get_ticks()
        elapsed = max(0, now - self._move_started_at)
        progress = min(1.0, elapsed / self._move_duration)

        self._visual_x = self._move_start_x + (
            self._move_target_x - self._move_start_x
        ) * progress
        self._visual_y = self._move_start_y + (
            self._move_target_y - self._move_start_y
        ) * progress

        frame_count = len(self._player_frames.get(self._facing, []))
        if frame_count:
            self._animation_frame = (
                elapsed // self._animation_frame_duration
            ) % frame_count

        if progress >= 1.0:
            self._visual_x = self._move_target_x
            self._visual_y = self._move_target_y
            self._is_moving = False
            self._animation_frame = 0

            if self._pending_encounter:
                self.encounter_triggered = True
                self.status_message = "¡Encuentro!"
                self._pending_encounter = False
            else:
                self.status_message = "Explorando"

    def _draw_tile(self, screen, tile_type, x, y):
        source_rect = self._tile_source_rects.get(tile_type)
        if self._tileset is not None and source_rect is not None:
            screen.blit(self._tileset, (x, y), source_rect)
            return

        color = FALLBACK_TILE_COLORS.get(tile_type, FALLBACK_TILE_COLORS[FLOOR])
        pygame.draw.rect(screen, color, (x, y, TILE_SIZE, TILE_SIZE))
        pygame.draw.rect(screen, BLACK, (x, y, TILE_SIZE, TILE_SIZE), 1)

    def _draw_player(self, screen):
        direction_frames = self._player_frames.get(self._facing, [])
        if direction_frames:
            frame = direction_frames[self._animation_frame % len(direction_frames)]
            screen.blit(frame, (round(self._visual_x), round(self._visual_y)))
            return

        fallback_rect = pygame.Rect(
            round(self._visual_x) + 4,
            round(self._visual_y) + 4,
            TILE_SIZE - 8,
            TILE_SIZE - 8,
        )
        pygame.draw.rect(screen, WHITE, fallback_rect)

    def _draw_hud(self, screen):
        font = self._get_font()
        movement_text = f"X: {self.grid_x}  Y: {self.grid_y}"
        if self.status_message:
            movement_text += f"  |  {self.status_message}"

        text_surface = font.render(movement_text, True, WHITE)
        panel_width = min(screen.get_width() - 16, text_surface.get_width() + 16)
        panel_height = max(28, text_surface.get_height() + 10)
        panel = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 175))
        screen.blit(panel, (8, 8))
        screen.blit(text_surface, (16, 12))

    def render(self, screen):
        """Draw the map, animated player, and coordinate/status HUD."""
        screen.fill(BG_COLOR)

        for row_index, row in enumerate(self.tiles):
            for col_index, tile_type in enumerate(row):
                pixel_x = col_index * TILE_SIZE
                pixel_y = row_index * TILE_SIZE
                self._draw_tile(screen, tile_type, pixel_x, pixel_y)

        self._draw_player(screen)
        self._draw_hud(screen)
