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


class Organize(unittest.TestCase):
    def _usb(self, tmp):
        import json
        for d in ("ISO", "Tools", "ventoy"):
            os.makedirs(os.path.join(tmp, d))
        for d, names in {"ISO": ["ubuntu-24.04.1-desktop-amd64.iso", "Win11_24H2_English_x64.iso", "FreeBSD-14.0-amd64.iso",
                                 "ubuntu-24.04.1-desktop-amd64.iso.sha256"],
                         "Tools": ["hirenpe.iso", "clonezilla-live-3.1.2-9-amd64.iso", "unknown-tool.iso"]}.items():
            for n in names:
                open(os.path.join(tmp, d, n), "w").write("x")
        json.dump({"auto_install": [{"image": "/ISO/Win11_24H2_English_x64.iso", "template": "/ventoy/t.xml"}]},
                  open(os.path.join(tmp, "ventoy", "ventoy.json"), "w"))

    def _args(self, **kw):
        import argparse
        d = dict(dry_run=False, undo=False, no_organize=False, order="name edition version", size=False, theme=None)
        d.update(kw)
        return argparse.Namespace(**d)

    def test_classify(self):
        c = versora.classify
        self.assertEqual(c("Win10_22H2_English_x64v1.iso", "os"), "Windows")
        self.assertEqual(c("ubuntu-24.04-desktop-amd64.iso", "os"), "Linux")
        self.assertEqual(c("pfSense-CE-2.7.iso", "os"), "BSD")
        self.assertEqual(c("ReactOS-0.4.14.iso", "os"), "Other")
        self.assertEqual(c("hirenpe.iso", "tools"), "Live OS")
        self.assertEqual(c("HBCD_PE_x64.iso", "tools"), "Live OS")
        self.assertEqual(c("SergeiStrelec_x64.iso", "tools"), "Live OS")
        self.assertEqual(c("clonezilla-live-3.1.2-9-amd64.iso", "tools"), "Applications")
        self.assertEqual(c("memtest64.efi", "tools"), "Applications")
        self.assertEqual(c("something.iso", "tools"), "Other")

    def test_hiren_name(self):
        self.assertEqual(versora.parse_name("hirenpe.iso"), "Hiren's BootCD PE")

    def test_moves_files_and_fixes_json(self):
        import json, tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self._usb(tmp)
            self.assertEqual(versora.organize(tmp, self._args()), 7)
            self.assertTrue(os.path.exists(os.path.join(tmp, "ISO", "Linux", "ubuntu-24.04.1-desktop-amd64.iso")))
            self.assertTrue(os.path.exists(os.path.join(tmp, "ISO", "Linux", "ubuntu-24.04.1-desktop-amd64.iso.sha256")))
            self.assertTrue(os.path.exists(os.path.join(tmp, "ISO", "Windows", "Win11_24H2_English_x64.iso")))
            self.assertTrue(os.path.exists(os.path.join(tmp, "Tools", "Live OS", "hirenpe.iso")))
            self.assertTrue(os.path.exists(os.path.join(tmp, "Tools", "Applications", "clonezilla-live-3.1.2-9-amd64.iso")))
            cfg = json.load(open(os.path.join(tmp, "ventoy", "ventoy.json")))
            self.assertEqual(cfg["auto_install"][0]["image"], "/ISO/Windows/Win11_24H2_English_x64.iso")

    def test_dry_run_and_undo(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self._usb(tmp)
            self.assertEqual(versora.organize(tmp, self._args(dry_run=True)), 0)
            self.assertTrue(os.path.exists(os.path.join(tmp, "ISO", "Win11_24H2_English_x64.iso")))
            versora.organize(tmp, self._args())
            versora.organize(tmp, self._args(undo=True))
            self.assertTrue(os.path.exists(os.path.join(tmp, "ISO", "Win11_24H2_English_x64.iso")))
            self.assertFalse(os.path.exists(os.path.join(tmp, "ISO", "Windows")))

    def test_never_overwrites(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self._usb(tmp)
            os.makedirs(os.path.join(tmp, "ISO", "Windows"))
            open(os.path.join(tmp, "ISO", "Windows", "Win11_24H2_English_x64.iso"), "w").write("keep")
            versora.organize(tmp, self._args())
            self.assertTrue(os.path.exists(os.path.join(tmp, "ISO", "Win11_24H2_English_x64.iso")))
            self.assertEqual(open(os.path.join(tmp, "ISO", "Windows", "Win11_24H2_English_x64.iso")).read(), "keep")

    def test_sync_renames_once_and_undo_restores(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "ventoy"))
            os.makedirs(os.path.join(tmp, "ISO", "Linux"))
            src = os.path.join(tmp, "ISO", "Linux", "ubuntu-26.10-desktop-amd64.iso")
            open(src, "w").close()
            args = self._args()
            self.assertEqual(versora.rename_isos(tmp, args), 1)
            new = os.path.join(tmp, "ISO", "Linux", "Ubuntu 26.10 Desktop.iso")
            self.assertTrue(os.path.exists(new))
            self.assertEqual(versora.rename_isos(tmp, args), 0)
            versora.organize(tmp, self._args(undo=True))
            self.assertTrue(os.path.exists(src))

    def test_folder_labels(self):
        self.assertEqual(versora.folder_label(["ISO"]), "Operating Systems")
        self.assertEqual(versora.folder_label(["iso", "Linux"]), "Linux")
        self.assertEqual(versora.folder_label(["Tools", "Live OS"]), "Live OS")
        self.assertEqual(versora.folder_label(["Tools", "Applications"]), "Applications")
        self.assertIsNone(versora.folder_label(["Backups"]))
        aliases = versora.dir_aliases([("/ISO/Linux/a.iso", 1), ("/Tools/Live OS/b.iso", 1), ("/Backups/c.iso", 1)])
        self.assertEqual({e["dir"]: e["alias"] for e in aliases if e["dir"] in ("/ISO", "/ISO/Linux", "/Tools", "/Tools/Live OS")},
                         {"/ISO": "Operating Systems", "/ISO/Linux": "Linux", "/Tools": "Tools", "/Tools/Live OS": "Live OS"})

    def test_sync_writes_folder_aliases(self):
        import json, tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self._usb(tmp)
            versora.sync(tmp, self._args())
            cfg = json.load(open(os.path.join(tmp, "ventoy", "ventoy.json")))
            dirs = {e["dir"]: e["alias"] for e in cfg["menu_alias"] if "dir" in e}
            self.assertEqual(dirs["/ISO"], "Operating Systems")
            self.assertEqual(dirs["/ISO/Linux"], "Linux")
            self.assertEqual(dirs["/Tools/Live OS"], "Live OS")
            versora.sync(tmp, self._args())                       # second run must not duplicate anything
            cfg = json.load(open(os.path.join(tmp, "ventoy", "ventoy.json")))
            self.assertEqual(len(cfg["menu_alias"]), len({json.dumps(e, sort_keys=True) for e in cfg["menu_alias"]}))


class Settings(unittest.TestCase):
    def test_resolution_first(self):
        self.assertEqual(versora.gfx_first("1366x768", "1920x1080,1366x768,1280x800"), "1366x768,1920x1080,1280x800")
        self.assertEqual(versora.gfx_first("max", "1920x1080"), "max")

    def test_control_set_and_remove(self):
        cfg = {"control": [{"VTOY_DEFAULT_MENU_MODE": "1"}]}
        versora.set_control(cfg, "VTOY_MENU_LANGUAGE", "en_US")
        versora.set_control(cfg, "VTOY_DEFAULT_MENU_MODE", "0")
        self.assertEqual(versora.get_control(cfg, "VTOY_DEFAULT_MENU_MODE"), "0")
        versora.set_control(cfg, "VTOY_MENU_LANGUAGE", None)
        self.assertIsNone(versora.get_control(cfg, "VTOY_MENU_LANGUAGE"))

    def test_theme_resolution_and_controls_saved(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("fusion", "clay"):
                for suffix in ("", "-compact"):
                    d = os.path.join(tmp, f"versora-{name}{suffix}")
                    os.makedirs(d)
                    open(os.path.join(d, "theme.txt"), "w").write('font = "VSfusrow Regular 24"')
            cfg = {}
            versora.apply_prefs(cfg, {"theme": "clay", "resolution": "1366x768", "menu_mode": "list", "language": "de_DE",
                                      "keyboard": "QWERTZ_DE", "timeout": "5"}, tmp)
            self.assertEqual(cfg["theme"]["default_file"], 2)
            self.assertTrue(cfg["theme"]["gfxmode"].startswith("1366x768,"))
            self.assertTrue(cfg["theme_legacy"]["gfxmode"].startswith("1366x768,"))
            self.assertEqual(versora.get_control(cfg, "VTOY_DEFAULT_MENU_MODE"), "0")
            self.assertEqual(versora.get_control(cfg, "VTOY_MENU_LANGUAGE"), "de_DE")
            self.assertEqual(versora.get_control(cfg, "VTOY_DEFAULT_KBD_LAYOUT"), "QWERTZ_DE")
            self.assertEqual(versora.get_control(cfg, "VTOY_MENU_TIMEOUT"), "5")
            self.assertEqual(versora.read_current(cfg)["theme"], "clay")
            versora.apply_prefs(cfg, {"timeout": "off"}, tmp)
            self.assertIsNone(versora.get_control(cfg, "VTOY_MENU_TIMEOUT"))


class AutoMode(unittest.TestCase):
    def test_ready_needs_two_polls_and_settle(self):
        import tempfile, time
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "a.iso")
            open(f, "w").write("x")
            sizes = {}
            ready = versora.make_ready(sizes, settle=0)
            self.assertFalse(ready(f))            # first look: size not confirmed yet
            self.assertTrue(ready(f))             # unchanged on the second look
            open(f, "a").write("more")            # still growing
            self.assertFalse(ready(f))
            slow = versora.make_ready({}, settle=3600)
            slow(f)
            self.assertFalse(slow(f))             # modified too recently

    def test_plan_moves_skips_files_not_ready(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "ISO"))
            open(os.path.join(tmp, "ISO", "ubuntu-24.04-desktop-amd64.iso"), "w").write("x")
            self.assertEqual(versora.plan_moves(tmp, lambda p: False), [])
            self.assertEqual(len(versora.plan_moves(tmp, lambda p: True)), 1)

    def test_script_root_and_ventoy_root(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "ventoy", "themes"))
            self.assertTrue(versora.is_ventoy_root(tmp))
            self.assertFalse(versora.is_ventoy_root(os.path.join(tmp, "ventoy")))

    def test_resolve_roots_prefers_argument(self):
        self.assertEqual(versora.resolve_roots(["E:\\"]), ["E:\\"])

    def test_watch_once_sorts_after_files_settle(self):
        import argparse, tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for d in ("ISO", "Tools", "ventoy"):
                os.makedirs(os.path.join(tmp, d))
            open(os.path.join(tmp, "ISO", "Win11_24H2_English_x64.iso"), "w").write("x")
            open(os.path.join(tmp, "Tools", "hirenpe.iso"), "w").write("x")
            old_find, old_sleep = versora.find_roots, versora.time.sleep
            versora.find_roots = lambda: [tmp]
            calls = {"n": 0}

            def sleeper(_):
                calls["n"] += 1
                if calls["n"] >= 3:
                    raise KeyboardInterrupt
            versora.time.sleep = sleeper
            try:
                try:
                    versora.watch(argparse.Namespace(interval=1, settle=0, once=False))
                except KeyboardInterrupt:
                    pass
            finally:
                versora.find_roots, versora.time.sleep = old_find, old_sleep
            self.assertTrue(os.path.exists(os.path.join(tmp, "ISO", "Windows", "Windows 11 24H2.iso")))
            self.assertEqual(len([f for f in os.listdir(os.path.join(tmp, "Tools", "Live OS")) if f != versora.HEADER]), 1)


if __name__ == "__main__":
    unittest.main()
