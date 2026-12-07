#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - de-pin the carried test files for 3.5.29.
# The established release pattern: every carried test file's
# VERSION-SURFACE lock rides the CURRENT release. The
# release-specific behaviour assertions stay byte-for-byte.
# One ENGINE surface rides too: the CLI help stamp
# "idden] marks hidden ones - v<version>" (test_v3517 pins it).
# ============================================================
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
T = os.path.join(ROOT, "tests")


def rep(fname, old, new, count=1):
    p = os.path.join(T, fname)
    t = io.open(p, encoding="utf-8").read()
    n = t.count(old)
    if n == 0 and t.count(new) >= count:
        print("  %-24s already ok" % fname)   # idempotent re-run
        return
    assert n == count, "%s: %d x %r (expected %d)" % (fname, n,
                                                      old[:60], count)
    t = t.replace(old, new)
    io.open(p, "w", encoding="utf-8").write(t)
    print("  %-24s ok  (%s...)" % (fname, old[:44]))


def rep_all(fname, old, new, expect):
    p = os.path.join(T, fname)
    t = io.open(p, encoding="utf-8").read()
    n = t.count(old)
    if n == 0 and t.count(new) >= expect:
        print("  %-24s already ok" % fname)   # idempotent re-run
        return
    assert n == expect, "%s: %d x %r (expected %d)" % (fname, n,
                                                       old[:60], expect)
    t = t.replace(old, new)
    io.open(p, "w", encoding="utf-8").write(t)
    print("  %-24s ok  (%d x %s...)" % (fname, n, old[:36]))


def main():
    print("== de-pin carried tests -> 3.5.29 ==")

    # ---- v3.5.2..v3.5.5: the VERSION_NAME head suffix -------------
    for f, n in (("test_v352.py", 1), ("test_v353.py", 1),
                 ("test_v354.py", 1), ("test_v355.py", 1)):
        rep_all(f, "'VERSION_NAME = (\"v' + V + ' (THE SETUP PANEL'",
                "'VERSION_NAME = (\"v' + V + ' (THE SIMPLE CONNECT'", n)

    # ---- v3.5.13 / v3.5.16..v3.5.25: the same suffix --------------
    rep_all("test_v3513.py", 'startswith("v%s (THE SETUP PANEL" % V)',
            'startswith("v%s (THE SIMPLE CONNECT" % V)', 1)
    for f in ("test_v3516.py", "test_v3517.py",
              "test_v3518.py", "test_v3519.py", "test_v3520.py",
              "test_v3521.py", "test_v3522.py", "test_v3523.py",
              "test_v3524.py", "test_v3525.py"):
        rep_all(f, "('VERSION_NAME = (\"v%s (THE SETUP PANEL' % V)",
                "('VERSION_NAME = (\"v%s (THE SIMPLE CONNECT' % V)", 1)

    # ---- v3.5.26: the de-pinned release lock ----------------------
    rep("test_v3526.py",
        "# de-pinned per the established pattern: the release lock rides\n"
        "    # the CURRENT version (v3.5.28)\n"
        "    assert V == \"3.5.28\"",
        "# de-pinned per the established pattern: the release lock rides\n"
        "    # the CURRENT version (v3.5.29)\n"
        "    assert V == \"3.5.29\"")
    rep_all("test_v3526.py", "assert 'VERSION = \"3.5.28\"' in a",
            "assert 'VERSION = \"3.5.29\"' in a", 1)
    rep_all("test_v3526.py", "assert 'VERSION = \"3.5.28\"' in b",
            "assert 'VERSION = \"3.5.29\"' in b", 1)
    rep("test_v3526.py", 'assert "v3.5.28 (THE SETUP PANEL" in head',
        'assert "v3.5.29 (THE SIMPLE CONNECT" in head')
    rep("test_v3526.py", 'assert "3.5.28" in nsi and "3.5.27" not in nsi',
        'assert "3.5.29" in nsi and "3.5.28" not in nsi')
    rep("test_v3526.py",
        'assert "3.5.28" in ctrl and "3.5.27" not in ctrl',
        'assert "3.5.29" in ctrl and "3.5.28" not in ctrl')
    rep("test_v3526.py", 'assert "3.5.28" in man and "3.5.27" not in man',
        'assert "3.5.29" in man and "3.5.28" not in man')

    # ---- v3.5.27: the same release lock, now riding 3.5.29 --------
    rep("test_v3527.py", '    assert V == "3.5.28"',
        '    assert V == "3.5.29"')
    rep_all("test_v3527.py", "assert 'VERSION = \"3.5.28\"' in a",
            "assert 'VERSION = \"3.5.29\"' in a", 1)
    rep_all("test_v3527.py", "assert 'VERSION = \"3.5.28\"' in b",
            "assert 'VERSION = \"3.5.29\"' in b", 1)
    rep("test_v3527.py", 'assert "v3.5.28 (THE SETUP PANEL" in head',
        'assert "v3.5.29 (THE SIMPLE CONNECT" in head')
    rep("test_v3527.py", 'assert "3.5.28" in nsi and "3.5.27" not in nsi',
        'assert "3.5.29" in nsi and "3.5.28" not in nsi')
    rep("test_v3527.py",
        'assert "3.5.28" in ctrl and "3.5.27" not in ctrl',
        'assert "3.5.29" in ctrl and "3.5.28" not in ctrl')
    rep("test_v3527.py", 'assert "3.5.28" in man and "3.5.27" not in man',
        'assert "3.5.29" in man and "3.5.28" not in man')
    rep("test_v3527.py", 'assert \'"version": "3.5.28"\' in man',
        'assert \'"version": "3.5.29"\' in man')
    rep("test_v3527.py", "assert 'id=\"ver\">v3.5.28</span>' in pop",
        "assert 'id=\"ver\">v3.5.29</span>' in pop")
    rep("test_v3527.py", 'assert man["version"] == "3.5.28", '
        '"stale embedded extension zip"',
        'assert man["version"] == "3.5.29", '
        '"stale embedded extension zip"')
    rep("test_v3527.py", "assert '<div class=\"v\">v3.5.28</div>' in c",
        "assert '<div class=\"v\">v3.5.29</div>' in c")
    rep("test_v3527.py",
        'assert "AdvPrint-Pro-Extension-v3.5.28.zip" in c',
        'assert "AdvPrint-Pro-Extension-v3.5.29.zip" in c')

    # ---- v3.5.28: the same release lock, now riding 3.5.29 --------
    rep("test_v3528.py", '    assert V == "3.5.28"',
        '    assert V == "3.5.29"')
    rep_all("test_v3528.py", "assert 'VERSION = \"3.5.28\"' in a",
            "assert 'VERSION = \"3.5.29\"' in a", 1)
    rep_all("test_v3528.py", "assert 'VERSION = \"3.5.28\"' in b",
            "assert 'VERSION = \"3.5.29\"' in b", 1)
    rep("test_v3528.py", 'assert "v3.5.28 (THE SETUP PANEL" in head',
        'assert "v3.5.29 (THE SIMPLE CONNECT" in head')
    rep("test_v3528.py", 'assert "3.5.28" in nsi and "3.5.27" not in nsi',
        'assert "3.5.29" in nsi and "3.5.28" not in nsi')
    rep("test_v3528.py",
        'assert "3.5.28" in ctrl and "3.5.27" not in ctrl',
        'assert "3.5.29" in ctrl and "3.5.28" not in ctrl')
    rep("test_v3528.py",
        'assert \'"version": "3.5.28"\' in man and "3.5.27" not in man',
        'assert \'"version": "3.5.29"\' in man and "3.5.28" not in man')
    rep("test_v3528.py", "assert 'id=\"ver\">v3.5.28<' in html",
        "assert 'id=\"ver\">v3.5.29<' in html")

    # ---- the engine CLI help stamp rides the current version ------
    for twin in (os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
                 os.path.join(ROOT, "tool", "windows", "portable", "hub",
                              "advprint.py")):
        t = io.open(twin, encoding="utf-8").read()
        old = "idden] marks hidden ones - v3.5.28)"
        assert t.count(old) == 1, "help stamp x%d in %s" % (
            t.count(old), twin)
        t = t.replace(old, "idden] marks hidden ones - v3.5.29)", 1)
        io.open(twin, "w", encoding="utf-8").write(t)
        print("  %-24s ok  (help stamp)" % os.path.relpath(twin, ROOT))

    a = io.open(os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
                "rb").read()
    b = io.open(os.path.join(ROOT, "tool", "windows", "portable", "hub",
                             "advprint.py"), "rb").read()
    assert a == b, "the twins drifted!"
    print("  twins byte-identical: OK")
    import py_compile
    for twin in (os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
                 os.path.join(ROOT, "tool", "windows", "portable", "hub",
                              "advprint.py")):
        py_compile.compile(twin, doraise=True)
    print("  py_compile: OK")

    print("== de-pin done ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
