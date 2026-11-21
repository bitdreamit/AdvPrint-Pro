# AdvPrint Pro v3.5.11 — Release Notes & Audit Response

**Released:** 2026-11-21 · **Base:** v3.5.10 (built 2026-11-18) · **Type:** security hardening, zero feature changes
**Audit reviewed:** the external v3.5.10 source audit (static review of hub / console / extension / packaging + a pytest run: 828 passed / 36 failed / 1 skipped)

---

## 1. Do we agree with the audit?

**Yes — with two corrections and one scoping decision.** The findings are
real, reproducible and well-prioritised. Per finding:

| # | Audit severity | Verdict | v3.5.11 action |
|---|---|---|---|
| S1 | High | **Agree** — the key derives the shipped extension ID, and the update feed + forcelist policy are plain HTTP | **Partially applied** (hygiene): `*.pem` + `extension-signing/` are git-ignored from now on. **Rotation deferred — owner decision** (steps in §3) |
| S2 | Medium | **Agree, verified** — negative/oversized chunk sizes + no pre-auth gate for chunked | **Fixed** (strict grammar + chunked = large pre-auth) |
| S3 | Medium | **Agree** — Chrome follows redirects/sub-resources for `page_url` | **Deferred on purpose** — every quick option changes what page printing can render (core feature). Needs the server-side-fetch redesign. Mitigations documented in §4 |
| S4 | Medium | **Agree with a correction** — the deb installs a **user unit** (`systemctl --user`, `loginctl enable-linger`), not a root service with `/var/lib/advprint`; the token-exposure risk is real anyway on multi-user machines | **Fixed** (0600 config / 0700 data dir / `NoNewPrivileges` + `PrivateTmp`) |
| S5 | Low–Med | **Agree on the header, disagree on flipping the default** — new installs already get `token_header_only: true`; old installs keep query tokens because the phone `/send` QR portal rides `?token=` links, and flipping would silently break them | **Fixed** (`Referrer-Policy: no-referrer` everywhere); default flip documented as opt-in (`"token_header_only": true` in config.json) |
| S6 | Low | **Agree** — shared predictable filename, symlink pre-create | **Fixed** (`mkstemp` + finally-unlink) |
| S7 | Low | **Agree** — no user-activation check, weak throttle | **Fixed** (`userActivation.isActive` gate + per-tab 3/10 s rate limit; user-started prints unaffected) |
| S8 | Low | **Agree** — safe today, fragile tomorrow | **Fixed** (`JOB_UPDATE_COLUMNS` allow-list) |
| B1 | Bug | **Agree, reproduced** — the audit's failing test is real | **Fixed** (`bool(...)` + new `held_reason` response field) |
| B2 | Quality | **Agree** — stale pins hide regressions (B1 hid inside them) | **Partially fixed** — the newest release test now reads `VERSION.txt`; new `test_v3511.py` locks every fix. The remaining ~30 stale per-version tests need the full overhaul (deferred) |
| B3 | Quality | **Agree** — three copies of the hub, binaries in git, ~30 per-release scripts | **Partially fixed** (esc2 removed, .gitignore). Twin-sync + embed tooling already automates the copies; full de-dup is a bigger refactor (deferred) |
| Section 5 ideas | — | **Agree in principle** | Deferred (Native Messaging, TLS, scoped tokens, CI) — larger features, not hardening fixes |
| Section 6 | — | Confirmed | No action — kept intact by this release (all gates re-run) |

**Audit corrections:**
1. **S4 / "Linux service runs as root"** — the shipped `advprint.service` is
   enabled per-user by `postinst` (`sudo -u "$U" systemctl --user enable`,
   with linger), and the unit file uses `WantedBy=default.target` (a user
   target). It becomes a root service only if someone enables it manually at
   system level. The permission fixes close the token exposure in both cases.
2. **S5 / "default is token_header_only: False"** — true for the built-in
   default dict and old installs, but `init_config()` has written
   `token_header_only: true` for every **new** install since v2.0. The
   exposure is "old installs only", which is why the default is not flipped
   in a hardening patch release.

---

## 2. What changed in v3.5.11 (code)

| Fix | File(s) | Change |
|---|---|---|
| S2 | `tool/unix/hub/advprint.py` (×2 twins) | `read_raw_body()`: chunk size must match `[0-9a-fA-F]{1,8}`; `_preauth_gate()`: `Transfer-Encoding: chunked` = large body → 401 before a byte is read |
| B1 | `advprint.py` | `/print` `auto_queued` wrapped in `bool(...)`; new `held_reason` response field for held jobs |
| S4 | `advprint.py` | `write_config_file()` → `os.open(..., 0o600)` + `fsync` + `os.replace` + chmod; `ensure_dirs()` → `mode=0o700` + chmod tightening |
| S4 | `installer/deb/data/advprint.service` | `NoNewPrivileges=yes`, `PrivateTmp=yes` (safe for the user-unit flow) |
| S5 | `advprint.py` | `CORS_HEADERS` += `("Referrer-Policy", "no-referrer")` → on every JSON/HTML/PDF response |
| S6 | `advprint.py` | `print_raw()` CUPS path → `tempfile.mkstemp(prefix="advprint-raw-", suffix=".prn")`, fd + file closed/unlinked in `finally` |
| S8 | `advprint.py` | `JOB_UPDATE_COLUMNS` frozenset; `db_update()` raises `ValueError` on unknown columns |
| S7 | `extension/content/hook.js` | `hasGesture()` — `window.print()` without `navigator.userActivation.isActive` falls back to the NATIVE print dialog |
| S7 | `extension/background.js` | `hookPrintAllow(tabId)` — max 3 page-triggered silent jobs / 10 s / tab; readable "rate limited" error |
| B3 | `tool/unix/hub/console.html` (+ embedded) | no-op `esc2(s){ return s; }` removed |
| B3 | `.gitignore` | `*.pem`, `extension-signing/` |
| B2 | `tests/test_v3510.py`, `tests/test_v3511.py` | version read from `VERSION.txt`; new lock-in tests for every fix |
| bump | full surface | VERSION.txt, manifest.json, advprint.py (VERSION/VERSION_NAME/console fallbacks/stat card), setup.nsi (7 spots), deb control, README / CHANGELOG / START-HERE / BUILD-WINDOWS.md, MANIFEST-3.5.11.txt |

**Deliberately NOT changed** (so no client, printer or workflow breaks):
`token_header_only` default, IPP pre-auth exemption, `page_url` behaviour,
extension ID / signing key, update-feed scope, Queue/Power-Switch v3.5.10
logic, Windows silent-execution guarantees.

---

## 3. S1 — signing key rotation runbook (owner decision)

The key in `extension-signing/advprint-printer.pem` must be treated as
compromise-candidate: it has been committed historically, and it derives
extension ID `likldbkamojokkfdlcjibiljpgbbnohc`, which the hub update feed
(`/extension/updates.xml`) and the deb forcelist policy reference over plain
HTTP. Rotation is NOT done in 3.5.11 because it renumbers the extension for
every installed browser and needs a coordinated cutover. When you decide to
rotate:

1. Generate a new key locally: `python tool/crx3.py gen-key extension-signing/advprint-printer-v2.pem`
   (never commit it; keep it in a password manager / CI secret).
2. Pack once to learn the NEW extension ID (crx3.py prints it), then replace
   the ID in: `scripts/build-all.py` (`EXPECTED_EXT_ID`), hub `advprint.py`
   (update feed + policy strings), `installer/deb/DEBIAN/postinst`
   (`EXTID=`), `extension/managed.json`, and any docs that reference the old ID.
3. Purge history: `git filter-repo --path extension-signing/advprint-printer.pem --invert-paths`
   → force-push → delete old release assets (they contain the old CRX).
4. Cut over: bump the version, publish updates.xml under the hub, remove the
   old forcelist entry from the policy JSON, uninstall the old extension
   everywhere.
5. Best long-term fix: publish through the Chrome Web Store (Google holds
   the key) and keep the self-hosted feed only as a fallback, served on
   loopback unless sharing is explicitly enabled.

Until then: keep the repo private, rotate the hub token regularly, and rely
on the existing gates (CRX signature verify, EXPECTED_EXT_ID guard).

---

## 4. S3 — page_url SSRF mitigations available today (owner decision)

While the server-side-fetch redesign is pending, you can reduce the attack
surface **without code changes**:

- Set `pdf_url_allowed_hosts` in config.json to the hosts your workflows
  actually print from — the guard then blocks `page_url` to everything else
  the moment you switch the page-source allow-list on in the console.
- Keep `ui_admin_mode` / management routes locked (already default), so only
  trusted machines can submit `page_url` jobs.
- Do NOT "fix" root-mode Chrome with `--no-sandbox` (audit note) — on Linux
  prefer running the hub as a normal user (`systemctl --user` flow the deb
  already installs).

---

## 5. Build & test status

- `python -m py_compile tool/unix/hub/advprint.py` — OK
- `scripts/embed_console.py` — console re-embedded into BOTH hub twins, twins byte-identical
- pytest: `tests/test_v3511.py` locks all fixes; `tests/test_v3510.py` survives version bumps; the audit's failing `test_v23_instant_auto_queue` passes again
- `scripts/build-all.py` full gate chain: CRX3 pack → EXPECTED_EXT_ID → embedded-CRX sync + filecmp → payload version guard → CRX verify → extension zip → NSIS stage → DEB (scanner-proof) → NSIS Setup EXE → SHA256SUMS

---

## 6. Carried guarantees (all re-verified in 3.5.11)

- v3.5.10 ONE POWER SWITCH (POPUP + CONSOLE + OPTIONS = THE SAME SWITCH)
  — untouched: the pushed `ext_prefs` mirror, the `_extPrefPushPending`
  no-auto-revert guard (last writer wins), the 1-minute
  `advprintExtPrefSync` alarm + popup-open sync and the LIVE Queue tab
  card all still pass their lock-ins and the behavioral simulation.
- v3.5.9 UNBREAKABLE DEB BUILD (SCANNER-PROOF STAGING) — untouched.
  The whole defense stays in `scripts/build-all.py`: `_read_visible()`
  visibility-retried reads, per-file staging verification before the
  tar, and the 3× stage/tar retry cycle.
- v3.5.8 REAL WINDOW BUTTONS + BRAND TITLE + TAB MEMORY — untouched.
- v3.5.7 SILENT WINDOWS (`CREATE_NO_WINDOW`, HIDE counts 21/6) —
  untouched; zero CMD flashes on every helper the hub launches.
- v3.5.6 LAN ADMIN CONSOLE + `ipp://` printer URLs, v3.5.5 full-source
  build kit (build.cmd / build-all.py gate chain) — untouched.
