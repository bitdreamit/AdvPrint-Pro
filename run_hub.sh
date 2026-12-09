#!/usr/bin/env bash
# ============================================================
#  AdvPrint Pro hub v3.5.33 - Linux / macOS starter (the REAL engine)
#  The hub serves http://127.0.0.1:9235 (or the port from the
#  ONE config file). Full check: python3 advprint.py doctor
# ============================================================
cd "$(dirname "$0")" || exit 1
HUBPY="tool/unix/hub/advprint.py"
echo " AdvPrint Pro hub 3.5.33 - starting..."
echo " Hub source : $HUBPY"
echo " Health     : http://127.0.0.1:9235/health  (after start)"
echo
python3 "$HUBPY" serve "$@"
rc=$?
echo
echo "[!] The hub exited (code $rc). Read the message above, or run:"
echo "    python3 tool/unix/hub/advprint.py doctor"
