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
