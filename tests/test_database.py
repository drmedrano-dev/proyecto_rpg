import sqlite3
import unittest

from src.database import Database
from src.entities import Enemy, Player


class DatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db = Database(":memory:")

    def tearDown(self) -> None:
        self.db.close()

    def test_seeded_enemy_matches_entity_contract(self) -> None:
        slime = self.db.load_enemy("Slime")
        self.assertIsInstance(slime, Enemy)
        self.assertEqual((slime.level, slime.max_hp, slime.attack, slime.defense),
                         (1, 20, 5, 1))
        self.assertEqual((slime.speed, slime.xp_reward), (8, 20))

    def test_unknown_enemy_returns_none(self) -> None:
        self.assertIsNone(self.db.load_enemy("Dragon"))

    def test_random_enemy_is_an_enemy(self) -> None:
        self.assertIsInstance(self.db.random_enemy(), Enemy)

    def test_each_load_returns_a_fresh_enemy(self) -> None:
        first = self.db.load_enemy("Slime")
        first.take_damage(10)
        self.assertEqual(self.db.load_enemy("Slime").hp, 20)

    def test_seeding_is_idempotent(self) -> None:
        self.db._seed_enemies()
        count = self.db.connection.execute(
            "SELECT COUNT(*) FROM enemy_templates").fetchone()[0]
        self.assertEqual(count, 3)

    def test_load_player_without_save_returns_none(self) -> None:
        self.assertIsNone(self.db.load_player())

    def test_player_round_trip_keeps_xp_and_current_hp(self) -> None:
        player = Player("Hero", 1, 50, 10, 3, speed=12)
        player.take_damage(15)
        player.gain_xp(130)  # levels up once, 30 xp left
        self.db.save_player(player)
        loaded = self.db.load_player()
        for attr in ("name", "level", "xp", "max_hp", "hp", "attack", "defense", "speed"):
            self.assertEqual(getattr(loaded, attr), getattr(player, attr), attr)

    def test_saving_twice_keeps_a_single_row(self) -> None:
        player = Player("Hero", 1, 50, 10, 3)
        self.db.save_player(player)
        player.gain_xp(20)
        self.db.save_player(player)
        count = self.db.connection.execute(
            "SELECT COUNT(*) FROM player_save").fetchone()[0]
        self.assertEqual(count, 1)
        self.assertEqual(self.db.load_player().xp, 20)

    def test_invalid_enemy_row_is_rejected_by_check(self) -> None:
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.connection.execute(
                "INSERT INTO enemy_templates (name, level, max_hp, attack, defense) "
                "VALUES ('Bad', 0, 10, 1, 1)")
            
    def _insert_player_row(self, **overrides) -> None:
        row = dict(name="Hero", level=1, xp=0, max_hp=50, hp=50,
                   attack=10, defense=3, speed=10)
        row.update(overrides)
        self.db.connection.execute(
            "INSERT INTO player_save (id, name, level, xp, max_hp, hp, attack, defense, speed) "
            "VALUES (1, :name, :level, :xp, :max_hp, :hp, :attack, :defense, :speed)", row)

    def test_player_save_rejects_invalid_stats(self) -> None:
        invalid_cases = [
            {"level": 0}, {"xp": -1}, {"max_hp": 0}, {"hp": -1},
            {"hp": 51}, {"attack": -1}, {"defense": -1},
        ]
        for overrides in invalid_cases:
            with self.subTest(overrides=overrides):
                with self.assertRaises(sqlite3.IntegrityError):
                    self._insert_player_row(**overrides)

    def test_player_save_accepts_dead_player(self) -> None:
        self._insert_player_row(hp=0)
        self.assertEqual(self.db.load_player().hp, 0)


if __name__ == "__main__":
    unittest.main()