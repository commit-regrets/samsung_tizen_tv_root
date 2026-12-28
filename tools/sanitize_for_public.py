#!/usr/bin/env python3
"""Redact device/host identifiers from a copy of this repo, for a public release.

    python tools/sanitize_for_public.py <src_dir> <dst_dir>   # copy + redact
    python tools/sanitize_for_public.py --check [paths...]   # exit 1 if tokens found

Copy mode copies the files git tracks in <src_dir> to <dst_dir> (skipping logs
and build trees besides, and the private tooling listed in NOT_SHIPPED) and
replaces the known private tokens with placeholders, printing a per-token count
so you can see what was actually touched.  Untracked files are never copied
(see _tracked).  Deliberately a *copy*: the private repo is never modified in
place, and binary files (payload.dll, the shellcode blob) pass through
untouched so their md5s stay valid.

--check mode walks the given paths (default: this repo's tracked tree, including
ignored files like docs/codreview.md - hand-written notes are exactly what leaks)
and exits 1 if any private token is present.  Run it on the sanitized COPY
before publishing anything - the private tree legitimately contains tokens, and
NOT_SHIPPED is a copy-mode rule only, so --check still reports a token anywhere
it exists.

Ported from the research tree (recon/sanitize_for_public.py); the token list below
is this repo's seed.  Extend it when a new identifier enters the history - CHANGELOG
entries are the usual place (they record real addresses on purpose).

Review before publishing either way - this tool catches the known tokens only,
not identifiers you may have written in prose it has never seen.
"""
import shutil
import re
import subprocess
import sys
from pathlib import Path

# token -> placeholder.  Order matters (longest / most specific first).
SUBS = [
    # device identity
    ("<DUID>", "<DUID>"),
    ("<MODEL>", "<MODEL>"),
    ("<FIRMWARE_BUILD>", "<FIRMWARE_BUILD>"),
    ("<FIRMWARE>", "<FIRMWARE>"),
    ("<PLATFORM_INTERNAL>", "<PLATFORM_INTERNAL>"),
    # network: exact hosts first, then the remaining subnet prefixes
    ("<TV_IP>", "<TV_IP>"),
    ("<HOST_IP>", "<HOST_IP>"),
    ("<LAN>.", "<LAN>."),
    ("<VPN_GW>", "<VPN_GW>"),
    # trailing dot: "10.0.301" (the pinned SDK in payload/global.json) must not match
    ("<WIFI_SUBNET>.", "<WIFI_SUBNET>."),
    # operator home path (de-anonymization; found live on the public repo in
    # SMARTTHINGS-OFFLINE-2026-10-30.md and v42-design-brief.md, 2026-11-13).
    # The name is computed, never a literal: this file is itself copied and
    # redacted by itself, and an escaped literal would evade its own SUBS pass.
    ("C:\\Users\\" + Path.home().name, "<HOME>"),
    # rotated beacon tokens that appeared in changelog prose (the bare-hex
    # prose form is the shape no regex can pick out safely - these exact
    # literals are dead credentials, so redact them precisely).  Add the
    # token being retired here AT ROTATION TIME; never the live one.
    ("<ROTATED_TOKEN>", "<ROTATED_TOKEN>"),
    ("<ROTATED_TOKEN>", "<ROTATED_TOKEN>"),
    ("<ROTATED_TOKEN>", "<ROTATED_TOKEN>"),
    ("<ROTATED_TOKEN>", "<ROTATED_TOKEN>"),
    # real firmware build suffix inside the masked model family
    # (browser_payload.js constants comment; found by the 2026-11-13 audit)
    ("<FW_BUILD>", "<FW_BUILD>"),
]

SKIP_DIRS = {".git", "__pycache__", ".venv", "node_modules",
             "server/logs", "logs", "payload/obj", "payload/out", "payload/bin",
             ".zcode"}
# Private tooling that must never SHIP.  The push guard cannot work in a public
# copy: its allowlist names the private remote (shipping it leaks that name, or
# redacts the case pattern into a hook that rejects every push), and its test
# demands an installed hook a fresh clone cannot have.  Drop both from copies;
# test_all skips its layer when the test file is absent (found 2026-11-17
# reviewing the DU7170 PR base).  Deliberately separate from SKIP_DIRS: copy
# mode drops these, but --check keeps scanning a tree that contains them -
# "private today" is not "safe to publish", and a token leaked into the guard
# is still a leak (review 2026-11-18).
NOT_SHIPPED = {"tools/hooks", "tools/test_push_guard.py"}
# The old SKIP_SUFFIX (.pyc/.dll/.exe) is gone: copy mode publishes tracked
# files only (see _tracked), and the tracked server/payload.dll must ship, so
# a suffix filter is both unnecessary and a trap for the next reader.

# Per-deploy 8-hex credentials the known-token list cannot anticipate.  Both
# the v41 beacon token (`tok=` in beacons/docs, `beacon_token` in state.json)
# and the v40 pairing token are generated at deploy time, so a list-only check
# would pass a tree that still carries the live one (found 2026-10-27).  The
# TOKEN_FILE= form is the deploy-transcript prose (`TOKEN_FILE=<ROTATED_TOKEN>`) -
# the live v49.2 token shipped on the public repo in exactly that form on
# 2026-11-13 because only the tok=/JSON shapes were covered (P1, security
# audit).  All three are deploy-credential shapes; rotate, don't publish.
TOKEN_RES = (
    re.compile(r"(?i)\btok\s*[=:]\s*([0-9a-f]{8})\b"),
    re.compile(r'("beacon_token"\s*:\s*")([0-9a-f]{8})(")'),
    re.compile(r"(?i)\btoken_file\s*=\s*([0-9a-f]{8})\b"),
    re.compile(r'("tok"\s*:\s*")([0-9a-f]{8})(")'),
)
# where the token value lives in each match (the two JSON shapes capture the
# surrounding quotes/whitespace as groups 1/3 and the value as group 2)
_VALUE_GROUP = {0: 1, 1: 2, 2: 1, 3: 2}
# `tok=deadbeef` is the documented forged-token negative test, not a credential.
TOKEN_ALLOW = {"deadbeef"}

# The token list lives in this file and its fixtures, so --check would always
# flag itself.  Not skipped in copy mode (a public copy has no need for the
# real tokens either - they redact to placeholders like everything else).
SELF_FILES = {"tools/sanitize_for_public.py", "tools/test_sanitize.py"}


def _matches(paths, rel: Path) -> bool:
    parts = rel.parts
    if any(p in paths for p in parts):
        return True
    joined = "/".join(parts)
    return any(joined == d or joined.startswith(d + "/") for d in paths)


def _is_skipped(rel: Path, *, drop_private: bool = False) -> bool:
    if _matches(SKIP_DIRS, rel):
        return True
    return drop_private and _matches(NOT_SHIPPED, rel)


def _iter_files(base: Path, *, drop_private: bool = False):
    for path in sorted(base.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(base)
        if _is_skipped(rel, drop_private=drop_private):
            continue
        yield path, rel


def _tracked(src: Path):
    """The paths git tracks in src (posix), or None if src is not a worktree.

    Copy mode publishes TRACKED files only.  The working tree also holds
    gitignored artifacts that were never reviewed for release: build trees,
    runtime logs and the kernel RAM dumps under ghidra/ (~20 MB of live
    kernel memory) - the 2026-11-13 snapshot build copied all of them until
    this filter existed.  Nothing leaves the tree unless git tracks it.
    """
    try:
        out = subprocess.run(["git", "-C", str(src), "ls-files", "-z"],
                             capture_output=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        return None
    return {p.decode("utf-8", "surrogateescape") for p in out.split(b"\x00") if p}


def _remote_tokens(src: Path):
    """Redaction tokens for every git remote of src, longest first.

    The push-guard allowlist and CHANGELOG prose name the private backup
    remote (found in review 2026-11-14: the GitLab URL was written into the
    changelog, which is exactly what the public snapshots are built from).
    Rather than hardcoding remote URLs into this file - it is itself copied
    and published, so a literal would leak through its own SUBS pass - the
    remote list is read from the source worktree at run time.  Each remote
    contributes three tokens: the raw URL, the host:path / host/path form,
    and the namespace/project segment (which also matches prose globs like
    `*host[:/]namespace/project*`).  All map to <PRIVATE_REMOTE>; a public
    copy of this tool then has no remote names in it either.
    """
    try:
        out = subprocess.run(["git", "-C", str(src), "remote", "-v"],
                             capture_output=True, check=True).stdout.decode(
            "utf-8", "surrogateescape")
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        return []
    toks = set()
    for line in out.splitlines():
        parts = line.split()
        if len(parts) < 2 or parts[-1] != "(fetch)":
            continue
        url = parts[1]
        toks.add(url)
        stripped = re.sub(r"^(git@|ssh://(git@)?|https://)", "", url)
        stripped = stripped.removesuffix(".git")
        toks.add(stripped)
        # namespace/project = everything after the FIRST ":" or "/" of the
        # host part (greedy .* would leave only the bare project name)
        path_seg = re.sub(r"^[^:]*[:/]", "", stripped)
        if "/" in path_seg:
            toks.add(path_seg)
    return [(t, "<PRIVATE_REMOTE>") for t in sorted(toks, key=len, reverse=True)
            if len(t) >= 8]


def _read(path: Path):
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None  # binary (or unreadable): never rewrite


def _find(text: str, extra=()):
    """[(token, count)] for one file, known tokens first, then live-shaped ones."""
    counts = {}
    for token, placeholder in list(SUBS) + list(extra):
        if token == placeholder:
            continue  # a public copy redacted its own SUBS list; placeholders
        n = text.count(token)  # are the expected state there, not a leak
        if n:
            counts[token] = n
    for idx, rx in enumerate(TOKEN_RES):
        g = _VALUE_GROUP[idx]
        for m in rx.finditer(text):
            value = m.group(g)
            if value in TOKEN_ALLOW:
                continue
            if idx == 0:
                label = f"tok={value}"
            elif idx == 1:
                label = f'beacon_token:"{value}"'
            elif idx == 2:
                label = f"TOKEN_FILE={value}"
            else:
                label = f'"tok":"{value}"'
            counts[label] = counts.get(label, 0) + 1
    return list(counts.items())


def do_copy(src: Path, dst: Path) -> int:
    if not src.is_dir():
        print(f"not a directory: {src}")
        return 2
    if dst.exists():
        print(f"refusing to overwrite existing {dst}")
        return 2

    tracked = _tracked(src)
    if tracked is None:
        print("refusing to copy: source is not a git worktree "
              "(copy mode publishes tracked files only - see _tracked)")
        return 2
    remote_subs = _remote_tokens(src)

    counts = {token: 0 for token, _ in SUBS}
    copied = 0
    untracked = 0
    for path, rel in _iter_files(src, drop_private=True):
        if rel.as_posix() not in tracked:
            untracked += 1
            continue
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        text = _read(path)
        if text is None:
            shutil.copy2(path, target)      # binary: pass through untouched
            copied += 1
            continue
        for token, placeholder in list(SUBS) + list(remote_subs):
            n = text.count(token)
            if n:
                counts[token] = counts.get(token, 0) + n
                text = text.replace(token, placeholder)
        # per-deploy credentials: same shape, unknown value.  Each TOKEN_RES
        # gets a matching replacement (JSON forms keep their surrounding
        # quote groups; the assignment forms collapse to the canonical
        # prefix + <BEACON_TOKEN>).
        def _json_repl(m):
            if m.group(2) in TOKEN_ALLOW:
                return m.group(0)
            return m.group(1) + "<BEACON_TOKEN>" + m.group(3)

        text, n1 = TOKEN_RES[0].subn(
            lambda m: "tok=deadbeef" if m.group(1) in TOKEN_ALLOW
            else "tok=<BEACON_TOKEN>", text)
        text, n2 = TOKEN_RES[1].subn(_json_repl, text)
        text, n3 = TOKEN_RES[2].subn(
            lambda m: "TOKEN_FILE=deadbeef" if m.group(1) in TOKEN_ALLOW
            else "TOKEN_FILE=<BEACON_TOKEN>", text)
        text, n4 = TOKEN_RES[3].subn(_json_repl, text)
        if n1 or n2 or n3 or n4:
            counts["<BEACON_TOKEN>"] = counts.get("<BEACON_TOKEN>", 0) + n1 + n2 + n3 + n4
        target.write_text(text, encoding="utf-8", newline="")
        copied += 1

    print(f"copied {copied} tracked files -> {dst} "
          f"(skipped {untracked} untracked)\n")
    print("redactions:")
    for token, n in counts.items():
        if token == "<PRIVATE_REMOTE>":
            print(f"  {'<PRIVATE_REMOTE> (git remotes)':<40} {n:>4}")
            continue
        flag = "" if n else "   (not found)"
        print(f"  {token:<40} {n:>4}{flag}")
    return 0


def do_check(paths) -> int:
    bad = 0
    for p in paths:
        base = Path(p).resolve()
        # remote URLs are per-worktree: derive the dynamic tokens from the
        # tree being checked (a file path falls back to its parent)
        probe = base if (base / ".git").exists() else base.parent
        extra = _remote_tokens(probe) if (probe / ".git").exists() else []
        files = _iter_files(base) if base.is_dir() else [(base, Path(base.name))]
        for path, rel in files:
            if rel.as_posix() in SELF_FILES:
                continue
            text = _read(path)
            if text is None:
                continue
            for token, n in _find(text, extra):
                print(f"  {token:<24} x{n:<4} {rel}")
                bad += n
    if bad:
        print(f"\nFAIL: {bad} private token occurrence(s). "
              f"Sanitize the copy before publishing "
              f"(or extend SUBS if this is a new identifier).")
        return 1
    print("OK: no private tokens found")
    return 0


def main() -> int:
    argv = sys.argv[1:]
    here = Path(__file__).resolve().parent
    root = here.parent
    if argv and argv[0] == "--check":
        return do_check(argv[1:] or [root])
    if len(argv) != 2:
        print(__doc__)
        return 2
    return do_copy(Path(argv[0]).resolve(), Path(argv[1]).resolve())


if __name__ == "__main__":
    sys.exit(main())
