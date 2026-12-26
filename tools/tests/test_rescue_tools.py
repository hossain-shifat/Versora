import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import versora


class RescueTools(unittest.TestCase):
    def test_tool_names_are_stable(self):
        for f, want in (("gparted-live-1.8.1-6-amd64.iso", "GParted Live 1.8.1-6"),
                        ("clonezilla-live-3.3.5-12-amd64.iso", "Clonezilla Live 3.3.5-12"),
                        ("supergrub2-classic-2.06s4-multiarch-CD.iso", "Super Grub2 Disk 2.06s4"),
                        ("HBCD_PE_x64_v2.0.2.iso", "Hiren's BootCD PE 2.0.2")):
            self.assertEqual(versora.parse_name(f), want)
            self.assertEqual(versora.parse_name(want + ".iso"), want)

    def test_tool_in_applications_moves_to_live_os(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "Tools", "Applications"))
            open(os.path.join(tmp, "Tools", "Applications", "Boot Repair Disk.iso"), "w").close()
            self.assertEqual(versora.plan_moves(tmp),
                             [("/Tools/Applications/Boot Repair Disk.iso", "/Tools/Live OS/Boot Repair Disk.iso")])


if __name__ == "__main__":
    unittest.main()
