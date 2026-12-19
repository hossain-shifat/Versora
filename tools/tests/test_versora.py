import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import versora


class ParseNames(unittest.TestCase):
    def test_table(self):
        for src, want in versora.TESTS:
            with self.subTest(src):
                self.assertEqual(versora.parse_name(src), want)

    def test_order_option(self):
        self.assertEqual(versora.parse_name("ubuntu-24.04.1-desktop-amd64.iso", "name version edition"),
                         "Ubuntu 24.04.1 Desktop")

    def test_windows_example(self):
        self.assertEqual(versora.parse_name("Windows11_Client_x64_26h6.iso"), "Windows 11 26H6")

    def test_duplicates_get_unique(self):
        rows = versora.build_aliases([("/a/Win11_24H2_x64.iso", 1), ("/b/Win11_24H2_ARM64.iso", 1)], "name edition version", False)
        self.assertEqual(len({r[1] for r in rows}), 2)


if __name__ == "__main__":
    unittest.main()


class ThemeConfig(unittest.TestCase):
    def _fake(self, tmp):
        for name in ("fusion", "clay"):
            for suffix in ("", "-compact", "-large"):
                d = os.path.join(tmp, f"versora-{name}{suffix}-v1.0.0")
                os.makedirs(d)
                open(os.path.join(d, "theme.txt"), "w").write('font = "VSfusrow Regular 24"')

    def test_all_lists_theme_names_only(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self._fake(tmp)
            blocks, names = versora.make_theme_blocks(tmp, ["all"])
            self.assertEqual(names, ["fusion", "clay"])
            t, leg = blocks["theme"], blocks["theme_legacy"]
            self.assertEqual(len(t["file"]), 2)                 # one entry per theme, not per size
            self.assertTrue(t["file"][0].endswith("versora-fusion-v1.0.0/theme.txt"))
            self.assertTrue(leg["file"][1].endswith("versora-clay-compact-v1.0.0/theme.txt"))
            self.assertEqual(t["default_file"], 1)
            self.assertNotIn("resolution_fit", t)
            self.assertRegex(t["ventoy_left"], r"^\d+%$")

    def test_default_and_single(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self._fake(tmp)
            blocks, _ = versora.make_theme_blocks(tmp, ["all"], default="clay")
            self.assertEqual(blocks["theme"]["default_file"], 2)
            one, _ = versora.make_theme_blocks(tmp, ["clay"], "large")
            self.assertIsInstance(one["theme"]["file"], str)
            self.assertIn("-large-", one["theme"]["file"])


if __name__ == "__main__":
    unittest.main()
