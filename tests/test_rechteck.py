import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def layers(path):
    source = path.read_text()
    return [
        [re.findall(r"&\w+(?:\s+[^&\s]+)*", row.strip()) for row in block.strip().splitlines()]
        for block in re.findall(r"\bbindings\s*=\s*<(.*?)>;", source, re.DOTALL)
    ]


class RechteckKeymapTest(unittest.TestCase):
    def test_base_matches_bt60_except_bottom_row(self):
        bt60 = layers(ROOT / "config/bt60_hs.keymap")[0]
        rechteck = layers(ROOT / "config/bs_lp_60.keymap")[0]
        self.assertEqual(rechteck[0], bt60[0][:-1])
        self.assertEqual(rechteck[1:4], bt60[1:4])
        self.assertEqual(
            rechteck[4],
            ["&kp LCTRL", "&kp LGUI", "&kp LALT", "&kp SPACE",
             "&kp RALT", "&kp RGUI", "&kp RCTRL", "&mo 1"],
        )
        self.assertEqual([len(row) for row in rechteck], [14, 14, 13, 12, 8])

    def test_raise_moves_bt4_and_clear_without_changing_other_keys(self):
        bt60 = layers(ROOT / "config/bt60_hs.keymap")[1]
        rechteck = layers(ROOT / "config/bs_lp_60.keymap")[1]
        self.assertEqual(rechteck[0], bt60[0][:-1])
        self.assertEqual(rechteck[1:4], bt60[1:4])
        self.assertEqual(
            rechteck[4],
            ["&bt BT_SEL 3", "&bt BT_CLR", "&trans", "&trans",
             "&kp PSCRN", "&trans", "&trans", "&trans"],
        )
        self.assertEqual([len(row) for row in rechteck], [14, 14, 13, 12, 8])

    def test_bluetooth_transmit_power_is_plus_8_dbm(self):
        config = ROOT / "config/bs_lp_60.conf"
        self.assertTrue(config.is_file(), f"Missing Rechteck configuration: {config.name}")
        self.assertIn("CONFIG_BT_CTLR_TX_PWR_PLUS_8=y", config.read_text().splitlines())

    def test_build_target_has_one_matrix_position_per_key(self):
        matrix = (ROOT / "build.yaml").read_text()
        self.assertRegex(matrix, r"- board: bs_lp_60//zmk\s+artifact-name: rechteck")
        board = ROOT / "boards/boardsource/bs_lp_60"
        self.assertIn("name: bs_lp_60", (board / "board.yml").read_text())
        source = (board / "bs_lp_60_nrf52840_zmk.dts").read_text()
        positions = re.findall(r"RC\((\d+),\s*(\d+)\)", source)
        self.assertEqual(len(positions), 61)
        self.assertEqual(len(set(positions)), 61)
        self.assertTrue(all(int(row) < 6 and int(col) < 12 for row, col in positions))
        bottom = positions[-8:]
        self.assertEqual(bottom, [("4", str(col)) for col in range(7)] + [("5", "11")])


if __name__ == "__main__":
    unittest.main()
