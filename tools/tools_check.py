#!/usr/bin/env python3
"""Look through the USB Tools folder and say which rescue tools are there and whether they are the latest.

Read only: nothing is downloaded, changed or deleted. Run by Versora-Update.bat.
"""
import html, json, os, re, sys, urllib.request

UA = {"User-Agent": "Versora"}


def open_url(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)


def text(url):
    with open_url(url) as r:
        return r.read().decode("utf-8", "replace")


def plain(url):
    """page text without tags, so 'hash  file name' lists can be read from HTML too"""
    return html.unescape(re.sub(r"<[^>]+>", " ", text(url)))


def vkey(version):
    return tuple(int(x) for x in re.findall(r"\d+", version or ""))


def newest(pattern, body):
    found = re.findall(pattern, body)
    if not found:
        raise ValueError("version not found on the official page")
    return max(found, key=lambda m: vkey(m[1]))


def info(version, name=""):
    return {"version": version, "name": name}


def from_page(url, pattern):
    name, ver = newest(pattern, plain(url) if url.endswith((".php", ".TXT")) else text(url))
    return info(ver.strip("."), name)


def github(repo, pattern, version):
    rel = json.loads(text(f"https://api.github.com/repos/{repo}/releases/latest"))
    name, ver = newest(pattern, " ".join(a["name"] for a in rel.get("assets", [])))
    return info(re.search(version, name)[1], name)


def hirens():
    return from_page("https://www.hirensbootcd.org/download/", r"(HBCD_PE_x64_v([\d.]+)\.iso)")


def systemrescue():
    return from_page("https://www.system-rescue.org/Download/", r"(systemrescue-(\d+\.\d+)-amd64\.iso)")


def rescuezilla():
    return github("rescuezilla/rescuezilla", r"(rescuezilla-([\d.]+)-64bit\.\w+\.iso)", r"rescuezilla-([\d.]*\d)")


def shredos():
    return github("PartialVolume/shredos.x86_64", r"(shredos-([\d._]+)_x86-64_v[\d.]+_\d+\.iso)",
                  r"shredos-([\d._]*\d)_x86-64")


def memtest():
    return from_page("https://www.memtest.org/archives", r"(mt86plus_(\d+\.\d+)_x86_64\.iso\.zip)")


def gparted():
    return from_page("https://gparted.org/gparted-live/stable/CHECKSUMS.TXT",
                     r"(gparted-live-(\d+(?:\.\d+)+-\d+)-amd64\.iso)")


def clonezilla():
    return from_page("https://www.clonezilla.org/downloads/stable/checksums.php",
                     r"(clonezilla-live-(\d+(?:\.\d+)+-\d+)-amd64\.iso)")


def boot_repair():                                  # one fixed name: there is no version to compare
    return info("", "boot-repair-disk-64bit.iso")


def supergrub():                                    # no reliable "latest" source: known release
    return info("2.06.4", "supergrub2-classic-2.06s4-multiarch-CD.iso")


# key, label, job, website, latest version, file-name pattern (group 1 = version), loose pattern for renamed files
TOOLS = [
    ("hirens", "Hiren's BootCD PE", "Windows repair, recovery", "hirensbootcd.org/download", hirens,
     r"HBCD_PE_x64(?:_v([\d.]*\d))?\.iso", r"hiren|hbcd"),
    ("systemrescue", "SystemRescue", "Linux rescue, partitions", "system-rescue.org/Download", systemrescue,
     r"systemrescue(?:cd)?-(\d+\.\d+)-amd64\.iso", r"system ?rescue"),
    ("bootrepair", "Boot Repair Disk", "GRUB / boot repair", "sourceforge.net/projects/boot-repair-cd", boot_repair,
     r"boot-repair-disk(?:-64bit)?()\.iso", r"boot[ -]?repair"),
    ("rescuezilla", "Rescuezilla", "disk imaging, GUI", "rescuezilla.com", rescuezilla,
     r"rescuezilla-([\d.]*\d)-64bit\.\w+\.iso", r"rescuezilla"),
    ("memtest", "Memtest86+", "RAM test", "memtest.org", memtest,
     r"(?:memtest86\+-|mt86plus_)(\d+\.\d+)[-_]x86_64\.iso", r"mem ?test"),
    ("gparted", "GParted Live", "partitions", "gparted.org/download.php", gparted,
     r"gparted-live-(\d+(?:\.\d+)+-\d+)-amd64\.iso", r"gparted"),
    ("clonezilla", "Clonezilla Live", "cloning, text menus", "clonezilla.org/downloads.php", clonezilla,
     r"clonezilla-live-(\d+(?:\.\d+)+-\d+)-amd64\.iso", r"clonezilla"),
    ("shredos", "ShredOS", "WIPES DISKS", "github.com/PartialVolume/shredos.x86_64", shredos,
     r"shredos-([\d._]*\d)_x86-64_.*\.iso", r"shredos"),
    ("supergrub", "Super Grub2 Disk", "boot a broken GRUB system", "supergrubdisk.org", supergrub,
     r"supergrub2-(?:classic-)?2\.06s(\d).*\.iso", r"super ?grub"),
]


# ------------------------------------------------------------------ what is on the USB
def names_map(root):
    try:
        with open(os.path.join(root, "ventoy", "versora-names.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def scan(root):
    """[(path, original file name)] for every image under Tools"""
    names, out = names_map(root), []
    for dp, dn, fn in os.walk(os.path.join(root, "Tools")):
        for f in sorted(fn):
            if f.lower().endswith((".iso", ".img")) and not f.startswith(("!", ".")):
                rel = "/" + os.path.relpath(os.path.join(dp, f), root).replace("\\", "/")
                out.append((os.path.join(dp, f), names.get(rel.lower(), f)))
    return out


def matches(tool, files):
    """(exact, loose): exact files carry the publisher's name and may be replaced; loose ones are never deleted"""
    exact, loose = [], []
    for path, orig in files:
        m = re.fullmatch(tool[5], orig, re.I)
        if m:
            exact.append((path, orig, m[1] or ""))
        elif re.search(tool[6], orig, re.I):
            loose.append((path, orig))
    return exact, loose


def status(tool, latest, exact, loose):
    if not exact:
        return "unknown" if loose else "missing"
    if any(o.lower() == latest["name"].lower() for _p, o, _v in exact) or not latest["version"]:
        return "current" if latest["version"] else "nocheck"
    want = vkey(latest["version"]) if tool[0] != "supergrub" else (4,)
    have = max(vkey(v) for _p, _o, v in exact)
    if not have:
        return "unknown"
    return "current" if have >= want else "old"


def ask(question):
    while True:
        try:
            a = input(f"{question} (Y/N): ").strip().lower()
        except EOFError:
            return False
        if a in ("y", "yes", "n", "no"):
            return a[0] == "y"


def run(root):
    files = scan(root)
    print(f"\n{len(files)} image(s) in Tools. Checking the newest versions online ...\n")
    missing, old = [], []
    for tool in TOOLS:
        exact, loose = matches(tool, files)
        try:
            latest = tool[4]()
        except Exception as e:                       # one broken site must not stop the others
            latest = None
            print(f"  {tool[1]:<18} {'present' if exact or loose else 'MISSING':<8} could not check latest: {e}")
            if not (exact or loose):
                missing.append(tool)
            continue
        state = status(tool, latest, exact, loose)
        have = max((v for _p, _o, v in exact), key=vkey, default="")
        note = {"missing": "MISSING", "old": f"UPDATE AVAILABLE (you have {have})", "current": "up to date",
                "nocheck": "present (no version to compare)", "unknown": "present, version unreadable"}[state]
        print(f"  {tool[1]:<18} {latest['version'] or '-':<14} {note}")
        if state == "missing":
            missing.append(tool)
        elif state == "old":
            old.append(tool)
    for title, group in (("Missing", missing), ("Updates available", old)):
        if group:
            print(f"\n{title}:")
            for t in group:
                print(f"  {t[1]:<18} {t[2]:<26} {t[3]}")
    if not old:
        print("\nNo updates found for the tools you have.")
    print("\nNothing was downloaded or changed. Copy new files into the Tools folder yourself, then run Versora-Update.bat again.")
    return 0


def main(argv):
    if len(argv) != 2 or not os.path.isdir(argv[1]):
        print("usage: tools_check.py <USB root>")
        return 2
    root = os.path.abspath(argv[1])
    if not ask("\nScan the Tools folder and check the versions?"):
        return 0
    try:
        return run(root)
    except KeyboardInterrupt:
        print("\nstopped")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
