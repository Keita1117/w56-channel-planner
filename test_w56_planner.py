"""Unit tests for w56_planner."""

import unittest

from w56_planner import (
    BAND_HIGH_MHZ,
    BAND_LOW_MHZ,
    center_frequency_mhz,
    find_combinations,
    is_non_overlapping,
    w56_channels,
)


class TestChannelTable(unittest.TestCase):
    def test_channel_count_is_12(self):
        self.assertEqual(len(w56_channels()), 12)

    def test_channel_numbers(self):
        numbers = [c.number for c in w56_channels()]
        self.assertEqual(
            numbers,
            [100, 104, 108, 112, 116, 120, 124, 128, 132, 136, 140, 144],
        )

    def test_center_frequency_formula(self):
        self.assertEqual(center_frequency_mhz(100), 5490)
        self.assertEqual(center_frequency_mhz(144), 5710)
        for c in w56_channels():
            self.assertEqual(c.center_mhz, center_frequency_mhz(c.number))

    def test_all_channels_fit_in_band(self):
        for c in w56_channels():
            self.assertGreaterEqual(c.low_mhz, BAND_LOW_MHZ)
            self.assertLessEqual(c.high_mhz, BAND_HIGH_MHZ)

    def test_all_channels_require_dfs(self):
        self.assertTrue(all(c.dfs_required for c in w56_channels()))


class TestCombinations(unittest.TestCase):
    def test_known_combination_exists(self):
        combos = find_combinations(3)
        as_numbers = [tuple(c.number for c in combo) for combo in combos]
        self.assertIn((100, 116, 132), as_numbers)

    def test_all_combinations_are_non_overlapping(self):
        for count in (2, 3, 4):
            for combo in find_combinations(count):
                self.assertTrue(is_non_overlapping(combo))

    def test_adjacent_channels_overlap(self):
        channels = {c.number: c for c in w56_channels()}
        self.assertFalse(
            is_non_overlapping((channels[100], channels[104]))
        )
        self.assertTrue(
            is_non_overlapping((channels[100], channels[116]))
        )

    def test_exclude_removes_channel(self):
        combos = find_combinations(3, exclude={100})
        self.assertTrue(combos)
        for combo in combos:
            self.assertNotIn(100, [c.number for c in combo])

    def test_exclude_can_empty_the_pool(self):
        all_numbers = {c.number for c in w56_channels()}
        self.assertEqual(find_combinations(2, exclude=all_numbers), [])


if __name__ == "__main__":
    unittest.main()
