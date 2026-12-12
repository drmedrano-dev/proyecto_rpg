import unittest

from config import HP_BAR_WIDTH
from src.ui import fill_width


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


if __name__ == "__main__":
    unittest.main()