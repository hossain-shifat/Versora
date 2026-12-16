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
    def test_theme_blocks(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("fusion", "clay"):
                for res in ("1440x900", "1920x1080"):
                    d = os.path.join(tmp, f"versora-{name}-{res}-v1.0.0")
                    os.makedirs(d)
                    open(os.path.join(d, "theme.txt"), "w").write('font = "VSfusrow Regular 24"')
            blocks, files = versora.make_theme_blocks(tmp, ["all"])
            t = blocks["theme"]
            self.assertEqual(len(t["file"]), 4)
            self.assertEqual((t["default_file"], t["resolution_fit"]), (0, 1))
            self.assertRegex(t["ventoy_left"], r"^\d+%$")
            one, _ = versora.make_theme_blocks(tmp, ["clay"], {"1440x900"})
            self.assertIsInstance(one["theme"]["file"], str)
