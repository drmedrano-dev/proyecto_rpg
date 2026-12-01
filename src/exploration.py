import pygame
from config import TILE_SIZE, WHITE, BLACK, BG_COLOR

FLOOR = 0
WALL = 1
ENCOUNTER = 2

# 18 filas x 25 columnas (18 * 32 = 576px, 25 * 32 = 800px)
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
    def __init__(self, tiles=None, start_pos=(1, 1), player=None):
        self.tiles = [row[:] for row in (tiles if tiles is not None else DEFAULT_MAP)]
        self.rows = len(self.tiles)
        self.cols = len(self.tiles[0]) if self.rows > 0 else 0
        self.grid_x, self.grid_y = start_pos
        self.player = player
        self.status_message = "Explora el mapa (WASD o Flechas)"
        self.encounter_triggered = False
        self._font = None

    def _get_font(self):
        if self._font is None and pygame.font.get_init():
            self._font = pygame.font.SysFont(None, 22)
        elif self._font is None:
            pygame.font.init()
            self._font = pygame.font.SysFont(None, 22)
        return self._font

    def is_walkable(self, col: int, row: int) -> bool:
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            return False
        return self.tiles[row][col] != WALL

    def consume_encounter(self) -> bool:
        """Devuelve True si hubo un encuentro pendiente y reinicia la bandera."""
        if self.encounter_triggered:
            self.encounter_triggered = False
            return True
        return False

    def move(self, dx: int, dy: int) -> None:
        target_col = self.grid_x + dx
        target_row = self.grid_y + dy
        if not self.is_walkable(target_col, target_row):
            self.status_message = "Camino bloqueado"
            return

        self.grid_x = target_col
        self.grid_y = target_row
        current_tile = self.tiles[self.grid_y][self.grid_x]

        if current_tile == ENCOUNTER:
            self.encounter_triggered = True
            self.status_message = "Zona de encuentro detectada"
        else:
            self.encounter_triggered = False
            self.status_message = f"Posicion: ({self.grid_x}, {self.grid_y})"

    def handle_events(self, events) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.move(0, -1)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.move(0, 1)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    self.move(-1, 0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.move(1, 0)

    def update(self) -> None:
        pass

    def render(self, screen: pygame.Surface) -> None:
        screen.fill(BG_COLOR)

        for row in range(self.rows):
            for col in range(self.cols):
                tile = self.tiles[row][col]
                rect = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)

                if tile == WALL:
                    color = (70, 75, 90)
                elif tile == ENCOUNTER:
                    color = (60, 140, 85)
                else:
                    color = (45, 45, 52)

                pygame.draw.rect(screen, color, rect)
                pygame.draw.rect(screen, BLACK, rect, 1)

        player_rect = pygame.Rect(
            self.grid_x * TILE_SIZE + 4,
            self.grid_y * TILE_SIZE + 4,
            TILE_SIZE - 8,
            TILE_SIZE - 8,
        )
        pygame.draw.rect(screen, WHITE, player_rect)

        font = self._get_font()
        hud_bg = pygame.Rect(8, 8, 360, 28)
        pygame.draw.rect(screen, BLACK, hud_bg)
        pygame.draw.rect(screen, WHITE, hud_bg, 1)
        text_surf = font.render(self.status_message, True, WHITE)
        screen.blit(text_surf, (14, 14))