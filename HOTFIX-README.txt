AdvPrint Pro v3.5.38 - HOTFIX 1 (the NSIS "OutFile is 3.5.37" fix)
====================================================================
by Bit Dream IT - Innovative Healthcare Solutions

WHAT HAPPENED
  build.cmd stopped at the NSIS stage:
    !! installer/setup.nsi OutFile is "3.5.37" - update it to:
       OutFile "../dist/AdvPrint-Pro-Setup-3.5.38.exe"
  The 3.5.38 version bump had missed installer/setup.nsi, whose
  OutFile (and the VIProductVersion / FileVersion / ProductVersion
  resources, the "DisplayVersion" uninstall-registry value and the
  setup-name strings) still carried 3.5.37.

WHAT THIS HOTFIX CHANGES
  - installer/setup.nsi carries 3.5.38 everywhere (the exe you build
    is AdvPrint-Pro-Setup-3.5.38.exe with version resource 3.5.38.0).
  - scripts/build-all.py AUTO-SYNCS those version strings from the
    release version now, so a future bump that misses setup.nsi can
    never abort the NSIS stage again (the same self-heal philosophy
    as the install-script re-staging).
  - run_hub.bat / run_hub.sh / FIX-FIREWALL.bat / START-HERE.txt /
    CHANGELOG.md banners + notes bumped to 3.5.38.

HOW TO USE (pick ONE)
  A. Rebuild yourself:
     1. extract this zip OVER your extracted AdvPrint-Pro-3.5.38
        tree (same folder - it only overwrites the 8 files below),
     2. run build.cmd again - every stage now passes:
        CRX3 -> extension zip -> DEB -> NSIS Setup EXE -> SHA256SUMS.
  B. Skip building:
     use the ready-made AdvPrint-Pro-Setup-3.5.38.exe that ships
     next to this zip in the same download folder.

NOTE
  The old source zip dropped a file named ".build-bin-makensis" at
  the tree root (a Linux-only NSIS wrapper path flattened by the
  zip step). On Windows it is never used - you can delete it.

Files in this hotfix:
  installer/setup.nsi
  scripts/build-all.py
  CHANGELOG.md
  run_hub.bat
  run_hub.sh
  FIX-FIREWALL.bat
  START-HERE.txt
  HOTFIX-README.txt (this file)
