import unittest

from audit_chants import (
    compress_repeated_components,
    names_for,
    ordered_match,
    token_labels,
)


class ChantAuditTests(unittest.TestCase):
    def test_component_alias_is_label_qualified(self):
        self.assertIn(("口", "くち"), names_for({"label": "口"}))
        self.assertIn(("口", "くち"), token_labels("くちを"))

    def test_same_sound_does_not_erase_component_identity(self):
        hits = token_labels("ひ")
        self.assertIn(("日", "ひ"), hits)
        self.assertIn(("火", "ひ"), hits)

    def test_descriptive_words_can_be_skipped_between_parts(self):
        expected = [
            names_for({"label": "口"}),
            names_for({"label": "丨"}),
        ]
        hits = [
            (0, "くちを", token_labels("くちを")),
            (1, "つらぬく", token_labels("つらぬく")),
            (2, "たて", token_labels("たて")),
            (3, "なか", token_labels("なか")),
        ]
        matched, _ = ordered_match(expected, hits)
        self.assertEqual(matched, 2)

    def test_child_friendly_aliases(self):
        self.assertIn(("冖", "ぼうし"), names_for({"label": "冖"}))
        self.assertIn(("冖", "ぼうし"), token_labels("ぼうしの"))

    def test_repeated_parts_can_be_compressed_when_count_is_said(self):
        comps = [
            {"label": "弓"}, {"label": "冫"},
            {"label": "弓"}, {"label": "冫"},
        ]
        expected = [names_for(c) for c in comps]
        compact = compress_repeated_components(comps, expected, "ゆみと にすいが ふたつずつで よわい")
        self.assertEqual(len(compact), 2)

    def test_three_identical_parts_use_three_count(self):
        comps = [{"label": "一"}, {"label": "一"}, {"label": "一"}]
        expected = [names_for(c) for c in comps]
        compact = compress_repeated_components(comps, expected, "よこぼう みっつ さん")
        self.assertEqual(len(compact), 1)

    def test_repeat_count_must_match_component_count(self):
        comps = [{"label": "一"}, {"label": "一"}, {"label": "一"}]
        expected = [names_for(c) for c in comps]
        compact = compress_repeated_components(comps, expected, "よこぼう ふたつ さん")
        self.assertEqual(len(compact), 3)

    def test_unknown_component_is_not_guessed(self):
        self.assertIsNone(names_for({"label": "未知の部品"}))

    def test_radical_position_for_阝(self):
        self.assertIn(("阝", "おおざと"), names_for({"label": "阝", "pos": "right"}))
        self.assertIn(("阝", "こざと"), names_for({"label": "阝", "pos": "left"}))


if __name__ == "__main__":
    unittest.main()
