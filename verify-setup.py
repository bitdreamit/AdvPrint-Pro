#!/usr/bin/env python3
# ============================================================
#  AdvPrint Pro - standalone NSIS installer integrity verifier
#  by Bit Dream IT - Innovative Healthcare Solutions
#
#  v3.5.28  "Installer integrity check has failed" triage tool.
#
#  Reproduces, in pure Python, the EXACT integrity gate the NSIS
#  stub runs when you double-click a Setup EXE (exehead/fileform.c
#  loadHeaders(), NSIS 3):
#    1. scans the file in 512-byte steps for the firstheader
#       (flags=0x0000000F mask, siginfo=0xDEADBEEF, nsinst =
#       0x6C6C754E 0x74666F73 0x74736E49 = "NullsoftInst");
#    2. checks length_of_all_following_data against the real
#       remaining file size  ->  catches TRUNCATED copies
#       (the "incomplete download" class);
#    3. CRC32 over bytes [512 .. firstheader+loa-4) compared with
#       the CRC stored in the last 4 bytes of the data block
#       ->  catches bytes MODIFIED after the build (antivirus
#       'repair', disk error, partial transfer);
#    4. decompresses the compressed header block (LZMA / zlib /
#       bzip2, whichever the installer uses) and requires exactly
#       length_of_header bytes  ->  catches a broken data block.
#
#  Usage:
#     python verify-setup.py <AdvPrint-Pro-Setup-x.y.z.exe> [more.exe ...]
#
#  Exit code 0 = every file PASSES (it will install).
#  Exit code 1 = at least one file FAILS (this is what triggers
#                the NSIS "Installer integrity check has failed"
#                dialog on the user's machine).
#  Works on any NSIS 3 installer, Windows / Linux / macOS.
# ============================================================
import bz2
import lzma
import os
import struct
import sys
import zlib

FH_SIG = 0xDEADBEEF
FH_INT1, FH_INT2, FH_INT3 = 0x6C6C754E, 0x74666F73, 0x74736E49
FH_FLAGS_MASK = 15


def _fmt(n):
    return "{:,}".format(n)


def _decompress_header(comp, want):
    """Best-effort decompression of the NSIS compressed header block.
    `comp` is the raw compressed span, `want` = length_of_header.
    Returns (ok, got, detail)."""
    # NSIS lzma: 5-byte props (0x5D + 4-byte dict size) then raw LZMA1
    if len(comp) > 5:
        try:
            filt = lzma._decode_filter_properties(lzma.FILTER_LZMA1, comp[:5])
            d = lzma.LZMADecompressor(format=lzma.FORMAT_RAW, filters=[filt])
            got = d.decompress(comp[5:], max_length=want)
            if len(got) == want:
                return True, got, "LZMA"
        except Exception:
            pass
    if comp[:3] == b"BZh":
        try:
            d = bz2.BZ2Decompressor()
            got = d.decompress(comp, max_length=want)
            if len(got) == want:
                return True, got, "bzip2"
        except Exception:
            pass
    if comp[:1] == b"\x78":
        try:
            d = zlib.decompressobj()
            got = d.decompress(comp, max_length=want)
            if len(got) == want:
                return True, got, "zlib"
        except Exception:
            pass
    return False, b"", "unknown/failed"


def verify_nsis(path):
    """Verify one installer. Returns (ok, problems, info).

    problems : list[str] human-readable FAILURES (empty when ok)
    info     : list[str] human-readable detail lines for the report"""
    problems, info = [], []
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        data = f.read()

    # 1. locate the firstheader exactly like the stub: chunked reads of
    #    512 bytes, signature must sit at a 512-aligned offset
    fh = -1
    off = 0
    while off + 28 <= size:
        if data[off + 4:off + 20] == b"\xef\xbe\xad\xde" + b"NullsoftInst":
            fh = off
            break
        off += 512
    if fh < 0:
        problems.append("no NSIS firstheader signature found - this file is "
                        "not a (complete) NSIS 3 installer")
        return False, problems, info
    info.append("firstheader @ offset %d (0x%X)" % (fh, fh))

    flags = struct.unpack_from("<I", data, fh)[0]
    loh, loa = struct.unpack_from("<2I", data, fh + 20)
    sig_ok = ((flags & ~FH_FLAGS_MASK) == 0)
    if not sig_ok:
        problems.append("firstheader flags 0x%X out of range - header is "
                        "damaged" % flags)
    info.append("fields: flags=0x%X length_of_header=%s "
                "length_of_all_following_data=%s" % (flags, _fmt(loh), _fmt(loa)))

    # 2. declared length vs real file size  (stub: "length_of_all > left")
    need = fh + loa
    if need > size:
        problems.append("TRUNCATED: the file is %s bytes shorter than its "
                        "own header declares (%s vs %s) - an incomplete "
                        "copy/download; re-copy the Setup EXE from dist\\ "
                        "and compare its SHA256 with "
                        "SHA256SUMS-<version>.txt"
                        % (_fmt(need - size), _fmt(size), _fmt(need)))
        return False, problems, info
    info.append("length: declared %s B from firstheader - fits the file %s"
                % (_fmt(loa),
                   "exactly" if need == size else
                   "(%s trailing bytes past the data block are ignored, "
                   "NSIS allows them)" % _fmt(size - need)))

    # 3. CRC32 over [512, fh+loa-4) vs the stored CRC at fh+loa-4
    #    (stub: reads chunks from offset 512 on, stops 4 bytes early,
    #    "end crc checking at crc" - tacked-on trailing data is ignored)
    end = fh + loa
    if end < 512 + 4:
        problems.append("data block too small to hold a CRC - corrupt file")
        return False, problems, info
    stored = struct.unpack_from("<I", data, end - 4)[0]
    calc = zlib.crc32(data[512:end - 4]) & 0xFFFFFFFF
    if calc != stored:
        problems.append("CRC MISMATCH: stored 0x%08X != computed 0x%08X - "
                        "bytes were modified AFTER the installer was "
                        "compiled (antivirus 'repair'/quarantine, disk "
                        "error or a partially transferred copy); add the "
                        "Defender exclusion for the project folder, "
                        "rebuild, and compare the fresh SHA256 with "
                        "SHA256SUMS-<version>.txt" % (stored, calc))
        return False, problems, info
    info.append("CRC: stored 0x%08X == computed 0x%08X (bytes %s .. end-4)"
                % (stored, calc, _fmt(512)))

    # 4. decompress the header block (stub's final gate)
    ok, got, how = _decompress_header(data[fh + 28:end], loh)
    if ok:
        info.append("compressed header: %s, decompressed %s/%s bytes"
                    % (how, _fmt(got and len(got) or 0), _fmt(loh)))
    else:
        problems.append("compressed header block failed to decompress "
                        "(length_of_header=%s) - data block damaged"
                        % _fmt(loh))
        return False, problems, info

    return True, problems, info


def main(argv):
    if len(argv) < 2:
        sys.stderr.write("usage: python verify-setup.py <Setup.exe> "
                         "[more.exe ...]\n")
        return 2
    bad = 0
    for path in argv[1:]:
        print("== %s" % path)
        if not os.path.exists(path):
            print("   [FAIL] file not found")
            bad += 1
            continue
        print("   size: %s bytes" % _fmt(os.path.getsize(path)))
        ok, problems, info = verify_nsis(path)
        for line in info:
            print("   [ok] %s" % line)
        for line in problems:
            print("   [FAIL] %s" % line)
        if ok:
            print("   VERDICT: PASS - this installer will pass NSIS's own "
                  "integrity check; if Windows still shows 'Installer "
                  "integrity check has failed', you are running a DIFFERENT "
                  "copy than this file (check Downloads / desktop copies)")
        else:
            print("   VERDICT: FAIL - this file triggers the NSIS error "
                  "'Installer integrity check has failed'")
            bad += 1
        print("")
    if bad:
        print("%d file(s) FAILED verification" % bad)
    else:
        print("all file(s) PASSED verification")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
