"""Unit tests for src/ui.py (stdlib unittest, no extra dependencies).

Run from the project root:  python -m unittest discover -s tests -v
"""
import unittest
import pygame

from config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    HP_BAR_WIDTH,
    HP_BAR_BG,
    HP_HIGH,
    HP_LOW,
)
from src.entities import Player, Enemy
from src.ui import UIRenderer, fill_width, draw_hp_bar


class TestFillWidth(unittest.TestCase):
    def test_full_hp_fills_the_bar(self):
        self.assertEqual(fill_width(60, 60), HP_BAR_WIDTH)

    def test_half_hp_fills_half_of_the_bar(self):
        self.assertEqual(fill_width(30, 60), HP_BAR_WIDTH // 2)

    def test_zero_hp_gives_empty_bar(self):
        self.assertEqual(fill_width(0, 60), 0)

    def test_negative_hp_is_treated_as_zero(self):
        self.assertEqual(fill_width(-10, 60), 0)

    def test_hp_above_max_is_capped_to_full_bar(self):
        self.assertEqual(fill_width(80, 60), HP_BAR_WIDTH)

    def test_zero_max_hp_gives_empty_bar(self):
        self.assertEqual(fill_width(0, 0), 0)

    def test_negative_max_hp_gives_empty_bar(self):
        self.assertEqual(fill_width(10, -5), 0)


class UIRendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.font.init()

    def setUp(self) -> None:
        self.surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.renderer = UIRenderer()

    def test_draw_hp_bar_uses_high_low_and_bg_colors(self) -> None:
        draw_hp_bar(self.surface, 10, 10, 80, 100)
        self.assertEqual(self.surface.get_at((10, 10))[:3], tuple(HP_HIGH[:3]))

        draw_hp_bar(self.surface, 10, 40, 20, 100)
        self.assertEqual(self.surface.get_at((10, 40))[:3], tuple(HP_LOW[:3]))

        draw_hp_bar(self.surface, 10, 70, 0, 100)
        self.assertEqual(self.surface.get_at((10, 70))[:3], tuple(HP_BAR_BG[:3]))

    def test_draw_creature_panel_for_player_and_enemy(self) -> None:
        player = Player("Aquin", 6, 50, 12, 5)
        enemy = Enemy("Flamito", 5, 40, 10, 4)

        self.renderer.draw_creature_panel(self.surface, (20, 20), enemy)
        self.renderer.draw_creature_panel(self.surface, (500, 300), player)

    def test_draw_creature_panel_handles_long_name_and_zero_hp(self) -> None:
        long_name_creature = Enemy(
            "SuperLongCreatureNameThatExceedsPanelWidth", 99, 100, 20, 10
        )
        long_name_creature.take_damage(100)

        self.renderer.draw_creature_panel(self.surface, (20, 20), long_name_creature)

    def test_draw_battle_menu_normal_and_empty_options(self) -> None:
        self.renderer.draw_battle_menu(self.surface, ["Attack", "Item", "Run"], 1)
        self.renderer.draw_battle_menu(self.surface, [], 0)

    def test_wrap_text_splits_long_message_within_max_width(self) -> None:
        max_width = 200
        long_message = (
            "A wild Flamito appeared in the tall grass! "
            "What should Aquin do on this critical turn?"
        )
        lines = self.renderer._wrap_text(long_message, max_width)

        self.assertGreater(len(lines), 1)
        for line in lines:
            self.assertLessEqual(self.renderer.font.size(line)[0], max_width)

    def test_draw_dialogue_box_handles_empty_none_and_very_long_messages(self) -> None:
        self.renderer.draw_dialogue_box(self.surface, "")
        self.renderer.draw_dialogue_box(self.surface, None)

        huge_message = " ".join(["Battle"] * 60)
        self.renderer.draw_dialogue_box(self.surface, huge_message)

        single_long_word = "X" * 120
        self.renderer.draw_dialogue_box(self.surface, single_long_word)
    def test_draw_battle_background_with_real_asset_and_fallback(self) -> None:
        slime = Enemy("Slime", 1, 20, 5, 1)
        unknown = Enemy("UnknownBoss", 5, 60, 10, 5)
        self.renderer.draw_battle_background(self.surface, slime)
        self.renderer.draw_battle_background(self.surface, unknown)
        self.renderer.draw_battle_background(self.surface, None)

    def test_draw_creature_sprite_with_surface_and_missing_fallback(self) -> None:
        custom_sprite = pygame.Surface((64, 64))
        custom_sprite.fill((255, 0, 0))
        player = Player("Hero", 6, 50, 12, 5, sprite=custom_sprite)
        unknown = Enemy("UnknownCreature", 3, 30, 8, 2, sprite=None)

        self.renderer.draw_creature_sprite(self.surface, (100, 200), player, is_player=True)
        self.assertEqual(self.surface.get_at((100, 200))[:3], (255, 0, 0))
        self.renderer.draw_creature_sprite(self.surface, (450, 100), unknown)

    def test_draw_combat_scene_renders_full_screen(self) -> None:
        from types import SimpleNamespace

        combat = SimpleNamespace(
            player=Player("Hero", 2, 50, 10, 3),
            enemy=Enemy("Goblin", 2, 35, 8, 3),
            message="Goblin appeared!",
        )
        self.renderer.draw_combat_scene(self.surface, combat, ["Attack", "Item"], 0, show_menu=True)
        self.renderer.draw_combat_scene(self.surface, combat, [], 0, show_menu=False)

if __name__ == "__main__":
    unittest.main()