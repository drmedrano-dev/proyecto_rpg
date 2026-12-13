# config.py
# Global configuration constants for the Turn-Based RPG
# REGLA: Agrega constantes aquí solo si se comparten entre módulos,
# y colócalas exclusivamente dentro de la sección de tu archivo asignado.

# ==============================================================================
# main.py & Global Constants (Tech Lead: @drmedrano-dev)
# ==============================================================================
# Screen Settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TILE_SIZE = 32
FPS = 60

# Standard RGB Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BG_COLOR = (30, 30, 30)

# Default player for a new game
DEFAULT_PLAYER_NAME = "Hero"
DEFAULT_PLAYER_LEVEL = 1
DEFAULT_PLAYER_MAX_HP = 50
DEFAULT_PLAYER_ATTACK = 10
DEFAULT_PLAYER_DEFENSE = 3

# Starter inventory (not persisted)
STARTER_POTION_NAME = "Potion"
STARTER_POTION_HEAL = 20
STARTER_POTION_QUANTITY = 3

# Main menu labels
MENU_NEW_GAME = "New Game"
MENU_CONTINUE = "Continue"
MENU_QUIT = "Quit"

# Combat action labels (no Run / flee)
COMBAT_ATTACK = "Attack"
COMBAT_ITEM = "Item"
COMBAT_BACK = "Back"


# ==============================================================================
# src/entities.py Constants
# ==============================================================================
# Minimum Damage
MIN_DAMAGE = 1


# ==============================================================================
# src/inventory.py Constants
# ==============================================================================
# Agrega aquí constantes compartidas de ítems o capacidad


# ==============================================================================
# src/combat.py Constants
# ==============================================================================
# Agrega aquí constantes compartidas de turnos o reglas de combate


# ==============================================================================
# src/exploration.py Constants
# ==============================================================================
# Agrega aquí constantes compartidas de mapa o navegación
# Player Sprite Animation
PLAYER_SPRITESHEET_PATH = "assets/sprites/characters/playerspritesheet.png"
PLAYER_FRAME_SIZE = 32
PLAYER_ANIMATION_FRAME_DURATION = 75
PLAYER_MOVE_DURATION = 300


# ==============================================================================
# src/ui.py Constants
# ==============================================================================
# HP Bar Colors & Dimensions
HP_HIGH = (46, 204, 113)
HP_LOW = (231, 76, 60)
HP_BAR_WIDTH = 120
HP_BAR_HEIGHT = 12
HP_BAR_BG = (80, 80, 80)

# UI Panel Positions (x, y)
ENEMY_PANEL_POS = (40, 40)
PLAYER_PANEL_POS = (460, 290)

# ==============================================================================
# src/database.py Constants
# ==============================================================================
# SQLite database file name (stored in the project root)
DATABASE_FILENAME = "juego.db"