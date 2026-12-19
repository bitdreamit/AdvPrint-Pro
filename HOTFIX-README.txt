AdvPrint Pro v3.5.38 - HOTFIX 2 (NSIS version-sync fix + the /docs guide refresh)
====================================================================
by Bit Dream IT - Innovative Healthcare Solutions

WHAT HAPPENED (hotfix 1)
  build.cmd stopped at the NSIS stage:
    !! installer/setup.nsi OutFile is "3.5.37" - update it to:
       OutFile "../dist/AdvPrint-Pro-Setup-3.5.38.exe"
  The 3.5.38 version bump had missed installer/setup.nsi. This hotfix
  carries 3.5.38 in EVERY setup.nsi version string, and build-all.py
  now AUTO-SYNCS them from the release version, so this can never
  abort a build again.

WHAT HOTFIX 2 ADDS - THE /docs GUIDE REFRESH
  The full guide the hub serves at http://127.0.0.1:9235/docs was
  still the v3.5.19-era text. It now documents the CURRENT product:
  - 3.3b Printer types & the TYPE ROUTES card (fresh screenshots of
    the Type selects + the routes card)
  - 3.5b ZPL label pages & raw streams in rules (the lang=escpos
    pitfall + the inline Content-Disposition warning)
  - 4.4 who prints the job (explicit printer > type routes > default)
  - 9a printLabel(), 9b printer_type + routed_by + /testprint routing
  - 9f ONE URL prints one label (GET /print/zpl + POST /print/combo +
    the Zebra Browser Print 9100 coexistence)
  - 9g Laravel (the kit, the text/plain inline route, the server-side
    printer_type example)
  - new section addresses: /docs/printer-types, /docs/zpl-labels,
    /docs/laravel (+ /content/ aliases and TOC cards)
  The hub twins carry the refreshed embedded guide; the standalone
  docs/AdvPrint-Pro-Full-Guide.html + .pdf are re-exported from the
  same text. Nothing else changes - install the new advprint.py on
  the HUB PC (or rebuild) and open /docs again.

HOW TO USE (pick ONE)
  A. Rebuild yourself:
     1. extract this zip OVER your extracted AdvPrint-Pro-3.5.38
        tree (same folder - it only overwrites the files listed
        below),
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
  tool/windows/portable/hub/advprint.py
  tool/unix/hub/advprint.py
  docs/AdvPrint-Pro-Full-Guide.html
  docs/AdvPrint-Pro-Full-Guide.pdf
  scripts/shoot_v3538.py
  scripts/patch_docs_3538.py
  scripts/verify_docs_3538.py
  scripts/export_docs_3538.py
  HOTFIX-README.txt (this file)
