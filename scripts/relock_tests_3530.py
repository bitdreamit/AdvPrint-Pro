#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - re-lock the older release tests to 3.5.30
# Every bump re-locks the version-surface assertions of the OLDER
# release test files to the version that actually ships (the
# behavior locks stay untouched). This is the same maintenance the
# 3.5.29 bump did to test_v3528.py - now 3.5.30 does it to
# test_v3528.py + test_v3529.py:
#   - the version literals that lock the SHIPPED surface move
#     3.5.29 -> 3.5.30 (VERSION.txt value, hub VERSION, the
#     VERSION_NAME head, setup.nsi / deb control / manifest stamps,
#     the hub_version pair answers, the popup ver badge, the embedded
#     extension zip manifest),
#   - semantic version payloads (the extension's SELF-declared
#     version inside a pair body, the historical step-26 comment, the
#     open-set comments) keep their historical version.
# ============================================================
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# (file, old, new, expected count)
EDITS = [
    # ---------------- tests/test_v3529.py ----------------
    ("tests/test_v3529.py",
     "1. the version bump surface carries 3.5.29 (both twins, byte",
     "1. the version bump surface carries 3.5.30 (both twins, byte",
     1),
    ("tests/test_v3529.py",
     'def test_v3529_version_txt():\n    assert V == "3.5.29"',
     'def test_v3529_version_txt():\n    assert V == "3.5.30"',
     1),
    ("tests/test_v3529.py",
     'def test_v3529_twins_carry_3529_and_are_identical():\n'
     '    a = io.open(os.path.join(HUB_DIR, "advprint.py"), encoding="utf-8").read()\n'
     '    b = io.open(os.path.join(UNIX_HUB, "advprint.py"), encoding="utf-8").read()\n'
     '    assert \'VERSION = "3.5.29"\' in a\n'
     '    assert \'VERSION = "3.5.29"\' in b',
     'def test_v3529_twins_carry_3529_and_are_identical():\n'
     '    a = io.open(os.path.join(HUB_DIR, "advprint.py"), encoding="utf-8").read()\n'
     '    b = io.open(os.path.join(UNIX_HUB, "advprint.py"), encoding="utf-8").read()\n'
     '    assert \'VERSION = "3.5.30"\' in a\n'
     '    assert \'VERSION = "3.5.30"\' in b',
     1),
    ("tests/test_v3529.py",
     '    assert "v3.5.29 (THE SIMPLE CONNECT" in head',
     '    assert "v3.5.30 (THE STEADY STATUS" in head',
     1),
    ("tests/test_v3529.py",
     '    assert "3.5.29" in nsi and "3.5.28" not in nsi',
     '    assert "3.5.30" in nsi and "3.5.29" not in nsi',
     1),
    ("tests/test_v3529.py",
     '    assert "3.5.29" in ctrl and "3.5.28" not in ctrl',
     '    assert "3.5.30" in ctrl and "3.5.29" not in ctrl',
     1),
    ("tests/test_v3529.py",
     '    assert \'"version": "3.5.29"\' in man and "3.5.28" not in man',
     '    assert \'"version": "3.5.30"\' in man and "3.5.29" not in man',
     1),
    ("tests/test_v3529.py",
     '        assert body["hub_version"] == "3.5.29"',
     '        assert body["hub_version"] == "3.5.30"',
     2),
    ("tests/test_v3529.py",
     '    assert "v3.5.29 THE SIMPLE CONNECT" in js',
     '    assert "v3.5.30 THE SIMPLE CONNECT" in js',
     1),
    ("tests/test_v3529.py",
     '    assert man["version"] == "3.5.29"\n'
     '    assert "<all_urls>" in man["host_permissions"]',
     '    assert man["version"] == "3.5.30"\n'
     '    assert "<all_urls>" in man["host_permissions"]',
     1),
    ("tests/test_v3529.py",
     '    assert man["version"] == "3.5.29", "stale embedded extension zip"',
     '    assert man["version"] == "3.5.30", "stale embedded extension zip"',
     1),
    # ---------------- tests/test_v3528.py ----------------
    ("tests/test_v3528.py",
     'def test_v3528_version_txt():\n    assert V == "3.5.29"',
     'def test_v3528_version_txt():\n    assert V == "3.5.30"',
     1),
    ("tests/test_v3528.py",
     '    assert \'VERSION = "3.5.29"\' in a\n'
     '    assert \'VERSION = "3.5.29"\' in b',
     '    assert \'VERSION = "3.5.30"\' in a\n'
     '    assert \'VERSION = "3.5.30"\' in b',
     1),
    ("tests/test_v3528.py",
     '    assert "v3.5.29 (THE SIMPLE CONNECT" in head',
     '    assert "v3.5.30 (THE STEADY STATUS" in head',
     1),
    ("tests/test_v3528.py",
     '    assert "3.5.29" in nsi and "3.5.28" not in nsi',
     '    assert "3.5.30" in nsi and "3.5.29" not in nsi',
     1),
    ("tests/test_v3528.py",
     '    assert "3.5.29" in ctrl and "3.5.28" not in ctrl',
     '    assert "3.5.30" in ctrl and "3.5.29" not in ctrl',
     1),
    ("tests/test_v3528.py",
     '    assert \'"version": "3.5.29"\' in man and "3.5.28" not in man',
     '    assert \'"version": "3.5.30"\' in man and "3.5.29" not in man',
     1),
    ("tests/test_v3528.py",
     "    assert 'id=\"ver\">v3.5.29<' in html",
     "    assert 'id=\"ver\">v3.5.30<' in html",
     1),
]


def main():
    print("== re-lock the older release tests to 3.5.30 ==")
    for rel, old, new, want in EDITS:
        p = os.path.join(ROOT, rel)
        t = io.open(p, encoding="utf-8").read()
        if new in t and old not in t:
            print("  %-46s already applied" % rel)
            continue
        n = t.count(old)
        assert n == want, "%s: %d x %r (want %d)" % (rel, n, old[:60], want)
        t = t.replace(old, new)
        io.open(p, "w", encoding="utf-8", newline="\n").write(t)
        print("  %-46s ok" % rel + "  " + old.strip().splitlines()[0][:36])
    print("== re-lock done ==")
    return 0



# ------------------------------------------------------------
# v3.5.30 FULL SWEEP (part 2): every older test file that locks a
# version surface follows the running release, exactly like the
# 3.5.29 bump re-locked them to 3.5.29. Behavior locks stay
# untouched; only the shipped-version literals move.
SWEEP = [
    # the VERSION_NAME feature keyword follows the running release
    ("tests/test_v352.py",
     "'VERSION_NAME = (\"v' + V + ' (THE SIMPLE CONNECT'",
     "'VERSION_NAME = (\"v' + V + ' (THE STEADY STATUS'", 1),
    ("tests/test_v353.py",
     "'VERSION_NAME = (\"v' + V + ' (THE SIMPLE CONNECT'",
     "'VERSION_NAME = (\"v' + V + ' (THE STEADY STATUS'", 1),
    ("tests/test_v354.py",
     "'VERSION_NAME = (\"v' + V + ' (THE SIMPLE CONNECT'",
     "'VERSION_NAME = (\"v' + V + ' (THE STEADY STATUS'", 1),
    ("tests/test_v355.py",
     "'VERSION_NAME = (\"v' + V + ' (THE SIMPLE CONNECT'",
     "'VERSION_NAME = (\"v' + V + ' (THE STEADY STATUS'", 1),
    ("tests/test_v3513.py",
     'advprint.VERSION_NAME.startswith("v%s (THE SIMPLE CONNECT" % V)',
     'advprint.VERSION_NAME.startswith("v%s (THE STEADY STATUS" % V)', 1),
    ("tests/test_v3516.py",
     "('VERSION_NAME = (\"v%s (THE SIMPLE CONNECT' % V)",
     "('VERSION_NAME = (\"v%s (THE STEADY STATUS' % V)", 1),
    ("tests/test_v3517.py",
     "('VERSION_NAME = (\"v%s (THE SIMPLE CONNECT' % V)",
     "('VERSION_NAME = (\"v%s (THE STEADY STATUS' % V)", 1),
    ("tests/test_v3518.py",
     "('VERSION_NAME = (\"v%s (THE SIMPLE CONNECT' % V)",
     "('VERSION_NAME = (\"v%s (THE STEADY STATUS' % V)", 1),
    ("tests/test_v3519.py",
     "('VERSION_NAME = (\"v%s (THE SIMPLE CONNECT' % V)",
     "('VERSION_NAME = (\"v%s (THE STEADY STATUS' % V)", 1),
    ("tests/test_v3520.py",
     "('VERSION_NAME = (\"v%s (THE SIMPLE CONNECT' % V)",
     "('VERSION_NAME = (\"v%s (THE STEADY STATUS' % V)", 1),
    ("tests/test_v3521.py",
     "('VERSION_NAME = (\"v%s (THE SIMPLE CONNECT' % V)",
     "('VERSION_NAME = (\"v%s (THE STEADY STATUS' % V)", 1),
    ("tests/test_v3522.py",
     "('VERSION_NAME = (\"v%s (THE SIMPLE CONNECT' % V)",
     "('VERSION_NAME = (\"v%s (THE STEADY STATUS' % V)", 1),
    ("tests/test_v3523.py",
     "('VERSION_NAME = (\"v%s (THE SIMPLE CONNECT' % V)",
     "('VERSION_NAME = (\"v%s (THE STEADY STATUS' % V)", 1),
    ("tests/test_v3524.py",
     "('VERSION_NAME = (\"v%s (THE SIMPLE CONNECT' % V)",
     "('VERSION_NAME = (\"v%s (THE STEADY STATUS' % V)", 1),
    ("tests/test_v3525.py",
     "('VERSION_NAME = (\"v%s (THE SIMPLE CONNECT' % V)",
     "('VERSION_NAME = (\"v%s (THE STEADY STATUS' % V)", 1),
    # test_v3526 + test_v3527: the shipped-version literals
    ("tests/test_v3526.py",
     '    # the CURRENT version (v3.5.29)\n    assert V == "3.5.29"',
     '    # the CURRENT version (v3.5.30)\n    assert V == "3.5.30"', 1),
    ("tests/test_v3526.py",
     "    assert 'VERSION = \"3.5.29\"' in a\n"
     "    assert 'VERSION = \"3.5.29\"' in b",
     "    assert 'VERSION = \"3.5.30\"' in a\n"
     "    assert 'VERSION = \"3.5.30\"' in b", 1),
    ("tests/test_v3526.py",
     '    assert "v3.5.29 (THE SIMPLE CONNECT" in head',
     '    assert "v3.5.30 (THE STEADY STATUS" in head', 1),
    ("tests/test_v3526.py",
     '    assert "3.5.29" in nsi and "3.5.28" not in nsi',
     '    assert "3.5.30" in nsi and "3.5.29" not in nsi', 1),
    ("tests/test_v3526.py",
     '    assert "3.5.29" in ctrl and "3.5.28" not in ctrl',
     '    assert "3.5.30" in ctrl and "3.5.29" not in ctrl', 1),
    ("tests/test_v3526.py",
     '    assert "3.5.29" in man and "3.5.28" not in man',
     '    assert "3.5.30" in man and "3.5.29" not in man', 1),
    ("tests/test_v3527.py",
     '    assert V == "3.5.29"',
     '    assert V == "3.5.30"', 1),
    ("tests/test_v3527.py",
     "    assert 'VERSION = \"3.5.29\"' in a\n"
     "    assert 'VERSION = \"3.5.29\"' in b",
     "    assert 'VERSION = \"3.5.30\"' in a\n"
     "    assert 'VERSION = \"3.5.30\"' in b", 1),
    ("tests/test_v3527.py",
     '    assert "v3.5.29 (THE SIMPLE CONNECT" in head',
     '    assert "v3.5.30 (THE STEADY STATUS" in head', 1),
    ("tests/test_v3527.py",
     '    assert "3.5.29" in nsi and "3.5.28" not in nsi',
     '    assert "3.5.30" in nsi and "3.5.29" not in nsi', 1),
    ("tests/test_v3527.py",
     '    assert "3.5.29" in ctrl and "3.5.28" not in ctrl',
     '    assert "3.5.30" in ctrl and "3.5.29" not in ctrl', 1),
    ("tests/test_v3527.py",
     '    assert "3.5.29" in man and "3.5.28" not in man',
     '    assert "3.5.30" in man and "3.5.29" not in man', 1),
    ("tests/test_v3527.py",
     "    assert '<div class=\"v\">v3.5.29</div>' in c",
     "    assert '<div class=\"v\">v3.5.30</div>' in c", 1),
    ("tests/test_v3527.py",
     '    assert "AdvPrint-Pro-Extension-v3.5.29.zip" in c',
     '    assert "AdvPrint-Pro-Extension-v3.5.30.zip" in c', 1),
    ("tests/test_v3527.py",
     "    assert '\"version\": \"3.5.29\"' in man",
     "    assert '\"version\": \"3.5.30\"' in man", 1),
    ("tests/test_v3527.py",
     "    assert 'id=\"ver\">v3.5.29</span>' in pop",
     "    assert 'id=\"ver\">v3.5.30</span>' in pop", 1),
    ("tests/test_v3527.py",
     '    assert man["version"] == "3.5.29", "stale embedded extension zip"',
     '    assert man["version"] == "3.5.30", "stale embedded extension zip"',
     1),
]


def sweep():
    print("== v3.5.30 FULL SWEEP (part 2) ==")
    for rel, old, new, want in SWEEP:
        p = os.path.join(ROOT, rel)
        t = io.open(p, encoding="utf-8").read()
        if new in t and old not in t:
            print("  %-44s already applied" % rel)
            continue
        n = t.count(old)
        assert n == want, "%s: %d x %r (want %d)" % (rel, n, old[:70], want)
        t = t.replace(old, new)
        io.open(p, "w", encoding="utf-8", newline="\n").write(t)
        print("  %-44s ok" % rel + "  " + old.strip().splitlines()[0][:34])
    print("== sweep done ==")
    return 0


if __name__ == "__main__":
    sys.exit(main() + sweep())
