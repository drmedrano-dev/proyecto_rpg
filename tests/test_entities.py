"""Unit tests for src/entities.py (stdlib unittest, no extra dependencies).

Run from the project root:  python -m unittest discover -s tests -v
"""
import unittest

from config import MIN_DAMAGE
from src.entities import Creature, Enemy, Player


class CreatureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.hero = Creature("Hero", 1, 50, 10, 3)
        self.slime = Creature("Slime", 1, 20, 5, 1)

    def test_attack_uses_attack_minus_defense(self) -> None:
        self.assertEqual(self.hero.attack_target(self.slime), 9)
        self.assertEqual(self.slime.hp, 11)

    def test_attack_never_below_min_damage(self) -> None:
        weak = Creature("Weak", 1, 10, 0, 0)
        tank = Creature("Tank", 1, 10, 0, 99)
        self.assertEqual(weak.attack_target(tank), MIN_DAMAGE)

    def test_hp_never_below_zero_and_is_alive(self) -> None:
        self.slime.take_damage(999)
        self.assertEqual(self.slime.hp, 0)
        self.assertFalse(self.slime.is_alive())

    def test_negative_damage_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.hero.take_damage(-1)
        self.assertEqual(self.hero.hp, 50)

    def test_heal_clamps_to_max_hp(self) -> None:
        self.hero.take_damage(10)
        self.hero.heal(999)
        self.assertEqual(self.hero.hp, self.hero.max_hp)

    def test_default_speed_and_custom_speed(self) -> None:
        self.assertEqual(self.hero.speed, Creature.DEFAULT_SPEED)
        self.assertEqual(Creature("Fast", 1, 5, 1, 1, speed=20).speed, 20)

    def test_status_effects(self) -> None:
        self.slime.apply_status("poison")
        self.slime.apply_status("poison")
        self.assertEqual(self.slime.status_effects, ["poison"])
        self.assertTrue(self.slime.has_status("poison"))
        self.slime.remove_status("poison")
        self.slime.remove_status("poison")  # no error when absent
        self.assertFalse(self.slime.has_status("poison"))

    def test_status_effects_not_shared_between_instances(self) -> None:
        self.hero.apply_status("sleep")
        self.assertFalse(self.slime.has_status("sleep"))

    def test_negative_heal_rejected(self) -> None:
        self.hero.take_damage(10)
        with self.assertRaises(ValueError):
            self.hero.heal(-5)
        self.assertEqual(self.hero.hp, 40)

    def test_invalid_stats_rejected(self) -> None:
        invalid_cases = [
            dict(level=0), dict(max_hp=0), dict(max_hp=-5),
            dict(attack=-1), dict(defense=-1),
        ]
        base = dict(name="X", level=1, max_hp=10, attack=1, defense=1)
        for overrides in invalid_cases:
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValueError):
                    Creature(**{**base, **overrides})

    def test_zero_attack_and_defense_allowed(self) -> None:
        creature = Creature("Dummy", 1, 10, 0, 0)
        self.assertEqual((creature.attack, creature.defense), (0, 0))


class PlayerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.player = Player("Hero", 1, 50, 10, 3)

    def test_gain_xp_without_level_up(self) -> None:
        self.assertFalse(self.player.gain_xp(20))
        self.assertEqual((self.player.level, self.player.xp), (1, 20))

    def test_level_up_keeps_current_hp_offset(self) -> None:
        self.player.take_damage(30)  # 20/50
        self.assertTrue(self.player.gain_xp(100))
        self.assertEqual(self.player.level, 2)
        self.assertEqual((self.player.hp, self.player.max_hp), (30, 60))
        self.assertEqual((self.player.attack, self.player.defense), (12, 4))

    def test_multiple_level_ups_in_one_call(self) -> None:
        self.assertTrue(self.player.gain_xp(300))  # 100 (lvl1) + 200 (lvl2)
        self.assertEqual((self.player.level, self.player.xp), (3, 0))

    def test_negative_xp_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.player.gain_xp(-5)
        self.assertEqual(self.player.xp, 0)

    def test_zero_xp_is_noop(self) -> None:
        self.assertFalse(self.player.gain_xp(0))
        self.assertEqual((self.player.level, self.player.xp), (1, 0))


class EnemyTests(unittest.TestCase):
    def test_default_and_custom_reward(self) -> None:
        self.assertEqual(Enemy("Slime", 1, 20, 5, 1).xp_reward, Enemy.DEFAULT_XP_REWARD)
        self.assertEqual(Enemy("Boss", 5, 99, 9, 9, xp_reward=80).xp_reward, 80)

    def test_negative_reward_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Enemy("Bad", 1, 1, 1, 1, xp_reward=-1)

    def test_positional_signature_matches_contract(self) -> None:
        # name, level, max_hp, attack, defense, sprite, xp_reward, speed
        e = Enemy("Slime", 1, 20, 5, 1, None, 20, 8)
        self.assertEqual((e.xp_reward, e.speed), (20, 8))

    def test_enemy_reward_feeds_player_xp(self) -> None:
        player, enemy = Player("Hero", 1, 50, 10, 3), Enemy("Slime", 1, 20, 5, 1)
        player.gain_xp(enemy.xp_reward)
        self.assertEqual(player.xp, 20)

    def test_subclasses_inherit_validation(self) -> None:
        with self.assertRaises(ValueError):
            Player("Bad", 0, 10, 1, 1)
        with self.assertRaises(ValueError):
            Enemy("Bad", 1, 0, 1, 1)


if __name__ == "__main__":
    unittest.main()