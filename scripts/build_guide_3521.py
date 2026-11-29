#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.21 - rebuild the FRESH, VERSION-FREE guide
# from scripts/v3519_guide_template.html (the template gained the
# Fast-Printing wording this release: warnings never delay a job,
# the hold grace, the faster retry, the IPP Completed example).
#
# Same mechanics as build_guide_3519.py:
#   1. render the template with the hub tokens left intact,
#   2. splice the result into DOCS_HTML in BOTH hub twins
#      (byte-identical, compiles clean),
#   3. regenerate docs/AdvPrint-Pro-Full-Guide.html from the SAME
#      content (tokens baked for a standard install).
# The guide stays 100% version-free (the owner's standing order).
# ============================================================
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import importlib.util
_spec = importlib.util.spec_from_file_location(
    "bg3519", os.path.join(HERE, "build_guide_3519.py"))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)


def main():
    rc = _mod.main()
    print("[DONE] v3.5.21 guide rebuilt (fast-printing wording, "
          "version-free, modern design)")
    return rc


if __name__ == "__main__":
    sys.exit(main())
