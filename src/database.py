import sqlite3
from pathlib import Path
from config import DATABASE_FILENAME

from src.entities import Enemy, Player


class Database:
    """SQLite persistence for enemy templates and the saved player.

    Only this class knows SQL. Creature, Player and Enemy stay unaware of it.
    """

    DEFAULT_PATH = Path(__file__).resolve().parent.parent / DATABASE_FILENAME

    # Example starter enemies; the team can adjust these values freely.
    _SEED_ENEMIES = [
        ("Slime", 1, 20, 5, 1, 8, 20),
        ("Goblin", 2, 35, 8, 3, 12, 35),
        ("Wolf", 3, 45, 11, 4, 16, 50),
    ]

    def __init__(self, path=DEFAULT_PATH) -> None:
        """Open the database (use ":memory:" for tests) and ensure tables exist."""
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        self._create_tables()
        self._seed_enemies()

    def close(self) -> None:
        """Close the underlying connection."""
        self.connection.close()

    def __enter__(self) -> "Database":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def _create_tables(self) -> None:
        self.connection.executescript("""
            CREATE TABLE IF NOT EXISTS enemy_templates (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE,
                level INTEGER NOT NULL CHECK (level >= 1),
                max_hp INTEGER NOT NULL CHECK (max_hp > 0),
                attack INTEGER NOT NULL CHECK (attack >= 0),
                defense INTEGER NOT NULL CHECK (defense >= 0),
                speed INTEGER NOT NULL DEFAULT 10,
                xp_reward INTEGER NOT NULL DEFAULT 20 CHECK (xp_reward >= 0)
            );
            CREATE TABLE IF NOT EXISTS player_save (
                id      INTEGER PRIMARY KEY CHECK (id = 1),
                name    TEXT    NOT NULL,
                level   INTEGER NOT NULL CHECK (level >= 1),
                xp      INTEGER NOT NULL CHECK (xp >= 0),
                max_hp  INTEGER NOT NULL CHECK (max_hp > 0),
                hp      INTEGER NOT NULL CHECK (hp >= 0 AND hp <= max_hp),
                attack  INTEGER NOT NULL CHECK (attack >= 0),
                defense INTEGER NOT NULL CHECK (defense >= 0),
                speed   INTEGER NOT NULL
            );
        """)
        self.connection.commit()

    def _seed_enemies(self) -> None:
        self.connection.executemany(
            "INSERT OR IGNORE INTO enemy_templates "
            "(name, level, max_hp, attack, defense, speed, xp_reward) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            self._SEED_ENEMIES,
        )
        self.connection.commit()

    @staticmethod
    def _row_to_enemy(row: sqlite3.Row) -> Enemy:
        return Enemy(row["name"], row["level"], row["max_hp"], row["attack"],
                     row["defense"], None, row["xp_reward"], row["speed"])

    def load_enemy(self, name: str) -> Enemy | None:
        """Build a fresh Enemy from its template, or None if the name is unknown."""
        row = self.connection.execute(
            "SELECT * FROM enemy_templates WHERE name = ?", (name,)).fetchone()
        return self._row_to_enemy(row) if row else None

    def random_enemy(self) -> Enemy | None:
        """Build a fresh Enemy from a random template, or None if there are none."""
        row = self.connection.execute(
            "SELECT * FROM enemy_templates ORDER BY RANDOM() LIMIT 1").fetchone()
        return self._row_to_enemy(row) if row else None

    def save_player(self, player: Player) -> None:
        """Store the player's state, replacing any previous save."""
        self.connection.execute(
            "INSERT OR REPLACE INTO player_save "
            "(id, name, level, xp, max_hp, hp, attack, defense, speed) "
            "VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?)",
            (player.name, player.level, player.xp, player.max_hp, player.hp,
             player.attack, player.defense, player.speed),
        )
        self.connection.commit()

    def load_player(self) -> Player | None:
        """Rebuild the saved Player (including xp and current hp), or None."""
        row = self.connection.execute(
            "SELECT * FROM player_save WHERE id = 1").fetchone()
        if row is None:
            return None
        player = Player(row["name"], row["level"], row["max_hp"], row["attack"],
                        row["defense"], None, row["speed"])
        player.xp = row["xp"]
        player.hp = row["hp"]
        return player
    
    