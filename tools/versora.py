#!/usr/bin/env python3
"""Versora for Ventoy - name parser + organizer + sync + settings tool (pure Python 3, no installs needed).

  python versora.py names  <file-or-folder> [...]   preview parsed names
  python versora.py organize <USB drive root>       sort the loose files of the ISO and Tools folders into
                                                    sub-folders (Linux / Windows / BSD / Other and
                                                    Live OS / Applications / Other). --dry-run previews, --undo reverts
  python versora.py sync   <USB drive root>         organize + parse names -> ventoy.json menu_alias
                                                    (images AND folders), update disk stats / image count in themes
  python versora.py settings <USB drive root>       save the boot menu settings for EVERY next boot:
                                                    theme, resolution, menu mode, language, keyboard, timeout.
                                                    No options = interactive questions (Enter keeps a value).
      --theme clay  --resolution 1920x1080|max  --variant standard|compact|large|xlarge
      --menu-mode tree|list  --language en_US  --keyboard QWERTY_USA  --timeout 10|off
  python versora.py theme  <name|all> [USB drive]   write the theme config for the themes on the USB:
                                                    fusion, midnight, graphite, verdant, clay, liquid or all.
                                                    "all" puts the six names into F5 > Theme Select.
      --variant standard|compact|large|xlarge       UI size for UEFI (default standard); legacy BIOS always
                                                    gets compact. large = Full HD and up, xlarge = 4K.
      --default clay                                theme that starts first when several are listed
  python versora.py watch                           AUTOMATIC mode: keeps running, finds the Ventoy USB by itself and
                                                    sorts + names + stats every time files are added (autosync-install.ps1
                                                    starts it at every Windows logon, no window)
  python versora.py autostart on|off                turn AutoSync on/off at every login (Windows startup, Linux/macOS autostart)
  python versora.py                                 no arguments: a small menu (double-click the file on Windows)
  python versora.py selftest                        run parser tests

The USB drive argument is optional: when the script lives in <USB>/ventoy/versora-tools it uses that USB, otherwise it
looks for Ventoy USB drives by itself.

Options for sync: --dry-run  --no-organize  --keep-names  --order "name version edition"|"name edition version"
                  --no-size (size is added to names by default)  --theme fusion (only this theme's stats)
Hand-written menu_alias entries are never touched; only entries this tool made are replaced.
Stats rings need Pillow (pip install pillow); everything else works without it.

Why settings is a PC-side command: Ventoy's F5 menu changes only live in memory for that one boot, and Ventoy's GRUB
has no command that can write to the USB. The values are therefore written into ventoy/ventoy.json, which Ventoy
reads at every boot.
"""
import argparse, base64, glob, hashlib, io, json, os, re, shutil, sys, time

EXTS = (".iso", ".wim", ".img", ".vhd", ".vhdx", ".efi", ".vtoy")

# ---------------------------------------------------------------- name parser
ARCH_RE = re.compile(r"^(x64|x86|x32|amd64|i[3-6]86|arm64|aarch64|armhf|armv7|64bit|32bit|win64|win32|ia32|intel|amd)$")
NOISE = set("""dvd dvd1 dvd2 dvd9 cd bd iso img install installation media offline online release final stable latest
 en us gb english international multi intl lang x64v1 x64v2 x64v3 client consumer consumers business editions edition
 version ver v retail vl mlf mlf_x23 oem eval evaluation sw boot bootable image official updated update refresh
 u1 u2 u3 sp1 sp2 sp3 arm sha256 sum release_candidate rc live-iso""".split())
EDITIONS = {  # lowercase token -> display
    "desktop": "Desktop", "server": "Server", "netinst": "Netinst", "minimal": "Minimal", "live": "Live",
    "installer": "Installer", "workstation": "Workstation", "cinnamon": "Cinnamon", "kde": "KDE", "gnome": "GNOME",
    "xfce": "XFCE", "mate": "MATE", "lxqt": "LXQt", "lxde": "LXDE", "budgie": "Budgie", "studio": "Studio",
    "core": "Core", "lite": "Lite", "standard": "Standard", "pro": "Pro", "home": "Home", "enterprise": "Enterprise",
    "education": "Education", "ltsc": "LTSC", "ltsb": "LTSB", "iot": "IoT", "datacenter": "Datacenter",
    "plasma": "Plasma", "i3": "i3", "sway": "Sway", "cosmic": "COSMIC", "unity": "Unity", "security": "Security",
    "everything": "Everything", "boot": "Boot", "dvd-full": "Full", "ultimate": "Ultimate", "professional": "Pro",
    "starter": "Starter", "classic": "Classic", "winpe": "WinPE", "installer": "Installer",
}
FEATURE_RE = re.compile(r"^(\d{2}h\d)$", re.I)          # 23h2, 26h6 ...
VERSION_RE = re.compile(r"^v?(\d{1,4}(?:\.\d{1,4}){0,4}|\d{1,4}(?:\.\d{1,4}){1,4}[a-z]\d{0,2})$")

DISTROS = [  # (regex on lowercase token string, canonical name)  -- first match wins
    (r"kubuntu", "Kubuntu"), (r"xubuntu", "Xubuntu"), (r"lubuntu", "Lubuntu"), (r"edubuntu", "Edubuntu"),
    (r"ubuntu ?(mate|budgie|studio|unity|cinnamon|kylin)", "Ubuntu {0}"), (r"ubuntu", "Ubuntu"),
    (r"linux ?mint|linuxmint", "Linux Mint"), (r"lmde", "LMDE"),
    (r"debian", "Debian"), (r"fedora", "Fedora"), (r"arch ?linux|archlinux", "Arch Linux"),
    (r"endeavour ?os|endeavouros", "EndeavourOS"), (r"manjaro", "Manjaro"), (r"garuda", "Garuda"),
    (r"kali ?linux|kali", "Kali Linux"), (r"parrot", "Parrot OS"), (r"tails", "Tails"),
    (r"opensuse ?(leap|tumbleweed|microos)|opensuse", "openSUSE {0}"), (r"suse ?linux|sles", "SUSE Linux"),
    (r"centos ?stream", "CentOS Stream"), (r"centos", "CentOS"), (r"rocky ?(linux)?|rockylinux", "Rocky Linux"),
    (r"alma ?(linux)?|almalinux", "AlmaLinux"), (r"rhel|red ?hat", "RHEL"), (r"oracle ?linux", "Oracle Linux"),
    (r"elementary ?(os)?|elementaryos", "elementary OS"), (r"zorin ?(os)?|zorinos", "Zorin OS"),
    (r"pop ?_?os|popos|pop!", "Pop!_OS"), (r"nixos|nix os", "NixOS"), (r"gentoo", "Gentoo"),
    (r"void ?linux|void", "Void Linux"), (r"alpine", "Alpine"), (r"slackware", "Slackware"),
    (r"mx ?linux|mx", "MX Linux"), (r"antix", "antiX"), (r"deepin", "Deepin"), (r"q4os", "Q4OS"),
    (r"proxmox ?(ve|backup|mail)?|proxmox", "Proxmox {0}"), (r"truenas ?(scale|core)?|truenas", "TrueNAS {0}"),
    (r"opnsense", "OPNsense"), (r"pfsense", "pfSense"), (r"freebsd", "FreeBSD"), (r"openbsd", "OpenBSD"),
    (r"netbsd", "NetBSD"), (r"haiku", "Haiku"), (r"reactos", "ReactOS"), (r"tiny ?core|tinycore", "Tiny Core"),
    (r"clonezilla", "Clonezilla"), (r"rescuezilla", "Rescuezilla"), (r"gparted ?(live)?|gparted", "GParted Live"),
    (r"system ?rescue(cd)?|systemrescue", "SystemRescue"), (r"mt86plus|memtest ?86\+?|memtest", "Memtest86+"),
    (r"acronis ?(?:true ?image|cyber ?protect)?", "Acronis True Image"), (r"ultimate ?boot ?cd|ubcd", "Ultimate Boot CD"),
    (r"super ?grub ?2?(?: ?disk)?|supergrub2?(?:disk)?", "Super GRUB2"), (r"dban", "DBAN"), (r"netboot ?xyz", "netboot.xyz"),
    (r"vmware ?(?:vmvisor|esxi|vsphere)|vmvisor|esxi|vmware ?vsphere", "VMware ESXi"),
    (r"hiren'?s? ?(?:boot ?cd)? ?(?:pe)?|hbcd", "Hiren's BootCD PE"), (r"sergei ?strelec|strelec", "Sergei Strelec"),
    (r"medicat", "Medicat"), (r"puppy ?(linux)?|puppy", "Puppy Linux"), (r"bodhi", "Bodhi Linux"),
    (r"solus", "Solus"), (r"nobara", "Nobara"), (r"bazzite", "Bazzite"), (r"steamos", "SteamOS"),
    (r"chimera", "Chimera"), (r"qubes", "Qubes OS"), (r"whonix", "Whonix"), (r"vyos", "VyOS"),
    (r"xcp ?ng|xcp-ng", "XCP-ng"),
]
WIN_VER = {"11": "11", "10": "10", "8.1": "8.1", "81": "8.1", "8": "8", "7": "7", "xp": "XP", "vista": "Vista"}


def _title(w):
    return EDITIONS.get(w.lower(), w[:1].upper() + w[1:])


def _tokens(stem):
    s = stem
    s = re.sub(r"(?i)x86[_\-]64", "x64", s)
    s = re.sub(r"(?i)pop[!_\-]*os", "pop os", s)
    s = re.sub(r"(?i)(\d+)[_\-]bit", r"\1bit", s)
    s = re.sub(r"(?i)(windows)(\d)", r"\1 \2", s)           # Windows11 -> Windows 11
    s = re.sub(r"(?i)(?<![a-z])(win)(\d{1,2})(?!\d)", r"\1 \2", s)  # Win10 -> Win 10
    s = re.sub(r"(?i)(?<![0-9a-z])(\d{2}h\d)(?![0-9a-z])", r" \1 ", s)             # glue-proof 22H2
    s = re.sub(r"(?<=[A-Za-z])\.|\.(?=[A-Za-z])", " ", s)                     # Windows.XP.SP3 -> Windows XP SP3
    s = re.sub(r"[\s_\-\[\]\(\)\{\},+]+", " ", s).strip()
    return [t for t in s.split(" ") if t]


def _is_junk(t):
    tl = t.lower()
    if ARCH_RE.match(tl) or tl in NOISE:
        return True
    if re.fullmatch(r"[0-9a-f]{8,}", tl):                    # hashes
        return True
    if re.fullmatch(r"\d{6,8}", tl):                         # dates / builds like 240113
        return True
    if re.fullmatch(r"x\d{2}-?\d{4,6}", tl):                 # X23-12345
        return True
    if re.fullmatch(r"(linux\d{2,3}|\d+\.\d+\.\d+\.\d+)", tl):
        return True
    return False


def _compose(name, edition, version, order):
    """three tab separated fields: name, version, edition (the menu shows them as columns)"""
    return "\t".join((name, version or "", " ".join(edition or [])))


def _parse_raw(filename, order="name version edition"):
    """'Windows11_Client_x64_26h6.iso' -> 'Windows 11 26H6'"""
    base = os.path.basename(filename.replace("\\", "/"))
    stem = base
    low = stem.lower()
    for e in EXTS:
        if low.endswith(e):
            stem = stem[: -len(e)]
            break
    toks = _tokens(stem)
    if not toks:
        return base
    lows = [t.lower() for t in toks]

    # ---------- Windows
    wi = next((i for i, t in enumerate(lows) if t in ("windows", "win")), None)
    if wi is not None:
        window = lows[wi + 1: wi + 5]
        srv = "server" in window[:1] or (window[:1] == ["server"])
        if srv:
            yr = next((t for t in lows[wi + 2: wi + 6] if re.fullmatch(r"20\d\d(r2)?", t)), None)
            name = "Windows Server" + (" " + yr.upper() if yr else "")
        else:
            wv = next((t for t in window if t in WIN_VER), None)
            if wv:
                name = "Windows " + WIN_VER[wv]
            else:
                name = None
        if name:
            edition, feature = [], None
            for t in toks[wi + 1:]:
                tl = t.lower()
                if FEATURE_RE.match(tl):
                    feature = t.upper()
                elif tl in ("pro", "home", "enterprise", "education", "ltsc", "ltsb", "iot", "datacenter", "standard", "ultimate",
                            "professional", "starter"):
                    d = EDITIONS[tl]
                    if d not in edition:
                        edition.append(d)
                elif re.fullmatch(r"sp\d", tl) and tl.upper() not in edition:
                    edition.append(tl.upper())
            if not feature and not srv:
                m = next((t for t in lows if re.fullmatch(r"(1[0-9]{3}|2[0-9]h[12])", t) and t not in WIN_VER), None)
                if m and re.fullmatch(r"1[5-9]\d\d", m):
                    feature = m
                ltsc = next((t for t in lows if re.fullmatch(r"20(15|16|19|21|24)", t)), None)
                if ltsc and "ltsc" in lows:
                    feature = ltsc
            if not feature and not srv:                        # 26300_9457 -> 26300.9457
                b = next((i for i, t in enumerate(lows) if re.fullmatch(r"[12]\d{4}", t)), None)
                if b is not None:
                    rev = lows[b + 1] if b + 1 < len(lows) and re.fullmatch(r"\d{1,5}", lows[b + 1]) else None
                    feature = lows[b] + ("." + rev if rev else "")
                    if "client" in lows and not edition:
                        edition.append("Client")
            return _compose(name, edition[:2], feature, order)

    # ---------- known distributions
    joined = " ".join(lows)
    for rx, canon in DISTROS:
        m = re.match(r"(?:^|.*?\b)(" + rx + r")(?=\b|\d|$)", joined)
        if not m or m.start(1) > 6 and not re.match(r"^[\w\s]{0,6}$", joined[: m.start(1)]):
            continue
        used = m.group(1)
        grp = None
        mm = re.match(rx, used)
        if mm and mm.groups():
            grp = next((g for g in mm.groups() if g), None)
        if "{0}" in canon:
            canon = canon.format((grp or "").strip()).strip()
            canon = " ".join(w if w.isupper() else w.capitalize() if w.islower() and canon.split()[0] != w else w
                             for w in canon.split())
            canon = canon.replace("Ve", "VE").replace("Opensuse", "openSUSE").replace("Scale", "SCALE").replace("Core", "CORE") if canon.startswith(("Proxmox", "TrueNAS", "openSUSE")) else canon
        rest = joined[m.end(1):].split()
        rest_orig = toks[len(joined[: m.end(1)].split()) - (1 if joined[: m.end(1)].endswith(" ") else 0):]
        # use tokens after the consumed words
        consumed = len(joined[: m.end(1)].split())
        rest = toks[consumed:]
        version, edition = None, []
        glued = re.match(r"\d+(?:\.\d+)*", joined[m.end(1):])           # UBCD534, debian12
        if glued:
            version = glued.group(0)
            if canon == "Ultimate Boot CD" and re.fullmatch(r"\d{3}", version):
                version = ".".join(version)
        if canon == "Oracle Linux":                                        # OracleLinux-R9-U3 -> 9.3
            rr = next((re.fullmatch(r"r(\d+)", t.lower()).group(1) for t in rest if re.fullmatch(r"r\d+", t.lower())), None)
            uu = next((re.fullmatch(r"u(\d+)", t.lower()).group(1) for t in rest if re.fullmatch(r"u\d+", t.lower())), None)
            if rr:
                version = rr + ("." + uu if uu else "")
        for t in rest:
            tl = t.lower()
            if _is_junk(t):
                continue
            if version is None and VERSION_RE.match(tl):
                version = VERSION_RE.match(tl).group(1)
                continue
            if FEATURE_RE.match(tl) and version is None:
                version = t.upper()
                continue
            if tl in EDITIONS and EDITIONS[tl] not in edition:
                edition.append(EDITIONS[tl])
        if "Live" in edition and len(edition) > 1:
            edition.remove("Live")
        if canon in ("Tails",) or "Live" in canon:
            edition = [e for e in edition if e != "Live"]
        return _compose(canon, edition[:2], version, order)

    # ---------- generic fallback: keep leading words, first version
    name_parts, version, edition = [], None, []
    for t in toks:
        tl = t.lower()
        if _is_junk(t):
            continue
        if VERSION_RE.match(tl) or FEATURE_RE.match(tl):
            if version is None:
                version = VERSION_RE.match(tl).group(1) if VERSION_RE.match(tl) else t.upper()
            continue
        if tl in EDITIONS and name_parts:
            if EDITIONS[tl] not in edition:
                edition.append(EDITIONS[tl])
            continue
        if version is None and not edition and len(name_parts) < 4:
            name_parts.append(t if (t.isupper() or any(c.isupper() for c in t[1:])) else t[:1].upper() + t[1:])
    name = " ".join(name_parts) or stem
    return _compose(name, edition[:2], version, order)


def arch_of(filename):
    f = filename.lower()
    if re.search(r"arm64|aarch64", f):
        return "ARM64"
    if re.search(r"x86_64|x64|amd64|64bit|win64", f):
        return "x64"
    if re.search(r"i[3-6]86|x86|32bit|win32", f):
        return "x86"
    return ""


TESTS = [
    ("Windows11_Client_x64_26h6.iso", "Windows 11 26H6"),
    ("Win11_24H2_English_x64.iso", "Windows 11 24H2"),
    ("Windows11_Client_x64_en-gb_26300_9457.iso", "Windows 11 26300.9457 Client"),
    ("Win10_22H2_English_x64v1.iso", "Windows 10 22H2"),
    ("en-us_windows_11_consumer_editions_version_24h2_x64_dvd_abc123.iso", "Windows 11 24H2"),
    ("Windows_Server_2022_x64.iso", "Windows Server 2022"),
    ("SW_DVD9_Win_Pro_10_22H2_64BIT_English_Pro_Ent_EDU_N_MLF_X23-12345.ISO", "Windows 10 22H2 Pro"),
    ("ubuntu-24.04.1-desktop-amd64.iso", "Ubuntu 24.04.1 Desktop"),
    ("ubuntu-22.04.3-live-server-amd64.iso", "Ubuntu 22.04.3 Server"),
    ("Fedora-Workstation-Live-x86_64-40-1.14.iso", "Fedora 40 Workstation"),
    ("archlinux-2025.01.01-x86_64.iso", "Arch Linux 2025.01.01"),
    ("debian-12.5.0-amd64-netinst.iso", "Debian 12.5.0 Netinst"),
    ("kali-linux-2024.1-installer-amd64.iso", "Kali Linux 2024.1 Installer"),
    ("kali-linux-2024.1-live-amd64.iso", "Kali Linux 2024.1 Live"),
    ("linuxmint-21.3-cinnamon-64bit.iso", "Linux Mint 21.3 Cinnamon"),
    ("clonezilla-live-3.1.2-9-amd64.iso", "Clonezilla Live 3.1.2-9"),
    ("proxmox-ve_8.2-1.iso", "Proxmox VE 8.2"),
    ("pop-os_22.04_amd64_intel_21.iso", "Pop!_OS 22.04"),
    ("manjaro-kde-23.1.3-240113-linux66.iso", "Manjaro 23.1.3 KDE"),
    ("rocky-9.3-x86_64-dvd.iso", "Rocky Linux 9.3"),
    ("AlmaLinux-9.3-x86_64-dvd.iso", "AlmaLinux 9.3"),
    ("CentOS-Stream-9-latest-x86_64-dvd1.iso", "CentOS Stream 9"),
    ("Zorin-OS-17-Core-64-bit.iso", "Zorin OS 17 Core"),
    ("openSUSE-Tumbleweed-DVD-x86_64-Snapshot20240101.iso", "openSUSE Tumbleweed"),
    ("Tails-amd64-6.0.img", "Tails 6.0"),
    ("gparted-live-1.5.0-6-amd64.iso", "GParted Live 1.5.0-6"),
    ("TrueNAS-SCALE-24.04.0.iso", "TrueNAS SCALE 24.04.0"),
    ("Windows.XP.SP3.iso", "Windows XP SP3"),
    ("en_windows_7_ultimate_with_sp1_x64_dvd_u_677332.iso", "Windows 7 Ultimate SP1"),
    ("en-us_windows_10_enterprise_ltsc_2021_x64_dvd_d289cf96.iso", "Windows 10 2021 Enterprise LTSC"),
    ("SW_DVD9_Win_Server_STD_CORE_2019_64Bit_English_DC_STD_MLF_X21-96581.ISO", "Windows Server 2019"),
    ("Win8.1_English_x64.iso", "Windows 8.1"),
    ("hirenpe.iso", "Hiren's BootCD PE"),
    ("HBCD_PE_x64.iso", "Hiren's BootCD PE"),
    ("Hirens.BootCD.PE.x64.iso", "Hiren's BootCD PE"),
    ("Strelec WinPE 11.iso", "Sergei Strelec 11 WinPE"),
    ("SergeiStrelec_x64_v2024.04.iso", "Sergei Strelec 2024.04"),
    ("MediCat_USB_v21.12.img", "Medicat 21.12"),
    ("mt86plus_7.00_64.iso", "Memtest86+ 7.00"),
    ("memtest86+-7.00.iso", "Memtest86+ 7.00"),
    ("dban-2.3.0_i586.iso", "DBAN 2.3.0"),
    ("Acronis_True_Image_2021.iso", "Acronis True Image 2021"),
    ("UBCD534.iso", "Ultimate Boot CD 5.3.4"),
    ("ultimate-boot-cd-5.3.8.iso", "Ultimate Boot CD 5.3.8"),
    ("supergrub2-classic-2.06s3-multiarch-CD.iso", "Super Grub2 Disk 2.06s3"),
    ("OracleLinux-R9-U3-x86_64-dvd.iso", "Oracle Linux 9.3"),
    ("AOMEI.PE.Builder.iso", "AOMEI PE Builder"),
    ("rescuezilla-2.4.2-64bit.jammy.iso", "Rescuezilla 2.4.2"),
    ("SystemRescue-11.00-amd64.iso", "SystemRescue 11.00"),
    ("EndeavourOS_Gemini-2024.04.20.iso", "EndeavourOS 2024.04.20"),
    ("elementaryos-7.1-stable.20231129rc.iso", "elementary OS 7.1"),
    ("FreeBSD-14.0-RELEASE-amd64-dvd1.iso", "FreeBSD 14.0"),
    ("pfSense-CE-2.7.2-RELEASE-amd64.iso", "pfSense 2.7.2"),
    ("linuxmint-22-cinnamon-64bit.iso", "Linux Mint 22 Cinnamon"),
    ("Ubuntu.24.04.iso", "Ubuntu 24.04"),
]


def selftest():
    bad = 0
    for src, want in TESTS:
        got = parse_name(src)
        ok = got == want
        bad += (not ok)
        print(("ok   " if ok else "FAIL ") + f"{src}  ->  {got}" + ("" if ok else f"   (want {want})"))
    print(f"{len(TESTS) - bad}/{len(TESTS)} passed")
    return bad


# ------------------------------------------------------------------ organize (sort files into folders)
OS_ROOTS = {"iso", "isos", "os", "operating systems", "operating system"}      # folders that hold operating systems
TOOL_ROOTS = {"tools", "tool"}                                                 # folders that hold tools
FOLDERS = {   # category -> physical folder name created on the USB
    "os": {"Linux": "Linux", "Windows": "Windows", "BSD": "BSD", "Other": "Other"},
    "tools": {"Live OS": "Live OS", "Applications": "Applications", "Other": "Other"},
}
LABELS = {    # lowercase folder name -> the name the boot menu shows (menu_alias "dir")
    "os": {"": "Operating Systems", "linux": "Linux", "windows": "Windows", "bsd": "BSD", "other": "Other"},
    "tools": {"": "Tools", "live os": "Live OS", "liveos": "Live OS", "live-os": "Live OS", "live_os": "Live OS",
              "applications": "Applications", "apps": "Applications", "other": "Other"},
}

_BSD = r"freebsd|openbsd|netbsd|ghostbsd|midnightbsd|hardenedbsd|dragonfly|pfsense|opnsense|truenas core"
_WIN = r"(?:^| )(?:windows|win ?(?:xp|vista|7|8|81|10|11)|server ?20\d\d|ltsc|ltsb)(?: |$)"
_OTHER_OS = r"haiku|reactos|esxi|vmware|xcp ?ng|macos|mac os|hackintosh|opencore|solaris|illumos|openindiana|minix|kolibri|menuet"
_LINUX_EXTRA = (r"pclinuxos|mageia|openmandriva|kde neon|peppermint|sparky|nitrux|rebornos|artix|blackarch|backbox|"
                r"pentoo|devuan|trisquel|pureos|sabayon|calculate|rosa|altlinux|vanilla os|endless|clear linux|athena|"
                r"cachyos|mint|rhel|fedora|ubuntu|debian|suse|arch|redhat")
_APPS = (r"clonezilla|rescuezilla|gparted|memtest|dban|shredos|nwipe|macrium|acronis|aomei|minitool|easeus|"
         r"partition ?(?:wizard|magic|guru)|parted ?magic|victoria|hdat2|mhdd|diskgenius|veeam|netboot|ipxe|refind|"
         r"super ?grub|boot ?repair|offline ?nt|ntpasswd|kon ?boot|passware|freedos|firmware|bios|ultimate ?boot|ubcd|"
         r"rufus|ventoy|ghost(?! ?bsd)")
_LIVE = (r"hiren|hbcd|strelec|medicat|win ?pe|(?:^| )pe(?: |$)|gandalf|tails|system ?rescue|puppy|kali|parrot|"
         r"tiny ?core|slax|porteus|knoppix|grml|antix|live|rescue|recovery")


def _norm(name):
    """'Hiren's_BootCD-PE_x64.iso' -> 'hirens bootcd pe x64'"""
    base = os.path.basename(name.replace("\\", "/"))
    low = base.lower()
    for e in EXTS:
        if low.endswith(e):
            base = base[: -len(e)]
            break
    return re.sub(r"[^a-z0-9]+", " ", base.lower().replace("'", "")).strip()


def classify_tool(name):
    """-> 'Applications' | 'Live OS' | 'Other'"""
    n = _norm(name)
    if any(re.search(key, name, re.I) for key, _label, _v in TOOL_NAMES):      # rescue tools boot: not applications
        return "Live OS"
    if re.search(_APPS, n):
        return "Applications"
    if re.search(_LIVE, n):
        return "Live OS"
    return "Other"


def classify_os(name):
    """-> 'Windows' | 'Linux' | 'BSD' | 'Other'"""
    n = _norm(name)
    if re.search(_BSD, n):
        return "BSD"
    if re.search(_WIN, n) or parse_name(name).startswith("Windows"):
        return "Windows"
    if re.search(_OTHER_OS, n):
        return "Other"
    if re.search(_APPS, n) or re.search(r"hiren|hbcd|strelec|medicat|win ?pe", n):      # a tool in the OS folder
        return "Other"
    for rx, _canon in DISTROS:
        if re.search(r"(?:^| )(?:" + rx + r")", n):
            return "Linux"
    if re.search(r"linux|gnu", n) or re.search(r"(?:^| )(?:" + _LINUX_EXTRA + r")", n):
        return "Linux"
    return "Other"


def classify(name, kind):
    return classify_os(name) if kind == "os" else classify_tool(name)


def root_dirs(root):
    """{'os': 'ISO', 'tools': 'Tools'} - the real folder names found on the USB (any letter case)"""
    out = {}
    for d in sorted(os.listdir(root)):
        if not os.path.isdir(os.path.join(root, d)):
            continue
        k = d.lower()
        if k in OS_ROOTS:
            out.setdefault("os", d)
        elif k in TOOL_ROOTS:
            out.setdefault("tools", d)
    return out


def folder_label(parts):
    """['ISO', 'Linux'] -> 'Linux'; ['ISO'] -> 'Operating Systems'; unknown folder -> None"""
    if not parts:
        return None
    top = parts[0].lower()
    kind = "os" if top in OS_ROOTS else "tools" if top in TOOL_ROOTS else None
    if not kind or len(parts) > 2:
        return None
    return LABELS[kind].get("" if len(parts) == 1 else parts[1].lower())


def _existing(base, name):
    """real folder name inside base that matches `name` ignoring letter case, else `name`"""
    try:
        for d in os.listdir(base):
            if d.lower() == name.lower() and os.path.isdir(os.path.join(base, d)):
                return d
    except OSError:
        pass
    return name


def plan_moves(root, ready=None):
    """[(old '/ISO/x.iso', new '/ISO/Linux/x.iso')] for loose files that sit directly in the OS / Tools folder.
    ready(path) -> bool lets the watcher skip files that are still being copied"""
    moves, seen = [], set()
    for kind, d in root_dirs(root).items():
        base = os.path.join(root, d)
        names = sorted(os.listdir(base))
        for f in names:
            if f in seen or f == HEADER or f.startswith(".") or not os.path.isfile(os.path.join(base, f)) or not f.lower().endswith(EXTS):
                continue
            if ready is not None and not ready(os.path.join(base, f)):
                seen.add(f)
                continue
            sub = _existing(base, FOLDERS[kind][classify(f, kind)])
            group = [f] + [x for x in names if x != f and x.lower().startswith(f.lower() + ".")]   # x.iso.sha256 ...
            for g in group:
                seen.add(g)
                moves.append((f"/{d}/{g}", f"/{d}/{sub}/{g}"))
    moves += misplaced_tools(root, ready)
    return moves


def misplaced_tools(root, ready=None):
    """rescue tools that an earlier version put in Tools/Applications or Tools/Other"""
    d = root_dirs(root).get("tools")
    if not d:
        return []
    base = os.path.join(root, d)
    live = _existing(base, FOLDERS["tools"]["Live OS"])
    moves = []
    for wrong in ("Applications", "Other"):
        sub = _existing(base, wrong)
        folder = os.path.join(base, sub)
        if not os.path.isdir(folder):
            continue
        names = sorted(os.listdir(folder))
        for f in names:
            if not f.lower().endswith((".iso", ".img")) or classify_tool(f) != "Live OS":
                continue
            if not any(re.search(key, f, re.I) for key, _label, _v in TOOL_NAMES):
                continue
            if os.path.exists(os.path.join(base, live, f)) or (ready and not ready(os.path.join(folder, f))):
                continue
            for g in [f] + [x for x in names if x.lower().startswith(f.lower() + ".")]:
                moves.append((f"/{d}/{sub}/{g}", f"/{d}/{live}/{g}"))
    return moves


def _remap(obj, mapping):
    """replace every string that equals an old path (any letter case) - ventoy.json keeps working after a move"""
    if isinstance(obj, str):
        return mapping.get(obj.lower(), obj)
    if isinstance(obj, list):
        return [_remap(x, mapping) for x in obj]
    if isinstance(obj, dict):
        return {k: _remap(v, mapping) for k, v in obj.items()}
    return obj


def _load_state(path):
    try:
        data = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return {"image": [], "dir": []}
    if isinstance(data, list):                      # older versions stored only the image list
        return {"image": data, "dir": []}
    return {"image": data.get("image", []), "dir": data.get("dir", [])}


# rescue tools: (file name contains, menu name, version pattern)
TOOL_NAMES = (
    (r"hbcd[ _-]?pe|hiren", "Hiren's BootCD PE", r"(\d+\.\d+(?:\.\d+)?)"),
    (r"system[ _-]?rescue", "SystemRescue", r"(\d+\.\d+)"),
    (r"boot[ _-]?repair", "Boot Repair Disk", None),
    (r"rescuezilla", "Rescuezilla", r"(\d+\.\d+(?:\.\d+)?)"),
    (r"memtest86|mt86plus", "Memtest86+", r"(?<![\d])(\d+\.\d+)"),
    (r"gparted", "GParted Live", r"(\d+(?:\.\d+)+(?:-\d+)?)"),
    (r"clonezilla", "Clonezilla Live", r"(\d+(?:\.\d+)+(?:-\d+)?|\d{8})"),
    (r"shredos", "ShredOS", r"(\d{4}\.\d+(?:_\d+)?)"),
    (r"super[ _-]?grub", "Super Grub2 Disk", r"(2\.\d+s\d+)"),
)


def parse_parts(filename):
    """(name, version, edition); any of the last two may be empty"""
    base = os.path.splitext(os.path.basename(filename))[0]
    for key, name, version in TOOL_NAMES:
        if re.search(key, base, re.I):
            v = re.search(version, base) if version else None
            return name, v[1] if v else "", ""
    f = _parse_raw(filename).split("\t")
    return tuple((f + ["", ""])[:3])


def parse_name(filename, order="name version edition"):
    """plain one-line name, used for file names: 'Windows 11 24H2 Pro'"""
    name, version, edition = parse_parts(filename)
    got = {"version": version, "edition": edition}
    return " ".join(x for x in [name] + [got.get(k, "") for k in order.split()[1:]] if x)


OS_BADGES = ("windows", "ubuntu", "fedora", "arch", "bazzite", "mint", "debian", "kali", "manjaro", "opensuse",
             "pop", "rocky", "alma", "mx", "zorin", "endeavouros", "clonezilla", "gparted", "hiren", "linux")


def os_of(name):
    n = name.lower()
    for key, words in [(k, (k,)) for k in OS_BADGES if k not in ("arch", "pop", "mx", "linux")] + [
            ("arch", ("arch linux",)), ("pop", ("pop!", "pop os", "pop_os")), ("mx", ("mx linux",))]:
        if any(w in n for w in words):
            return key
    return "linux"


NOT_APP_ICONS = {"active", "bin", "boot", "c", "cancel", "cfg", "check", "cmd", "copy", "crt", "dir", "doc", "file", "fm",
                 "go-previous", "help", "img", "info", "lang", "lua", "mem", "mod", "mode_text", "mp3", "mp4", "net", "os",
                 "part", "pass", "pf2", "png", "py", "rename", "screen", "search", "select", "settings", "sh", "sort",
                 "space", "strcase", "terminal", "trash", "txt", "vhd", "wim", "header"}
ICON_ALIASES = (("hiren", "hirens"), ("gparted", "gparted"), ("clonezilla", "clonezilla"), ("supergrub", "supergrub"),
                ("windows11", "windows11"), ("windows10", "windows10"), ("windows8", "windows8"), ("windows", "windows"),
                ("hiren", "boot_windows"), ("macos", "macOS"), ("gparted", "partitions"), ("clonezilla", "backup"),
                ("memtest", "memtest86"), ("partedmagic", "partedmagic"))


def icon_for(name, stems, filename=""):
    """file name (without .png) in ventoy/versora-icons that fits a parsed OS / app name; drop in
    <name>.png (for example linuxmint.png) and a matching ISO uses it at the next run"""
    words = set(re.findall(r"[a-z0-9]+", name.lower()))
    n = re.sub(r"[^a-z0-9]", "", name.lower())
    for word, icon in ICON_ALIASES:
        if word in n and icon in stems:
            return icon
    for text in (name, filename):
        n = re.sub(r"[^a-z0-9]", "", text.lower())
        hits = []
        for stem in stems:
            key = re.sub(r"[^a-z0-9]", "", stem.lower())
            if stem in NOT_APP_ICONS or stem.startswith(("debug_", "vtoy", "iso", "power_")) or len(key) < 2:
                continue
            if (len(key) >= 4 and key in n) or key in words:
                hits.append(stem)
        if hits:
            return max(hits, key=lambda h: (h.lower() not in ("linux", "windows"), len(h)))     # the distro beats "linux"
    return "linux" if os_of(name) != "windows" and "linux" in stems else "iso"


ICON_HEADING = base64.b64decode(              # the word ICON, shown above the icon column
    "iVBORw0KGgoAAAANSUhEUgAAAEgAAABICAYAAABV7bNHAAADy0lEQVR42u2YS4wWRRCAP1firi4GQow8hBgNuhxgA0EMBiLy8GyMK1kTTZqDIgbEEOyEpL31hVYUIyB7on0gGMHgycRHiEExUbM+loPRNSbs6k0Befy8dD1Yf9L5MzP8M/7Lz6G+y3RPV/X01FRX1xQoiqIoiqIoiqIoiqIoiqIoiqIoiqIoxVyXddOH2A/sa3KOnc6a9UUCPsRHgH5gETAVOAOMAl8Cbztrjhbo3ghsAB4FZgM3iO6HwMvOmuMZOnOBoeTW086agQy52cDP0t3grNnRKNMxntb3IU7zIR4BDgB9wO1AF3ALMB9YB3whC83SnwF8C2wF7gEmAzcBdwMbgSEf4qomlrK26jtMyLrprNkP7E8Wuli+NsDzzpqXmjDOFOAwMAf4G3gV2AMMAxOBB4BNwH05+h3AIaAHuARsAd4EasBK4HVgOnDAh9ib5UkJC3yI9zprvmqJgVrENjHOGLDaWfN+MnZeXuwgsFkM2Mhq2ZIAW5w125KxD3yII8DXwCTgBeDJnHWcBbrFi0obqGOctlYPYKS7t8E4qaeOOWtedNb8mjG8Rq6ngV0ZuoPAJ9J9zIfYmbOc+k7o9yFOuiYMlBgHYEcFA3cBy6T7ubOmliP6sVy7gftzZL4BBiV2PXGtGGilXE/KNihLD1D3iKECuR+S9rwCuYGqwbpjHLbXBKBXuj86a/6pME16qv1WIPd7jk4j78hWnetDXNJuD5qSfP3RinNMTtonC+RO5Og0xqszwN56TtRuA6WB8FzFObqT9oUCuXRs4hXmrG+zPklB2hqD6oy1MsP/P89y1nwnx3xXwyFy1Q10KscTynA2aXcWyHXm6FzJi55qp4H+BC5Ke2bFOZqKLSViVZoTnQJ6fIjL22IgZ83l5GieI78MZRlO2rcVyM3I0clb2zngrTJH/njFoMPJF15UQf+nxAuL8pvepD3U5Nz1bfYwcGu7DPRG0n6mghfWgM+ku1RKHlmsSk7LI03OfQw4KmWTNW0xkCziXek+7kN8qCCx3OxDvCNjKMr15qzcxYc4H3hQuvucNedLLHF3/R+unX/zz8r2ulP+3LfLS/8ip9syKXcskbJGVkDdBCwEtvoQkfhRA1bIS14P/AX4kmt7D9guSW35fKNVFUUf4izgYBNx6C5nzXCG/kzgUymQZXEa6HPWfNSgl1YU1zlrdmfM/QrwXHLr6lcUnTUjwGJx5UPAiGS/fwDfS9FraZZxRH8UWCDFskE5omv8VyZ9DZjXaJwSDKAoiqIoiqIoiqIoiqIoiqIoiqIoiqK0gH8BLXMSJVX+eboAAAAASUVORK5CYII=")
OLD_BADGES = {"015477cd25bd8b1cd80ef6aff9e8d652", "0df92ec6099e95011c02b46e3bf7983d", "1f6aab2b2b7add15754e7158797b3c76", "37e1f62713c3c3826e404255fd434d14", "47982be0292f65856de4397a66f28425", "48fe7b02a2d43465571f08fb579c3e6f", "49750ce21d1e2037f002f13c4ea931a7", "573af4b54b12237157b94264feb55f17", "61451c75faea867e2e367c7682a070c1", "69d8953554da3600e4ee640d4a90ce80", "891f2952d741fe4dfab33593b17086d0", "8fc82d7b0055605aa9d63243f2572241", "8fce10e80f2b1f4702f3511a96bd87d0", "902d3e6d6799a9797fd347fe77202df9", "a77417190d9469a1e32f3dc95d99aa10", "b1c04275fbd271d53ef86e39ecc28010", "b3771cd485b3ed6780554fdb9124c5fb", "c10bb7a0c9c6d0bb37f56f6d79ef57e3", "d133c97254477680dcfdd61848b4d7bf", "d612b4433fab7a36a8c372aff0b08e52"}


def install_icons(root, images, originals):
    """put the icons in use into every theme as icons/vs-<name>.png, return Ventoy menu_class entries"""
    vdir = os.path.join(root, "ventoy")
    src = os.path.join(vdir, "versora-icons")
    for f in glob.glob(os.path.join(src, "*.png")):          # letter badges and blank heading of earlier versions
        with open(f, "rb") as h:
            old = hashlib.md5(h.read()).hexdigest() in OLD_BADGES
        if old or os.path.basename(f) == "header.png":
            _remove(f)
    stems = {os.path.basename(p)[:-4] for p in glob.glob(os.path.join(src, "*.png"))}
    if not stems:
        return []
    out = []
    for path, _size in images:
        stem = os.path.splitext(os.path.basename(path))[0]
        orig = originals.get(path.lower(), path)
        out.append({"key": stem, "class": "vs-" + icon_for(parse_name(orig), stems, os.path.basename(orig))})
    used = {e["class"][3:] for e in out}
    for icons in glob.glob(os.path.join(vdir, "themes", "versora-*", "icons")):
        for old in glob.glob(os.path.join(icons, "vs-*.png")):
            _remove(old)
        for name in used & stems:
            shutil.copyfile(os.path.join(src, name + ".png"), os.path.join(icons, f"vs-{name}.png"))
        with open(os.path.join(icons, "vs-header.png"), "wb") as h:
            h.write(ICON_HEADING)
    return sorted(out, key=lambda e: -len(e["key"]))


ENV_FILE = "versora-env"      # GRUB environment block: the theme picked in the boot menu


def reset_env(vdir, keep=True):
    """the boot menu can only overwrite an existing file, so create it (4 KB, so NTFS keeps it outside the file table)"""
    f = os.path.join(vdir, ENV_FILE)
    if keep and os.path.exists(f):
        return
    head = b"# GRUB Environment Block\n"
    with open(f, "wb") as h:
        h.write(head + b"#" * (4096 - len(head)))


def fat_variants(entries):
    """FAT32 short names show up lower case in Ventoy (ISO -> iso): repeat those aliases with that spelling"""
    out = []
    for e in entries:
        p = e.get("image", "")
        parts = p.split("/")
        if len(parts) > 2 and parts[1].isupper() and len(parts[1]) <= 8:
            parts[1] = parts[1].lower()
            out.append(dict(e, image="/".join(parts)))
    return out


CHAR_PX = {"11": 7, "14": 8, "16": 10, "22": 13}
ROW_FONT = {"12": ("mono", "11", "monob"), "16": ("mono", "14", "monob"),
            "21": ("monol", "16", "monol"), "32": ("mono", "22", "monob")}


def table_themes(root, widths):
    """give every Versora theme a monospace row font and column headings above VERSION / EDITION / SIZE"""
    vdir = os.path.join(root, "ventoy")
    fonts = set()
    for tf in glob.glob(os.path.join(vdir, "themes", "versora-*", "theme.txt")):
        txt = open(tf, encoding="utf-8").read()
        char = 8
        for key, sel in (("item_font", False), ("selected_item_font", True)):
            m = re.search(r'(?m)^(\s*%s = )"(VS\w{3})(rowsel|row|monob|monol|mono) (?:Regular|Bold) (\d+)"' % key, txt)
            if not m:
                continue
            size = m[4] if m[3].startswith("row") else {"11": "12", "14": "16", "16": "21", "22": "32"}.get(m[4])
            if size not in ROW_FONT:
                continue
            kind, px, bold = ROW_FONT[size]
            kind = bold if sel else kind
            face = f'{m[2]}{kind} {"Bold" if kind == "monob" else "Regular"} {px}'
            txt = txt[:m.start()] + f'{m[1]}"{face}"' + txt[m.end():]
            fonts.add(f"/ventoy/themes/fonts/{m[2]}{kind}-{px}.pf2")
            char = CHAR_PX[px]
        txt = re.sub(r'(?m)^\+ label \{[^\n]*id = "vs_col_\w+"[^\n]*\}\n', "", txt)
        txt = re.sub(r'(?m)^\+ (?:label \{[^\n]*text = "NAME"|image \{[^\n]*"column-header\.png")[^\n]*\n', "", txt)
        open(tf, "w", encoding="utf-8", newline="\n").write(txt)
    return fonts


HEADER = "!header.vtoy"     # placeholder row for the column headings; ventoy_grub.cfg makes Enter do nothing on it
OLD_HEADER = "!header.iso"


def header_rows(root, images, widths):
    """put a heading row in every folder that lists images, return its menu_alias entries"""
    want = {p.rsplit("/", 1)[0] for p, _s in images}
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(".") and d.lower() not in ("ventoy", "system volume information", "$recycle.bin")]
        rel = os.path.relpath(dp, root).replace("\\", "/")
        if OLD_HEADER in fn:
            _remove(os.path.join(dp, OLD_HEADER))
        if HEADER in fn and ("" if rel == "." else "/" + rel) not in want:
            _remove(os.path.join(dp, HEADER))                     # folder has no images any more
    title = "".join(t.ljust(w) for t, w in zip(("NAME", "VERSION", "EDITION"), widths)) + "SIZE"
    out = []
    for d in sorted(want):
        f = os.path.join(root, d.lstrip("/"), HEADER)
        if not os.path.exists(f):
            with open(f, "wb") as h:
                h.write(bytes(65536))                               # Ventoy hides images under 32 KB
        out.append({"image": d + "/" + HEADER, "alias": title})
    return out


def load_names(root):
    """{new path (lower case): original file name} for files this tool renamed"""
    try:
        return json.load(open(os.path.join(root, "ventoy", "versora-names.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def plan_renames(root, ready=None):
    """[(old path, new path)] giving every .iso under ISO / Tools its parsed name. The size is left to the menu."""
    names, out, taken = load_names(root), [], set()
    for d in root_dirs(root).values():
        for dp, dn, fn in os.walk(os.path.join(root, d)):
            dn.sort()
            rel = "/" + os.path.relpath(dp, root).replace("\\", "/")
            for f in sorted(fn):
                stem, ext = os.path.splitext(f)
                if ext.lower() != ".iso" or f.startswith(".") or f == HEADER:
                    continue
                orig = names.get((rel + "/" + f).lower())
                base = parse_name(orig or f) if orig or ", " not in stem else stem.replace(",", "")
                clean = re.sub(r'[\\/:*?"<>|\[\]]+', " ", base).strip(" .")
                if not clean or clean.lower() == re.sub(r" \(\d+\)$", "", stem.lower()):
                    continue
                new, i = clean + ext.lower(), 2
                while os.path.exists(os.path.join(dp, new)) or (rel + "/" + new).lower() in taken:
                    new, i = f"{clean} ({i}){ext.lower()}", i + 1
                if ready is not None and not ready(os.path.join(dp, f)):
                    continue
                taken.add((rel + "/" + new).lower())
                for g in [f] + [x for x in fn if x.lower().startswith(f.lower() + ".")]:      # x.iso.sha256 ...
                    out.append((f"{rel}/{g}", f"{rel}/{new}{g[len(f):]}"))
    return out


def rename_isos(root, a):
    pairs = plan_renames(root, getattr(a, "ready", None))
    for old, new in pairs:
        print(f"  rename {old}  ->  {os.path.basename(new)}")
    if a.dry_run or not pairs:
        return 0
    vdir = os.path.join(root, "ventoy")
    log_f = os.path.join(vdir, "versora-organize-log.json")
    names, done = load_names(root), []
    for old, new in pairs:
        try:
            os.rename(os.path.join(root, old[1:]), os.path.join(root, new[1:]))
        except OSError as e:                                  # open in another program: try again next run
            print(f"  could not rename {old}: {e}")
            continue
        done.append([old, new])
        if new.lower().endswith(".iso"):
            names[new.lower()] = names.pop(old.lower(), os.path.basename(old))
    json.dump(names, open(os.path.join(vdir, "versora-names.json"), "w", encoding="utf-8"), indent=1)
    _after_move(root, done)
    _log_moves(log_f, done)
    print(f"renamed {len(done)} file(s)")
    return len(done)


def _after_move(root, done):
    """keep ventoy.json and the alias state pointing at the files after they moved"""
    vdir = os.path.join(root, "ventoy")
    mapping = {o.lower(): n for o, n in done}
    jf = os.path.join(vdir, "ventoy.json")
    if os.path.exists(jf):
        cfg = json.load(open(jf, encoding="utf-8-sig"))
        json.dump(_remap(cfg, mapping), open(jf, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
    state_f = os.path.join(vdir, "versora-aliases.json")
    if os.path.exists(state_f):
        st = _load_state(state_f)
        st["image"] = [mapping.get(x.lower(), x) for x in st["image"]]
        json.dump(st, open(state_f, "w"))


def _log_moves(log_f, done):
    """the log grows run after run, so --undo can go all the way back to the original names"""
    try:
        old = json.load(open(log_f, encoding="utf-8"))
    except (OSError, ValueError):
        old = []
    json.dump(old + done, open(log_f, "w", encoding="utf-8"), indent=1)


def organize(root, a):
    """sort loose images into sub-folders; returns the number of moved files"""
    vdir = os.path.join(root, "ventoy")
    log_f = os.path.join(vdir, "versora-organize-log.json")
    if getattr(a, "undo", False):
        return undo_organize(root, log_f, a)
    found = root_dirs(root)
    if not found:
        print("organize: no ISO or Tools folder found in", root, "- nothing to sort")
        return 0
    moves = plan_moves(root, getattr(a, "ready", None))
    todo = []
    for old, new in moves:
        src, dst = os.path.join(root, old[1:]), os.path.join(root, new[1:])
        if os.path.exists(dst):
            print(f"  skip (target exists): {new}")
            continue
        todo.append((old, new))
    for old, new in todo:
        print(f"  {old}  ->  {new}")
    print(f"organize: {len(todo)} file(s) to sort" + (" (dry run, nothing moved)" if a.dry_run else ""))
    if a.dry_run or not todo:
        return 0
    done = []
    for old, new in todo:
        src, dst = os.path.join(root, old[1:]), os.path.join(root, new[1:])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.move(src, dst)
        done.append([old, new])
    jf = os.path.join(vdir, "ventoy.json")
    if os.path.exists(jf):
        shutil.copy(jf, jf + ".bak")
    _after_move(root, done)
    names = load_names(root)
    if names:
        m = {o.lower(): n.lower() for o, n in done}
        json.dump({m.get(k, k): v for k, v in names.items()},
                  open(os.path.join(vdir, "versora-names.json"), "w", encoding="utf-8"), indent=1)
    _log_moves(log_f, done)
    print(f"organize: moved {len(done)} file(s). Undo with: versora.py organize {root} --undo")
    return len(done)


def undo_organize(root, log_f, a):
    if not os.path.exists(log_f):
        print("organize --undo: nothing to undo (no log found)")
        return 0
    done = json.load(open(log_f, encoding="utf-8"))
    where, back = {}, []                      # where: simulated location -> exists
    exists = lambda p: where.get(p, os.path.exists(os.path.join(root, p[1:])))
    for old, new in reversed(done):
        if exists(new) and not exists(old):
            back.append((os.path.join(root, new[1:]), os.path.join(root, old[1:]), old, new))
            where[new], where[old] = False, True
    for _s, _d, old, new in back:
        print(f"  {new}  ->  {old}")
    print(f"organize --undo: {len(back)} step(s) back" + (" (dry run)" if a.dry_run else ""))
    if a.dry_run:
        return 0
    mapping = {}
    for src, dst, old, new in back:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.move(src, dst)
        for k, v in mapping.items():
            if v.lower() == new.lower():
                mapping[k] = old
        mapping.setdefault(new.lower(), old)
    for src, _d, _o, _n in back:
        try:
            if os.listdir(os.path.dirname(src)) == [HEADER]:
                os.remove(os.path.join(os.path.dirname(src), HEADER))
            os.rmdir(os.path.dirname(src))          # only removes the folder when it is empty
        except OSError:
            pass
    names_f = os.path.join(root, "ventoy", "versora-names.json")
    if os.path.exists(names_f):
        os.remove(names_f)
    jf = os.path.join(root, "ventoy", "ventoy.json")
    if os.path.exists(jf) and mapping:
        cfg = json.load(open(jf, encoding="utf-8-sig"))
        json.dump(_remap(cfg, mapping), open(jf, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
    os.remove(log_f)
    print("turn AutoSync off before this, or it renames them again. Then: sync --keep-names")
    return len(back)


def dir_aliases(images):
    """menu_alias 'dir' entries for every folder with images in it that has a label (ISO -> Operating Systems ...)"""
    dirs = {}
    for path, _size in images:
        parts = path.strip("/").split("/")[:-1]
        for i in range(1, len(parts) + 1):
            dirs["/" + "/".join(parts[:i])] = parts[:i]
    out = []
    for d, parts in sorted(dirs.items()):
        label = folder_label(parts)
        if label:
            # Ventoy compares paths case-sensitively and a FAT stick can report "iso" for "ISO": add each spelling
            for v in dict.fromkeys([d, d.lower(), d.upper()]):
                out.append({"dir": v, "alias": label})
    return out


def prune_old_themes(troot, apply=True):
    """Older releases shipped versora-clay-v1.0.9, so every update added another copy of every theme. Keep ONE copy of each
    theme folder, with the plain name (versora-clay), and drop old per-resolution folders (versora-clay-1024x768).
    Returns the folder names that were (or would be) removed or renamed."""
    if not os.path.isdir(troot):
        return []
    names = set(os.listdir(troot))
    groups, done = {}, []
    for d in sorted(names):
        full = os.path.join(troot, d)
        if not os.path.isdir(full):
            continue
        if re.fullmatch(r"versora-[a-z]+-\d{3,4}x\d{3,4}(?:-v\d+(?:\.\d+)*)?", d):        # old per-resolution folders
            done.append(d)
            if apply:
                shutil.rmtree(full)
            continue
        m = re.fullmatch(r"(versora-[a-z]+(?:-compact|-large|-xlarge)?)-v(\d+(?:\.\d+)*)", d)
        if m:
            groups.setdefault(m.group(1), []).append((tuple(int(x) for x in m.group(2).split(".")), d))
    for base, items in groups.items():
        items.sort()
        if base in names:                          # the plain-named folder wins, every versioned copy goes
            old = [d for _v, d in items]
        else:                                      # keep the newest one, under the plain name
            old = [d for _v, d in items[:-1]]
            if apply:
                os.rename(os.path.join(troot, items[-1][1]), os.path.join(troot, base))
            done.append(items[-1][1] + " -> " + base)
        for d in old:
            done.append(d)
            if apply:
                shutil.rmtree(os.path.join(troot, d))
    return done


def theme_paths_ok(root, cfg):
    """every theme.txt that ventoy.json points at really exists"""
    for key in ("theme", "theme_legacy"):
        for f in _theme_files(cfg, key):
            if not os.path.exists(os.path.join(root, f.lstrip("/").replace("/", os.sep))):
                return False
    return True


# ------------------------------------------------------------------ sync
def _human(n):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB":
            return (f"{n:.0f} {u}" if u in ("B", "KB") else f"{n:.1f} {u}".replace(".0 ", " ") if n >= 100 * 1 and False else f"{n:.1f} {u}")
        n /= 1024


def _fstype(root):
    try:
        if os.name == "nt":
            import ctypes
            buf = ctypes.create_unicode_buffer(32)
            drv = os.path.splitdrive(os.path.abspath(root))[0] + "\\"
            ctypes.windll.kernel32.GetVolumeInformationW(drv, None, 0, None, None, None, buf, 32)
            return buf.value or "?"
        best = ("", "?")
        for line in open("/proc/mounts"):
            dev, mnt, fs = line.split()[:3]
            if os.path.abspath(root).startswith(mnt) and len(mnt) >= len(best[0]):
                best = (mnt, fs)
        return {"exfat": "exFAT", "vfat": "FAT32", "ntfs": "NTFS", "fuseblk": "NTFS"}.get(best[1], best[1])
    except Exception:
        return "?"


def scan_images(root):
    out = []
    for dp, dn, fn in os.walk(root):
        rel = os.path.relpath(dp, root).replace("\\", "/")
        if rel == ".":
            rel = ""
        dn[:] = [d for d in dn if not d.startswith(".") and d.lower() not in ("ventoy", "system volume information", "$recycle.bin")]
        for f in fn:
            if f.lower().endswith(EXTS) and not f.startswith("._") and f != HEADER:
                out.append(("/" + rel + "/" + f if rel else "/" + f, os.path.getsize(os.path.join(dp, f))))
    return sorted(out)


def build_aliases(images, order, with_size, names=None):
    """rows of [path, padded table text, size]: NAME  VERSION  EDITION  SIZE"""
    names = names or {}
    orig = lambda path: names.get(path.lower(), os.path.basename(path))
    cells = [list(parse_parts(orig(p))) for p, _s in images]
    seen = {}
    for i, c in enumerate(cells):
        seen.setdefault(tuple(c), []).append(i)
    for group in seen.values():
        if len(group) > 1:
            arches = {arch_of(orig(images[i][0])) for i in group}
            for n, i in enumerate(group):
                a = arch_of(orig(images[i][0]))
                cells[i][0] += f" {a}" if a and len(arches) > 1 else f" ({n + 1})"
    for i, (_p, size) in enumerate(images):
        name, version, edition = cells[i]
        cells[i] = [name, version or edition or "-", edition or version or "-"]
        cells[i] += [_human(size)] if with_size else []
    widths = build_aliases.widths = column_widths(cells)
    return [[p, "".join(c[k][:widths[k] - 2].ljust(widths[k]) for k in range(3)) + "".join(c[3:]), s]
            for (p, s), c in zip(images, cells)]


def column_widths(cells):
    return [min(max([len(t)] + [len(c[k]) for c in cells]) + 2, cap)
            for k, (t, cap) in enumerate((("NAME", 26), ("VERSION", 18), ("EDITION", 18)))]


def is_generated(e):
    """True for an alias this tool wrote earlier (any order, with or without size), even if the state file is lost"""
    path, alias = e.get("image"), e.get("alias", "")
    if not path:
        return False
    norm = lambda t: " ".join(w for w in re.sub(r"[\d.]+ (?:B|KB|MB|GB|TB)$", "", t).replace(",", " ").split() if w not in ("-", "\u00b7"))
    return norm(alias) in {norm(parse_name(path, o)) for o in ("name version edition", "name edition version")}


def update_theme_stats(tdir, used, free, total, nimg, fs):
    tf = os.path.join(tdir, "theme.txt")
    if not os.path.exists(tf):
        return False
    txt = open(tf, encoding="utf-8").read()

    def setlabel(txt, ident, value):
        value = value.replace("%", "%%").replace('"', "'")
        return re.sub(r'(id = "%s".*?text = ")[^"]*(")' % ident, lambda m: m.group(1) + value + m.group(2), txt, flags=re.S | re.M)

    pu = round(used * 100 / total) if total else 0
    vals = {"vs_used_pct": f"{pu}%", "vs_free_pct": f"{100 - pu}%", "vs_total_pct": "100%",
            "vs_used_val": _human(used), "vs_free_val": _human(free), "vs_total_val": _human(total),
            "vs_used_sub": f"{nimg} images", "vs_free_sub": fs, "vs_total_sub": "USB drive",
            "vs_count": f"{nimg} images"}
    for k, v in vals.items():
        txt = setlabel(txt, k, v)
    open(tf, "w", encoding="utf-8", newline="\n").write(txt)
    draw_rings(tdir, {"used": used / total if total else 0, "free": free / total if total else 0})
    return True


def draw_rings(tdir, fracs):
    try:
        from PIL import Image, ImageDraw, ImageFilter
    except ImportError:
        print("  (Pillow missing: ring arcs not drawn - pip install pillow)")
        return
    g = json.load(open(os.path.join(tdir, "ring.json")))
    r_ = g["ratio"]; S = 4
    w, h = [round(v * r_) for v in g["size"]]
    for kind, frac in fracs.items():
        col = g["color_" + kind]
        rgb = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5))
        big = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        cx, cy, rr, wd = g["cx"] * r_ * S, g["cy"] * r_ * S, g["r"] * r_ * S, g["width"] * r_ * S
        box = (cx - rr - wd / 2, cy - rr - wd / 2, cx + rr + wd / 2, cy + rr + wd / 2)
        d.arc(box, 0, 360, fill=rgb + (45,), width=int(wd))
        if frac > 0.002:
            d.arc(box, -90, -90 + 360 * min(frac, 1.0), fill=rgb + (255,), width=int(wd))
        arc = big.resize((w, h), Image.LANCZOS)
        glow = arc.filter(ImageFilter.GaussianBlur(w * 0.03))
        glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.45)))
        out = Image.alpha_composite(glow, arc)
        out.save(os.path.join(tdir, f"ring_{kind}.png"))


SYNCLOCK = os.path.join(os.path.expanduser("~"), ".versora-sync.lock")


def _remove(path):
    """delete a file; it is fine if it has already gone"""
    try:
        os.remove(path)
    except FileNotFoundError:
        pass


def sync(root, a):
    """one sync at a time on this PC: AutoSync and Versora-Update.bat must not rename and delete together"""
    f = _lock(SYNCLOCK)
    if f is None:
        print("another sync is running (AutoSync), waiting for it ...")
        while f is None:
            time.sleep(0.5)
            f = _lock(SYNCLOCK)
    try:
        _sync(root, a)
    finally:
        f.close()                                     # closing the file releases the lock


def _sync(root, a):
    vdir = os.path.join(root, "ventoy")
    if not os.path.isdir(vdir):
        sys.exit(f"no 'ventoy' folder in {root} - pass the USB data partition root")
    if not a.no_organize:
        organize(root, a)
        if not getattr(a, "keep_names", False):
            rename_isos(root, a)
    jf = os.path.join(vdir, "ventoy.json")
    cfg = json.load(open(jf, encoding="utf-8-sig")) if os.path.exists(jf) else {}
    state_f = os.path.join(vdir, "versora-aliases.json")
    mine = _load_state(state_f)
    mine_img, mine_dir = set(mine["image"]), set(mine["dir"])

    images = scan_images(root)
    rows = build_aliases(images, a.order, a.size, load_names(root))
    old_alias = cfg.get("menu_alias", [])
    manual = [e for e in old_alias if not (e.get("image") in mine_img or e.get("dir") in mine_dir or is_generated(e) or str(e.get("image", "")).endswith("/" + HEADER))]
    manual_paths = {e.get("image") for e in manual if "image" in e}
    manual_dirs = {e.get("dir") for e in manual if "dir" in e}
    gen_dirs = [e for e in dir_aliases(images) if e["dir"] not in manual_dirs]
    gen = [{"image": p, "alias": n} for p, n, _ in rows if p not in manual_paths]
    cfg["menu_alias"] = manual + gen_dirs + gen
    troot_ = os.path.join(vdir, "themes")
    removed = prune_old_themes(troot_, apply=not a.dry_run)
    for r in removed:
        print("  old theme folder " + ("would go: " if a.dry_run else "removed: ") + r)
    if cfg.get("theme") and not a.dry_run and not theme_paths_ok(root, cfg):        # the folders they pointed at are gone
        prefs1 = load_prefs(vdir)
        files = _theme_files(cfg)
        names1 = [n for n in (_theme_of(f) for f in files) if n] or ["all"]
        variant1 = prefs1.get("variant") or (_variant_of(files[0]) if files else "standard")
        blocks, _ = make_theme_blocks(troot_, names1 if names1 != ["all"] else ["all"], variant1, prefs1.get("theme") or "clay")
        cfg.update(blocks)
        apply_prefs(cfg, {k: v for k, v in prefs1.items() if k not in ("theme", "variant")}, troot_)
        print("theme paths refreshed")
    if "theme" not in cfg and scan_themes(troot_):                  # fresh USB: all themes, no manual ventoy.json needed
        prefs0 = load_prefs(vdir)
        blocks, _ = make_theme_blocks(troot_, ["all"], prefs0.get("variant") or "standard", prefs0.get("theme") or "clay")
        cfg.update(blocks)
        print("fresh USB: theme settings written (all themes, clay first)")
    ensure_tree(cfg)
    want = load_prefs(vdir).get("theme")                            # the saved theme survives a fresh ventoy.json
    for block in ("theme", "theme_legacy"):
        files = cfg.get(block, {}).get("file")
        if want and isinstance(files, list):
            hit = [i for i, f in enumerate(files) if _theme_of(f) == want]
            if hit:
                cfg[block]["default_file"] = hit[0] + 1
    install_f5(vdir, cfg, load_prefs(vdir).get("f5") != "classic", write=not a.dry_run)
    if not a.dry_run:
        fonts = table_themes(root, build_aliases.widths)
        for block in ("theme", "theme_legacy"):
            if "fonts" in cfg.get(block, {}):
                listed = cfg[block]["file"] if isinstance(cfg[block]["file"], list) else [cfg[block]["file"]]
                used = []
                for t in listed:
                    d = os.path.basename(os.path.dirname(t))
                    if os.path.exists(os.path.join(vdir, "themes", d, "theme.txt")):
                        used += [f for f in theme_fonts(os.path.join(vdir, "themes"), d) if f not in used]
                cfg[block]["fonts"] = used
        classes = install_icons(root, images, load_names(root))
        cfg["menu_alias"] += header_rows(root, images, build_aliases.widths)
        classes.insert(0, {"key": "!header", "class": "vs-header"})
        cfg["menu_alias"] += fat_variants(cfg["menu_alias"])
        reset_env(vdir)
        cfg["menu_class"] = classes + [e for e in cfg.get("menu_class", []) if not str(e.get("class", "")).startswith("vs-")]   # first match wins
    for e in gen_dirs:
        print(f"  folder {e['dir']:52.52s} -> {e['alias']}")
    for p, n, _ in rows:
        print(f"  {os.path.basename(p):60.60s} -> {n}")
    total, used, free = shutil.disk_usage(root)
    print(f"{len(images)} images | used {_human(used)} free {_human(free)} total {_human(total)} | {_fstype(root)}")
    if a.dry_run:
        print("dry run: nothing written")
        return
    if os.path.exists(jf):
        shutil.copy(jf, jf + ".bak")
    json.dump(cfg, open(jf, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
    json.dump({"image": sorted(e["image"] for e in gen + fat_variants(gen)), "dir": sorted(e["dir"] for e in gen_dirs)}, open(state_f, "w"))
    troot = os.path.join(vdir, "themes")
    for d in sorted(os.listdir(troot)) if os.path.isdir(troot) else []:
        if d.startswith("versora-") and (not a.theme or d.startswith("versora-" + a.theme + "-")):
            ok = update_theme_stats(os.path.join(troot, d), used, free, total, len(images), _fstype(root))
            print("stats ->", d, "ok" if ok else "skipped")
    print("done. backup:", jf + ".bak")


# ------------------------------------------------------------------ theme config
THEME_ORDER = ["fusion", "midnight", "graphite", "verdant", "clay", "liquid"]
SUFFIX = {"compact": "-compact", "standard": "", "large": "-large", "xlarge": "-xlarge"}
GFX = {   # tried left to right by GRUB, the first mode the screen offers is used
    "compact": "1024x768,1280x1024,1280x800,1366x768,1440x900,1600x900,1920x1080",
    "standard": "1920x1080,1600x900,1440x900,1366x768,1280x1024,1280x800",
    "large": "1920x1080,2560x1440,1600x900",
    "xlarge": "3840x2160,2560x1440",
}


def scan_themes(troot):
    """{theme: {variant: folder}} for folders named versora-<theme>[-compact|-large|-xlarge][-v<version>]"""
    out = {}
    for d in sorted(os.listdir(troot)) if os.path.isdir(troot) else []:
        m = re.fullmatch(r"versora-([a-z]+?)(-compact|-large|-xlarge)?(?:-v[\d.]+)?", d)
        if m and os.path.exists(os.path.join(troot, d, "theme.txt")):
            variant = {"-compact": "compact", "-large": "large", "-xlarge": "xlarge"}.get(m.group(2), "standard")
            out.setdefault(m.group(1), {})[variant] = d
    return out


def theme_fonts(troot, folder):
    txt = open(os.path.join(troot, folder, "theme.txt"), encoding="utf-8").read()
    return [f"/ventoy/themes/fonts/{n}-{sz}.pf2" for n, sz in sorted(set(re.findall(r'"(VS\w+) \w+ (\d+)"', txt)))]


def make_theme_blocks(troot, names, variant="standard", default=None):
    """theme block (UEFI) + theme_legacy block. Each lists ONE folder per theme, so F5 > Theme Select shows names only."""
    found = scan_themes(troot)
    names = [n for n in THEME_ORDER if n in found] if names == ["all"] else names

    def blk(var):
        files, fonts, meta = [], [], None
        for n in names:
            if n not in found:
                sys.exit(f"theme '{n}' not found in {troot} (have: {', '.join(sorted(found)) or 'none'})")
            d = found[n].get(var)
            if not d:
                sys.exit(f"theme '{n}' has no '{var}' folder in {troot}")
            files.append(f"/ventoy/themes/{d}/theme.txt")
            for f in theme_fonts(troot, d):
                if f not in fonts:
                    fonts.append(f)
            mj = os.path.join(troot, d, "meta.json")
            if meta is None and os.path.exists(mj):
                meta = json.load(open(mj))
        meta = meta or {"ventoy_left": "3%", "ventoy_top": "97%", "ventoy_color": "#94a3b8"}
        b = {"file": files if len(files) > 1 else files[0]}
        if len(files) > 1:
            b["default_file"] = (names.index(default) + 1) if default in names else 1      # 1-based
        b.update({"gfxmode": GFX[var], "display_mode": "GUI", "ventoy_left": meta["ventoy_left"],
                  "ventoy_top": meta["ventoy_top"], "ventoy_color": meta["ventoy_color"], "fonts": fonts})
        return b

    return {"theme": blk(variant), "theme_legacy": blk("compact")}, names


# ------------------------------------------------------------------ find the USB, automatic mode
def is_ventoy_root(path):
    v = os.path.join(path, "ventoy")
    return os.path.isdir(v) and (os.path.exists(os.path.join(v, "ventoy.json")) or os.path.isdir(os.path.join(v, "themes")))


def script_root():
    """<USB>/ventoy/versora-tools/versora.py -> <USB>"""
    here = os.path.dirname(os.path.abspath(__file__))
    up = os.path.dirname(here)
    if os.path.basename(here).lower() == "versora-tools" and os.path.basename(up).lower() == "ventoy":
        root = os.path.dirname(up)
        if is_ventoy_root(root):
            return root
    return None


def find_roots():
    """every mounted drive that holds a Ventoy data partition (has a ventoy folder)"""
    out = []
    try:
        if os.name == "nt":
            import ctypes
            ctypes.windll.kernel32.SetErrorMode(1)                    # no "insert a disk" pop-ups for empty card readers
            mask = ctypes.windll.kernel32.GetLogicalDrives()
            cands = [f"{chr(65 + i)}:\\" for i in range(26) if mask & (1 << i)]
        else:
            cands = []
            for line in (open("/proc/mounts") if os.path.exists("/proc/mounts") else []):
                mnt = line.split()[1].replace("\\040", " ")
                if mnt.startswith(("/media/", "/run/media/", "/mnt/", "/Volumes/")):
                    cands.append(mnt)
            if os.path.isdir("/Volumes"):
                cands += [os.path.join("/Volumes", d) for d in os.listdir("/Volumes")]
    except Exception:
        cands = []
    for c in cands:
        try:
            if is_ventoy_root(c) and c not in out:
                out.append(c)
        except OSError:
            pass
    return out


def resolve_roots(paths):
    if paths:
        return [os.path.normpath(p) for p in paths]       # the bat passes F:\\ventoy\\..
    r = script_root()
    if r:
        return [r]
    found = find_roots()
    if not found:
        sys.exit("no Ventoy USB found. Plug it in, or pass the drive: versora.py sync E:\\")
    return found


def make_ready(sizes, settle=20):
    """True when a file is no longer being copied: size unchanged since the last poll, not modified for `settle`
    seconds and (Windows) not locked by the copying program"""
    def ready(path):
        try:
            st = os.stat(path)
        except OSError:
            return False
        prev = sizes.get(path)
        sizes[path] = st.st_size
        if prev != st.st_size or time.time() - st.st_mtime < settle:
            return False
        try:
            open(path, "rb+").close()
        except OSError:
            return False
        return True
    return ready


def watch(a):
    """automatic mode: poll for Ventoy USB drives, sort + name new files by itself. Runs until stopped."""
    import argparse as _ap
    logf = os.path.join(os.path.expanduser("~"), ".versora-watch.log")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        try:
            with open(logf, "a", encoding="utf-8") as f:
                f.write(line + "\n")
            if os.path.getsize(logf) > 200000:
                os.replace(logf, logf + ".old")
        except OSError:
            pass

    if not a.once:
        global _LOCK
        _LOCK = _lock()
        if _LOCK is None:
            print("AutoSync is already running.")
            return
        try:
            open(PIDFILE, "w").write(str(os.getpid()))
        except OSError:
            pass
    sizes, last, first = {}, {}, set()
    settled = make_ready(sizes, a.settle)
    seen_ready = {}

    def ready(path):
        if path not in seen_ready:
            seen_ready[path] = settled(path)
        return seen_ready[path]

    log("Versora watch started (every %ss)" % a.interval)
    while True:
        seen_ready.clear()
        for root in find_roots():
            ns = _ap.Namespace(dry_run=False, undo=False, no_organize=False, order="name version edition", size=True,
                               theme=None, ready=ready)
            try:
                sig = tuple(scan_images(root))
                if root not in first or plan_moves(root, ready) or plan_renames(root, ready) or sig != last.get(root):
                    buf = io.StringIO()
                    old = sys.stdout
                    sys.stdout = buf
                    try:
                        sync(root, ns)
                    finally:
                        sys.stdout = old
                    moved = sum(1 for ln in buf.getvalue().splitlines() if ln.startswith("organize: moved"))
                    first.add(root)
                    last[root] = tuple(scan_images(root))
                    log(f"synced {root} ({len(last[root])} images" + (", files sorted" if moved else "") + ")")
            except BaseException as e:                                  # never die: the USB may be unplugged mid-copy
                if isinstance(e, KeyboardInterrupt):
                    raise
                log(f"{root}: {e.__class__.__name__}: {e}")
        if a.once:
            return
        time.sleep(a.interval)


# ------------------------------------------------------------------ autostart (no scripts needed)
PIDFILE = os.path.join(os.path.expanduser("~"), ".versora-watch.pid")


LOCKFILE = os.path.join(os.path.expanduser("~"), ".versora-watch.lock")
_LOCK = None


def _lock(path=None):
    """open file holding an exclusive lock, or None when a running watcher holds it. Freed by the OS on exit."""
    try:
        f = open(path or LOCKFILE, "a")
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return f
    except OSError:
        return None


def _pid_alive(pid):
    try:
        if os.name == "nt":
            import ctypes
            h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)        # PROCESS_QUERY_LIMITED_INFORMATION
            if not h:
                return False
            ctypes.windll.kernel32.CloseHandle(h)
            return True
        os.kill(pid, 0)
        return True
    except (OSError, ValueError):
        return False


def _stop_watch():
    free = _lock()
    if free is not None:                      # nobody holds the lock: the PID file is stale, kill nothing
        free.close()
        return False
    try:
        pid = int(open(PIDFILE).read().strip())
    except (OSError, ValueError):
        return False
    if pid == os.getpid() or not _pid_alive(pid):
        return False
    try:
        if os.name == "nt":
            import subprocess
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
        else:
            os.kill(pid, 15)
        for _ in range(30):                                   # wait until it is really gone
            if not _pid_alive(pid):
                break
            time.sleep(0.1)
        try:
            os.remove(PIDFILE)
        except OSError:
            pass
        return True
    except OSError:
        return False


def _autostart_paths():
    home = os.path.expanduser("~")
    if os.name == "nt":
        local = os.environ.get("LOCALAPPDATA", os.path.join(home, "AppData", "Local"))
        start = os.path.join(os.environ.get("APPDATA", os.path.join(home, "AppData", "Roaming")),
                             "Microsoft", "Windows", "Start Menu", "Programs", "Startup")
        return os.path.join(local, "Versora", "versora.py"), os.path.join(start, "Versora AutoSync.vbs")
    if sys.platform == "darwin":
        return (os.path.join(home, ".versora", "versora.py"),
                os.path.join(home, "Library", "LaunchAgents", "com.versora.autosync.plist"))
    return (os.path.join(home, ".local", "share", "versora", "versora.py"),
            os.path.join(home, ".config", "autostart", "versora-autosync.desktop"))


def _systemd(on, py="", script=""):
    """Linux: also a systemd user service, because i3 / Hyprland / Sway ignore ~/.config/autostart"""
    import subprocess
    if os.name == "nt" or sys.platform == "darwin" or not shutil.which("systemctl"):
        return
    unit = os.path.join(os.path.expanduser("~"), ".config", "systemd", "user", "versora-autosync.service")
    run = lambda *c: subprocess.run(["systemctl", "--user", *c], capture_output=True)
    if on:
        os.makedirs(os.path.dirname(unit), exist_ok=True)
        with open(unit, "w", encoding="utf-8") as f:
            f.write('[Unit]\nDescription=Versora AutoSync\n\n[Service]\nExecStart="%s" "%s" watch\n\n'
                    '[Install]\nWantedBy=default.target\n' % (py, script))
        run("daemon-reload")
        run("enable", "versora-autosync.service")
    elif os.path.exists(unit):
        run("disable", "--now", "versora-autosync.service")
        os.remove(unit)
        run("daemon-reload")


def refresh_autostart():
    """AutoSync runs a copy on the PC: update it when this file is newer, so an upgrade really takes effect"""
    import filecmp
    script, entry = _autostart_paths()
    me = os.path.abspath(__file__)
    if os.path.exists(entry) and me != script and script_root() and (
            not os.path.exists(script) or not filecmp.cmp(me, script, shallow=False)):
        print("updating the AutoSync helper on this PC ...")
        autostart(True)


def _stop_legacy():
    """Windows: the old autosync-install.ps1 helper has no lock and would keep rewriting ventoy.json with old names"""
    import subprocess
    if os.name != "nt":
        return
    start = os.path.dirname(_autostart_paths()[1])
    lnk = os.path.join(start, "Versora AutoSync.lnk")
    if os.path.exists(lnk):
        os.remove(lnk)
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne %d -and $_.Name -like 'py*' -and "
                    "$_.CommandLine -like '*versora.py* watch*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
                    % os.getpid()], capture_output=True, creationflags=0x08000000)


def autostart(on):
    import subprocess
    script, entry = _autostart_paths()
    _stop_legacy()
    if not on:
        stopped = _stop_watch()
        _systemd(False)
        if os.path.exists(entry):
            os.remove(entry)
        print("AutoSync is OFF." + (" The running helper was stopped." if stopped else ""))
        return
    os.makedirs(os.path.dirname(script), exist_ok=True)
    shutil.copy(os.path.abspath(__file__), script)                  # a copy on this PC: works with the USB unplugged
    py = sys.executable
    if os.name == "nt":
        pyw = os.path.join(os.path.dirname(py), "pythonw.exe")
        py = pyw if os.path.exists(pyw) else py
        os.makedirs(os.path.dirname(entry), exist_ok=True)
        with open(entry, "w", encoding="utf-16") as f:
            f.write('CreateObject("WScript.Shell").Run """%s"" ""%s"" watch", 0, False\r\n' % (py, script))
    elif sys.platform == "darwin":
        os.makedirs(os.path.dirname(entry), exist_ok=True)
        with open(entry, "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0"><dict><key>Label</key><string>com.versora.autosync</string>'
                    '<key>ProgramArguments</key><array><string>%s</string><string>%s</string><string>watch</string></array>'
                    '<key>RunAtLoad</key><true/><key>KeepAlive</key><true/></dict></plist>\n' % (py, script))
    else:
        os.makedirs(os.path.dirname(entry), exist_ok=True)
        with open(entry, "w", encoding="utf-8") as f:
            f.write("[Desktop Entry]\nType=Application\nName=Versora AutoSync\nExec=\"%s\" \"%s\" watch\nX-GNOME-Autostart-enabled=true\n" % (py, script))
    _stop_watch()
    kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000                # DETACHED_PROCESS | CREATE_NO_WINDOW
    else:
        kw["start_new_session"] = True
    subprocess.Popen([py, script, "watch"], **kw)
    _systemd(True, py, script)
    print("AutoSync is ON (started now, and at every login).")
    print("  program:", script)
    print("  log    :", os.path.join(os.path.expanduser("~"), ".versora-watch.log"))
    print("Copy ISOs into ISO\\ and tools into Tools\\ on the USB; they sort and name themselves after the copy ends.")


def menu():
    refresh_autostart()
    while True:
        roots = find_roots() or ([script_root()] if script_root() else [])
        print("\nVersora  |  USB found: " + (", ".join(roots) if roots else "none (plug the Ventoy USB in)"))
        print("AutoSync: " + ("ON" if os.path.exists(_autostart_paths()[1]) else "OFF (choose 2 to name new files automatically)"))
        print("  1  Sort and name my files now")
        print("  2  Turn AutoSync ON  (does 1 by itself, forever)")
        print("  3  Turn AutoSync OFF")
        print("  4  Save theme / resolution / language for every boot")
        print("  5  Undo the last sorting")
        print("  0  Quit")
        try:
            c = input("Choose: ").strip()
        except EOFError:
            return
        ns = argparse.Namespace(dry_run=False, undo=False, no_organize=False, order="name version edition", size=True,
                                theme=None, resolution=None, variant=None, menu_mode=None, language=None, keyboard=None,
                                timeout=None, f5=None, ready=None)
        try:
            if c == "1":
                for r in resolve_roots([]):
                    sync(r, ns)
            elif c == "2":
                autostart(True)
            elif c == "3":
                autostart(False)
            elif c == "4":
                for r in resolve_roots([]):
                    settings(r, ns)
            elif c == "5":
                ns.undo = True
                for r in resolve_roots([]):
                    organize(r, ns)
            elif c in ("0", "q", ""):
                return
        except SystemExit as e:
            print(e)


# ------------------------------------------------------------------ F5 menu: theme names + active mark
F5_FILE = "versora_f5.cfg"
THEME_TITLES = {"fusion": "Fusion", "midnight": "Midnight", "graphite": "Graphite", "verdant": "Verdant", "clay": "Clay",
                "liquid": "Liquid"}


def f5_text(cfg):
    """GRUB script for the F5 menu. It keeps every original Ventoy F5 entry (language, keyboard, resolution with its [*]
    mark, power ...) and only replaces 'Theme Select': theme NAMES instead of theme.txt paths, [*] on the active one."""
    uefi = {_theme_of(f): f for f in _theme_files(cfg, "theme") if _theme_of(f)}
    legacy = {_theme_of(f): f for f in _theme_files(cfg, "theme_legacy") if _theme_of(f)}
    names = [n for n in uefi]
    if len(names) < 2:
        return None

    def rel(f):                                    # "/ventoy/themes/versora-clay/theme.txt"
        return f if f.startswith("/") else "/" + f
    L = ['submenu "$VTLANG_THEME_SELECT" --class=debug_theme_select --class=F5tool {']
    for n in names:
        title = THEME_TITLES.get(n, n.capitalize())
        pu, pl = rel(uefi[n]), rel(legacy.get(n, uefi[n]))
        L += ["    unset vtActive",
              f'    if regexp "/versora-{n}(-compact|-large|-xlarge)?/" "$theme"; then set vtActive="[*]"; fi',
              f'    menuentry "{title} $vtActive" --class=debug_theme_item --class=debug_theme_select --class=F5tool {{',
              '        if [ "$grub_platform" = "pc" ]; then',
              f'            vt_set_theme_path "$vtoy_iso_part{pl}"',
              f'            set versora_theme="{pl}"',
              '            save_env -f "$vtoy_iso_part/ventoy/versora-env" versora_theme',
              "        else",
              f'            vt_set_theme_path "$vtoy_iso_part{pu}"',
              f'            set versora_theme="{pu}"',
              '            save_env -f "$vtoy_iso_part/ventoy/versora-env" versora_theme',
              "        fi",
              "    }"]
    L += ['    menuentry "Restart now (new theme on every screen)" --class=debug_theme_item --class=F5tool {', "        reboot", "    }",
          '    menuentry "$VTLANG_RETURN_PREVIOUS" --class=vtoyret VTOY_RET {', "        echo 'Return ...'", "    }", "}"]
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "f5-menu.cfg"), encoding="utf-8") as f:
        return f.read().replace("@THEMES@", "\n".join(L))


def install_f5(vdir, cfg, enable=True, write=True):
    """write ventoy/versora_f5.cfg and point Ventoy's F5 key at it (control VTOY_F5_CMD); off = back to Ventoy's own F5"""
    path = os.path.join(vdir, F5_FILE)
    try:
        text = f5_text(cfg) if enable else None
    except OSError:                               # f5-menu.cfg is not next to this copy: leave F5 as it is
        return
    if text:
        if write:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        set_control(cfg, "VTOY_F5_CMD", "configfile $vt_plugin_path/ventoy/" + F5_FILE)
    else:
        set_control(cfg, "VTOY_F5_CMD", None)
        if write and os.path.exists(path):
            os.remove(path)


# ------------------------------------------------------------------ settings (saved for every boot)
RES_RE = re.compile(r"^(max|\d{3,4}x\d{3,4})$")
COMMON_RES = ["1920x1080", "1366x768", "1600x900", "1440x900", "1280x1024", "1280x800", "1024x768", "2560x1440", "3840x2160", "max"]
SETTINGS_FILE = "versora-settings.json"      # kept in ventoy/ so `theme` and `settings` never forget each other


def _theme_of(path):
    m = re.search(r"/versora-([a-z]+?)(?:-compact|-large|-xlarge)?(?:-v[\d.]+)?/theme\.txt$", path or "")
    return m.group(1) if m else None


def _variant_of(path):
    m = re.search(r"/versora-[a-z]+?(-compact|-large|-xlarge)?(?:-v[\d.]+)?/theme\.txt$", path or "")
    return {"-compact": "compact", "-large": "large", "-xlarge": "xlarge"}.get(m.group(1) if m else None, "standard")


def _theme_files(cfg, key="theme"):
    f = cfg.get(key, {}).get("file", [])
    return [f] if isinstance(f, str) else list(f)


def get_control(cfg, key):
    for e in cfg.get("control", []):
        if key in e:
            return e[key]
    return None


def set_control(cfg, key, value):
    ctl = cfg.setdefault("control", [])
    for e in ctl:
        if key in e:
            if value is None:
                ctl.remove(e)
            else:
                e[key] = str(value)
            return
    if value is not None:
        ctl.append({key: str(value)})


def ensure_tree(cfg):
    if not any("VTOY_DEFAULT_IMAGE" in c for c in cfg.get("control", [])):
        set_control(cfg, "VTOY_DEFAULT_IMAGE", "F6>versora_start")     # runs ventoy_grub.cfg at boot
    set_control(cfg, "VTOY_TREE_VIEW_MENU_STYLE", "1")     # no size in front of each row: it breaks the columns
    """folders (Operating Systems > Linux ...) only show in Ventoy's tree view: switch it on when nothing is set"""
    if get_control(cfg, "VTOY_DEFAULT_MENU_MODE") is None:
        set_control(cfg, "VTOY_DEFAULT_MENU_MODE", "1")


def gfx_first(res, current):
    """put the wanted resolution first; GRUB takes the first mode the screen offers, the rest stay as fallback"""
    if res == "max":
        return "max"
    rest = [m for m in str(current).split(",") if m and m != res and m != "max"]
    return ",".join([res] + rest)


def apply_prefs(cfg, prefs, troot):
    """write the saved choices into the ventoy.json dict (theme, resolution, menu mode, language, keyboard, timeout)"""
    files = _theme_files(cfg)
    names = [n for n in (_theme_of(f) for f in files) if n]
    cur_default = None
    if len(files) > 1:
        i = int(cfg.get("theme", {}).get("default_file", 1)) - 1
        cur_default = _theme_of(files[i]) if 0 <= i < len(files) else None
    want, variant = prefs.get("theme"), prefs.get("variant")
    if want or variant:
        found = scan_themes(troot)
        if want and want not in found:
            sys.exit(f"theme '{want}' not found in {troot} (have: {', '.join(sorted(found)) or 'none'})")
        if want and want not in names:
            names = [n for n in THEME_ORDER if n in found]
        blocks, _ = make_theme_blocks(troot, names or ["all"], variant or (_variant_of(files[0]) if files else "standard"),
                                      want or cur_default)
        keep = {k: cfg[k]["gfxmode"] for k in ("theme", "theme_legacy") if not variant and "gfxmode" in cfg.get(k, {})}
        cfg.update(blocks)
        for k, gfx in keep.items():
            if k in cfg:
                cfg[k]["gfxmode"] = gfx
    res = prefs.get("resolution")
    if res:
        for key in ("theme", "theme_legacy"):
            if key in cfg:
                cfg[key]["gfxmode"] = gfx_first(res, cfg[key].get("gfxmode", ""))
    if prefs.get("menu_mode"):
        set_control(cfg, "VTOY_DEFAULT_MENU_MODE", "1" if prefs["menu_mode"] == "tree" else "0")
    if prefs.get("language"):
        set_control(cfg, "VTOY_MENU_LANGUAGE", prefs["language"])
    if prefs.get("keyboard"):
        set_control(cfg, "VTOY_DEFAULT_KBD_LAYOUT", prefs["keyboard"])
    if "timeout" in prefs:
        set_control(cfg, "VTOY_MENU_TIMEOUT", None if prefs["timeout"] in (None, "off") else prefs["timeout"])
    return cfg


def read_current(cfg):
    files = _theme_files(cfg)
    default = None
    if files:
        i = int(cfg.get("theme", {}).get("default_file", 1)) - 1 if len(files) > 1 else 0
        default = _theme_of(files[i]) if 0 <= i < len(files) else None
    gfx = str(cfg.get("theme", {}).get("gfxmode", "")).split(",")[0] or None
    mode = get_control(cfg, "VTOY_DEFAULT_MENU_MODE")
    return {"theme": default, "resolution": gfx, "variant": _variant_of(files[0]) if files else None,
            "menu_mode": {"1": "tree", "0": "list"}.get(mode), "language": get_control(cfg, "VTOY_MENU_LANGUAGE"),
            "keyboard": get_control(cfg, "VTOY_DEFAULT_KBD_LAYOUT"), "timeout": get_control(cfg, "VTOY_MENU_TIMEOUT") or "off"}


def _ask(label, cur, choices=None):
    hint = f" [{'/'.join(choices)}]" if choices else ""
    try:
        v = input(f"  {label}{hint} (now: {cur or 'default'}, Enter = keep): ").strip()
    except EOFError:
        return None
    return v or None


def ask_settings(cur, found):
    print("Boot menu settings. They are saved in ventoy.json and used at EVERY boot.\n")
    out = {}
    for key, label, choices in (("theme", "Theme", [n for n in THEME_ORDER if n in found] or None),
                                ("resolution", "Resolution", COMMON_RES),
                                ("menu_mode", "Menu mode", ["tree", "list"]),
                                ("language", "Language code, for example en_US", None),
                                ("keyboard", "Keyboard layout, for example QWERTY_USA", None),
                                ("timeout", "Auto-boot timeout in seconds, or off", None)):
        v = _ask(label, cur.get(key), choices)
        if v:
            out[key] = v.lower() if key in ("theme", "menu_mode") else v
    return out


def check_prefs(p):
    if p.get("resolution") and not RES_RE.match(p["resolution"]):
        sys.exit(f"resolution must look like 1920x1080 or max, got '{p['resolution']}'")
    if p.get("menu_mode") and p["menu_mode"] not in ("tree", "list"):
        sys.exit("menu mode must be tree or list")
    if p.get("variant") and p["variant"] not in SUFFIX:
        sys.exit("variant must be one of: " + ", ".join(sorted(SUFFIX)))
    if p.get("timeout") not in (None, "off") and not str(p["timeout"]).isdigit():
        sys.exit("timeout must be a number of seconds or off")
    return p


def load_prefs(vdir):
    try:
        return json.load(open(os.path.join(vdir, SETTINGS_FILE), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def settings(root, a):
    vdir = os.path.join(root, "ventoy")
    if not os.path.isdir(vdir):
        sys.exit(f"no 'ventoy' folder in {root}")
    jf = os.path.join(vdir, "ventoy.json")
    cfg = json.load(open(jf, encoding="utf-8-sig")) if os.path.exists(jf) else {}
    troot = os.path.join(vdir, "themes")
    cur = read_current(cfg)
    new = {k: v for k, v in {"theme": a.theme, "resolution": a.resolution, "variant": a.variant, "menu_mode": a.menu_mode,
                             "language": a.language, "keyboard": a.keyboard, "timeout": a.timeout, "f5": a.f5}.items() if v}
    if not new:
        if sys.stdin.isatty():
            new = ask_settings(cur, scan_themes(troot))
        else:
            print("current settings:")
            for k, v in cur.items():
                print(f"  {k:11s} {v or 'default'}")
            return
    if not new:
        print("nothing changed")
        return
    prefs = check_prefs({**load_prefs(vdir), **new})
    apply_prefs(cfg, prefs, troot)
    install_f5(vdir, cfg, prefs.get("f5") != "classic", write=not a.dry_run)
    print("saved for every boot: " + ", ".join(f"{k}={v}" for k, v in new.items()))
    if a.dry_run:
        print("dry run: nothing written")
        return
    if os.path.exists(jf):
        shutil.copy(jf, jf + ".bak")
    json.dump(cfg, open(jf, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
    json.dump(prefs, open(os.path.join(vdir, SETTINGS_FILE), "w", encoding="utf-8"), indent=2)
    if a.theme:
        reset_env(vdir, keep=False)                  # a theme chosen on the PC replaces the one saved at boot
    print("written:", jf, "(backup: ventoy.json.bak)")


def set_theme(root, name, variant, default, dry):
    vdir = os.path.join(root, "ventoy")
    if not os.path.isdir(vdir):
        sys.exit(f"no 'ventoy' folder in {root}")
    troot = os.path.join(vdir, "themes")
    blocks, names = make_theme_blocks(troot, [name], variant, default)
    jf = os.path.join(vdir, "ventoy.json")
    cfg = json.load(open(jf, encoding="utf-8-sig")) if os.path.exists(jf) else {}
    cfg.update(blocks)
    prefs = load_prefs(vdir)
    prefs.pop("theme", None)                      # the command line decides the theme and the scale this time
    prefs.pop("variant", None)
    apply_prefs(cfg, prefs, troot)                # resolution, language ... stay as the user saved them
    ensure_tree(cfg)
    install_f5(vdir, cfg, prefs.get("f5") != "classic", write=not dry)
    print(f"themes: {', '.join(names)}  |  UEFI: {variant}, legacy BIOS: compact  |  {len(blocks['theme']['fonts'])} fonts")
    if dry:
        print("dry run: nothing written")
        return
    if os.path.exists(jf):
        shutil.copy(jf, jf + ".bak")
    json.dump(cfg, open(jf, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
    if os.path.exists(os.path.join(vdir, SETTINGS_FILE)):          # keep the saved choices in step with this command
        saved = load_prefs(vdir)
        saved["variant"] = variant
        start = default if default in names else (names[0] if len(names) == 1 else None)
        if start:
            saved["theme"] = start
        else:
            saved.pop("theme", None)
        json.dump(saved, open(os.path.join(vdir, SETTINGS_FILE), "w", encoding="utf-8"), indent=2)
    print("written:", jf, "(backup: ventoy.json.bak)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["names", "sync", "organize", "settings", "theme", "watch", "autostart", "selftest"])
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--order", default="name version edition")
    ap.add_argument("--size", action="store_true", default=True, help="size after each name (default)")
    ap.add_argument("--no-size", dest="size", action="store_false", help="names without the file size")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--keep-names", action="store_true", help="sync: leave file names as they are, only set menu names")
    ap.add_argument("--no-organize", action="store_true", help="sync: do not sort files into folders first")
    ap.add_argument("--undo", action="store_true", help="organize: put the files of the last run back")
    ap.add_argument("--theme", help="sync: only this theme's stats | settings: theme that starts")
    ap.add_argument("--variant", choices=sorted(SUFFIX), help="theme/settings: UI size for UEFI (default standard)")
    ap.add_argument("--default", help="theme command: theme that starts first, e.g. clay")
    ap.add_argument("--resolution", help="settings: 1920x1080 (or any other) or max")
    ap.add_argument("--menu-mode", choices=["tree", "list"], help="settings: folders (tree) or one flat list")
    ap.add_argument("--language", help="settings: menu language code, e.g. en_US")
    ap.add_argument("--keyboard", help="settings: keyboard layout, e.g. QWERTY_USA")
    ap.add_argument("--timeout", help="settings: seconds until the first entry boots, or off")
    ap.add_argument("--f5", choices=["named", "classic"], help="settings: F5 Theme Select with theme names + [*] (named) or Ventoy's own list of paths (classic)")
    ap.add_argument("--interval", type=int, default=15, help="watch: seconds between checks (default 15)")
    ap.add_argument("--settle", type=int, default=20, help="watch: a new file must be unchanged this many seconds (default 20)")
    ap.add_argument("--once", action="store_true", help="watch: check once and stop")
    a = ap.parse_args()
    if a.cmd is None:
        menu()
        return
    if a.cmd == "autostart":
        if a.paths[:1] not in (["on"], ["off"]):
            sys.exit("usage: versora.py autostart on|off")
        autostart(a.paths[0] == "on")
        return
    if a.cmd == "selftest":
        sys.exit(1 if selftest() else 0)
    if a.cmd == "names":
        for p in a.paths:
            files = [p] if os.path.isfile(p) or not os.path.isdir(p) else [x for x, _ in scan_images(p)]
            for f in files:
                print(f"{os.path.basename(f)}  ->  {parse_name(f, a.order)}")
        return
    if a.cmd == "theme":
        if len(a.paths) not in (1, 2):
            sys.exit("usage: versora.py theme <fusion|midnight|graphite|verdant|clay|liquid|all> [USB drive]")
        for r in resolve_roots(a.paths[1:]):
            set_theme(r, a.paths[0].lower(), a.variant or "standard", a.default, a.dry_run)
        return
    if a.cmd == "watch":
        try:
            watch(a)
        except KeyboardInterrupt:
            pass
        return
    if a.cmd == "sync" and not a.dry_run:
        refresh_autostart()
    roots = resolve_roots(a.paths)
    if a.cmd == "settings" and len(roots) > 1:
        sys.exit("more than one Ventoy USB found, pass the drive: versora.py settings E:\\")
    for r in roots:
        if len(roots) > 1 or not a.paths:
            print(f"== {r}")
        if a.cmd == "organize":
            organize(r, a)
        elif a.cmd == "settings":
            settings(r, a)
        else:
            sync(r, a)


if __name__ == "__main__":
    main()
