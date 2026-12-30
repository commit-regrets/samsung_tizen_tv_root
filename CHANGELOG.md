# Changelog

All notable changes to this toolkit, newest first. Dates are day-level and times
are deliberately omitted — the *why* of a change belongs here, the *how* belongs
in `docs/`.

**Maintenance rule:** every change to the scripts, payload, server or docs gets an
entry here, under `Unreleased` if it is not part of a dated batch. A change with no
entry is an incomplete change. `AGENTS.md` repeats this rule for agents.

> **Archive:** the 2026-10-20 .. 2026-10-25 entries (the v1..v37 payload
> lineage, the boot-tuning passes, the browser-chain bring-up) moved to
> [`docs/CHANGELOG-ARCHIVE.md`](CHANGELOG-ARCHIVE.md) - verbatim, nothing
> edited. New entries still go here.

---

## 2026-12-30 — docs: README refreshed for v50; TV Plus — the 2026-12-20 manifest change did not stop the prelaunch

**Why:** after the `0ae1878` release the owner noticed the public README was
not updated. It was last touched with v49 and still said the payload is v47,
called the app-repair step "the v49 payload", presented the two-key TV Plus
fix as sufficient, and predated the v50 busname fix and the carve-band
correction of 2026-11-05.

**README.md**

- State table: payload v47 -> v50 (still pointing at the `AGENTS.md` state
  row for md5/size - the docs gate forbids artifact numbers outside it).
- "How it works" step 4 and the debloat section now say what the boot step
  re-applies, including the v50 step: masking a D-Bus-activated service also
  needs its generated activation unit stopped, or callers of the bus name wait
  out their timeout (the soundbar volume stall).
- TV behaviour: the two TV Plus keys are necessary but no longer sufficient
  since the TV Plus 8.3.x update; there is no confirmed fix short of
  disabling the app (observation below).
- Porting: the 156 MiB carve band is real RAM the kernel allocates from whose
  contents the video nodes cannot read back. The README still said kernel
  objects never live there - refuted 2026-11-05 (`OPEN-ISSUES` item 2).
- Documentation table: the TV Plus row rewritten; `docs/PUBLISHING.md` added
  (it explains why two private tool files are absent from a public copy).
- `debloat/README.md`: the contract sentence no longer calls the mask replay
  "unchanged in v46" (v49 and v50 extended it).
- `docs/OPEN-ISSUES.md`: the "Current state" heading still said TV runs v48
  (it introduced the 2026-11-05 snapshot below it). The heading now carries
  the current facts (v50, 73 rows, 29 masks, `tv_health` 17/17 on
  2026-12-20) and a pointer to the kept snapshot; "SmartThings online /
  hardware lanes green" were 2026-11-05 observations and are no longer
  claimed in the heading.

**TV Plus observation (read-only, over the root channel; no TV change).**
To word the README's TV Plus status, the pending cold-boot check of the
2026-12-20 entry was looked at on the live set, up since a 2026-12-28 boot the
PC did not witness (the server was not running). The runtime manifest still
reads `prelaunch.support=false`, yet TV Plus is running: a `/usr/bin/wrt`
process with `HEPsqFNie0.tvplusstandalone` on its command line, started about
37 minutes after boot, `launch_mode=backgroundAtStartup` (decoded from the
base64 app-control extra) - the prelaunch path again. So the runtime-manifest
edit is not sufficient; whether the read-only package copy governs is open.
Not observed: whether it took the foreground, and what triggered the launch
37 minutes in. `widgetinfo` did not record that launch, so it is not an
indicator.

Two corrections to the check itself went into `docs/TVPLUS-AUTOSTART.md`: the
old verify criterion ("no process whose executable is under the app
directory") can never match, because a web app's process executable is
`/usr/bin/wrt` - the doc now scans command lines, notes `CLK_TCK` 250 for
start times, and says to look again within the first hour; and its status
line now reads "no confirmed fix". `tv_health` does not check any of this
(unchanged).

Still the owner's decision: disable the app (`pkgcmd -D` - guaranteed, but it
blocks manual launching), or keep investigating what triggers the preload.

**Private tree only - the push-guard selftest was red on a checkout artifact.**
`tools/test_all.py` failed just its `push-guard` layer: the working-tree copy
of `tools/hooks/pre-push` had been rewritten with CRLF (its mtime says
2026-12-20; the committed blob is LF), so the selftest's byte comparison with
the installed hook and its LF check failed. The file has no extension, so the
`*.sh` LF pin never reached it. `.gitattributes` now pins
`tools/hooks/pre-push` to LF, and the working copy was restored from the
committed blob. The pin is the change; the restore is this machine only.

## 2026-12-28 — ops: public release `0ae1878` - v50, the `dbusnames` health check and the 2026-11-17 publish tooling reach the public repo

**Why:** the public `main` was still the 2026-11-13 snapshot (`5cef160`). The
2026-11-17 "rev 3" snapshot was prepared in a staging folder but never pushed,
and the 2026-12-20 work (v50, the soundbar-volume fix) came after it, so none
of it was public (owner, 2026-12-28: "this was not pushed to github").

**What shipped:** public `main` `5cef160..0ae1878` - "Public release
2026-12-28: payload v50 (generated D-Bus activation units stopped; soundbar
volume stall fixed), dbusnames health check, publish tooling, TV Plus
prelaunch findings" - one commit on top of the previous snapshot
(fast-forward, no force): 27 files, +1140/-237. It carries `payload/Program.cs`
+ `server/payload.dll` v50 (48,128 B), the `dbusnames` check and its tests,
`debloat/tools/mask.sh` + `registry.tsv`, the docs and this changelog through
2026-12-20, and the sanitizer changes of 2026-11-17. Because of `NOT_SHIPPED`
the public tree loses `tools/hooks/pre-push` and `tools/test_push_guard.py`
(both had shipped with the 11-13 snapshot).

**How (the documented procedure, unchanged):** sanitized copy built from the
clean private tree at `9292b95` with `tools/sanitize_for_public.py` into a
fresh folder (137 tracked files copied, 71 untracked skipped, 2 private files
dropped); the five gates run in the copy - `test_all` green with the two
by-design SKIPs (`sanitize`, `push-guard`), `sanitize --check`, `embed
--check`, `build --check-embedded`, `update_state --check`; then the copy was
mirrored into the separate staging clone (no hook, GitHub as its only
remote), `--check` and the three cheap gates re-run on the staged tree, and
the push made from there - never from this private tree.

**Beyond the sanitizer's token list:** none of the 19 beacon tokens the server
has ever accepted (used + revoked) occurs anywhere in the copy - text, or the
DLL's bytes in UTF-8 and UTF-16; no LAN IP beyond test fixtures and the
already-public `192.168.1.50` usage example; no Windows path, user name or PC
hostname; no MAC or email; every 8-hex value on the added lines classified
(artifact md5 prefixes, a date in backup file names, synthetic test tokens).
The two 11-14 "ops" entries name the backup only as "private GitLab".

**Known consequences:**

- The open DU7170 port PR (#1, head `994759a`, based on `5cef160`) now
  conflicts in `CHANGELOG.md` (both add entries on top) and in
  `server/payload.dll` (binary - unavoidable with any payload update on
  `main`); a `git merge-tree` simulation showed `docs/OPEN-ISSUES.md` and
  `server/server.py` merging cleanly. The PR needs a rebase.
- One cosmetic dangling link: the 2026-11-13 ops entry (below) links to
  `tools/hooks/pre-push`, which the public tree no longer has
  (`docs/PUBLISHING.md` §4 says why). Left as historical wording.
- Local leftovers: the sanitized copy `../tvroot-pub-2026-12-28/` (the gate
  run leaves `server/logs/` and `__pycache__` in it) is disposable, and the
  never-pushed 2026-11-17 folder `../tvroot-rev3/` is superseded by this
  release.

## 2026-12-20 — TV state: TV Plus still prelaunched after its 8.3.025 update; launcher path found, targeted manifest change pending cold boot

Owner reported Samsung TV Plus still opening after a restart. The two settings
from the 2026-11-13 fix still read correctly in system and user:
`autorun_tv_plus = False`, `auto_start = 1`,
`/opt/usr/apps/tvplus_autorun_enable` absent, `startup_appid` and
`booting_appid_backup = com.samsung.tv.csfs` (Home). Several follow-up leads
were tested on real cold boots; none of the earlier hypotheses was sufficient.

- **App updates after the original fix:** `HEPsqFNie0` (TV Plus) went
  8.2.008 -> 8.3.016 on 2026-11-25 -> 8.3.025 on 2026-12-02, from
  `/var/log/appfw/app-installers/installation-history.log`. The 2026-11-13
  verification was against 8.2.008. All three update gates still read off.
- **Stale boot-source flag (cleared, not sufficient):**
  `/opt/usr/apps/bstr_tvplus_mode` (2026-11-05) and `bstr_csfs_mode`
  (2026-11-13) both existed. `boot-helper-dyboost-tv` prefers the TV Plus file
  when both exist. It was moved to
  `/opt/usr/data/bstr_tvplus_mode.bak-20261220`, `/tmp/tvplus_ready` removed,
  and the next cold boot still launched TV Plus with only `bstr_csfs_mode`
  present.
- **Recent-use prelaunch state (cleared, not sufficient):** TV Plus had
  `use_count=67` and a launch date in `widgetinfo` in
  `/opt/dbspace/.webappservice.db`. Those fields for
  `HEPsqFNie0.tvplusstandalone` and `com.samsung.tv.tvPlusDeeplinker` were
  zeroed (backup `/opt/usr/data/webappservice.db.bak-20261220-recent`); the
  next cold boot relaunched TV Plus and recreated the use record.
- **Last-source keys (reset, overwritten at boot):** set `db/boot/last_service`
  to `dtv`, cleared `db/bms-service/current_serviceid`, and set
  `db/appfw/current_fullscreen_appid_backup` to Home in both layers (original
  values saved in `/opt/usr/data/tvplus-autostart-state-20261220.bak`). The next
  boot put them back to `vc-service` / the TV Plus service id / TV Plus.
- **Actual caller found in the early boot process arguments:** the TV Plus
  process was launched with `caller_process=org.tizen.litewebappservice`,
  `caller_pid=835`, and `launch_mode=backgroundAtStartup`. Both Home and the
  TV Plus process were running within the first seconds; TV Plus was
  fullscreen by t=38.9 s, before the root payload was available. This is
  Tizen **prelaunch** of a recently used web app, not `autorun_tv_plus` or
  `app-boot-manager`. Disassembly of
  `/usr/apps/org.tizen.litewebappservice/bin/litewebappservice` confirms the
  `backgroundAtStartup` preload path and
  `was_inner_check_recently_used_app`; its `wepPreload` routine runs at
  service start and `db/first_screen/type`, `booting_appid` and
  `current_fullscreen_appid` read Home at that point.
- **Current targeted change (cold boot pending):** TV Plus's runtime manifest
  `/opt/usr/apps/HEPsqFNie0/res/config.xml` advertised
  `prelaunch.support=true`; it now says `false`
  (backup `/opt/usr/data/tvplus-prelaunch-res-config.bak`). The inner package
  copy `res/wgt/config.xml` is read-only and still says `true` (backup
  `/opt/usr/data/tvplus-prelaunch-wgt-config.bak`); it is not yet known which
  copy `litewebappservice` uses. TV Plus was **not disabled** and remains
  installed; a cold boot after this edit is the remaining check. A TV Plus
  update can overwrite the edited manifest.

`docs/TVPLUS-AUTOSTART.md` was rewritten with the three-layer chronology,
exact evidence, backups, revert steps and verification criteria. The previous
2026-11-13 two-key instructions remain necessary but are not sufficient for
the updated TV Plus. Do not disable TV Plus without a fresh owner decision:
the owner declined disabling because it also blocks manual launching.

## 2026-12-20 — tests: lock the generated-busname / D-Bus stall regression into live health and failure fixtures

**Why:** v50 fixed the masked-`data-service` soundbar stall, but the original
tests could not have caught it: the service was correctly masked and stopped,
the dependency gate checked only systemd `Requires=`, and `tv_health` checked
only listed services. Nothing asserted the state of the generated
`/run/systemd/generator.late/*.busname` activation units, or compared the
payload's `busnames=` claim with the live TV.

- `tools/tv_health.py` gains the 17th check, **`dbusnames`**. It asks the TV
  which generated `.busname` units map to the current mask list, requires each
  to be `inactive` or `failed`, and requires the newest mask beacon's
  `busnames=<found>/<left>` to match the live count with `left=0`. A missing
  field, unreadable live state, a leftover, an active unit or a count mismatch
  fails the check. This is independent of the payload's self-report.
- `tools/test_tv_health.py` grows from 16 to 17 checks, adds five `dbusnames`
  mutations (live unit active, live state unreadable, beacon field missing,
  beacon leftover, live/beacon count mismatch), and exercises `read()` for the
  generator scan and beacon parse.
- `tools/test_debloat.py` adds a failure-path fixture: a generated busname
  unit that remains `active` after its stop must fail `mask.sh` with
  `busnames=1/1`, not report a clean run.
- The live check on the already cold-booted v50 TV passes **17/17**
  (`dbusnames - live-down=3/3 beacon=3/0`). The `AGENTS.md` tool table and
  `docs/TESTING.md` record the new count and meaning.

## 2026-12-20 — v50: stop generated D-Bus activation units; fixes the masked `data-service` soundbar volume stall

**Why:** with a Samsung soundbar on HDMI eARC each volume step took ~3 s and
quick presses were dropped; TV speakers were fine and a cold boot helped until
the boot mask step ran. The blocking path was independently confirmed from the
TV binaries: `hdmicec-service`'s CEC volume handler calls
`CCECManager::SendRemoconKPILog` -> `SendKPILogging` ->
`KPILogFramework::CLogger::AddEventLogSync`; that function calls
`g_dbus_connection_call_sync` with a literal **3000 ms** timeout and returns the
success value even when the call fails. The call is to `org.tizen.tv.logger`,
owned by the masked `data-service.service`.

The first explanation ("no owner, so the bus waits") was incomplete. The hang
goes through systemd-dbus1-generator's `/run/systemd/generator.late/*.busname`
units. While such a unit is active/listening for a masked service, kdbus keeps
the caller's message pending for the full method timeout. That was reproduced
on `org.tizen.tv.logger` (4 s and 2 s client timeouts) and independently on
`net.auad`; stopping the generated `.busname` unit removes the name from
`busctl list` and calls fail immediately with `Destination ... not known`.
Hand-written vendor `.busname` units (SWU/firmware) returned an error promptly
and are not this path.

**Fix (v50):** `MaskServices()` in `payload/Program.cs` scans
`/run/systemd/generator.late/*.busname`, matches each unit's `Service=` against
the live mask list, then — after the services are confirmed stopped — issues
one batched `systemctl --no-block stop` for those activation units and polls
`systemctl is-active` until none is active/activating/reloading/deactivating.
Unreadable generated files or leftover active units count in `fail`, never as
clean. The result beacon gains `busnames=<found>/<left>` (expected `3/0` here).
`debloat/tools/mask.sh` mirrors the step and its offline fixtures cover a
matched generated unit plus an unrelated non-masked one. The service stays
masked: **29 units / 23 binaries / 73 apps are unchanged and KPI uploads stay
off**.

A reversible test also proved that unmasking `data-service` with a
`PrivateNetwork=yes` drop-in gives it a network-isolated owner and makes the
logger call return immediately; it is a viable fallback but not the chosen fix.
The independent pass corrected the earlier report: the logger timeout constant
is 3000 ms; the generated busname units (not merely a missing owner) are the
hang mechanism; `63` library-loading processes in one snapshot are not proven
to be 63 distinct programs; and the `data-service` RSS cost should not be read
as PSS.

Deployed 2026-12-20 14:53: `SIZE=48128`, md5
`b2463b45872d64fecfe91cdd630a9a5e`, `PREV_IL=55a2714c`, `TOKEN_FILE=<BEACON_TOKEN>`,
`COPY=ok`, `DEPLOY_DONE`; the restart rooted after 20 s and the mask thread
beaconed `masks=29 stopped=29 killed=1 fail=0 missing=0 activating=1
listed-activating=0 loop-check=ok newhome=set(1),loop-active busnames=3/0`.
To exercise the new path, the three generated busname units were re-armed
active/listening with both services still masked, then the payload was
restarted: `busnames=3/0` again, all three units inactive/dead, no names in
`busctl list`, and calls returned `Destination ... not known` in under 1 s.
**Cold-boot acceptance PASSED 2026-12-20 19:14-19:15** after the user's power-cycle: the latest boot launched attempt 1 at t=28, high-alloc fast-exit t=39, attempt 2 `self-patch uid=0` t=44, `ROOTCHAN` t=44, and `masks=29 stopped=29 killed=3 fail=0 missing=0 activating=10 listed-activating=0 loop-check=ok newhome=set(0),loop-started busnames=3/0` at t=49, with `art=b2463b45`. Live after it: all three generated busname units inactive/dead, none of `org.tizen.tv.logger`, `org.tizen.tv.dataservice` or `net.auad` in `busctl list`, calls failed `Destination ... not known` in under 1 s, and `tv_health` 16/16.

Also updated: `docs/state.json` / `AGENTS.md` (v50 and the live evidence),
`docs/OPEN-ISSUES.md` item 9 (now fixed; item 10 `ghdaemon` stays open),
`docs/LOGGUIDE.md` (the `busnames=` field), `debloat/AGENTS.md` discipline 15,
and the two `data-service` rows in `debloat/registry.tsv`. Three binaries were
copied read-only to the ignored `out/soundbar-review-20261220/` folder for
analysis; the investigation paid for both live restarts and short
`PrivateNetwork=yes` runs of `data-service` (the first only after the drop-in
was installed; no uploads were possible) and restored the mask and policy files
after each test.

## 2026-11-17 — publish tooling: the private push guard no longer ships; the token selftest skips honestly in a copy

Reviewing the DU7170 PR's export base (public rev `5cef160`) found the
published snapshot failing three offline layers through no fault of the
contributor — a sanitized copy of that base reproduces exactly `sanitize`,
`push-guard` and `server-unit`:

- **sanitize selftest vs itself**: copy mode rewrites every tracked file,
  `tools/test_sanitize.py` included (only `--check` exempts `SELF_FILES`), so
  the copy's fixtures carry placeholders where the raw tokens should be. That
  fails thirteen checks: ten `token gone:` checks compare a placeholder against
  an output that legitimately contains it, and three are self-contradictory —
  two literally `X in out and X not in out` (`rotated-token literal redacted`,
  `fw build redacted`) and `widened tok shapes redacted` contradicting the
  `server.py` JSON check. They can never pass in a public copy. The selftest
  now detects the redaction from the fixtures' own values (`TOKENS["tv_ip"]` /
  `TOKENS["duid"]` start with `<`) and exits 77 — the documented layer skip —
  with the reason printed. The full selftest still runs in the private tree.
- **push guard in a public clone**: `test_push_guard.py` demanded an installed
  `.git/hooks/pre-push`, which a fresh clone cannot have — the base's only
  push-guard failure. The hook itself is private policy: the tracked hook on
  `develop` is the allowlist naming the private GitLab (the older `5cef160`
  copy is the denylist naming the *public* remote), so shipping it either leaks
  the private remote name or, redacted, breaks the case pattern into a hook
  that rejects every push. A new `NOT_SHIPPED` set now drops both the hook and
  its test from copies, deliberately separate from `SKIP_DIRS` so `--check`
  still scans a tree that contains them (a private file is not a safe file;
  2026-11-18 review pass). `test_all` reports a documented SKIP only when both
  are absent; if `tools/hooks/pre-push` is present without the test it fails,
  because that is a private tree, not a public copy.
- **server-unit fixtures vs the sanitizer**: `test_server_unit.py`'s token
  fixtures embedded 8-hex tokens inside redaction-shape contexts —
  `"tok": "<BEACON_TOKEN>"` in the malformed-rows fixture (the export base's only
  server-unit failure; the copy's fixture carried a placeholder the parser
  rightly refuses) and the real retired `<ROTATED_TOKEN>` throughout the revocation
  block (two further failures on `develop`, where those checks postdate the
  base). The valid token is now built by concatenation (`"0123" + "abcd"`) and
  the revocation block uses a synthetic token (`0badc0de`), so every check
  runs identically in the private tree and in copies.
- **`test_sanitize.py`'s "skipped trees not copied" fixture** now locks the
  new skips (tracked `tools/hooks/pre-push` + `tools/test_push_guard.py` must
  not ship).

No user-facing content changes: the sanitized export's `--check` is clean
before and after, and `--check` on the private tree still reports the guard
files because `NOT_SHIPPED` is copy-mode only. The change is tooling/test-side,
but it does change what the snapshot ships (two private files fewer). The
export rev built after this entry is the first one whose fresh-clone `test_all`
passes: every runnable layer OK plus the two documented skips (`sanitize`,
`push-guard`).

## 2026-11-14 — ops: private GitLab backup for develop; push guard flips to allowlist

Owner asked for the full private history to have a remote home (the 2026-11-13
"pushed then deleted" incident was only survivable by luck). Created the
private GitLab backup (host and path deliberately NOT recorded here — the
changelog is what the public snapshots are built from; the allowlist in
`tools/hooks/pre-push` and `.git/config` name it) via GitLab push-to-create
(the SSH key was already registered; push-to-create projects default to
Private) and pushed `develop` there — a real remote copy of the private
lineage, while the public GitHub `main` keeps receiving sanitized snapshots
only.

The pre-push guard flipped from denylist to **allowlist** as part of this: it
now refuses EVERY remote except the backup URL (a denylist cannot catch a repo
that does not exist yet, and a same-name repo on another host would pass). The
scp-style URL needed a leading glob — `host:path` does not match a
host-anchored pattern (found in the first push attempt).
`tools/test_push_guard.py` asserts the GitHub URLs, a different GitLab repo
and foreign remotes are refused, and all three URL spellings of the backup are
allowed. Privacy verified: unauthenticated access to the GitLab project lands
on the sign-in wall (302 → 403). Refusal verified live: the revoked `<ROTATED_TOKEN>`
beacon probe stayed out of `beacons.log` while the live-token probe was
admitted, on the server the review restarted (port-80 owner pysrv, started
00:14, post-`fc260e1`). Installed `.git/hooks/pre-push` and the tracked copy
updated together; 18/18 layers green.

## 2026-11-14 — review: 2026-11-13 security pass (sanitizer, push guard, rotation)

Review of the six commits after the v49.2 acceptance (`72533c2..75cf188`).

**Verified good.** The public snapshot `5cef160` (origin/main, 139 files,
2.3 MB) carries no private literal: no LAN IP, no operator name/path, none of
the four retired tokens, no live token, no `<FW_BUILD>` fw build, no logs/dumps.
`sanitize_for_public.py --check` passes on the extracted tree. The push guard is
tracked `100755`, installed byte-identical in `.git/hooks`, refuses the public
remote and allows others; the sanitizer's tracked-only copy mode correctly
ships `server/payload.dll` while refusing a non-worktree; `test_sanitize` /
`test_push_guard` are registered and all 18 layers pass. The rotation itself
worked: the TV's new token is accepted end-to-end and the old one is gone from
every tracked file.

**P1 — rotation did not revoke.** `BEACON_TOKENS_USED` deliberately keeps every
token that ever admitted a beacon, so the leaked `<ROTATED_TOKEN>` (and 16 other
historical tokens) stayed valid after the rotation. Proven live: a forged
`DSHROOT tok=<ROTATED_TOKEN> …` sent from the PC was admitted to `TV_PEERS` and
appended to `beacons.log`, while an unknown token was refused - so anyone who
kept the token from the public window could still forge beacons and claim the
shell slot. The changelog's "nothing with it has been accepted since" only
observed TV-originated beacons.

**Fix.** `server/server.py` gains `BEACON_TOKENS_REVOKED`, read from
`logs/beacon-tokens.revoked` (one 8-hex token per line, `#` comments,
git-ignored), and `_beacon_token_status()`: revocation wins over both
`BEACON_TOKENS` and `USED`. The 16 retired tokens were written there and the
server restarted; a forged old-token beacon is now refused (`revoked beacon
token <ROTATED_TOKEN>`), the live token is still accepted, an unknown one is refused.
`test_server_unit.py` locks the new precedence and the file parser;
`docs/SERVER-HOSTING.md` documents the rotation step ("append the retired token
to `logs/beacon-tokens.revoked`"). Policy unchanged: at rotation time add the
token being retired to that file - never the live one.

**Residuals (P3, left as noted, no behaviour bug):** the push guard is a manual
`.git/hooks` install (a fresh clone has it only after copying `tools/hooks/`;
`test_push_guard` fails until then); its `git ls-files` check runs without
`cwd`, so it can fail if the layer is invoked from outside the repo root; the
home-path SUBS token is computed from the running user, so `--check` is
machine-relative for that one shape.

## 2026-11-13 — security: audit residuals closed; rotated token proven live

Follow-up to the rotation entry. All five round-2 audit findings addressed:

- **P2 (`{"tok": "<hex>"}` JSON shape)**: server.py's own beacon-token
  serialization form was uncovered by TOKEN_RES (protected only by the
  `server/logs` path rule). TOKEN_RES[3] catches `"tok"\s*:\s*"<8hex>"`; the
  two JSON regexes share a `_json_repl` replacement and `_VALUE_GROUP` names
  where the value lives.
- **P3 (prose shapes)**: `tok=` and `TOKEN_FILE=` regexes widened
  (`(?i)`, `\s*[=:]\s*`), so `TOK=…`, `tok : …`, `TOKEN_FILE = …` are caught.
- **P3 (bare-hex prose)**: a blanket bare-hex regex would eat artifact md5
  truncations, so instead a rotated-token literal denylist went into SUBS
  (<ROTATED_TOKEN> / <ROTATED_TOKEN> / <ROTATED_TOKEN> / <ROTATED_TOKEN> → `<ROTATED_TOKEN>`). Policy:
  add the token being retired here AT ROTATION TIME, never the live one; do
  not record live tokens in prose at all.
- **P3 (fw build suffix)**: `<FW_BUILD>` → `<FW_BUILD>` in SUBS; the real
  build digits inside the masked model family no longer ship
  (browser_payload.js constants comment).
- **P3 (SKIP_SUFFIX dead code)**: deleted, with a comment explaining why
  (tracked-only copy supersedes it; the tracked payload.dll must ship).
- **P3 (guard untested)**: new `tools/test_push_guard.py` layer (registered
  in test_all.py as `push-guard`, now 18 layers) — executes the hook with sh
  for refuse/allow URLs, byte-compares `.git/hooks/pre-push` against the
  tracked copy, checks the git index records 100755 (Windows has no exec
  bit; the index is what a POSIX clone sees). `test_sanitize.py` gained the
  non-worktree refusal test (exit 2).

Published as `47be65e..5cef160` (sanitizer self-check OK; rotated tokens and
fw build verified absent from the pushed tree).

**Rotated-token acceptance proven live**: PC server restarted under a fresh
`pysrv.exe` copy (WindowsApps `python.exe` is firewall-blocked; the rename
sits beside the real pythoncore-3.14-64 interpreter), token set loaded
(17 entries), payload processes killed (21542/23812/23813), AUL relaunched
and rooted, and `beacons.log` shows `tok=<new>` accepted end-to-end:
`direct-patch uid=0`, `SUCCESS-R00T`, `ROOTCHAN`, `apps n=73 … fail=0`,
`masks=29 … loop-check=ok`. The old token's last accepted beacon is
20:37:14; nothing with it has been accepted since.


## 2026-11-13 — security: live beacon token was public; rotated; sanitizer closes the prose form

Security audit (sub-agent, after the release) found the **live** v49.2 beacon
token on the public repo: deploy transcripts write `TOKEN_FILE=<hex>`, a prose
form the sanitizer's `tok=`/JSON regexes never matched, so `--check` passed a
tree carrying it. Attack path: forge `DSHROOT tok=<token>` beacons accepted by
the PC server (impersonation / log poisoning; the 31337 shell stays
allowlist-gated).

Remediation, all verified:

- **Rotated live**: fresh 8-hex token written to
  `/opt/usr/home/owner/share/rootchan.token` (0644 root) over the 31337
  channel, payload processes killed (21516/21517/3075), AUL relaunched, uid=0
  again ~65 s later, new process (21542, started 23:12) postdates the token
  write (23:11:18) — the running payload carries the new value. Registered in
  `server/logs/beacon-tokens.json`. The raw new token is deliberately NOT
  recorded in this changelog (that is the prose-form leak class).
- **Sanitizer**: TOKEN_RES gains the `(?i)token_file=<8hex>` shape (and
  do_copy redacts it); `C:\Users\<user>` home-path redaction added to SUBS
  (the username was already public in two docs — computed from `Path.home()`,
  never a literal, so the tool does not re-leak it through its own source);
  `_find` skips SUBS entries whose token equals their placeholder (a public
  copy redacts its own list, and its `--check` was flagging its own
  placeholders — 45 false hits). Selftest covers the TOKEN_FILE form and the
  home path; suite green.
- **Republished**: public `main` force-pushed as a fresh single-commit
  snapshot `da6192e..47be65e` ("...token rotated, prose-form credential
  redaction"), 138 files; pushed tree scanned — zero occurrences of any token
  (old or new) or the username. Old `<ROTATED_TOKEN>`/`da6192e` are unreachable but
  GitHub may retain objects; rotation is the real mitigation, and
  `<ROTATED_TOKEN>`/`<ROTATED_TOKEN>`/`<ROTATED_TOKEN>` (older, already rotated) left the branch
  too.
- Residual honestly noted: the sanitizer still has no generic leak-class
  detection (a NEW private IP or an unknown prose form passes silently) —
  flagged P2 by the audit, left for a future pass. Client-side push guard is
  bypassable with `--no-verify`; server-side branch protection on the public
  repo is the real fix there.


## 2026-11-13 — tools: sanitize copy mode publishes tracked files only; public release da6192e

Follow-up to the ops entry below. Building the new public snapshot exposed a
second leak class: the sanitizer copied the *directory tree*, so gitignored
untracked artifacts went too — the kernel RAM dumps under `ghidra/`
(~20 MB of live kernel memory), four old payload build dirs, the remote
daemon's `obj/`, and `tools/state/rootwatch.log`. The existing public release
had none of them; only the skip-list (`server/logs`, `payload/obj`, ...) was
covered.

`do_copy` now runs `git ls-files` in the source and copies tracked files only,
refusing a tree that is not a git worktree; the report says
`copied N tracked files ... (skipped M untracked)`. This snapshot skipped 48
untracked files (137 copied). `test_sanitize.py` locks it: the scratch tree is
git-initted, an untracked secret log is planted, and the copy must not contain
it.

Published with the fixed tool: public `main` `21fd414..da6192e` —
"Public release 2026-11-13: payload v49.2, debloat app-repair step, TV Plus
autostart docs" (23 files, +1152/−48 vs the Nov 9 snapshot; `--check` passed
on the staged tree before the push, from a separate staging clone, never from
this private tree).

Push guard installed: `.git/hooks/pre-push` in the private tree refuses any
push to the `github-work` / `samsung_tizen_tv_root` remote (verified with a
dry-run), so a direct push of private history cannot recur. The hook is
checked in as [tools/hooks/pre-push](tools/hooks/pre-push) — install with
`cp tools/hooks/pre-push .git/hooks/pre-push && chmod +x .git/hooks/pre-push`
(keep it LF; the sanitized clone has no hook, which is what allows its push).


## 2026-11-13 — ops: private history briefly pushed to the public remote, deleted

`git push origin main develop` (after the v49.2 merge) pushed the full private
history as a new `develop` branch onto `github-work:commit-regrets/
samsung_tizen_tv_root` — a repo whose `main` is a sanitized "Initial public
release" snapshot with unrelated history. The push was rejected for `main`
(non-fast-forward), which surfaced the mismatch; `develop` had already gone up
carrying real LAN IPs (16 commits), a per-deploy beacon token (2 commits) and
the TV DUID (1 commit) in changelog history. Deleted the same hour
(`git push origin --delete develop`; remote verified back to `main` @
`21fd414` only). Exposure window was minutes; the exposed token is stale
(rotated several times since; the value is not repeated here after the
prose-form leak) and the IPs are private-LAN.

Lesson, now procedure: **the public remote only ever receives sanitized
snapshots** (via `tools/sanitize_for_public.py`), never direct pushes from this
repo. Until a guard exists, check `git ls-remote origin` before any push from
this tree — a remote whose `main` has one squashed commit is the public one.


## 2026-11-13 — payload v49.2: analyzer signature fixes + stop-fail accounting

A second review pass on v49.1 found two more P2s (both in `tools/beacons.py`)
and two P3s:

- **`APPS-WARN` matched every `apps n=…` line.** The matcher reports *every*
  matching signature, so a healthy boot decoded as `APPS-OK` + `APPS-WARN` and
  trained the reader to ignore the severity. The catch-all is now anchored to
  the non-clean shapes: `fail=[1-9]` or `absent=[1-9]`, or `missing>0` with
  `disabled` different from `missing`.
- **`APPS-FAIL` no longer matched what the payload emits.** The old signature
  was `$`-anchored at `apps fail (db unreadable)`, but v49.1 emits
  `… sentinels=<p>/<t> stopped=<s>`; a real DB failure decoded as nothing. Fixed,
  and `apps skip (empty …)` has its own `APPS-SKIP-EMPTY` code.
- **The analyzer layer is now tested.** `tools/test_logs.py` gained four
  fixtures — clean, repaired, DB-failure+partial, empty/pre-root skips — that
  assert the exact code set per shape, including "clean must not warn".
- **A failed stop of an active unit counted nowhere.** It is now counted in
  `fail`, so the clean shape keeps meaning "the gated units are really down".

Artifact v49.2 = 46,592 B, md5 `55a2714c8fffa78515fd7172b95bf14b`; `PREV_IL` =
v49.1 `0e08de65`. Deployed 2026-11-13 20:14 (`TOKEN_FILE=<ROTATED_TOKEN>`, `COPY=ok`,
`DEPLOY_DONE`), `tv_health` 16/16; the live analyzer run reports **zero**
`APPS-WARN`, and a simulated reset + restart beacons `apps n=73 missing=1
disabled=1 absent=0 fail=0 sentinels=1/2 stopped=1`.

**Cold-boot acceptance PASSED 2026-11-13 20:36** (mains cycle, no PC action
during the boot): attempt 1 `fast-exit` t=39, attempt 2 `self-patch uid=0`
t=47, `ROOTCHAN` t=47, then `apps n=73 missing=0 disabled=0 absent=0 fail=0
sentinels=0/2 stopped=0` t=48 and `masks=29 stopped=29 killed=5 fail=0
missing=0 activating=5 listed-activating=0 loop-check=ok
newhome=set(1),loop-started` t=55. The launch carried `art=55a2714c…`;
`tv_health` 16/16; and `server_upgrade=False`, `auto_start=1` and
`autorun_tv_plus=False` all persisted across the boot.

Post-review (same evening, tooling only — the artifact is unchanged):
`APPS-REPAIRED` now requires `disabled == missing`, so a partial repair
(`missing=2 disabled=1`) decodes as `APPS-WARN` only instead of both, and a
dedicated `test_logs.py` fixture locks it.

## 2026-11-13 — payload v49.1: independent-review fixes to the app-repair step

The review of v49 found 0 P0/P1, 4 P2 and 7 P3 — all in the new step
(hardening/evidence quality), nothing that invalidated the deploy or the
2026-11-13 cold-boot evidence. Fixed:

- **P2 `sqlite3` missing read as "all absent".** `sh: sqlite3: not found`
  passed the error filter, so the beacon could say `absent=73`. `DbUnreadable()`
  now matches `not found` / `No such file`, and an empty result for a non-empty
  list is also a DB failure (`apps fail (db unreadable) sentinels=…`).
- **P2 counts came from exit codes.** `disabled` is now measured from a
  **re-read** of the rows after the disables (`disabled = missing - still`),
  never from `pkgcmd`'s status; `fail` includes the residual. `stopped` counts
  only units that were **actually active** (`systemctl is-active --quiet` first),
  so a healthy boot reports `stopped=0` instead of counting stop attempts.
- **P2 analyzer blind spot.** `tools/beacons.py` gained `APPS-WARN` (any
  `apps n=…` that is not the clean/repair shape) and `APPS-SKIP-UID`.
- **P2 uninstall left the repair armed.** `uninstall.sh` now removes
  `debloat-enforce` first and all four policy files
  (`debloat-apps.txt`/`debloat-sentinels.txt` included), so a stock restore
  cannot leave boot-time app re-disabling armed for the next recover.
- **P3s:** sentinels run **before** the DB read (a DB failure cannot skip
  them); `SentinelDir` is `mkdir -p`'d; an empty list gets its own
  `apps skip (empty …)` message; `pkgcmd` runs under `ulimit -f unlimited`
  (one line, removes the doubt); `docs/state.json` is LF again and points at
  `CHANGELOG.md` for the v42–v48 narrative.
- `tools/test_constants.py` grew three regression checks (missing-sqlite3
  filter, active-only stop, two `Run(query)` calls) and `docs/LOGGUIDE.md`
  documents the new semantics.

Artifact v49.1 = 46,592 B, md5 `0e08de65e47fb08206fe8b0fd6e806e0`;
`PREV_IL` = v49 `66f49c59`. Deployed 2026-11-13 19:49 (`TOKEN_FILE=<ROTATED_TOKEN>`,
`COPY=ok`, `DEPLOY_DONE`); `tv_health` 16/16. Verified live: a plain restart
beacons `apps n=73 missing=0 disabled=0 absent=0 fail=0 sentinels=0/2
stopped=0`, and a simulated reset (`pkgcmd -A` pisa + sentinel removed) then a
payload restart beacons `apps n=73 missing=1 disabled=1 absent=0 fail=0
sentinels=1/2 stopped=1` with the row/sentinel restored. Cold-boot acceptance
for this build: **superseded by v49.2 before the cold boot**.

## 2026-11-13 — payload v49: the boot step re-asserts the debloat app rows

The 2026-11-12 preload update reset `package_app_info.app_disable` for three
disabled ad/voice ids and removed the pisa sentinel; the payload only
re-asserted the unit masks, so the TV stayed half-debloated until someone ran
`apply.sh` again. v49 adds the other half:

- `ReassertDebloatApps()` runs on its own thread after `MaskServices()`, gated
  by `/opt/usr/data/debloat-enforce` (`apply.sh` arms it after a successful run,
  `restore.sh` disarms it; absent → `apps skip (not armed)`, so a TV that never
  ran the debloat apply is untouched).
- One read-only sqlite query against `/opt/dbspace/.pkgmgr_parser.db` finds
  listed ids whose `app_disable` is not `true`; `pkgcmd -D --global` runs only
  for those (normally zero). Ids with no row are counted `absent=`, not failed.
- `debloat-sentinels.txt` lines (`<sentinel> [unit ...]`) are re-created under
  `/opt/usr/share/systemd/system` when missing, and the gated units stopped.
- Beacon: `apps n=<n> missing=<k> disabled=<k> absent=<a> fail=<f>
  sentinels=<p>/<t> stopped=<s>`; nothing is silent.

Plumbing: `server.py` serves `/debloat-apps.txt` generated from
`debloat/registry.tsv` (kind=app, status=applied) and `/debloat-sentinels.txt`
from the new `debloat/sentinels.txt`; `deploy.sh` installs all four policy
files; `apply.sh` arms the marker; `restore.sh` disarms it. Tests/docs:
`tools/test_constants.py` cross-checks the wiring (both file names in
payload/deploy/server, registry generation, the marker in apply/restore/payload,
`.timeout 5000`, a read-only DB, the sentinel map), and `debloat/README.md`
documents arm/disarm.

Artifact v49 = 46,080 B, md5 `66f49c5954c7bb0ac8c47ca12ffc07ab`; `PREV_IL` =
v48 `bf3df7dc`. Deployed 2026-11-13 19:23 over 31337 (`pysrv.exe` server on
port 80), `TOKEN_FILE=<ROTATED_TOKEN>`, 4 `MASKFILE`s (29/23/73/2 entries),
`COPY=ok`, `DEPLOY_DONE`; `tv_health` 16/16. A first build (md5 `ae8f4e21…`)
was deployed at 19:15 and superseded before the cold boot by a rebuild that
adds `.timeout 5000` to the DB read, so a pkgmgr lock early in a boot cannot
skip the repair.

Verified live: a plain deploy beaconed `apps skip (not armed)`; after arming,
`apps n=73 missing=0 disabled=0 absent=0 fail=0 sentinels=0/2 stopped=3`. Then a
simulated update (`pkgcmd -A` on pisa + `rm` its sentinel) and a payload restart
produced `apps n=73 missing=1 disabled=1 absent=0 fail=0 sentinels=1/2
stopped=3`, with the row `true`, the sentinel re-created root:root 0644 and
pisa/adagent `failed` (condition not met).

**Cold-boot acceptance PASSED 2026-11-13 19:31** for build `66f49c59`
(superseded by the v49.1 review fixes the same evening): mains cycle, no PC
action during the boot: launch t=23 s (attempt 1 `fast-exit` t=27), attempt 2
`direct-patch uid=0` t=33 s, `ROOTCHAN` t=34 s, then
`apps n=73 missing=0 disabled=0 absent=0 fail=0 sentinels=0/2 stopped=3` at
t=34 s and `masks=29 stopped=29 killed=5 fail=0 missing=0 activating=15
listed-activating=0 loop-check=ok newhome=set(0),loop-started` at t=40 s. The
launch line carried `art=66f49c59…`; `tv_health` 16/16; the armed marker and
both policy files survived the boot; and
`db/built-in-app-upgrader/server_upgrade` read `Boolean: False` again after it
(the update gate persisted).

Trap found while simulating the reset: a `sqlite3` *write* through the channel
hits `Run()`'s `ulimit -f 2048`, can leave a hot journal, and every later
`-readonly` open then says "attempt to write a readonly database". Recover with
`ulimit -f unlimited; sqlite3 <db> "pragma quick_check;"` (verified: `ok`). The
payload only reads the DB.

## 2026-11-13 — docs: README states root ≠ debloat

The README's debloat paragraph could be read as "rooting also debloats". It now
says explicitly what each side does: the deploy installs the service-mask policy
only (`services-units.txt` 29 units + `services-bind.txt` 23 kill binaries into
`/opt/usr/data/`, re-applied by the payload every boot), while the 73
`package_app_info.app_disable` rows and the canalysis/pisa sentinels are written
by `debloat/tools/apply.sh` (which also arms `/opt/usr/data/debloat-enforce`;
with that marker the v49 payload repairs them at boot — see the entry above). It
also notes that on a TV without that apply,
`tv_health` reports drift and `root.ps1` exits 4 (deploy succeeded, acceptance
did not) — use `-SkipHealth` or run the apply first.

## 2026-11-13 — docs: TV Plus auto-start and Samsung-update control pages

Split the two TV-side how-tos out of the README so it stays a landing page:

- `docs/TVPLUS-AUTOSTART.md` — the two independent Start Screen Option keys
  (`db/menu/autorun_tv_plus` and `db/menu/smart_hub/ontvsetting/auto_start`),
  the `boot-helper-dyboost-tv` marker and `app-boot-manager` evidence, the
  apply/verify/revert commands, and the "no service needs to run; the Home
  switch is even in the TV menu" note.
- `docs/SAMSUNG-UPDATES.md` — the three update paths (firmware OTA, store,
  built-in/preload), turning each off, what the boot payload does and does not
  re-assert, the 2026-11-12 re-add of the three disabled ad/voice services
  with the installer-log evidence, the detect/restore procedure, and the
  hard-stop options.

The README gains a short "After rooting — TV behaviour" section linking both,
two rows in its Documentation table, and a Safety bullet that now points at the
update page.

## 2026-11-13 — TV state: Samsung built-in app updates disabled (the 2026-11-12 reset)

Follow-up to the drift described in the second entry below: the 2026-11-12
update of `pisa-service` / `utterance-recommender-service` came from the
**built-in app upgrader**, not the firmware OTA stack (already masked) and not
the store toggle (`db/apps/auto_update` was already `False`).

Evidence: `/usr/apps/org.tizen.was-builtinupgrade/bin/was-builtinupgrade`
reads `db/built-in-app-upgrader/server_upgrade` and logs
`"Do not support server upgrade!!"` on the off branch; `appbinary-manager`
(DBus, `CUpdateService` / `m_DownloadAppBinaryCB`, "download files from Emp
Server") performs the download. `/var/log/appfw/app-installers/installation-history.log`
shows the whole 2026-11-12 batch: `30IKH0OX8U`, `com.samsung.tv.pisa-service`,
`com.samsung.tv.utterance-recommender-service`, `com.samsung.tv.coba.adagent`,
`lib-ariafw-tv`.

Change: `db/built-in-app-upgrader/server_upgrade = false` in the `system` and
`user` layers (read-back `Boolean: False` in both; survived the session).
Firmware OTA stays pinned (`db/menu/support/softwareupdate/autoupdate = 0`,
re-asserted at boot, ten update units masked) and the store toggle stays
`db/apps/auto_update = false`. Games keep their own
`db/games/auto_update = true` (left alone; the game apps are already disabled).

Verification is observational, not immediate: the next Samsung batch should
leave no new `Update` line in `installation-history.log` and no
`app_package_installed_time` change in `package_app_info`. `tv_health` remains
the debloat detector - it is what caught the 2026-11-12 reset.

Not changed: no payload or unit-mask changes. If a future path bypasses this
gate, the hard stop is masking `appbinary-manager.service` and disabling
`org.tizen.was-builtinupgrade`; both must go through the debloat
list/registry route so `tv_health` stays green.

## 2026-11-13 — TV state: TV Plus auto-start fixed (Start with Smart Hub Home + the real autorun key)

Follow-up to the entry below, which closed with "the autorun keys are NOT the
launcher". They are — the earlier attempt missed that `db/menu/autorun_tv_plus`
only drives a **marker file**, while the *boot target* is decided by
`db/menu/smart_hub/ontvsetting/auto_start` ("Start with Smart Hub Home").

Evidence, read live over 31337:

- `boot-helper-dyboost-tv` (root, `/usr/apps/boot-helper-dyboost-tv/bin/`)
  contains `handleTvplusAutoRunCallback`, the log `key = %s, value = %d(bool)`
  and the literal `/opt/usr/apps/tvplus_autorun_enable`. That marker existed
  (root-owned, empty, mtime = cold boot + ~30 s). Setting
  `buxton2ctl set-bool system|user db/menu/autorun_tv_plus 0` removed it within
  a second (the callback fired) and read back `Boolean: False` in both layers.
- `app-boot-manager` (`/usr/bin/`, firmware string
  `app-boot-manager-1.6.4/src/modes_app_booting_cold_boot_mode.c`) reads
  `db/menu/smart_hub/ontvsetting/auto_start` and logs
  `"multiviewbootfile exists and Start with Smart Hub Home Off"` — that key is
  exactly the Start Screen Option **Start with Smart Hub Home**.
  `db/appfw/startup_appid` and `db/appfw/booting_appid_backup` were both
  `org.tizen.tv-viewer`, so a cold boot tunes the last source (a TV Plus
  virtual channel: `db/bms-service/current_serviceid` was set), and
  tv-viewer + `slive-provider-daemon` bring up TV Plus.
- The owner had only disabled **General & Privacy → Smart Features → Autorun
  Last App**; the TV Plus-specific switch (**Advanced Features → Start Screen
  Option → Autorun Samsung TV Plus**) was still on — that is the
  `db/menu/autorun_tv_plus` key.

Change (system + user layers): `db/menu/autorun_tv_plus = false`,
`db/menu/smart_hub/ontvsetting/auto_start = 1`. `db/boot/instant_on` stays 1
(as found); no other key touched. TV Plus stays installed and launchable
manually — only the power-on launch is gone.

**Verified by the owner with a mains cold boot 2026-11-13 ~18:40:** the TV
lands on Smart Hub Home (no TV Plus channel), and Settings → All Settings →
Advanced Features → Start Screen Option shows "Start with Smart Hub Home" ON.
Post-boot read-back: both keys persisted, the marker file absent, `tv_health`
root/artifact/witness/masks/loop-check all pass (13/16; the three failures are
the unrelated drift below).

**Collateral drift, cause identified and restored:** `tv_health` first read
`applied` 70/73 and `sentinels` 1/2. The cause is the vendor app updater, not a
hand edit: `/var/log/appfw/app-installers/installation-history.log` shows
**Update** operations at `20261112.171846Z`-`20261112.171907Z` (2026-11-12
18:18-18:19 CET) for `com.samsung.tv.pisa-service` (31.10.2825 -> 31.12.1525)
and `com.samsung.tv.utterance-recommender-service` (1.4.2225 -> 1.4.3125). A
package update rewrites the rows (`app_package_installed_time` = 1794503937 /
1794503945; `app_disable` back to false), and the pisa sentinel
`/opt/usr/share/systemd/system/pisa-service` disappeared 4 s after the pisa
update succeeded (directory mtime 18:19:01). With the
`ConditionPathExists=!` gate open, systemd started `pisa-service.service`
(wanted by `multi-user.target` and `vdtizen-bootseq-PNP-starter.target`) and
`adagent-service.service` (`WantedBy=basic.target`) at the next boot
(18:40:31); `pisa-service.path` (active) also watches the sentinel path itself,
so a missing file triggers the service immediately.

Restored 2026-11-13 18:47 with the documented tooling: a 3-id list through
`debloat/tools/apply.sh` - dry run `3 of 3`, then `APPLY=1` gave
`disabled=3 failed=0 of 3` and `sentinel: pisa-service` (undo:
`/opt/usr/data/debloat-undo-20261113-184750.sh`). `tv_health` is back to
**16/16** (73 rows, sentinels 2/2, pisa/adagent units failed the condition and
no processes remain). **The `--global` deny store is durable across reboots
but not across vendor app updates** - an update of a disabled package re-enables
it and drops the pisa/canalysis sentinel, so re-run `tv_health` after any app
update.

## 2026-11-13 — TV state: Samsung TV Plus auto-run + Instant On disabled

Owner complaint: the set opened TV Plus at every power-on. Root cause read live
over the root channel: buxton key `db/menu/autorun_tv_plus` was `true` in the
`system` layer (stock default on this model). Changed with
`buxton2ctl set-bool system db/menu/autorun_tv_plus 0` (note: `set-bool`
refuses the word `false` — pass `0`; read-back verified `Boolean: False`).

Follow-up the same day: after a cold boot the value had persisted (verified
`False` in all three layers, `autorun_app_id` empty) but TV Plus still opened —
the launcher was not the autorun setting at all. Second cause: buxton
`db/boot/instant_on = 1` (Settings → General → System Manager → Instant On).
With Instant On the quick-start path resumes straight into TV Plus regardless
of the autorun menu keys — `autorun_tv_plus` and `autorun_app` were both off
and the launch happened anyway, and disabling Instant On is the documented fix.
Set `db/boot/instant_on` to `0` (read-back verified); `always_instanton` was
already `0` in both layers.

Trade-off recorded: with Instant On off, every remote power-on is a full boot
(~1 min to picture) instead of a quick resume — which also means the boot hook
runs and the debloat masks re-assert on every power-on, not only mains cycles.
**REVERTED the same day at the owner's request: the Instant On change did not
stop the TV Plus launch** (the owner still saw it), so both keys were restored
to their as-found values — `db/boot/instant_on = 1`, `db/menu/autorun_tv_plus =
True` (read-back verified). The investigation remains useful as evidence: the
autorun buxton keys are NOT the launcher on this model, so whatever opens TV
Plus at power-on does not consult them. Findings for the next attempt: on
power-on TV Plus (`HEPsqFNie0`) launches through a path outside
`db/menu/autorun_tv_plus`, `db/boot/app_booting/autorun_app[_id]` (both
off/empty) and the autorun menu UI; candidates left unverified are the
instant-on resume target, `slive-daemon` and the appfw booting path
(`db/appfw/booting_appid_backup`). Owner is pursuing it separately.
**RESOLVED the same day — see "TV state: TV Plus auto-start fixed (Start with
Smart Hub Home + the real autorun key)" above**: the boot target is
`db/menu/smart_hub/ontvsetting/auto_start` ("Start with Smart Hub Home"), the
autorun_tv_plus key only drives a marker file written by
`boot-helper-dyboost-tv`, and the first attempt's Instant On hypothesis was
wrong (instant_on stayed 1 and the fix works). This entry's lesson stands:
verify the claimed mechanism against the firmware binary before trusting a
buxton key correlation.

## 2026-11-09 — tools: `sanitize_for_public.py --check` accepts a single file path

`--check docs/VETRO.md` crashed with `'str' object has no attribute
'as_posix'`: the single-file branch built its `rel` as `base.name` (a str),
not a `Path`. Found while gating the new docs for publication; directory-wide
checks (the documented usage) were unaffected. `tools/test_sanitize.py` now
covers the file path on both a dirty and a clean file.

## 2026-11-05 — control-center: static home-screen prototype (preview only)

Added `control-center/`: a static, Tizen-browser-friendly home screen
(`web/index.html`, `web/app.js`, `web/apps.json`, `web/style.css`). It is
**not** installed on the TV and does not change `home_appid` — it is served
over plain HTTP and navigated with the remote's arrow/OK keys, which the TV
browser already delivers as normal key events (`control-center/README.md` has
the serve command and the `?library=1` all-apps shortcut). The app list lives
in `web/apps.json` (label, glyph, colour, optional icon). Real app icons are
extracted locally from the TV (trademarks, not redistributed) and are now
`.gitignore`d (`control-center/web/icons/`).

## 2026-11-05 — docs: VETRO.md, the Vetro install + root-agent record

Added `docs/VETRO.md` (linked from the README docs table): how Vetro 0.3.5 was
installed on this QNX1D and what it actually uses. Key facts recorded: Vetro
is marked root and needs a **Partner** certificate tied to the TV's DUID
(created via Apps2Samsung with two Samsung sign-ins); its root agent runs as
`uid=0` through **TV-local SDB** — Developer Mode Host PC IP set to
`127.0.0.1` — not through our 31337 channel or the payload; TV-Store relay and
Vetro want *different* Host PC IP settings so only one mode can be active;
the APL launcher was uninstalled at the owner's request; the dashboard is
plain HTTP with no login, trusted LAN only. Deliberately separate from
`HANDOFF.md` (shared docs were being edited concurrently).

## 2026-11-05 — research: the carve band holds real kernel allocations; video60 aliases it identically

Two read-only investigations, **no code changed**: (1) the accepted RAM dump
(`ghidra/Image_TV_running_full.bin`) shows `init_task.tasks.prev` and
`children.next` pointing at a live task at VA `0xE5628000` (PA `0x45628000`) —
inside the 156 MiB carve band that the 2026-11-03 measurement declared
task-free. That premise is corrected: the band is real RAM the kernel
allocates from. (2) A live experiment ran the payload itself on
`/dev/video60` (nodes 40+30 renamed for the session behind a TV-side
auto-revert watchdog; fresh `kill -9` rolls): video60 works fully as a
physmap node (v27 window, scans, verified patches, ~1 s roots) but reads the
band exactly like video40/30 — a live cred object at PA `0x40C12200` came
back as UTF-16 UI text (`"Heads on "`) through both the aligned window and a
plain mmap. So the high pointer is often a *real* object; the content read
through any video node is always foreign (video-DMA view). The v33 fast-exit
and the attempt-2 floor are structural, and stay as they are. Also checked
and closed: no `/proc/kcore`, `/dev/mem` or `/dev/kmem` on this build, so no
kernel-mediated band access exists even as root.

Why: the old "high value = garbage read / no task allocates there" model
mis-stated the mechanism, and a wrong model invites wrong fixes (the
alternate-node idea died here instead of in a payload change). Docs updated to
the corrected model: `docs/OPEN-ISSUES.md` item 2 (annotation),
`docs/LOGGUIDE.md` (`high-alloc`/`high-scan` rows + the sample block),
`docs/EXPLOIT.md` and `docs/FAILED.md` carve-band sentences,
`docs/HANDOFF.md` item 6 pointer, and the two explicit "no task allocates"
sentences in `AGENTS.md` (§1 and trap 5). Full note with the raw beacon/dump lines:
`research/BAND-ALIASING-2026-11-05.md` in the reference workspace (the tree
that also carries `firmware/` and `research/BOOT-HOOKS-2026-10-21.md`).
TV state after the experiment: `tv_health` 16/16, nodes restored, watchdog
disarmed, payload on video40.

## 2026-11-05 — remote: minimal event6 daemon (observe and filter)

Added `remote/RemoteDaemon.csproj` + `remote/Program.cs`: a net6.0 console daemon
that opens `/dev/input/event6` with a blocking read, parses the 16-byte
`input_event` records, and either logs keys (`observe`) or remaps them
(`filter`). In filter mode it `EVIOCGRAB`s the remote, creates one `/dev/uinput`
keyboard and forwards every unmapped key, so only mapped keys are withheld.
Actions are `launch:<app-id>` via `/usr/bin/app_launcher`; a missing
`/dev/uinput` or a failed grab refuses filter mode rather than half-applying.

Tested on the QNX1D: observe logged Home `63`, OK `28`, Back `1`; filter mode
with `map.140=launch:org.tizen.menu` launched Settings and forwarded
Home/OK/Back through `uinput`. The daemon was then stopped and the TV config
restored to `observe`. No `home_appid`, UI or boot change. Codes/mapping and
usage are in `remote/README.md`; the `EVIOCGRAB`/`uinput` approach follows
Vetro's public-domain input agent as a design reference. `.gitignore` ignores
`remote/out|bin|obj`.

## 2026-11-05 — review follow-up: Screen Mirroring phone test and two stale sentences

The review found that batch 5 re-disabled
`org.tizen.ScreenMirroring-app-tv` without the phone test its reverted row
required. The owner has now confirmed **SmartThings is online with it
disabled** (2026-11-05); the registry row carries that phone-test evidence and
README/AGENTS/OPEN-ISSUES record it. No app, unit or TV change.

Two stale sentences are corrected: the `tools/test_debloat.py` module docstring
said the applied set was "four applied lists" (the check uses seven), and the
Vetro 0.3.5 changelog entry said the merge-regen gate still expects exactly two
role flips (the later `merge.js` commit changed it to zero). Both now describe
the current gate.

## 2026-11-05 — docs: refresh OPEN-ISSUES from v47/66 rows to v48/73 rows

`docs/OPEN-ISSUES.md` still opened with v47 (`0df29b15…`), 66 app rows and the
2026-11-01/02 boots. The current-state block now says v48 (`bf3df7dc…`,
43,008 B), **73 app rows / 29 units / 23 binaries**, the v48 cold boot
(2026-11-04 22:11) and the batch 4/5/6 cold boots (2026-11-05 12:31/12:59),
plus the live 19/19 re-run. Item 5's debloat paragraph is rewritten from
"37 apps" to 73 and records the tagpro deferral and the 17 remaining tier-2b
ids. The v44–v46 pending paragraphs are now labelled closed history, with a
short current-pending list above them; no behaviour or TV change.

## 2026-11-05 — live hardware layer re-run on the 73-row set

After a fresh TV browser launch, `python tools/test_all.py --tv --tv-ip
<TV_IP>` passed **all 19 layers**. The live `stub-protocol` layer
(hello `PGDB`, kernel image readable, normal read, oversize READ/WRITE refused,
stub alive) and `tv-health-live` (16/16: 73 rows, 29/29 masks, artifact,
sentinels, backups) both passed on the current set. This closes the live
verification gap left after batch 6 and the v48 deploy; no code change.

## 2026-11-05 — debloat: tagpro service deferred by the owner

`org.tizen.tv.tagpro-service-tv.service` stays unmasked. It is the only
remaining service candidate with a measurable PSS (~5.1 MB), but its purpose is
still unclear, it requires `ps_agent.service`, and it runs with high
capabilities; the owner chose to defer it rather than test a mask for that
gain. Recorded as a `unit` / `deferred` row in `debloat/registry.tsv`
(2026-11-05, owner). No TV change and no new list.

## 2026-11-05 — debloat: merge.js now applies the two catalog overrides itself

Previously `node debloat/tools/merge.js` wrote the raw Vetro roles, so a regen
flipped `com.samsung.tv.iacr` and `com.samsung.tv.screen-analysis-dbmgr` to
tracking and the committed inventory needed a manual post-edit; `test_debloat`
encoded that as "exactly two flips". The merge now owns a small `OVERRIDES` map
that sets **area=system, role=keep** for those two, and running it reproduces
the committed inventory **exactly** (no diff after the change). A future Vetro
catalog update therefore needs only `node debloat/tools/merge.js` — no hand
edits.

The reasons are unchanged: `screen-analysis-dbmgr` had tcc-measured
picture-processing breakage, and `iacr`'s coupling is unknown. `test_debloat`'s
merge layer now asserts no role flips, an equal summary, and keep/system in
both the committed and regenerated outputs (instead of expecting the two
flips). No TV-side change.

## 2026-11-05 — docs: the Vetro version is 0.3.5 (the vendored catalog was already that tag)

The local Vetro clone is at `v0.3.5-8-g52b02b4`, and its
`app/service/app-catalog.js` and `app-facts.js` are **byte-identical to tag
`v0.3.5`** (git blobs `f928e4d3…` / `4635d065…`) and to the copies under
`debloat/third_party/vetro/`. Only the labels were stale: README/AGENTS/
REFERENCES, `merge.js`'s header and generated `source` string, and the
`qnx1d-inventory.json` `source` field now say **0.3.5**. No classification or
decision changes.

0.3.5's one catalog change (PR #44) is already in the vendored rules: `iacr` and
`screen-analysis-dbmgr` classify as advertising/tracking. This project still
keeps both **keep/system** by the two documented manual overrides —
`screen-analysis-dbmgr` because tcc measured picture-processing breakage, and
`iacr` because its coupling is unknown. `test_debloat`'s merge-regen layer
now enforces those overrides with **zero role flips**; at the time of this
0.3.5 entry it still expected exactly two, and the later same-day `merge.js`
entry above changed that gate. The rest of 0.3.5 is the
TV app/dashboard (screen redesign, tuner key, remote input renumbering, Node
4.4 service, Frame home order) — not vendored catalog data, so nothing to port.

## 2026-11-05 — debloat batch 6: the utterance-recommender service core

The parked voice leftover is now handled. The package
`com.samsung.tv.utterance-recommender-service` has no `app_id` row of its own,
but `package_app_info` carries its service component
`com.samsung.tv.utterance-recommender-core` (`app_component=svcapp`,
`app_onboot=true`), and `pkgcmd -D -t app -n ...-core --global` succeeds
(`rc=0`, row true). Applied 12:39 through a one-id list:
`disabled=1 failed=0 of 1`, readback **73** rows, undo
`/opt/usr/data/debloat-undo-20261105-123912.sh`; the running
`utterance-recommender-core` process was killed and does not come back. The UI
component `...-app` was already disabled in batch 3. **Cold boot PASSED 12:59**
(73 rows, masks 29/29, `tv_health` 16/16; boot attempt 2 at t=71).

## 2026-11-05 — debloat batch 5: the Gaming Hub daemon pair and Screen Mirroring disabled

Follow-up to batch 4 after its cold boot passed. Owner-accepted and applied
12:33: `lists/batch5-tier2b-leftovers.txt` (`com.samsung.tv.ghdaemon`,
`com.samsung.tv.ghservice`, `org.tizen.ScreenMirroring-app-tv`) —
`disabled=3 failed=0 of 3`, readback **72** rows, undo
`/opt/usr/data/debloat-undo-20261105-123302.sh`. The kill pass left no
ghdaemon/ghservice/ScreenMirroring processes; the picture guard ran
(`CheckAutoMotionPlus=0`, expected on Home). PSS before the change: ghdaemon
~2.5 MB, Screen Mirroring ~2.4 MB, ghservice idle — storage/attack surface
plus a small memory gain, not a large one. Screen Mirroring's re-disable was
phone-tested 2026-11-05: the owner confirmed SmartThings online with it
disabled.

Still excluded: `home.game` (Home tile), the Game Bar app (non-removable keep),
HbbTV/Cobalt/AI Sound (non-removable system packages), and `tagpro`/`rscmgr`
(unmeasured). **Cold boot PASSED 12:59** (73 rows after batch 6, masks
29/29, `tv_health` 16/16).

Ledger: registry gains `ghdaemon`/`ghservice` as applied and moves
`ScreenMirroring-app-tv` from `reverted` to applied; batch 6 adds the
utterance-core row; `test_debloat.py` treats batch 5 as the sixth applied list
and batch 6 as the seventh; README/AGENTS standing set is **73 app rows**.

## 2026-11-05 — debloat batch 4: the tier-2b game trio disabled (owner: PC over HDMI, no cloud gaming)

The set is used as a PC monitor over HDMI, so the TV-side cloud-gaming trio is
not used. Owner-accepted and applied 12:21 through the tested script:
`lists/batch4-tier2b-game.txt` (`gamepadguide`, `gaminghub`, `gamehome`) —
`disabled=3 failed=0 of 3`, readback **69** rows, 0 activating, undo
`/opt/usr/data/debloat-undo-20261105-122100.sh`. All three app_disable rows
read `true`; no gamehome/gaminghub/gamepadguide units or processes exist. The
picture guard ran (`CheckAutoMotionPlus=0`, expected while Samsung Home is in
front). No RAM gain: none of the three ran at idle — this is storage/attack
surface only.

Deliberately outside the batch: `com.samsung.tv.home.game` (Home tile — test
separately if ever), the Game Bar app `com.samsung.tv.gamebar` (non-removable
keep; its service is already masked and the key-launched app is not affected by
this batch), and `ghdaemon`/`ghservice` (optional, unmeasured). The HDMI
display path and Game Mode are not these packages. **Cold boot PASSED 12:31**
(69 rows persisted, masks 29/29, `tv_health` 16/16).

Ledger: the three registry rows move `deferred` → `applied`
(`list:batch4-tier2b-game.txt`, 2026-11-05, owner); the tier-2b header now says
17 deferred / 5 applied; `test_debloat.py` treats batch 4 as the fifth applied
list (with a three-id exactness check); README/AGENTS standing set is **69 app
rows**.

## 2026-11-04 — v48: the retry-counter writes are verified, so a failed write can no longer disarm the caps

No boot-path behaviour changes on a normal boot. The 2026-11-04 long-exit
session showed the gap: `/tmp/.dsh_try` was root-owned (the diagnostic planted
it), every attempt write threw into `catch { }`, and the relaunch re-read the
stale count. v48 adds `WriteCounter(path, value)` — write, read back, and on any
mismatch/exception beacon `counter-write-failed file=<name> want=<n> got=<...>`;
never a silent retry. The consequence is bounded in both directions:

- `.dsh_try`: a failed write forces long mode (`attempt = 5`) instead of
  fast-exiting at the same uncounted attempt, so the fast budget cannot become a
  relaunch loop.
- `.dsh_long`: the exit is taken only when the incremented count persisted;
  otherwise the pass beacons `long-exit suppressed (counter write failed)` and
  falls through to the old in-process idle, so `LongExitMax=3` cannot be
  disarmed.

Deployed as v48 (`bf3df7dc…`, 43,008 B) over 31337 on 2026-11-04 22:01
(`PREV_IL=0df29b15` = the v47 rollback copy, `TOKEN_FILE=<ROTATED_TOKEN>`,
`ART_FILE=bf3df7dc…`, `COPY=ok`, `DEPLOY_DONE`); the relaunch rooted on attempt 1
(`direct-patch uid=0`), beaconed `art=bf3df7dc…` and `masks=29 stopped=29
killed=0 fail=0 missing=0 activating=0 listed-activating=0 loop-check=ok
newhome=set(1),loop-active`, and `tv_health` reported 16/16.
**Cold-boot acceptance PASSED 2026-11-04 22:11** (mains cycle, no PC): launch
t=28 s (attempt 1 `high-alloc … fast-exit`), attempt 2 `direct-patch uid=0`
t=36 s, `ROOTCHAN` t=36, `masks=29 stopped=29 killed=4 fail=0 missing=0
activating=13 listed-activating=0 loop-check=ok newhome=set(0),loop-started`
t=42 s; both starts carried `art=bf3df7dc…`; `tv_health` 16/16; zero
`counter-write-failed` lines.
`test_constants.py` locks the three properties (read-back helper, fast→long
fallback, suppressed exit), `beacons.py` decodes the new line as `COUNTER-WRITE`,
and `LOGGUIDE.md` carries both new rows. Offline suite 17/17.

## 2026-11-04 — kernel symbols recovered for Ghidra: no kallsyms proven, `__ksymtab` parsed, the live RAM dump is the authoritative analysis target

No payload change, and no TV state change beyond one read-only RAM capture
(`tools/dump_kernel_ram.py`). This entry records a Ghidra analysis session
(both kernels symbolized, every exploit constant cross-checked), corrections
to [`docs/KERNEL-DUMPS.md`](docs/KERNEL-DUMPS.md) (its flash-vs-RAM drift
numbers had compared raw file offsets from mismatched dump bases, and its
`init_task.cred` line compared a cred VALUE against an ADDRESS), and review
fixes to the two new dump tools (below).

**No kallsyms — now proven, not assumed.** A full-image search for both
layouts (absolute `kallsyms_addresses` and base-relative
`kallsyms_offsets`+`relative_base`, plus the `token_table`/`token_index`
signature) found nothing real on either build; the only hits were trivial
0..255 u16 tables. The `init_task` string visible in Ghidra at `0xc08992d8`
(flash image) is `__ksymtab_strings` content, not a kallsyms entry. The
AGENTS.md "no kallsyms" note (blocked pid-hash/IDR locators) stands, now
verified.

**The actual symbol source is `__ksymtab`.** Export entries are 12-byte
`{u32 value (absolute VA), u32 name_ptr, u32 namespace_ptr}` — the 5.4
`struct kernel_symbol`; 0 means NO namespace (all 9,118 entries on this
build, verified word-by-word), CRCs live in a separate `__kcrctab` when
`CONFIG_MODVERSIONS` is on and are not inferable from this table,
name-sorted across the ksymtab + ksymtab_gpl arrays, strings tail-shared.
Parsing them (structural scan for `(VA, VA, 0)` at stride 12, decode through
the string area, validate by uniqueness/sortedness/known-symbol anchor)
recovers **9,118 exports** from the RAM dump and **9,114** from the OTA
extraction, zero name conflicts — including the whole credential family
(`commit_creds`, `prepare_kernel_cred`, `prepare_creds`, `override_creds`,
`revert_creds`) and `init_task`. `init_cred` is NOT an export (no such
string in either image) — its address is the value of `init_task.cred`
(`0xc095ce04` RAM / `0xc094ae44` OTA). An earlier flash pass applied only
8,328 symbols from a tighter scan; the corrected 9,114-symbol table is what
the current `Image_5.4.249_v8.bin` program carries.

**Two builds in play, quantified in VA space** (all measured, see
KERNEL-DUMPS.md): `.text` moves ~0 (commit_creds `0xc0050c14` flash →
`0xc0050b5c` RAM, −0xB8); `.rodata` +0x10000 (banner `0xc0768098` →
`0xc0778098`); `.data`: init_task `0xc0945180` → `0xC0957180` = +0x12000,
exactly `DATA_SHIFT` in kernel_root.py/physmap.py — but init_cred moved
`0xc094ae44` → `0xc095ce04` = **+0x11FC0** (−0x40 off DATA_SHIFT), so the
shift is per-symbol inside `.data`, not section-uniform; `DATA_SHIFT` is the
init_task anchor only. The running build's banner: `abuild@A1305DKG`, Wed Feb
18 18:20:43 UTC 2026; the flash image: `abuild@A0609LHG`, Dec 29 2025.

**Ghidra state (MCPTest project, ghidra-mcp fork on :8089):** `Image_TV_full.bin`
(RAM, authoritative) and `Image_5.4.249_v8.bin` (OTA extraction, re-imported
under the v8 variant — the first `Image_5.4.249.bin` import landed v5t, which
mis-decodes movw/movt/Thumb-2, and is superseded) are both at base
`0xC0008000`, fully symbolized and SAVED — the RAM program:
7,993 function renames + 1,125 data labels = all 9,118 symbols, 0 failures,
plus a hand-added `init_cred` label at `0xc095ce04`; the flash program:
all 9,114 symbols as labels (adopting names at Auto Analyze).
`commit_creds` (0xc0050b5c, 788 B),
`prepare_kernel_cred` (0xc0050e70) and the cred family resolve by name;
`init_task` sits at the AGENTS.md value with a validated struct. The
intermediate shifted-base program was deleted, and so were the trimmed/12 MB
captures: neither starts at the kernel entry (both begin mid-code at VA
`0xC0107FC0` of some earlier capture), neither matches the verified capture
(the trimmed file agrees on ~11.6% of overlapping bytes and shows the static
`swapper` comm), and their provenance could not be established — re-dump
rather than analyse strays. Fork quirks recorded in KERNEL-DUMPS.md:
`/run_script_inline` is disabled unless `GHIDRA_MCP_ALLOW_SCRIPTS=1`,
`/import_file` is GET-only and names the program after the file basename
(ELF-wrap a copy named `Image_TV_full.bin` to control the load address — the
on-disk dump keeps the name `Image_TV_running_full.bin`),
`/rename_functions` has no bulk form (~27 min per 9.1k symbols),
`/run_analysis` is a no-op, and multi-program writes need a `program` field
on every call.

**Review fixes to the new dump tools** (both untracked until now, caught by
post-session review): `dump_kernel_chunked.py` no longer defaults its host to
this LAN's TV address — `<tv-ip>` argument or `TV_IP` env is required
(`tools/sanitize_for_public.py` treats the real address as a private token,
so a hardcoded default would have failed the public-release gate) — and its
default output is now `ghidra/Image_flash_partition.bin` (the old default
name said "TV_running" for a FLASH capture); `dump_kernel_ram.py` drops its
unused hardcoded host fallback (the physmap lane needs no TV IP — it pairs
through the PC gateway) and its stub-wedge note now cites the correct
reference (the AGENTS.md §2 read-band note, not trap 9, which is the
`/mnt/systemrw` trap). README's flash-vs-RAM paragraph now names the
mechanism (different builds, per-build link layout — not a runtime shift).
A second review pass fixed the same trap-9 mislabel in KERNEL-DUMPS.md's
RAM-dumper section (the tool docstrings had been fixed, the paragraph had
not), and `dump_kernel_ram.py` now rejects `-h`/`--help`/any `-`-flag
instead of swallowing them as the output filename — an argument IS the
output path and the tool dumps immediately, so a stray `--help` once
triggered a real (read-only) dump; flags now exit before any TV contact.
A third review pass fixed three more: (1) the ksymtab third word is the
5.4 `namespace` pointer, not a CRC — MODVERSIONS state is not inferable
from it (doc corrected; on this build all 9,118 third words are 0, so the
`(VA, VA, 0)` scan stays complete, and KERNEL-DUMPS.md now warns that a
namespaced build needs a looser filter); the scan doc also gained the
`.bss` caveat — symbol values reach `0xc0ac3ef4`, past the file end
`0xC0A28000`, so scan bounds must not be the image size; (2)
`dump_kernel_chunked.py` now length-checks every chunk against the request
(a short transfer used to be written silently), dumps to
`Image_flash_partition.bin.partial` and renames only on md5 match, and
exits 1 on MISMATCH or an unparseable TV md5 (it used to print MISMATCH
and exit 0); (3) the artifact-size distinction is documented — the script
always pulls a 12 MiB partition window while the OTA-package image the
symbol counts came from is `0x9C8400` (10,257,408 B) — same flashed
build, different artifacts.
A fourth review pass closed the rest: the docs gate (`tools/test_docs.py`)
caught the README declutter dropping the EBUSY / ENOENT/ENODEV tokens
(restored) and a hand-copied short md5 in the AGENTS.md RAM-dump row
(de-duplicated to the §3 pointer) — and `docs/KERNEL-DUMPS.md` now joins the
LIVING list, with one deliberate exemption: the full md5 there pins the
git-ignored LOCAL RAM capture's identity so a re-dump can be compared, which
is not a repo artifact. The flash export count was corrected 8,328 → 9,114
(the old number was the tighter scan's parse, conflated with the applied
label count); `init_cred` corrected to NOT-an-export; the three artifacts
(OTA extraction / partition dump / RAM dump) are now named explicitly and
the partition-dump section is phrased as procedure — its on-unit specifics
(mmcblk0p5, 1 MiB header, p6 mirror) have no recorded successful run in the
tree, so the TV-side md5 match is the stated acceptance gate; the dead
"research tree" reference now points at the downloaded zip's layout.
`dump_kernel_chunked.py` gained the remaining guards: parent-dir creation
for the `.partial` (a fresh clone has no git-ignored `ghidra/`), `__END__`
detection on the accumulated buffer (a marker split across recvs used to
hit the 60 s timeout), and `-h`/`--help` rejection (an argument IS the
hostname). Ghidra: the OTA-extraction program was re-imported at
`ARM:LE:32:v8` as `Image_5.4.249_v8.bin` and carries the corrected 9,114
exports as labels (21 s, label-first, 0 failures) — the v5t
`Image_5.4.249.bin` program is superseded and was deleted from the project on
2026-11-04 (leaving the RAM `Image_TV_full.bin` and `Image_5.4.249_v8.bin`).

**Constants re-validated, zero mismatches, `tools/` untouched:** find_task.py's
`0xC0957180`, physmap.py's `OFF_INIT_TASK` (0x93D180 + DATA_SHIFT = file
0x94F180), and every struct offset the payload uses (comm +0x400, cred
+0x3F8 / real_cred +0x3F4, ptracer_cred +0x3F0 — NULL on init — tasks +0x23C,
children/sibling +0x2F8/+0x300, pid/tgid +0x2E8/+0x2EC) were read back
directly at the live init_task.

## 2026-11-04 — live hardware evidence: the v45 `long-exit` repair branch fired for real (and recovered in ~25 s)

No repo or payload change — this entry records the first live observation that
closes HANDOFF pending item 9 / `V45-BLIND-WALK.md` acceptance item 2, plus
one new finding it surfaced (OPEN-ISSUES item 8).

**Method.** The natural route to LONG mode (four consecutive failed fast
attempts) never occurred: of six `root.ps1 -Force` deploy restarts, five
rooted on attempt 1 and the sixth (roll 6) drew the natural
`fast-exit attempt=1` precursor — a single degraded process — and rooted on
its attempt-2 re-roll ~1 s later. LONG mode was therefore entered the way the
v45 acceptance doc invites ("force the bad case if it recurs"): over the root
channel, `/tmp/.dsh_try` was pre-set to 4 and the app killed with deploy.sh's
restart shape (detached `kill -9` by cmdline match + `aulctl start`), so the
relaunched process read `attempt=5 (long retry mode)` on its first pass. Only
the ENTRY to long mode was forced; whether a pass is degraded stayed the
natural stale-read lottery. Both counter files are tmpfs and reset at boot;
nothing durable was touched. Pid index for the (git-ignored) beacon log:
deploy rolls 1-5 rooted attempt 1 (pids 13639, 14608, 15554, 16451, 17335),
roll 6 fast-exited (18227) and rooted attempt 2 (19110); forced long-mode
starts 19275 and 20072 rooted round 0, 19667 rooted after two failed rounds,
20806 drew the degraded pass and long-exited, 20974 was the post-exit re-roll
that rooted.

**What fired.** Four forced long-mode starts: two rooted in round 0 (first
live proof that a *coherent* long pass also roots normally), one rooted after
two failed hunt rounds, and the fourth drew the fully degraded state — rounds
0-5 failing, `self=00000000`, `pu=unread`, the parent pointer translating
into device-buffer content (`phead=` is ASCII `SEARCH_RESULT__JUMP_IN`, the
carve-band signature), and the cred-scan budget exhausted (`cred-scan miss
patched=4 total=8`). That pass then ended, exactly per design:

```
fail round 5
device closed
long-exit attempt=5 count=1        <- the v45 beacon, first time live
start uid=5001 pid=... art=0df29b15...   (relaunch ~2 s later, fresh window)
attempt=5 (long retry mode)        <- re-read the still-4 counter: the degraded
                                      pass's own .dsh_try write had silently
                                      failed (see below)
(round 0 also degraded, then:)
child=... pu=5001 tag=exact stale=0
direct-patch uid=0  ->  SUCCESS-R00T  ->  ROOTCHAN
masks=29 stopped=29 killed=0 fail=0 ... loop-check=ok newhome=set(1),loop-active
```

**Recovery: ~25 s** from the `long-exit` beacon (t=43185) to a rooted channel
(t=43211) — vs. the v44 baseline this branch replaces (five minutes re-reading
one stale mapping, recoverable only by a mains cycle). The relaunched process
carried the deploy's `art=` witness; `tools/beacons.py` decodes the line as
`LONG-EXIT` with the expected hint, and `id -u` = 0 / the v47 artifact md5
verified after the cascade. `count` reached 1 of the cap 3 — the count=2/count=3
cascade and the post-cap idle remain offline-tested only, and the natural
four-fast-fail entry has still never been observed on hardware (attempt 2
stays the floor; nothing about the normal boot path changed).

**New hardening note (OPEN-ISSUES item 8), cause identified after review:**
the degraded process's `.dsh_try` write failed silently — and the cause was
the diagnostic itself. The counter had been planted over the root channel
(`echo 4 > /tmp/.dsh_try` as root), leaving a root-owned file in sticky
`/tmp`; the payload updates the counter at start while still uid 5001, so
the write threw and `catch { }` hid it. All four forced starts read the
unchanged root-owned `4` (pids 19275, 19667, 20072 and 20806 all beaconed
`attempt=5`); `.dsh_long` was created by the payload itself (live-verified:
`1`, owner, 11:39 — so the cap stayed armed; an earlier reading of that file
as "absent" was a misparse of `cat` output without a trailing newline); and
the same log holds the control case — deploy.sh removes the counter as root,
attempt 1 creates it as uid 5001, attempt 2 updates it (roll 6: pid 18227
wrote `1`, pid 19110 beaconed `attempt=2`). A normal boot creates `.dsh_try`
as uid 5001 on attempt 1 and updates it normally — there is no normal-path
counter defect. Residual: the beaconed `attempt=`/`count=` are computed from
read+1 without verifying the write, so any counter-write failure (the
root-planted file being the demonstrated case) desynchronizes the
fast-attempt budget and can disarm `LongExitMax=3` with no beacon. Fix idea
(design + review before any payload change): read back each counter write and
beacon a dedicated failure line.

## 2026-11-04 — docs: README decluttered for a reader audience

No code, payload or TV-side behaviour changed. The README carried
research-session detail a toolkit user does not need, all of it already on
record elsewhere (nothing deleted from the project's memory):

- Removed the Developer Mode/`sdbd` side-note from the intro — the test unit's
  own quirk, falsified as a root path and recorded in `docs/FAILED.md`'s sdb
  section (OPEN-ISSUES item on the S90D cross-check).
- Fact table: the "Persistent payload" row drops the deploy date and the
  `tok=`/`art=` beacon detail (the `AGENTS.md` §1 state row is the single
  source for the artifact).
- Dropped the sibling-repository merge-history sentence from the debloat
  section.
- Requirements: the deploy-template marker mechanics (`H=`/`WANT=`/`SIZE_WANT=`/
  `TOKEN=`, TEST-NET placeholder) condensed to the user-facing fact — nothing
  is committed with a real address; the mechanics live in `AGENTS.md` §5/§9
  and `docs/SERVER-HOSTING.md`.
- Porting: the read-reliability paragraph keeps the operational rules
  (`0xE0000000` limit, `0x46000000` wedge danger, low/high page test) and links
  OPEN-ISSUES item 2 for the 156 MiB carve-out measurement, instead of
  repeating the device-tree forensics inline.
- Safety: the video40 `EBUSY`/`ENOENT` fallback rationale condensed to the
  operational rule (the why stays in AGENTS.md trap 3); the stale
  "per-host generated deploy script" phrase in Repository layout dropped
  (deploy.sh has been a rendered template since v37 — nothing generated on
  disk).
- Also cleared two stale "owed" statuses this sweep found, plus one
  cross-reference: `AGENTS.md` §9 still called v47 "built; deploy owed" (it
  deployed 2026-11-02 00:00 and cold-booted 00:11), `docs/HANDOFF.md`'s v46.1
  paragraph still said "the live proof still needs a real deploy + boot" (it
  landed 2026-11-01 21:01/21:10), and `docs/KERNEL-DUMPS.md`'s RAM section said
  "trap 9 there" (traps live in `AGENTS.md` §8; it now cites §2 + trap 5, and
  keeps trap 9 only as the unrelated `/mnt/systemrw` risk).

## 2026-11-03 — small maintenance: the two documented HTTP residuals pinned, the last locale-dependent file read closed, and `mask.sh` pass 5 re-verified live

No server or TV-side behaviour changed; the only source edits are two test
assertions and an `encoding=` argument, so the deployed v47 stays valid and the
§1 state row is untouched.

- **The two documented HTTP-method residuals are now pinned, not fixed** (the
  2026-10-31 decision, kept): `tools/test_server_unit.py` gains two checks
  right after the 405 check — `HEAD` is served as GET *with the body included*
  and `OPTIONS` is served as GET — so an accidental change of either lane shows
  up as a visible test diff instead of a silent server change. No client uses
  either method. Closes HANDOFF pending item 4.
- **`tools/beacons.py` reads the beacon log as UTF-8.** The two
  `read_text(errors="replace")` calls (the `--newest-start` read and the main
  grouping read) now pass `encoding="utf-8"` — the log is written by
  `server.py` as UTF-8, and a cp1252-console locale could crash or mangle the
  read. This was the only genuine locale-dependent TV-data read left: a sweep
  found everything else already pinned or binary-mode, and `test_logs.py`'s
  fixtures are ASCII written and read under the same locale on purpose (left
  as-is). Closes the "encoding hardening" bullet in OPEN-ISSUES "Deliberately
  deferred".
- **`mask.sh` pass 5 re-verified on the TV** (HANDOFF pending item 3's
  "re-verify on the next live run" is satisfied): 2026-11-03 ~23:45, freshly
  mains-cold-booted on v47 (boot rooted t=37 s, payload mask step `masks=29
  stopped=29 killed=3 fail=0 missing=0 listed-activating=0 loop-check=ok`).
  The script was served from a temporary copy in `server/` (`.sh` is not in
  DENY_SUFFIX, so the static handler serves it; the copy was deleted after the
  run), the two lists fetched over HTTP matched the committed files
  byte-for-byte, and it ran as `curl -s http://<pc>/mask.sh | sh -s <units>
  <binaries>` over the root channel. Summary:
  `newly-masked=0 already=29 stopped=29 refusal-ok=29 missing-units=0
  symlink-fail=0 kill-refused=0 fail=0 killed=1 reload_ok=1 loop-check=ok
  activating=0 listed-activating=0 listed-running=0 newhome=active` — the
  is-active parsing found no listed unit active/activating after the stop pass,
  and the kill pass removed one leftover `p2p-asm-UI` process. TV tmpfs files
  cleaned up.
- **Operational notes from the same session (no repo change):** the TV's
  `curl` to the PC failed (rc=28) mid-session because the port-80 server was
  DOWN — no listener, no `pysrv.exe` process; restarting it under `pysrv.exe`
  (AGENTS §5) fixed it and beacons then flowed for the cold boot. On the
  31337 channel, one compound command
  (`curl -s http://<pc>/debloat-masks.txt -o /tmp/u.txt && curl -s
  http://<pc>/debloat-kill.txt -o /tmp/b.txt && wc -c /tmp/u.txt /tmp/b.txt`,
  ~130 chars) never returned `__END__` inside a 90 s client timeout and the
  channel only recovered after the 120 s `Run()` cap killed the tree — while
  short commands kept working. The mechanism is NOT trap 7's >100-char
  fragility (that stays a browser-stub observation, AGENTS §8): the channel
  is single-threaded, so any command occupies it until it exits or the 120 s
  cap kills it — these two curls were hanging on the dead PC server and the
  channel simply waited. Measured the same evening: a 135-char instant
  `echo` answers immediately. The durable rule for the channel is therefore
  "bound every remote fetch" (`curl -m <s>`), not "keep commands short" —
  a hung command costs the channel for up to 120 s regardless of length.

Docs: HANDOFF (pending items 3 and 4 done), OPEN-ISSUES (HEAD/OPTIONS residual
marked pinned, encoding item closed), `debloat/AGENTS.md` (live re-verify line).

## 2026-11-03 — the high-half read mechanism measured: DMA-window theory refuted

OPEN-ISSUES item 2 / HANDOFF item 6, investigated on the live TV (v47 payload,
root channel): passive `/proc/iomem`, `/proc/cmdline`, `/proc/zoneinfo`,
`/proc/meminfo` and device-tree (`memory/reg`, `reserved-memory/reserved@*/reg`)
reads, then deliberate **read-only** high-PA reads through the browser stub on
video30 (the stub's node — corrected from an earlier video40 mis-attribution
in this entry; `TVPHYS_HI=0x60000000`). No writes to the TV, no code behaviour
changed — the only source edit is a comment in `Program.cs` (comments never
enter the IL; the csproj pins `IncludeSourceRevisionInInformationalVersion=false`,
so a rebuild stays byte-identical and the deployed v47 remains valid).

- **The "video40 DMA window (~512 MiB)" suspect is REFUTED.** The real cause of
  every unreadable "high" object is a **156 MiB no-map carve-out at PA
  0x40000000-0x49C00000** (DT `reserved-memory` reserved@0-4, contiguous,
  `no-map`), sitting INSIDE the lowmem span — so VA 0xE0000000 is the
  carve-out EDGE, not "well inside the map". Cross-checked exact: zoneinfo
  Normal spanned-present = 39,936 pages = the carve-out; HighMem
  spanned-present = 724 MiB missing = the 472 MiB inter-bank gap
  (0x69800000-0x87000000, reserved@5/6/7/9) + a 252 MiB reserved@10-19 tile
  (0x87000000-0x96C00000). System RAM is 0x20000000-0x697fffff +
  0x87000000-0xadffffff (`sdp_sparsemem`, `vmalloc=400M`); `high_memory`
  VA `0xF0400000` confirmed. CmaTotal 408 MiB is buddy-managed present RAM,
  not a hole.
- **Deliberate reads (video30 — the browser stub's node, 32-byte, two reps each):** the carve band reads
  fine but holds device content, not kernel objects (descriptors, tables,
  ASCII — stable and structured); `0x46000000` itself READS, `0x46100000`
  HANGS — the historical hang boundary is now precise (0x46000000 = base of
  DT reserved@3, the first page reads, pages beyond wedge the stub). **New
  fact:** the top 104 MiB of the linear map (PA 0x49C00000-0x50400000, VA
  0xE9C00000-0xF0400000 — real present RAM) reads fine through video30 (the
  browser stub's node). The
  kernel-image control read byte-exact. One stub wedged at 0x46100000 as
  expected and was cleared with `RSET`; no reboot was needed at the time —
  the set rebooted on its own hours later (see the S90D entry below: the
  wedged renderer stayed blocked in the driver read).
- **Consequences (no boot-path change):** every high task/cred pointer ever
  beaconed (PA 0x4083d000-0x448b8000) fell in the carve band — tasks never
  allocate there, so the garbage-read treatment and the `high-alloc`
  fast-exit stay correct; attempt 2 remains the floor. The repo's 0x40000000
  sweep cap is exactly the first absent frame — proven optimal, unchanged
  (AGENTS §9 forbids widening past proven RAM).
- **high-scan verdict re-read (the second half of item 2):** all 12 lines are
  3 pre-v43 (which predate per-run tags entirely — genuine misses of the
  then-constant tag, not the v44 `hit+8` bug) + 9 post-v44; every post-v44
  high parent translated into the carve band with `pc=0`. Misses are
  ±16 MiB-band-limited (`SpanPages=4096`, so 6-32 MiB of the 512 MiB band):
  five are budget-limited (ms 2501-2721 vs BudgetMs 2500) and one (2026-11-01
  16:09:05, ms=829) was a COMPLETED full-band sweep with 0 hits — a bounded
  miss, not evidence of absence. `cred-elsewhere` lines are not high-half
  evidence (physical `at=`/`cred=` vs virtual `C=`/`P=` — LOGGUIDE already
  said so); they only prove owner-ids creds read coherently in lowmem.

Docs updated: AGENTS §1 / traps 5+16 / §11, OPEN-ISSUES item 2 + deferred
list, EXPLOIT (memory map + high-half limit), LOGGUIDE (`high-alloc` /
`high-scan` rows), HANDOFF item 6, PORTABILITY step 4 and TESTING (the two
remaining living docs that still named the DMA window as the suspect);
comment-only mechanism fixes in
`tools/physmap.py`, `docs/BOOT-REGRESSION-SMACK.md` and `payload/Program.cs`.
No clamp, bound or behaviour changed anywhere. Dated CHANGELOG history was
left verbatim (the 2026-10-26/27 entries still name the DMA window as the
then-current suspect — that is what the record is for).

## 2026-11-03 — the two S90D falsifiable checks settled: SDB root-exec falsified, parseinfo already closed

Both checks from OPEN-ISSUES' tizen-tv-control-center cross-reference are now
closed. Live work on the TV (v47, root channel): the 2026-10-20 sdb recon
probes re-run, one buxton key flipped 1→0→1 and restored (readback `=1`,
handshake verified), `sdbd` restarted via its socket unit — nothing else. No
toolkit code changed.

- **Check 1 — SDB root-exec with Developer Mode ON: FALSIFIED.** Developer
  Mode was found **already ON** live (`db/sdk/develop/mode = Int32: 1`, the PC
  authorized in `db/sdk/develop/ip`), so `FAILED.md`'s premise ("measured with
  Developer Mode OFF") was wrong and the re-probe ran under the S90D
  precondition directly. The service matrix is IDENTICAL to the 2026-10-20
  record: `shell:` open but whitelist-only (`shell:0 id` → STREAM CLOSED,
  `applist` works), `sync:`/`tcp:` open, `root:` open but `root:on` →
  `Permission denied`, all `local*:`/`dev:`/`framebuffer:`/`log:`/`jdwp:`/
  `remount:` closed. Developer Mode ON does not unlock sdb root on this unit.
- **New sdbd mechanism knowledge** (strings on `libsdbd_plugin.so` + live
  flip test): the plugin reads `db/sdk/develop/{mode,ip}` directly, and
  `develop/mode` gates **CONNECTION AUTHORIZATION**, not the root capability —
  with `mode=0` the TCP connect succeeds but the CNXN handshake is reset, with
  `mode=1` the handshake completes. `sdbd_rootperm` is a separate capability
  string in `sdbd.bin` that stays unfilled regardless. The listener unit
  `sdbd_tcp.socket` carries a drop-in with
  `ConditionPathExists=/home/owner/apps_rw/com.samsung.tv.store/data/develop_mode`
  (marker present, owner-owned), and `sdbd.service` runs as `User=sdk` with
  only `cap_kill,cap_dac_override,cap_setgid,cap_setuid,cap_sys_admin=i` —
  sdbd is not root anyway, so even a successful `root:on` could not have
  produced a root shell. This strengthens the dead-end record.
- **Operational trap (cost one repair):** flipping `db/sdk/develop/mode` left
  `sdbd_tcp.socket` and `sdbd.service` FAILED with port 26101 closed —
  something watches the key and tears the units down, and they do not come
  back on their own. Repair used and verified the same day:
  `systemctl start sdbd_tcp.socket` (listener back, handshake + `root:on` →
  `Permission denied` identical to before). Recorded in `FAILED.md`.
- **Check 2 — `parseinfo.sh` unsigned replacement: already settled, no new
  experiment.** The S90D-proposed test was already run live on this TV on
  2026-10-21 (private recon notes): the consumer is `AT-HUB.service`
  (starter.target.wants, `ExecStart=/opt/etc/parseinfo.sh &` as root); an
  append test with backup was rejected at exec — `[uep][bash] the file is NOT
  signed!!`, the script did not run and its marker was never created. Today's
  verification: the file is still pristine (md5 `2c4ccd56…`, 805 B, 0777,
  root) and ran at that evening's boot (`/proc/target_version` carried the
  expected OSU string) — UEP verifies scripts at exec, so the S90D wholesale
  replacement cannot transfer to this unit. The test's `parseinfo.sh.bak`
  backup is still on the TV — harmless residue.
- **The ~21:48 reboot was automatic — owner-confirmed.** Nobody touched the
  set and there was no mains cycle; boot beacons at 21:49:29 carry `t=46s`,
  the deploy token and `ROOTCHAN` t=47 s, `masks=29 … loop-check=ok` t=60 s
  (v47 rooted the boot normally, no PC involvement in the root). Credible
  cause, by exclusion: the renderer left BLOCKED inside the video30 driver
  read at 0x46100000 by the morning's high-PA diagnostic (~1-3 h earlier —
  `RSET` freed the gateway socket, but the renderer process stayed wedged).
  The platform keeps no panic record (`/sys/fs/pstore` and `/proc/pstore`
  absent, current-boot dmesg has no watchdog/panic/ramoops lines), so the
  cause cannot be proven from the device — this is attribution, not proof.
  A heavy root-channel grep dispatched around the same minute raced the
  reboot and is not causative (it runs through the payload's `Run()`
  wrapper, 2 MiB cap + 120 s tree-kill; a userspace grep cannot take the
  kernel down). This is the THIRD recorded hang at the 0x46000000 boundary
  and the FIRST from a single isolated read rather than a bulk scan, with
  the reboot following hours later, not immediately. Operational lesson:
  a read past 0x46000000 through video30 (the browser stub's node) is
  potentially SYSTEM-fatal with
  delayed effect, not just stub-fatal — after any deliberate high-PA
  diagnostic, `RSET` the gateway AND reload the browser page promptly to
  kill the blocked renderer. Recorded in `FAILED.md`; the comment in
  `tools/physmap.py` now says the same. (No toolkit path can hit this:
  sweep caps 0x40000000, readmany clamp 0x46000000 — only deliberate
  diagnostics with `TVPHYS_HI` reach the boundary.)

Docs: OPEN-ISSUES (both checks struck with results, plus the
system-fatal note on the high-half item), FAILED.md (sdb
Developer-Mode-ON correction + mode-flip trap + unit facts; the parseinfo
entry gains the AT-HUB consumer and the still-pristine confirmation; new
browser-lane trap for the delayed automatic reboot).

### 2026-11-03 addendum — README factual refresh

The README still taught the refuted DMA-window theory in its porting section
(it was missed by the memory-map doc sweep) and carried three stale facts,
each now fixed with no code change:

- **"No sdb, no developer mode"** reworded to a requirements statement ("the
  exploit chain needs no …") with the measured reality spelled out: the test
  unit ships with Developer Mode ON and `sdbd` listening on 26101
  (whitelist-only shell, `sdb root` denied — `docs/FAILED.md`). The old
  wording read as a device-fact claim that today's S90D check disproved.
- **Read-reliability limit** rewritten around the measured 156 MiB no-map
  carve-out at PA `0x40000000-0x49C00000` and the system-fatal note for reads
  past `0x46000000` (was: "~512 MiB V4L2 DMA window suspect").
- Persistent-payload row **v41 → v47** (deployed 2026-11-02, `tok=` + `art=`).
- Debloat paragraph: "planned for the v42-era payload; not implemented yet"
  replaced with what is true now — the payload re-asserts the masks at every
  boot and `root.ps1` runs the `tv_health` debloat check after a deploy.

### 2026-11-03 addendum — tv_health 12 -> 16 checks

`tools/tv_health.py` verified the debloat registry claims but not four other
documented persistence/safety claims, each previously checked only by hand
(or only visible as a beacon line). Four new checks, batched into two extra
channel calls (the channel is line-based; one `sh -c` per call):

- **bootrow** — the `boot_sequence` row for the app in
  `/opt/dbspace/user/5001/.appsvc.db` must be 1 (the persistence hook itself;
  `deploy.sh` writes it, `uninstall.sh` deletes it, nothing verified it since).
- **autoupdate** — both buxton `softwareupdate/autoupdate` keys read back
  `Int32: 0`, queried live (the OTA pin was only ever shown by the payload's
  boot beacon, which the tool never parsed).
- **maskfile** — `/opt/usr/data/debloat-masks.txt` + `debloat-kill.txt` exist,
  are root-owned and not world-writable (the mask step **executes what it
  reads** — the v42 hardening; a uid-5001-writable policy file would be an
  escalation path).
- **backups** — `share/mcs_orig.dll` / `mcs_ni_orig.dll` still match the
  `.md5` records `deploy.sh` wrote beside them, i.e. `uninstall.sh`'s recovery
  path is intact without hardcoding stock md5s in the tool.

`test_tv_health.py` extends the healthy fixture and adds one mutation per new
check (including the unreadable/missing forms); the injected-`run` fake gained
the two new command shapes. Two dispatch couplings in that fake are
load-bearing: `ls -l /opt/usr/data` must stay ahead of the looser `ls `
sentinel handler, and `cat`'s handler must stay `startswith` because the new
files command contains `cat ` inside `$(…)`.
**Verified live 2026-11-03: 16/16 on the TV** (v47; the backups check also
surfaced the full stock md5s `f61f60dd…`/`6c9bdcc4…` for the first time,
matching the recorded prefixes). AGENTS.md §5 table updated.

### 2026-11-03 addendum — external review round: node attribution + residual honesty

A second review pass found one factual error of ours and several places where
the docs still hedged the old theory. All fixed; no behavior change anywhere.

- **Node attribution corrected: today's deliberate high-PA read, the 0x46100000
  hang and the delayed auto-reboot were all on video30 — the browser stub's
  node — not video40.** The stub has opened `/dev/video30` since 2026-10-24
  (`tools/physrpc.S`), so this *confirms* the recorded video30 hazard rather
  than contradicting it (trap 3's "video40 scans to 0x60000000" stands, and
  video40 was never read past the carve band by anything today). Fixed in the
  2026-11-03 changelog entries (3 spots) and `docs/FAILED.md`'s browser-lane
  trap. LOGGUIDE's video40 mentions are the payload's own probe and stay.
- **`payload/Program.cs` `Kptr` comment rewritten** (was the last code comment
  still teaching the refuted "map ends at 0xE0000000 / everything above is
  vmalloc"): now states the measured map — linear map to `0xF0400000`, the
  carve-out edge at `0xE0000000`, the readable top 104 MiB — and keeps the
  operational rule (treat >= 0xE0000000 as a garbage read; attempt 2 the
  floor). Comment-only; rebuild verified byte-identical (`0df29b15…`).
- **`docs/EXPLOIT.md`** split two claims that read as one: slab objects live
  in the linear part, which runs to `0xF0400000` — so one *could* live in the
  readable top 104 MiB (none ever observed); "garbage read" is the operational
  rule for the whole `>= 0xE0000000` band, and the v33 gate's rejection of the
  readable top is recorded as a deliberate trade, not a closed question.
- **`docs/PORTABILITY.md`** no longer presents the DMA window as the current
  suspect in one paragraph and refutes it in the next.
- **`tv_health` maskfile check also fails a GROUP-writable policy file** (the
  parse now reads both write bits), with a raw `-rw-rw-rw-`/`-rw-r-----` ls
  fixture pinning the mode indexes; offline tests and the live 16/16 re-run
  green.

Review-accepted-as-is (fail-safe, unreachable on this unit): a buxton warning
line on its own stdout line would fail `autoupdate` (re-runnable); an
uppercase `.md5` record would fail `backups` (deploy writes lowercase); a TV
snapshotted before `deploy.sh` wrote `.md5` sidecars would permanent-FAIL
`backups` until redeployed — worth remembering only when onboarding a second
TV.

### 2026-11-03 addendum — the kernel-pointer bullet stopped calling the readable top a failed read

`docs/FAILED.md`'s kernel-pointer bullet said reads above `0xE0000000` fail and, in the same parenthesis, called `0xE9C00000-0xF0400000` the readable top. It now matches `docs/EXPLOIT.md`: the carve band (`0xE0000000-0xE9C00000`) is device content and every sampled high task/cred pointer fell there; the top 104 MiB reads and has never held an observed task/cred; `>= 0xE0000000` stays a garbage read operationally, so the v33 fast-exit still rejects that readable top. The `< 0xE0000000` sanity-check warning is unchanged. The same pass corrected two `AGENTS.md` sentences that still called the 2026-11-03 deliberate top-band read and the `0x46000000` wedge a video40 result; both were the browser stub's video30.

## 2026-11-02 — v47: the payload's mask dump asks for full unit names

The mask step's restart-loop check parsed `systemctl list-units --all --no-legend
--plain`. Without `--full`, systemd clips the UNIT column at the terminal width,
and a clipped name can never match the policy list, so `listed-activating` could
read 0 while a listed unit was restarting. `mask.sh` got `--full` on 2026-11-01;
the payload had the identical line (`Program.cs`, `ListUnitsCmd`) and is fixed
here.

- `ListUnitsCmd` now passes `--full`; the parser needs no change (it splits on
  whitespace and reads the ACTIVE state at `f[2]`).
- `test_constants.py` asserts the flag in the payload dump **and** that
  `mask.sh` carries it too, so the two sides cannot drift apart again.
- rebuilt artifact: 42,496 B, md5 `0df29b15…` — the same size as v46 because the
  string table is padded; the md5 is the identity.

Deploy + cold-boot acceptance owed (recorded in HANDOFF pending).

**Deployed 2026-11-02 00:00** over 31337: `PREV_IL=c540a6ab` (the v46 rollback
copy), `TOKEN_FILE` rotated, `ART_FILE=0df29b15`, `MASKFILE` 29 units / 23
binaries, `COPY=ok`, `DEPLOY_DONE`. The relaunch rooted after 52 s (attempt 1
fast-exit, attempt 2 rooted) and `root.ps1` printed the two-witness `proven`
line. The mask step ran on the new dump: `masks=29 stopped=29 killed=1 fail=0
missing=0 activating=0 listed-activating=0 loop-check=ok
newhome=set(1),loop-active`; live `tv_health` 12/12.

**Cold-boot acceptance PASSED 2026-11-02 00:11 (mains cycle):** launch t=18 s
(attempt 1 `fast-exit`), attempt 2 started, `direct-patch uid=0` t=40 s,
`ROOTCHAN` t=40 s, then `masks=29 stopped=29 killed=4 fail=0 missing=0
activating=1 listed-activating=0 loop-check=ok newhome=set(0),loop-started`
at t=45 s; both launches carried `art=0df29b15…`; live `tv_health` 12/12.

**Health-check fix found by that boot:** the `loops` check required
`activating == 0` globally, but an idle boot legitimately has one unit starting
(`activating=1` here, a non-listed transient) — it failed the first post-boot
run. It now reads the mask step's own beacon (`listed-activating=0`,
`loop-check=ok`, `fail=0`, `missing=0`) and reports the global count as context,
with offline mutations for each.

## 2026-11-01 — live-stub layer passed; the preloaded renderer trap

The last SKIPped layer is green.  With the TV browser fully quit and reopened
(a renderer created after the boot), the page reached `RUNNING`, found
`elf_base = 0xafa4f000 [✓ ELF]`, announced its pairing token and
`tools/test_stub.py` passed 7/7: hello `PGDB`, kernel image readable, normal
read, oversize READ refused (-22), stub alive after bad READ, cross-page WRITE
refused (-22), stub alive.

**Trap found the hard way:** loading the page into the browser's **preloaded
first renderer** (started at boot) aborts at the anchor step -
`elf_base = 0xafaae350 [✗ invalid — abort]`, `THREW Error: abort: elf_base
inválido` - because that process's heap state differs from a fresh renderer's
(the last working run, 2026-10-27, saw `0xafa64000 [✓ ELF]`).  Quit the TV
browser completely, reopen it, then load the page.  The `/save` dump carries
the abort reason, so this is diagnosable from the PC.

Docs: HANDOFF (pending item 1 closed, the new trap), AGENTS §7 checklist.

## 2026-11-01 — follow-up: mask.sh reads the state, not the exit code

The stop-pass check added hours earlier still accepted the case it was meant to
catch: `is-active --quiet` exits 0 only for `active`/`reloading`, so a unit that
`stop` had just released and `Restart=` was already re-arming (`activating`)
exited non-zero and was counted `stopped`.  A unit that was `activating` at that
call and `active` by the later dump matched neither check, and the script could
exit 0 with it running.

- Pass 2 now reads the state (`systemctl is-active <unit>`) and accepts only
  `inactive`/`failed`; anything else is `FAIL: <unit> is still active after a
  successful stop (state=<state>)`.
- Pass 5 no longer greps only `activating`: every listed unit in the dump must
  be `inactive`/`failed`; `active` (or reloading/deactivating) is a `RUNNING`
  failure, which covers the re-arm window after the stop pass.  The summary
  gains `listed-running=`.
- Offline stub: `is-active` answers with a state and honours `--quiet`; new
  cases for `state=activating` at stop time and a listed `active` unit in the
  dump.
- The file-header and pass-5 comments now name both dump failure classes
  (`activating`, and `active`/reloading/deactivating) instead of only the loop.

Also: `-DryRun -NoWait` no longer prints a wait line (the real path skips it);
`test_all` ends with "all selected tests passed, but N layer(s) were SKIPPED"
when a layer was recorded as a skip; the refused `tok=deadbeef` probe carries
the `probe=` nonce too (uniformity — it never reaches the log); tv_health's
docstring says 5 s (the poll is five tries) and the CR strip is `tr -d '\015'`
instead of `'\r'`, which the shell passed through as the two characters.

## 2026-11-01 — review fixes: honest guards, and a mask pass that means stopped

**Gateway test: the probe nonce.** The previous guard matched the test's tokens
and `pid=701..705`; neither describes a test line — a refused token never
reaches the log, the log records no peer (so `127.0.0.1` is not a signal), and
those are ordinary pids a real beacon can carry. Every line the test injects
now carries `probe=<random>`; the guard fails only if that nonce appears in the
bytes appended to `beacons.log`. Mutation-checked: injecting a probe line fails
the layer, restoring it passes.

**root.ps1 -Force: a failed health check now fails the launcher.** Exit 4 =
deployed, but the debloat acceptance did not pass (distinct from 1 = wait
failed, 3 = two-witness failed). A health exit 2 (cannot read the TV) gets its
own message and is not called drift. `--timeout 25` is passed explicitly —
`tv_health.py` overwrites `ROOT_SHELL_TIMEOUT` per call from its own flag, so
the old env assignment was inert. `-DryRun` now prints the health line as
skipped for `-NoWait` and `-SkipHealth`.

**test_all --tv: health is opt-in by address.** `--tv-ip <ip>` is required; the
TV_IP/ROOT_TV env fallback is gone, so an exported address cannot turn a
stub-only run into 12 live checks. Without an address the layer is recorded as
SKIP — the summary says `1 layer(s) SKIPPED`, not just a printed line.

**test_tv_health: TV_IP leaked into the "no --tv" test.** With TV_IP exported,
`main([])` tried to read the TV instead of exiting 2, which is why the suite
showed `tv-health` red while the layer passed standalone. The test now clears
and restores TV_IP/ROOT_TV around that assertion.

**mask.sh: stopped means stopped, and full names.** Pass 2 asks
`is-active --quiet` after a successful stop and fails a unit that is still up
(a `Restart=` unit can be re-arming); pass 5 fetches `list-units --full` so a
name clipped at the terminal width cannot read as "no loop". Tests: a stubbed
`is-active` that keeps one unit active makes `mask.sh` exit 1 with the FAIL
line, and the dump is asserted to carry `--full`.

**tv_health check 12 (`masked`).** One batched `is-enabled` over the payload's
own list (its 93 comment lines filtered) requires all 29 units to answer
`masked-runtime`, polling up to 5 s so a check right after rooting does not race
the payload's background mask step. Live: 12/12.

The payload's own `list-units` dump (`Program.cs`) has the same clipping risk
and needs a v47 rebuild — recorded in HANDOFF pending, not done here.

## 2026-11-01 — three checks that were still manual

**Gateway log check is no longer size-based.** `test_gateway.py` compared
`server/logs/beacons.log` byte size before/after and failed if the file grew —
which a legitimate TV beacon during the run does (it happened once on
2026-11-01 and read as a test failure). The test now allows growth and fails
only on a *test-shaped* line: its own rendered tokens (`t_live`, `t_stale`, the
`deadbeef` probe) or a `pid=701..705` shape. It reads from the recorded offset,
so a pre-existing line cannot match.

**`root.ps1 -Force` accepts the debloat state.** After the two-witness proof the
launcher now runs `tools/tv_health.py --tv <ip>` and prints the 11 checks; a
mismatch is a loud WARNING (exit code unaffected — a stale registry must not
fail a good deploy), and `-SkipHealth` opts out. The `-DryRun` output names the
command and marks it skipped when asked.

**Live debloat layer.** `python tools/test_all.py --tv --tv-ip <ip>` adds
`tv-health-live` (the same 11 checks against the real TV) after the stub test;
the address falls back to `TV_IP` / `ROOT_TV`, and without one the layer SKIPs
with a message. Verified live: `tv-health-live OK`; the stub layer still needs
a fresh page load, unchanged.

Docs: TESTING.md (4d: the live and launcher paths), AGENTS §5 (the test_all
row), HANDOFF (tv_health in the first commands), root.ps1 comment-based help
(-SkipHealth).

## 2026-11-01 — debloat: batch 2 cold boot passed

Mains cycle 21:54 (boot #32): the 66 `app_disable` rows persisted, the payload
rooted on attempt 2 (t=33 s, attempt 1 `fast-exit`) with `tok=`/`art=` on the
launch line, and the mask step ran `masks=29 stopped=29 killed=3 fail=0
missing=0 activating=7 listed-activating=0 loop-check=ok newhome=set(0),loop-started`
at t=40 s. Live afterwards: `id -u` 0, 66 rows, 29 masks, 0 activating units,
easysetup active, `rootchan.art` intact - so none of the 29 newly disabled
commercial apps came back or left a restart loop. The batch-2 "cold boot owed"
notes are gone from the state row, OPEN-ISSUES, debloat/AGENTS and
debloat/README.

## 2026-11-01 — debloat: the decision registry (`registry.tsv`) + its gate

The status of a package lived in three places that could disagree: the list
files (applied), `tier2b-home-dependent.txt` (deferred) and `apply.sh`'s `DENY`
(never). They did disagree — this evening tier2b still called
`aov-dashboard`/`voice-app` "deferred" while both were disabled since batch 3,
and the README still said "24 units / 24 binaries" when the lists held 29 / 23.

`debloat/registry.tsv` is now the decision ledger: one row per id
(app/unit/binary), one status per id — `applied`, `deferred`, `never`,
`reverted`, `rejected` — with reason, evidence (the list/denylist/live audit),
date and owner. 147 rows: 66 applied + 20 deferred + 38 never (15 denylist +
13 DRM via the glob + 6 units + 4 binaries) + 16 reverted + 6 rejected + 1
deferred binary (`rscmgr-service`, the batch-2 leftover).

`tools/test_debloat.py` grew a registry layer (16 checks) that makes the three
sources agree: applied == the union of the four applied lists (and they are
disjoint), deferred == the tier2b comment entries (the two APPLIED-marked ones
excluded), every `DENY` id is `never` and the rest of `never` is the
`unified-drm-*` glob, the phone-path units/binaries and the
easysetup/BT units are `never`, every `reverted` id is still recorded in
batch3, and no id carries two statuses. Mutation-checked: deleting one applied
row makes the layer fail with the exact diff.

One-role-per-id is deliberate: the sharing batch was 16 ids but
`com.samsung.tv.multiscreen` is also a tier2b entry, so it is recorded as
`deferred` (with the reverted batch named in its reason) rather than twice.
The list files remain the apply/undo input; the registry is the lookup.

Docs: `debloat/README.md` (layout + a "Registry" section with the status
table), `debloat/AGENTS.md` (the rule), `tools/test_debloat.py` docstring.

## 2026-11-01 — debloat: batch 2 (commercial/hotel/factory) applied

`debloat/lists/batch2-commercial.txt` (new, 29 ids) went through the discipline:
live audit of all ids first, then the `APPLY=0` dry run (29/29, no refusals),
then the real run — `disabled=29 failed=0 of 29`, readback **66 rows** in
`package_app_info.app_disable`, 0 activating units, `id -u` = 0, Home/launcher
alive, undo log on the TV (`/opt/usr/data/debloat-undo-20261101-213858.sh`,
29 `pkgcmd -A` pairs).

The plan's 30-of-33 list minus one: `com.samsung.ep.hotel.uigadgets` has **no
app row** in `package_app_info` on this set (`pkgcmd -D` would fail "Failed to
get appinfo"), so it was dropped after the audit; the three coupled ids
(`org.tizen.ep-hotel-channel`, `org.tizen.ep-hotel-factory`,
`org.tizen.factory`) stay out as planned. Every applied entry is
role=unused/commercial with no keep-role referrer.

Resource honesty: idle gain is ~0 MB — hotel/factory code does not run — so
this buys storage and attack surface, not RAM. Leftover found during the
audit: `/usr/bin/rscmgr-service` (Remote Shop Care) is a **service, not an
app**, so the app disable does not touch it; it is a q3deps-gated follow-up
and was not touched.

**Cold boot owed** (the `--global` store is durable and was cold-boot verified
2026-10-29, but the discipline is a reboot after every apply).

Docs: `debloat/README.md` (standing set 66, the new list), `debloat/AGENTS.md`
(state, Open, leftover), `docs/OPEN-ISSUES.md` header, `docs/state.json`.

## 2026-11-01 — debloat README: the standing-set counts

Stale-count sweep after the live audit against the TV (37 disabled rows, 29 masks,
446 installed packages). The list section still described the pre-OTA,
pre-batch-3 tree: `services-units.txt` "24 masked units",
`services-bind.txt` "24 binaries", `tier1-tracking.txt` "(11)",
`tier2a-tcc-apps.txt` "(9)". Current lists are **29 / 23 / 10 / 5**, and the
standing set is **37 app rows** (tier 1 10 + tier 2a 5 + voice 22), so the
Status bullet - which read as if the 20-row 2026-10-29 run were current - now
states the standing set and keeps that run as history. The payload line also
said "v42, deployed 2026-10-30"; the mask-replay mechanism is still v42 but the
deployed payload is v46 (2026-11-01).

No behaviour change: `tools/test_debloat.py` and `tools/test_docs.py` pass
unchanged.

## 2026-11-01 — v46.1: the two second-review fixes to the stale-process proof

An independent review of v46 (2026-11-01, second reviewer) found two defects in
the *evidence*, not in the rooting chain: the freshness comparison could call a
stale process the new DLL, and a failed deploy deleted an artifact marker it had
never written. Both reproduced from the code, both fixed here. **No payload
change** — `Program.cs` is untouched, so `server/payload.dll` is still v46
(`c540a6ab…`, 42,496 B) and needs no rebuild.

- **Freshness needs the per-deploy token, not just the md5.** Redeploying the
  same bits rewrites `rootchan.art` with the *same* md5, so the survivor's
  original start line matched and `root.ps1` printed "the new DLL is live"
  (and exited 0) while the old process still owned 31337. The beacon token is
  rendered fresh per deploy (`server.py`'s `secrets.token_hex(4)`), printed by
  `deploy.sh` as `TOKEN_FILE=`, and read once per process at startup — so every
  start line carries `tok=` (verified in the live log:
  `DSHROOT tok=<deploy token> t=35s start uid=5001 pid=3141`). The launcher now
  requires **both** `TOKEN_FILE=`/`tok=` (*freshness*: this deploy's token was
  already on disk when the process started) and `ART_FILE=`/`art=` (*identity*:
  which DLL it read) before calling a relaunch proven. A token mismatch means
  the answering process predates the deploy — the same-bits case the md5 cannot
  see. On `wrc=3` ("rooted, but 31337 never dropped") the script now exits **3**
  instead of claiming success.
- **One implementation of "newest launch".** `root.ps1` re-implemented the scan
  and kept an OLDER `art=` when a newer launch carried none, disagreeing with
  `beacons.py` (which lets the newest run win and reports "unknown"). The rule
  now lives in `tools/beacons.py --newest-start` — a raw-line scan, because
  `parse_lines()` drops the `tok=` that precedes the uptime prefix — and the
  launcher asks for it. A relaunch with no marker reads "unknown", never an
  older process's md5.
- **Rollback removes only evidence this attempt wrote.** `ROLLBACK=1` is armed
  before the DLL is touched, but `rootchan.art` is written only after the
  installed-file md5 verify. Any failure in between (AOT move, copy, label, mv,
  md5) therefore deleted the PREVIOUS deploy's marker — which still names
  exactly the DLL the rollback restores (`payload_backup.dll` comes from the
  same successful deploy), blanking the next start beacon to "unknown" for no
  reason. `ART_WRITTEN`/`RESTART_ARMED` gates the two `rm`s; `ART_WRITTEN` is
  set before the redirect so a write that fails after truncating is still
  cleaned up.

Tests: `test_logs.py` covers `newest_start` (a newer no-art launch wins, the
production `tok=` wire shape, the on-TV marker file, the `--newest-start` JSON);
`test_shell.py` asserts the happy-path marker (content + `ART_FILE=`) and that a
label-mismatch rollback *keeps* a pre-seeded marker; `test_constants.py` locks
the rollback gating, the two-witness comparison and the absence of the duplicate
scan. Full offline suite: 16/16.

**Live: deployed over 31337 and the proof fired the same evening (2026-11-01
21:01).** `deploy.sh` installed 42,496 B (`WANT`/`ART_FILE` = `c540a6ab…`,
`PREV_IL=35cc7577…` = the v45 rollback copy, `TOKEN_FILE` rotated, `MASKFILE` 29
units / 23 binaries, `RESTART=kill 3141`, `COPY=ok`, `DEPLOY_DONE`); the relaunch
rooted in **4 s** on attempt 1 (`direct-patch uid=0`) and `root.ps1` printed
`proven: the answering process started after this deploy with c540a6ab… (beacon
token and artifact marker both match)`. The newest launch line is
`start uid=5001 pid=22961 art=c540a6ab…` with the deploy's `tok=`, i.e. both
witnesses on the wire; live after it: `id -u` = 0, `CapEff=0x3fffffffff`,
installed DLL md5 `c540a6ab`, `rootchan.art` 0644, `restart.log` empty (no
`RESTART_KILL=`/`RESTART_START=`), `masks=29 stopped=29 killed=1 fail=0 missing=0
activating=0 listed-activating=0 loop-check=ok`. **The cold boot passed the same evening (2026-11-01 21:10, mains cycle, nothing
touched during the boot).** Boot #30: launch at t=18 s (attempt 1, `fast-exit` -
the high-alloc lottery, unchanged), relaunch at t=29 s, `self-patch uid=0` at
t=32 s, `ROOTCHAN 31337 uid=0` t=32 s, then `masks=29 stopped=29 killed=3 fail=0
missing=0 activating=15 listed-activating=0 loop-check=ok newhome=set(0),loop-started`
at t=39 s. **Both fresh launch lines carried the deploy's token and
`art=c540a6ab…`** (`tok=<deploy token> t=29s start uid=5001 pid=2497 art=c540a6ab…`),
so the marker survives a cold boot and the two-witness proof reads the same on a
boot as after a deploy. Live after it: `id -u` = 0, `CapEff=0x3fffffffff`,
installed DLL md5 `c540a6ab`, `rootchan.art` = `c540a6ab`, token unchanged; the
analyzer reports `ROOTED at t=32s`, `artifact md5: c540a6ab…`, attempts
`fast-exit; rooted`.

## 2026-11-01 — v46 (built, not deployed): the stale-process proof

Pending #2 of `docs/HANDOFF.md`: after a deploy, "old app never died, new DLL
not loaded" could still pass the `id -u` gate — the dying old app's listener
answers the port probe / uid query, and nothing in the record named which DLL
the answering process had started with. v46 makes it provable from
`beacons.log` alone:

- **The payload beacons its artifact.** `deploy.sh` writes the verified
  artifact md5 into `share/rootchan.art` (0644) AFTER the installed-file md5
  verify and BEFORE the restart; the payload reads it once at startup (a
  read-once helper mirroring `BeaconToken()`, strict 32-lowercase-hex) and
  appends `art=<md5>` to its first `start uid=… pid=…` beacon. A stale old
  process beaconed the PREVIOUS art at its own startup; a fresh relaunch
  beacons the new one. A missing file (pre-v46 deploy, hand-built payload) is
  no `art=` at all — unknown, not stale.
- **The restart is no longer silent.** The detached restart subshell writes
  `RESTART_KILL=` / `RESTART_START=` to `share/restart.log` (echoed as
  `RESTART_LOG=`) instead of `/dev/null` — the OPEN-ISSUES residual where a
  failed kill or start simply vanished. `tools/wait_rooted.py` reads the log
  back over the channel after a rooted answer (best-effort; it recognizes the
  busybox "can't open" error text inside a successful reply, because
  `root_shell.py` always exits 0 once `__END__` arrives). `RESTART=skip` drops
  a stale `restart.log`.
- **The launcher cross-checks, softly.** `root.ps1` extracts `ART_FILE=<md5>`
  from the deploy output and the newest `start … art=` from
  `server/logs/beacons.log` and prints match / mismatch — never fatal, because
  one dropped beacon must not fail a good deploy.
- **Cleanup paths stay honest.** `deploy.sh`'s `ROLLBACK=1` branch removes
  `rootchan.art` + `restart.log` — a rolled-back deploy must not leave a
  witness naming the new md5 (payload-reviewer finding) — and
  `uninstall.sh` removes both with the other deploy state.
- `tools/beacons.py` captures the optional `art=` on start lines (the regex
  tail is `(?:\s|$)` so a future appended field cannot break boot splitting);
  the boot dict and each run's attempt row carry `art`, and the CLI prints
  `artifact md5:` for the newest run.

Recorded trade: `rootchan.art` lives in `share/` (uid-5001-writable), the same
accepted trust class as `rootchan.token`/`rootchan.host` — a TV-side process
could rewrite it. That rewrite risk is the LAN boundary (`SECURITY.md`), not a
new one; the proof is operator evidence in `beacons.log`, not an
authentication channel, and is not oversold. `docs/LOGGUIDE.md`,
`docs/OPEN-ISSUES.md`, `docs/HANDOFF.md` and `AGENTS.md` §9 are synced in the
same pass.

Tests: `tools/test_logs.py` gained an ARTSWAP fixture (art swaps between two
runs in one boot; a legacy no-art start stays unknown, not stale),
`tools/test_wait_rooted.py` covers `read_restart_log` (log body, failed cat,
crash), and `tools/test_constants.py` locks the ordering (the art write sits
after the md5 verify), the `restart.log` redirect and the uninstall `rm`.
Full offline suite: 16/16.

Artifact: 42,496 B, md5 `c540a6ab454d3085044e8ab068c38369`. **Not deployed** —
the TV still runs v45 (the §1 state row carries both). Deployment is a separate
explicit step (`root.ps1 -Force`), which rotates the beacon token; the live
acceptance line (a real deploy whose start beacon carries the new art, plus a
cold boot) is added here when it happens.

## 2026-11-01 — `docs/HANDOFF.md`: a cold-start page for the next agent

The state of the project was spread across `AGENTS.md` (state, procedures,
traps), `docs/OPEN-ISSUES.md` (work list) and the changelog (why). A fresh
agent had to read all three before it could even tell what was done. New
`docs/HANDOFF.md` is the one-page answer: where things stand (repo, TV, server,
boot numbers), what landed this session, a **prioritised pending table** where
every row names what it needs (TV / owner / nothing) and how to prove it, the
first commands to run, and the short list of rules that cost hours.

It deliberately carries **no artifact md5/size/token** — those stay
single-sourced in the §1 state row — and it is now in `test_docs.py`'s
`LIVING` list, so a stale claim in it fails the suite like anywhere else. The
`AGENTS.md` read-first paragraph points at it.

## 2026-11-01 — v45: LONG mode exits for a fresh process instead of hunting in one

The v44 deploy restart exposed the last dead end in the retry design: four fast
attempts are allowed, then LONG mode keeps **one process** alive for good. When
that process's mapping is stale, the pass ends without root and the payload idles
for 120 s and repeats the same reads — it found the landmark child but could not
read `self`, the parent pointer translated to junk, and the cred-scan budget was
spent. Five minutes later nothing had changed; the mains cycle rooted on
attempt 3.

**The fix (v45):** a LONG-mode pass that ends without root now exits —
`CloseDevice()`, `KillChildren()`, beacon `long-exit attempt=<n> count=<k>`,
`Environment.Exit(0)` — so AUL relaunches a fresh process, which is the only
thing that re-rolls the mmap. Bounded by `/tmp/.dsh_long` at **3 exits per boot**
(tmpfs, so it resets at boot like `/tmp/.dsh_try`); after that the old idle
behaviour returns, so a pathological boot cannot become a relaunch storm.

The design note's original criterion was **wrong** and is corrected in
[`docs/V45-BLIND-WALK.md`](docs/V45-BLIND-WALK.md): it proposed firing only on a
fully blind pass (`seen=0` in every round), and the observed pass *had* latched
its child, so that gate would not have fired. The rule is therefore "any rootless
long pass". Cost to know: each fresh process also resets the process-wide
cred-scan budget, so worst-case collateral across a pathological boot is 32
uid-5001 cred patches instead of 8 — recorded in the note rather than silently
accepted.

Also: `tools/beacons.py` decodes the new beacon as `LONG-EXIT`, and the
`BLIND-WALK` hint now says v45+ exits by itself (power-cycle only applies to v44
and earlier). `tools/test_constants.py` locks the counter, the cap, the beacon and
the ordering (device/children released before the exit); `tools/test_logs.py` has
a fixture where the long pass exits and the relaunch roots, asserting `LONG-EXIT`
is decoded and no `BLIND-WALK` is claimed.

Artifact: 41,984 B, md5 `35cc7577c102ad04f0bb8522e974f7d9`, reproducible
(two builds identical). **Deployed over 31337 the same day** (`COPY=ok`,
`DEPLOY_DONE`, `PREV_IL` = v44): the deploy relaunch rooted in 10 s and
`root.ps1` verified it with `id -u` = 0 - the first use of the honest gate on a
real deploy. **Cold-boot acceptance PASSED 2026-11-01 16:15** (mains cycle):
attempt 1 `fast-exit` (t=32 s, the allocation lottery), attempt 2
`tag=exact` + `direct-patch uid=0` at t=37 s, `ROOTCHAN` t=38, `masks=29
stopped=29 killed=4 fail=0 missing=0 activating=4 listed-activating=0
loop-check=ok newhome=set(0),loop-started` at t=44 s, **no `long-exit` line** -
the normal path is untouched. Live: uid 0, `CapEff=0x3fffffffff`, 37
`app_disable='true'` rows, 29 masks, boot row 1, easysetup-daemon active with
NRestarts=0. `tools/beacons.py` verdict: ROOTED at t=37 s of TV uptime.

## 2026-11-01 — review follow-up: an honest post-deploy gate, a budget reset, and the blind-walk signature

The v44 deploy exposed a real gap: `root.ps1 -Force` printed "31337 is back;
payload active" while the *new* payload was still hunting, because the check was
a bare TCP probe and `deploy.sh`'s kill is detached - the dying old app's
listener answered it. Three changes, each pinned by a test:

- **`root.ps1` now proves root after a deploy.** It calls the new
  `tools/wait_rooted.py`, which waits (bounded) for the old listener to drop and
  then for the channel to answer `id -u` = 0. Exit 3 is distinct: rooted, but
  the port never dropped - the previous DLL may still be running, so the launcher
  warns instead of claiming success. On timeout it prints the last beacons and
  the recovery (mains power-cycle) instead of a false "payload active".
  *Tested offline* with an injected port/uid/clock: drop-then-root, never-drop,
  a hunting payload (uid 5001) that must not pass, a flapping channel, no
  listener (uid never asked), the parser, and the CLI contract. The layer also
  asserts that `root.ps1` uses the helper and no longer carries the old claim.
- **`deploy.sh` clears `/tmp/.dsh_try` before its restart.** The payload's fast
  attempt budget lives in `/tmp` and resets only on a successful root, so a
  deploy after a boot that already spent it would relaunch straight into long
  mode - which cannot re-roll a stale read. *Tested* two ways: the deploy happy
  path pre-seeds `tmp/.dsh_try` and asserts it is gone afterwards, and a meta
  check locks the `rm` before `RESTART=kill`.
- **`tools/beacons.py` derives `BLIND-WALK`.** A boot whose whole long-mode pass
  ended `seen=0` every round (the task-list walk read nothing) now gets its own
  finding and hint - "an in-process retry cannot fix a blind read; power-cycle" -
  instead of only "not rooted". *Tested* with the 2026-11-01 log shape and a
  negative case where one round saw a landmark.

Also written: **`docs/V45-BLIND-WALK.md`**, the design note for the actual repair
(exit long mode on a blind pass, capped per boot) with the hardware acceptance
list, because that changes the boot path and needs its own cold-boot session.

`python tools/test_all.py`: **16 layers** (the new gate test added). No payload
change - the TV still runs v44, md5 per the state row.

## 2026-11-01 — v44 deployed and cold-boot verified

Deployed v44 over the 31337 channel at 14:16:55 (through the server restarted
earlier the same day, so the token-file fix was already live):
`SIZE=41472`, md5 `7fce4683`, `PREV_IL=85cd0120` (the v43 rollback copy),
`TOKEN_FILE` rotated (rendered by the new server and persisted at render time -
the token-file fix's first live use), `MASKFILE` 29 units / 23 binaries,
`BOOT_ROW_COUNT=1`, `AUL_RELOAD=ok`, `AOT=already-disabled`, `COPY=ok`,
`DEPLOY_DONE`.

**The post-deploy restart did not root** - the documented attempt-1 stale
window, not a v44 regression. Attempt 1 found `child=... tag=exact` but the
parent read was high (`parent=c2d42e00 cred=e48c0100`) and fast-exited;
attempts 2-4 saw `seen=0` with an empty `tail:` (the walk read nothing
coherently); attempt 5 (long mode) found the child with `tag=exact` again, but
`self=00000000`, the direct parent read `e099b980` with junk cred/real, and
`cred-scan miss patched=6 total=8` spent the process-wide scan budget. Long
mode does not exit, so it cannot re-roll; the mains cycle is the designed
recovery.

**Cold-boot acceptance PASSED 2026-11-01 14:23:02** (mains cycle, no PC touched
during the boot): attempt 1 `tag=exact` + high parent -> `high-alloc ... fast-exit`;
attempt 2 `tag=exact`, `self cred == real`, `self-patch uid=5001` (self-patch
did not stick yet) + high parent -> fast-exit; **attempt 3**
`child=d1ce9140 self=cad25080 pu=5001 tag=exact stale=0`, `self cred == real`,
`self-patch uid=0` at t=38 s, `ROOTCHAN` t=38 s, then
`masks=29 stopped=29 killed=5 fail=0 missing=0 activating=3 listed-activating=0
loop-check=ok newhome=set(0),loop-started` at t=45 s. Live after it: `uid=0`,
`CapEff=0x3fffffffff` under the app's label, 29 masks, 37 app rows (unchanged),
md5 `7fce4683` on the TV. Cold boot to root: **38 s on attempt 3** (two
attempts drew high parents).

**v44's rules seen working on hardware:** `tag=exact` on every hunt across the
failed restart and the boot (the per-run tag is the accept), `stale=0` in these
walks (the fast-exit kills its children, so no leftover was presented), and the
ranked `self` path patched when the task was visible (`self=...` + `self cred ==
real`). The high-scan diagnostic is no longer blind (`hits`/`verdict` vary), but
both high-alloc exits still read `verdict=miss`/`cred-elsewhere` with `cov`
inside the sweep - the high-half mechanism stays open as recorded.

**Launcher false positive, recorded:** `root.ps1 -Force` printed "31337 is back;
payload active" while the new payload was still hunting. `deploy.sh`'s kill is
detached, so the dying old app's listener satisfied the port probe. The honest
post-deploy signal is a fresh beacon (or `root_shell.py id`); noted in
`docs/OPEN-ISSUES.md` rather than changed here.

State: `docs/state.json` moves the TV to v44 (md5/date) and the generated row is
refreshed; `docs/OPEN-ISSUES.md` closes the owed deploy and records the launcher
gap.

## 2026-11-01 — second review: the server-restart blind spot, and the regression suite it earned

A second independent read of the same tree (the PC server this time, plus the
tests themselves) found **one P2** and three test gaps; all are fixed and pinned.

**P2 - a PC-server restart blinded `beacons.log` for a deployed payload.**
`BEACON_TOKENS` lived only in memory. Restarting `server.py` (nothing else
changed) made every token the running payload could send unknown, so each beacon
was refused **and never written to `beacons.log`** - it reached the server
console only. That is the same "no beacon = AUL never launched the app" misread
the 0600 `rootchan.host` fix had just closed, one layer down, and it hits exactly
the cold-boot-diagnostics workflow (start the server, watch the TV's next boot).
The set (used tokens + the last two renders) is now persisted to
`logs/beacon-tokens.json` - HTTP-denied under `/logs/**`, git-ignored, and it
holds nothing `deploy.sh` does not already serve to the LAN - and reloaded at
start. A corrupt or hand-edited file is tolerated; malformed rows are skipped.

**The tests that would have caught it, and the other findings:**

- `tools/test_gateway.py` gained the token lifecycle end-to-end: a **used**
  token survives later renders, an unused one older than the last two is
  refused, and - the regression test - the server is **stopped and restarted on
  the same ports and log dir**, and the live token must still be accepted (the
  evicted one still refused). It also covers the abandoned waiting client
  releasing the single client slot (a Ctrl-C'd `auto_root` used to hold it for
  30 minutes and answer every later tool `BUSY`). Each new assertion was
  mutation-checked: deleting the reload fails only the restart check, and
  restoring the old unconditional trim fails the used-token check.
- **New `tools/test_server_unit.py`** (in-process, over a socketpair): a *class
  table* for the request gate - every `DENY_SUFFIX`/`DENY_DIRS` entry against a
  planted file in lower **and** upper case, `/logs/...`, `..`, `..%2F`,
  `%2e%2e`, a docroot sibling - plus the deploy render, the token
  trim/save/reload round-trip, `log()` never raising on an unwritable file,
  `_client_gone`, and the absolute whole-request deadline. It exists because a
  fixture that only names `server.py` misses the next leaked file. The expected
  deny set is a **constant in the test**, not `server.DENY_SUFFIX`: the first
  draft iterated the module's own set, so removing `.pyc` made the test pass by
  not testing it (found by mutation-checking the draft, and now itself pinned
  by a coverage assertion).
- **New `tools/test_hygiene.py`**: every `.py` in the tree compiles (the tools
  no test imports can rot for weeks), every tracked `.json` parses, and every
  TV-side `.sh` is CR/BOM-free, starts with a shebang and parses under `sh -n`.
- `tools/test_shell.py` now rewrites `/proc/self/attr/current` into the fixture
  tree and seeds it with the **browser** label, so the label prelude is
  exercised (`RELABEL=ok` + the file content) instead of being a line nobody
  checked; an untakeable label must warn and continue (advisory, like
  `deploy.sh`), not abort.
- `tools/sim_rpc.py`'s `hunt_self`/`hunt_new_phyrfork` now end the walk on an
  unreadable comm page, mirroring the payload's `catch { break; }` (the twin
  raised out of the generator instead, so a future fixture would have modelled
  "skip ahead"); a holed-comm-page test pins it.

**Small fixes from the same read:** `mask.sh`'s summary key `start-failures=`
is renamed `fail=` - since the second pass it counts failed stops as well as
failed start-refusals, and the old name read as a stop failure that never
happened; `AGENTS.md` §9 now records the deliberate self-side rank-1 floor (a
`NotOurs` pid still lands at rank 1 for `self`, unlike the child side) so a
later agent does not "fix" it away. Docs updated to match: `LOGGUIDE`'s token
row (a restart is no longer a mismatch cause), `SECURITY`'s token paragraph,
`SERVER-HOSTING`'s render bullet and log table, `TESTING`'s layer list (2b and
4d), `OPEN-ISSUES`' current state and the `AGENTS.md` §1 logs table.

**One-time migration, done on the live set (2026-11-01):** the old server process
(started 2026-10-30 13:06) never wrote the file, so a restart under the new code
would have started with an empty set and refused the running payload's beacons.
The live token was therefore seeded into `server/logs/beacon-tokens.json`
(`used: true`) and verified on scratch ports - a fresh start accepts it, a forged
token is still refused. A future first start on a *fresh* `logs/` has the same
gap: seed the token, or redeploy (which renders and persists a new one).
`server.py` now also prints `[beacon] token set loaded: N entries (M used)` at
start, so that a restart is *visibly* verified instead of assumed - the live
restart on 2026-11-01 showed `1 entry (1 used)`, `GET /index.html` 200, and the
unchanged `uid=0(root)` over 31337 afterwards.

`python tools/test_all.py`: **15/15 offline layers** (was 13 - the two new
layers). No payload change: `payload/Program.cs` and `server/payload.dll` are
untouched, so the artifact stays built-not-deployed and the TV still runs v43.

Also caught while checking the live setup: the **live** beacon token had been
pasted into the `docs/state.json` notes (and therefore the generated AGENTS.md
row) and into this changelog. The sanitizer only matches `tok=<8 hex>` and
`"beacon_token": "<8 hex>"`, so prose slipped through `--check`. The two live
copies are redacted here; a token is not an authenticator in this design (a LAN
host can fetch `/deploy.sh`), but a published credential that the gate claims to
redact is still the wrong default. The next deploy rotates it anyway. The
sanitizer pattern is left as-is deliberately: widening it to bare 8-hex after
the word "token" would flag every historical mention, and the publish checklist
already says to rotate before publishing.

## 2026-11-01 — independent verification pass: two doc/generator fixes

An independent payload review of the uncommitted v44/second-pass tree returned
**0 P0 / 0 P1**. It confirmed the v44 tri-state/ranked rules, the sim twin
equivalence (including the deliberate self-side rank-1 floor for a `NotOurs`
pid), the debloat failure paths, and the server hardening. Two cosmetic items
it found are fixed here:

- `tools/update_state.py` rendered `deployed <TV date>` after the **repo**
  payload row even when the repo builds a version the TV does not run - it read
  as if v44 (`7fce4683…`) were on the TV. When the repo md5 differs from the
  TV's, the row now says `built (not deployed)`; the row was regenerated.
- `tools/sim_rpc.py`: the rewritten v43 test 3's comment said the holed pid word
  sat at `0x20E02FE8`; `0x20E02D10 + O_PID(0x2E8)` is `0x20E02FF8`. Comment
  only - the hole covers the whole page and the fixture was already correct.

Left as recorded, not changed: the ranked-self accept does not beacon its rank
(`stag=`), so a rank-1 `self=` is invisible in the log until `self-patch uid=`
says 5001. The patch itself stays gated by `SameCredPair && CredUid==5001` and
the live `getuid()` check. If it is ever wanted, it is a one-line `child=…`
beacon extension - and it will move the artifact md5.

## 2026-10-31 — second review pass: the TV-side shell scripts, the PC server and the Python lane

The v44 review covered the payload's landmark rules. A second sweep read the
rest of the tree against the recorded traps; every finding below was reproduced
(the debloat ones under **BusyBox 1.37 ash**, which is what the TV runs).

**Debloat scripts — four ways a partial run reported success** (all verified by
running the real scripts under busybox ash with stubbed `pkgcmd`/`sqlite3`/
`systemctl`/`dbus-send`):

- `apply.sh`: a failed **undo-log** write was ignored (POSIX sh does not abort on
  a compound redirection failure), so a batch could be disabled with no replay
  record and exit 0. The header and both per-action writes are now `printf`
  simple commands whose status is tested, and a failure aborts **before** the
  disable.
- `apply.sh`: `if : > "$sentinel"` — `:` is a POSIX **special builtin**, so ash
  terminates at a redirection error *before* the `else`; the documented
  `FAILED: sentinel` line and the picture guard never ran on the TV (Git Bash's
  bash takes the `else`, which is why the offline test passed). Contained in a
  subshell, with the source form locked by `test_debloat`.
- `mask.sh`: a failed `systemctl stop` was not counted, so a unit could be
  "masked but running" while the run exited 0. The failure now increments
  `fail` (which the exit test already reads).
- `unmask.sh`: a failed `daemon-reload` was ignored. The masks stay loaded in
  systemd until a good reload, so this now fails the run like `mask.sh` does.

**deploy / uninstall**

- `deploy.sh` sets `umask 077` and wrote `rootchan.host`/`rootchan.allow`
  without a chmod, so a fresh deploy (after an uninstall deleted them) left
  them `0600 root`. The payload is still uid 5001 when it sends its **first**
  beacon and it reads `rootchan.host` on every one — so every pre-root beacon
  (`start`, `device`, `kernel`, `attempt`, `child`) was silently dropped and
  `beacons.log` looked like "AUL never launched the app". Both files are now
  `chmod 644` (the token already was, after the same bug in v41).
- `uninstall.sh` never took the app's SMACK label. The 31337 channel runs under
  it already, but the **documented browser-lane fallback**
  (`run_root.py "curl .../uninstall.sh | sh"`) runs under
  `User::Pkg::org.tizen.browser`, which cannot write `bin/` — so it always
  failed `IL_FAIL`. It now takes and verifies the label first, like `deploy.sh`.

**PC server (`server.py`)**

- `__pycache__/*.pyc` (byte-compiled `server.py`) was served: `DENY_SUFFIX`
  had `.py` but not `.pyc`. Added `.pyc/.pyo/.pyd` and a `__pycache__` path
  deny, with a gateway test that plants a probe `.pyc`.
- **A whole HTTP request now has an absolute deadline** (`HTTP_REQUEST_TIMEOUT`,
  15 s default). The per-recv timeout let one peer send a byte every few seconds
  and hold the single-threaded accept loop (page, `/pair`, `/deploy.sh`,
  beacons, shell slot) for as long as the 1 MB header cap allowed. Tested with a
  trickled request at a 1 s budget.
- `log()` could raise inside the TV reader threads (disk full/permission), which
  left `rpc_tv`/`tv_sock` set with no reader; it is now best-effort and never
  raises.
- A beacon token that had actually admitted a beacon is no longer evicted: the
  trim kept "the last two renders", so two stray `GET /deploy.sh` calls pushed
  the running payload's token out, after which its beacons were refused and the
  TV never rejoined `TV_PEERS`. Only **unused** renders are trimmed now.
- A superseded stub was closed without clearing `tv_sock`, so after a page
  reload the 9999 console's writer sent into a dead socket; `tv_sock` is cleared
  with the close.
- An abandoned client waiting for a stub (Ctrl-C'd `auto_root`) held the only
  client slot for 30 minutes and `RSET` answered `IDLE` without freeing it. The
  waiter now polls its socket (0.5 s) and releases the slot when the client is
  gone.

**Python lane**

- `kernel_root.patch_full` / `physmap.patch_full` now **shape-check a
  task-pointer cred** (`_sane_cred`) before writing. `root()` and
  `root_cred_via_tag()` read the cred pointer straight out of a task page; a
  stale word whose target `+4` happened to read 5001 could zero 8 words of
  arbitrary kernel memory. AGENTS.md already claimed this gate; now the code
  has it.
- `iter_owner_creds(limit=…)` stops after N hits but **drains the in-flight
  `readmany` batch**; `tv_rootwatch`'s early `break` abandoned up to 16 MiB of
  queued pages and then wrote op 5 onto that socket (shell either never started
  or started behind stale page bytes). Its patch budget is now **process-wide**,
  like the payload's `_scanPatched` (loop mode used to add 8 foreign owner creds
  per cycle), and the scan path no longer claims "rooted" from a content count —
  it says `UNVERIFIED` and asks for `id -u`.
- `tv_rootwatch` no longer dies on one transient RPC error (the cycle body is
  guarded; loop mode re-arms), and its docstring no longer advertises a
  `--shell` flag that does not exist.
- `physmap.readmany` now refuses the stub's over-cap count and rejects ranges
  past `0x46000000` (the known driver hang; the SMACK scan's `0x45F00000` top
  still fits); `RPC.__init__` closes the socket on an unexpected hello error; the
  `0x40008000` image-base candidate reports "above TVPHYS_HI" instead of a
  misleading read failure.
- `smack_relabel.find_tasks_by_tag_scan` returned the **physical** address it
  scanned while every other locator returns a kernel VA and the label matcher
  applies `phys()` itself — so the `--scan` fallback read a wrong frame and could
  never match a task. It returns VAs now (regression test in `sim_rpc`).
- `auto_root.run` detects a refused op 7 (`pid <= 0`) instead of waiting the
  full timeout; `beacons.py --last N` numbers boots from the full log instead
  of renumbering the slice from 0.
- `sim_rpc.direct_parent_patch` now mirrors the v43 **pair rule**: a cred is
  written only when `cred == real_cred`, and `real_cred` is never patched by
  itself. The twin still had the pre-v43 independent patch, so the offline
  oracle endorsed a write the payload refuses (two new tests, both
  mutation-checked).

**Docs:** `USAGE.md`/`AGENTS.md` no longer claim `root.ps1` prints the `id`
check (it prints the command); `SECURITY.md` states what the tokens do and do
not prove (they stop forged/mistaken beacons, not a host that can already reach
port 80 — the LAN is the boundary); `TESTING.md` records the Git-Bash-vs-ash
blind spot.

**No payload change:** `payload/Program.cs` is untouched, so the v44 artifact
stays `7fce4683…` / 41,472 B and the TV still runs v43. `server/deploy.sh` was
edited, so the next deploy picks up the chmod and the label prelude.

**Left open, recorded in `docs/OPEN-ISSUES.md`:** the token is self-service by
design (documented, not fixed); `mask.sh`/the payload do not use `--full` when
listing units (a very long unit name could be ellipsized at 80 columns —
unverified on the TV); `mask.sh` counts a failed stop but not a listed unit that
stays `active` while its stop returned 0; `HEAD` answers with a body and
`OPTIONS` is served as `GET`.

## 2026-10-31 — payload v44: the v43 landmark rules were too coarse (two accept holes)

An independent review of v43 found that the accept rule was written to a
contract the code did not actually implement, in two ways that compound:

- **pid=0 took the legacy latch.** `TaskPid` returned `-1` for both "the page
  did not read" and "it read a pid that is not ours", so a freed `PHYRFORK`
  task whose pid/tgid words read **zero** (the stale shape this project has
  observed: cred lines reading `00000000` while comm stayed coherent) walked
  into the `pu == 5001` prefix branch - and a leftover landmark's real_parent
  chain points at the same app's old task, so `pu == 5001` is exactly what it
  shows. The one true read failure and the positive evidence of a stranger were
  the same value.
- **Last match won.** Every accept assigned `ours = task` unconditionally and
  the walk is prev-chain order with no relation to freshness, so a weaker
  accept visited later replaced an exact one (same for `self`), and the patch
  then used that task's cred. The sim's `[stale, fresh]` fixture could not see
  it because its stale task had a readable pid.
- **`stale=` was cumulative.** It was declared outside the poll loop while
  `seen`/`skip-orphan` reset every poll, so the beacon double-counted the same
  leftover and did not mean what the docs said.
- **The high-scan NUL check was blind to v43 tags.** It required NUL at
  `hit+8`, correct only for the retired constant `"PHYSRPT1"`; every real tag
  (`pid >= 16`) has a hex digit at byte 8, so `hits` stayed 0 and the sweep
  could only ever report `miss`. Read-only and diagnostic-only, but it was the
  measurement behind the high-half question.

Fixes, all in `payload/Program.cs` (v44):

- `TaskPid` is tri-state (`PidRead.Unreadable` / `Ours` / `NotOurs`). Only the
  `catch` - a read that threw - keeps the legacy parent-uid fallback; a pid
  that read zero, disagrees with `tgid`, or has the high half set is refused
  and counted.
- The accept is ranked (exact 3 > pid 2 > prefix 1) for the child **and** for
  `self` (exact tag > our own pid/tgid > legacy `PHYSRPT` prefix), and only a
  strictly better rank overwrites.
- `staleTags` resets per poll, like `seen`/`skip-orphan`.
- The `high-scan` NUL check is `hit + commPat.Length`.

**One deliberate trade, recorded:** a fresh child whose comm has not landed and
whose pid words read stale-mismatched no longer gets the legacy catch-all. That
state is indistinguishable from a stale task by any local evidence, and attempt
2 remains the floor. `tag=exact` was the actual accept on both v43 boot
attempts, so the common path is unaffected.

`tools/sim_rpc.py` mirrors all four (`task_pid` tri-state, ranked
`hunt_new_phyrfork`, new `hunt_self`, `PROBE_COMM` built from `PROBE_PID` so the
tag is 12 bytes and the NUL sits at `len(tag)`; `walk_prev` now ends on a failed
link read as the payload does). v43 test 3 was **rewritten**: it used to plant a
zero-pid task and call it "pid unreadable" - it was asserting the pid=0 accept.
It now puts the pid words in an RPC hole, the only true read failure. New tests:
pid=0 refusal, mismatched-pid refusal, exact-vs-pid clobber, exact-vs-prefix
clobber, and three `self` precedence cases. Each was mutation-checked: reverting
the tri-state makes only the pid=0 test fail (old result:
`child=0xc0f02000 how=prefix`), and reverting the rank makes exactly the two
clobber tests fail.

`tools/test_constants.py` locks the tri-state, the refusal, the rank, the
per-poll reset, the tag-length NUL check, the uppercase-hex tag builder and the
sim mirrors. Docs: `docs/OPEN-ISSUES.md` current state now says v43/41,472 B and
records v44 as built-not-deployed; `docs/LOGGUIDE.md` gains `tag=none`, the
per-poll `stale=` meaning and the high-scan NUL note; `AGENTS.md` §9 gains the
v44 invariants; `docs/state.json` moves the repo to v44.

Artifact: **41,472 B, md5 `7fce4683…`** (clean rebuild reproduces it).
**Not deployed** - the TV still runs v43; installing it is a separate decision
and needs a cold-boot check (`tag=` should still read `exact`; a stale left-over
now reads `stale>=1` instead of being latched).

Not changed in this pass: `debloat/tools/apply.sh` - under Git Bash's `sh` the
reported sentinel failure did not reproduce here (`tools/test_debloat.py` was
green at the baseline), so the TV-side script was left alone rather than changed
blind. The same-day **second review pass** (entry above) later reproduced the
abort under BusyBox ash and fixed it there - that entry supersedes this note.

## 2026-10-30 — v43 deployed and boot-verified; the deploy-restart wait

`deploy.sh` installed v43 at 20:07 (41,472 B, md5 `85cd0120`, a fresh beacon
token, PREV_IL = the v42 rollback copy). The app that the deploy kills did
**not** come back quickly: 31337 stayed closed and no beacon appeared for ~15
minutes (it then ran fine at 20:23), so the first conclusion - "the new DLL is
broken" - was wrong. AUL simply relaunched late.

**Trap for the log guide:** after a deploy restart, read the **on-TV marker**
(`/opt/usr/home/owner/share/root_boot.txt`) before believing a silent
`beacons.log`; the marker keeps every beacon regardless of server reachability.
Do not power-cycle on a 1-2 minute silence.

The 21:25:55 cold boot then verified the hardening end to end - `self-patch` at
t=56 s, `masks=29 ... listed-activating=0 loop-check=ok` - and the marker shows
the new accept path in the wild:

```
t=35s child=c798a280 self=00000000 pu=unread tag=exact stale=0
t=55s child=dc069700 self=d7cd0000 pu=5001    tag=exact stale=0
t=56s self cred=c9fc3900 real=c9fc3900  ->  self-patch uid=0
```

Attempt 1 accepted the landmark by **exact per-run tag** while its parent cred
was unreadable - exactly the case the old code could only latch as `maybe` - and
attempt 2 rooted through `self`. TV live: uid 0, 37 rows, 29 masks, md5
`85cd0120`.

## 2026-10-30 — payload v43: per-run landmark tags, pid/tgid accept rule, cred-pair check

The `PHYRFORK`/`PHYSRPT1` comm names were **constants**, so a landmark left over
from an earlier AUL launch was indistinguishable from this run's; the `pre`
snapshot papered over it but could not cover a landmark created between the
snapshot and the fork, or a reused pid. v43 makes the tags per run and adds two
independent accept checks:

- payload self tag `PHYSRPT`+hex(getpid()); landmark tag `PHYRFORK`+hex(child
  pid), written in the child into a pre-pinned buffer with raw byte writes only
  (no CLR allocation after `fork()`), because 16-byte comm fits 8 chars + 8 hex;
- the hunt order is exact tag -> `task->pid == task->tgid == fork()` pid ->
  legacy parent-uid **only when both pid words are unreadable**. A readable pid
  that disagrees is a leftover and is **refused**, counted as `stale=` in the
  beacon, rather than patched;
- `O_PID 0x2E8` / `O_TGID 0x2EC` come from the same DWARF `task_struct` as the
  TV-measured `cred 0x3F8` / `real_cred 0x3F4` / `comm 0x400`, so the check reads
  the fingerprint-verified layout (and `pid == tgid` also rejects a pthread,
  which would inherit the creator's tgid);
- every task-based patch now requires **`cred == real_cred`** (`SameCredPair`).
  The old code patched the two pointers independently, so one stale word was
  enough to write a cred whose `real_cred` was a different object.

Tests: `tools/sim_rpc.py` mirrors the accept order (`task_pid`, `hunt_new_phyrfork`
with `expect_tag`/`expect_pid`/`stats`) and gained three v43 self-tests (exact tag
beats an older landmark; the pid check accepts a child whose tag has not landed
yet; unreadable pid still uses the legacy latch). `tools/test_constants.py` locks
`O_PID`/`O_TGID`, the tag builder, the refusal and the pair check. Beacons show
`tag=exact|pid|prefix` and `stale=` on the `child=` line.

Artifact: 41,472 B, md5 `85cd0120…`. Deployment is a separate step (deploy.sh +
a restart); the state row records which build the TV actually runs.

## 2026-10-30 — first 29-unit / 37-row cold boot: clean

Mains cycle at 19:29:41, the durable test of the standing set:

`
t=49s  direct-patch, ROOTCHAN 31337
t=49s  masks begin n=29
t=54s  masks=29 stopped=29 killed=4 fail=0 missing=0 activating=1
       listed-activating=0 loop-check=ok newhome=set(0),loop-started
`

Live afterwards: uid 0, **37 pp_disable rows**, **29 masks**,
org.tizen.easysetup-daemon row alse with its **unit active and
NRestarts=0** (the 5 s loop the mask used to freeze is gone because the
daemon now runs), samsung-analytics false, smartthings-client +
smartthings-thing + stfind-daemon alive, and the global ctivating count
back to 0 once the vendor's sleep 100 oneshot finished - the ctivating=1 in
the beacon is that oneshot (see the 16:08 entry), not a loop.

This is the state to reason from: 37 rows / 29 units / 23 binaries, with the
SmartThings stack and the phone-path services untouched, and the phone online
(the owner confirmed it again after this boot, ~19:44).

## 2026-10-30 — standing set applied (37 rows / 29 units), phone confirmed online

The final set is live and accepted: `masks=29 stopped=29 killed=4 fail=0
missing=0 activating=0 listed-activating=0 loop-check=ok`, **37 `app_disable`
rows** (tier 1 10 + tier 2a 5 + voice 22), `org.tizen.easysetup-daemon` and
`com.samsung.tizen.samsung-analytics` both `false` with the easysetup unit
active and unmasked, and `smartthings-client` + `smartthings-thing` +
`stfind-daemon` running. The owner confirmed the phone **online** after the
apply, so this is the accepted standing state (the next mains cycle is the
first boot of it).

Docs reconciled in the same pass so nothing stale survives: `OPEN-ISSUES`'s
banner (v41/34-unit/42-row -> v42/29-unit/37-row) and its item-5 history,
`TESTING` (29/23 locks), `debloat/README` (29 units, and the easysetup unit
recorded as removed), `LOGGUIDE` (a current boot prints `n=29`), the root
`AGENTS.md` §7 batch-3 entry (the cause, not "unproven") plus a new standing-set
entry, `debloat/AGENTS`'s round-4 history, the v42 design brief and the two
2026-10-29 run logs (the easysetup row and unit recorded as removed), and the
investigation doc's "cause unproven" wording.

## 2026-10-30 — SmartThings phone-offline: cause is org.tizen.easysetup-daemon

Owner-confirmed bisect, one variable at a time, 0 masks, analytics left
enabled. Voice 22 and tier 1's remaining 10 stayed **online**. Adding the 6
tier 2a ids went **offline**; re-enabling them with no stack restart (thing
pid unchanged) went **online**, so the thing respawn was not the cause.
Disabling `org.tizen.easysetup-daemon` alone then went **offline**. Its
manifest carries the IoT master/resource metadata that `smartthings-thing`
also provides. It is now denylisted, dropped from tier 2a, and its unit is
off the mask list — masking the unit would stop the same daemon. Re-enabled
and launched; the owner confirmed the phone **online** again (~18:51). The other
five tier 2a ids stayed enabled through the online readings and remain
disableable. Full step log: `docs/SMARTTHINGS-OFFLINE-2026-10-30.md`.

## 2026-10-30 — SmartThings phone-offline: 0/0 is ONLINE; bisecting the rows

Owner confirmed the phone shows the TV **online** after the fully-stock
restore (0 live masks, 0 `app_disable` rows, ST stack restarted).  That
closes "it is something other than the debloat" and re-opens the row
bisect.  `samsung-analytics` stays denylisted (SES privilege) but is not
the cause.  Voice 22 re-disabled → still **online** (18:35).  Tier 1's
remaining 10 added on top (rows 32, analytics stays enabled, stack pids
unchanged) → still **online** (18:37, owner).  Adding the 6 tier 2a ids
(rows 38; thing pid changed 28614→1777 during the disable) → **offline**
(18:42, owner).  Re-enabling the 6 with no stack restart (thing pid still
1777) → **online** (18:44, owner), so the respawn is not the cause.  Next
single variable: `org.tizen.easysetup-daemon` (IoT master/resource metadata).
Full step log: `docs/SMARTTHINGS-OFFLINE-2026-10-30.md`.

## 2026-10-30 — SmartThings phone-offline: samsung-analytics was NOT sufficient

Owner confirmed the phone still showed the TV offline after analytics was
re-enabled and the client restarted.  The SES privilege dependency is real
(the client's tizen-manifest requests it) so the denylist stays, but it is
not the cause of this outage.  TV was then restored to the last known-good
shape: **0 app_disable rows, 0 live masks**, ST client+thing restarted,
policy files parked as `.bak` so a reboot does not re-mask.  That is the
~18:00 state that previously read online; the next phone check decides
whether anything other than the debloat rows is still in the way.

## 2026-10-30 — SmartThings phone-offline: samsung-analytics was the cause

The phone listed the TV offline while `smartthings-client` / `smartthings-thing`
/ `stfind-daemon` were all alive and holding cloud sockets.  Of the 39 disabled
app rows (0 masks), **exactly one** is used by the client:
`com.samsung.tizen.samsung-analytics`.  The client's own
`tizen-manifest.xml` requests the appdefined privilege
`http://com.samsung.tizen.samsung-analytics/appdefined/samsung-analytics`,
which that package provides; `pkgcmd -D` on analytics removes the grant
without killing the client, which is why "stack alive" was necessary but not
sufficient.  Confirmed live: flag `true` -> `pkgcmd -A` -> flag `false`
(rows 39 -> 38), analytics launched, client restarted.

Lists locked so it cannot recur:

- `samsung-analytics` dropped from tier 1 / batch 1 and added to the
  `apply.sh` denylist, with the five SmartThings-stack ids
  (`smartthings-client`, `smartthings-thing`, `smartthingsfind-daemon`,
  `mde-framework`, `tvsensor-iot-service`);
- those three stack ids dropped from tier 2a (9 -> 6);
- `pushd` / `register-device` / `p2p-asm` dropped from the mask/kill lists
  (34 -> 30 units, 26 -> 23 binaries) — they were already ruled out as the
  cause (~1.5 MB) but sit on the phone-control path the owner uses.

Standing disable set at that point was **38 app rows** (tier 1 10 + tier 2a
6 + voice 22) and **30 units**.  **Superseded later the same evening:** the
row-by-row bisect found `org.tizen.easysetup-daemon` to be the cause, so the
final standing set is **37 rows** (tier 1 10 + tier 2a 5 + voice 22) and
**29 units** - see the entry above.  `test_debloat.py` locks all four counts
plus "stack ids absent from tier 2a", "easysetup absent from tier 2a and
from the mask list" and "phone-path units commented not active".

## 2026-10-30 — correction: the SmartThings dependency arrow was inverted, cause unproven

`c09340d`'s subject ("smartthings-client -> multiscreen") and the sentence
"smartthings-client declares multiscreen as a package it uses" describe the
graph **backwards**.  Vetro maps `usedBy` -> inventory `referencedBy`, which
answers *who uses this package*: `multiscreen` appearing in
`smartthings-client.referencedBy` means **multiscreen uses the client**, not
that the client needs multiscreen.  The Q80A menu's COUPLED column never
missed an edge - it is a subset of the same list.

What that leaves: the sharing revert was prudence on a plausible path
(Multi-Screen / D2D is how a phone reaches a Samsung TV on the LAN), not a
proof.  And the phone is **still dead** after the revert and a cold boot, with
every sharing app re-enabled and `multiscreen.service` active - so the cause is
somewhere else and is now being found by bisection:

- baseline live: **0 masks** (session-only; the payload re-masks at next boot),
  every previously masked unit started, 42 app rows untouched;
- `pushd` (the cloud->TV push daemon), `register-device` and `p2p-asm` were
  unmasked and started for the test (PSS 203 / 387 / 901 KB) - all three had
  been down since round 4, which predates batch 3;
- next, if the phone is still dead: the 20 tier 1+2a rows, then the 22 voice
  rows, each with one phone test in between.

The lesson is *not* "the menu is incomplete" (it is not); it is "read
`referencedBy` in the right direction, and do not assert a cause from a graph
you have not checked the direction of".

## 2026-10-30 — batch 3's sharing half REVERTED: it broke SmartThings

The owner reported SmartThings phone control no longer worked after batch 3.
Cause, from the inventory: **`com.samsung.tizen.smartthings-client` declares
`com.samsung.tv.multiscreen` as a package it uses** (`referencedBy`) - and
`com.samsung.tv.multiscreen` was one of the 16 sharing ids disabled an hour
earlier. The optional menu's COUPLED column had listed multiscreen's users as
`slive-daemon`/`tvplus`/`channel-list`/... but **not** smartthings-client, so
the menu alone would never have caught this; the inventory would.

Action, immediately and without bisecting:

- the 16 sharing ids are re-enabled (`pkgcmd -A ... --global`), rows 58 -> **42**
  (tier 1+2a 20 + voice 22);
- `com.samsung.tv.multiscreen.service` - the trap-14a companion mask added with
  the disable - is removed from the mask list and the unit unmasked+started;
  with its app enabled, `app_launcher -r` succeeds and the 5 s loop cannot
  happen, so the list is back to **34 units / 26 binaries**;
- `lists/batch3-optional.txt` now holds **22 voice ids** and a long REVERTED
  block naming all 16 sharing ids, the dependency that caused it, and the
  bisect protocol for anyone who wants the AirPlay receiver's ~7.3 MB back
  (one id at a time, phone test between each, inventory `referencedBy` checked
  per id);
- the list's "not installed" skip reason is corrected: `org.tizen.5-way-function`
  is the mainApp of `com.samsung.tv.PanelKeyApp`, and `...airplay-app-2-dummy`
  is the mainApp of `com.samsung.tv.airplay-app-2` - neither is a package id.

`test_debloat.py` now locks the batch-3 list to exactly those 22 ids and to
"the reverted ids are not active lines", so this cannot silently come back.

**Lesson for the next list change:** the Q80A menu's COUPLED column is
incomplete; the inventory's `referencedBy` is the authority for "who uses this
package", and a keep-side user means a phone/cloud feature may depend on it.
Also: the multiscreen mask entry went in without a q3deps run - it was removed
again, so the 34-entry list has no un-gated name, but the gate must come before
the add.

State after the revert: 42 apps disabled, 34 units masked. The 16:08 cold boot
had run the temporary 35/58 state cleanly; the current 34/42 state is the next
boot's test.

## 2026-10-30 — first 35-unit / 58-app cold boot: clean

The mains cycle after the OTA stack and batch 3 (16:08:54). Rooted
direct-patch at t=49 s and the mask step finished at t=52 s:

    masks=35 stopped=35 killed=4 fail=0 missing=0 activating=1
    listed-activating=0 loop-check=ok newhome=set(0),loop-started

All 35 units are `masked-runtime` with none active (24 `inactive` + 11
`failed`), all 58 `app_disable` rows are true, both sentinels are present,
uid 0, and the picture loop restarted itself (`loop-started`, since the
transient unit dies with the boot). The 38 batch-3 apps stayed down -
the `/proc` scan for `/opt/usr/apps/<disabled id>` found none.

**`activating=1` is `security-emdaemon.service`, and it is not a loop:** a
vendor `Type=oneshot` whose `ExecStart` is `/usr/bin/sleep 100` (a boot delay,
`WantedBy=sysinit.target`, `After=secure-clock.service`). It sits in
`activating start` for ~100 s after every boot and then goes inactive; it is not
on our list and our masks do not touch anything it requires. Recorded here so
the next reader does not chase it as a fourth restart loop.

## 2026-10-30 — batch 3: the optional features this household does not use

**Owner's decisions:** no voice; no AirPlay / Multi View / screen mirroring;
**SmartThings is used** (phone control). Everything follows from those three
sentences.

`lists/batch3-optional.txt` (new, 38 ids):
- **voice, 22 ids** - the whole area minus `org.tizen.multi-assistant-service`,
  which tier 2a already disabled (a repeat `--global` exits 25 mid-batch, so it
  is not repeated). Kills Bixby/Alexa/wake-word engines and the remote's mic
  button.
- **sharing, 16 ids** - casting, mirroring, Multi View, USB-cam view, Remote
  PC/Workspace. **`com.samsung.tv.coba.mobilebff` is deliberately kept** (the
  CoBA mobile backend a phone-side control path could ride on), and
  `org.tizen.5-way-function` / `airplay-app-2-dummy` are skipped because they
  are **not installed on this unit**. The *real* `com.samsung.tv.airplay-app-2`
  is in the list - the vendor menu only carries the `-dummy` placeholder, and
  the receiver was the only resident one (~7.3 MB PSS, 2 procs).
- **the `samsung` area is untouched** - SmartThings, Samsung account, Cloud,
  Pass, SSO all stay.

Applied through the tested script, not by hand: pushed `apply.sh` + the list
over the channel in base64 chunks (the channel is line-based), dry run
`would disable 38 of 38`, then the real run `disabled=38 failed=0`, rows
**20 -> 58**, undo `cat /opt/usr/data/debloat-undo-20261030-155433.sh | sh`.
`pkgcmd -D` does not kill running instances, so the kill pass ran separately:
one process (the AirPlay receiver) was alive and is gone.

**The unit scan found a third restart loop** - trap 14a, exactly as documented:
`com.samsung.tv.multiscreen.service` has `Restart=always`, `RestartSec=5`, and
its `ExecStart` runs `app_launcher -r`; with the app disabled it looped
(7 -> 39 restarts while we watched). It joined the durable mask list
(34 -> **35**) and v42 re-ran: `masks=35 stopped=35 killed=0 fail=0 missing=0
activating=0 listed-activating=0 loop-check=ok newhome=set(1),loop-active`.

To verify by hand: SmartThings phone control should still work (that is what
was kept); anything sharing/voice-related is expected to be gone.

## 2026-10-30 — the five tcc service candidates: measured, and rejected

The next debloat step was meant to be the five extra service candidates from
tcc (~46 MB sum-RSS in the note: `slive-provider-daemon` 17.6,
`mcf-agent-service` 9.0, `screen_sharing` 8.9, `user-presence` 7.4,
`wifi_state_manager` 3.4). Measured live with `/proc/<pid>/smaps_rollup`
instead of trusting the sum:

| candidate | RSS | **PSS** | unit | note |
|---|---|---|---|---|
| `slive-provider-daemon` | 15.7 MB | **1.77 MB** | `slive-provider-daemon.service` | `Restart=always`, /opt app |
| `screen_sharing` | 9.2 MB | **1.01 MB** | `screen_sharing.service` | casting/mirroring |
| `user-presence` | 7.1 MB | **0.49 MB** | `user-presence.service` | presence |
| `wifi_state_manager` | 3.5 MB | **0.08 MB** | `wsm-service.service` | Wi-Fi state |
| `mcf-agent-service` | not running | — | `mcf-agent-service.service` | it is an **app** (`app_launcher -s com.samsung.tizen.mcf-agent`), inactive |

**Total ~3.4 MB of PSS**, not 46 MB — the sum-RSS figure was ~10x the real cost
because these daemons share nearly everything (same inflation that made the
"192 MB services prize" an upper bound). Against that: two are `Restart=always`
services wanted by `starter.target`/bootseq targets, one is the Wi-Fi state
machine the root channel's network path depends on, and one is an app that the
right lever (`pkgcmd -D --global`) would handle as an app row, not a unit.

**Verdict: no-go on all five.** Recorded in `debloat/AGENTS.md` and
`docs/OPEN-ISSUES.md` with the PSS numbers so the next session does not
re-propose them from the old sum-RSS note. The remaining debloat value is
app-level (batch 3) and the Control Center layer, not these daemons.

## 2026-10-30 — review of the 34-unit step: four stale spots, one open question closed

The second review of the OTA-stack change confirmed the counts (34/26, all ten
names, both new binaries) and the trap-9 rejection, and found four more places
still describing the old world:

- **`docs/TESTING.md`** still advertised a "24-unit mask-list lock and
  24-binary kill-list lock"; the layer locks 34/26 and now also asserts the OTA
  names by name - services, timers and paths alike.
- **The v42 brief** still said `SWUCoreTV`/`SWUService`/`SWUVerifierTV` have no
  units - the claim this round corrected. Both occurrences now carry the
  correction and point at `swu-core-tv.service`, `swu-service.service`,
  `swu-verifier-tv.service`, so a later agent cannot re-derive "launchpad
  leftovers".
- **`docs/OPEN-ISSUES.md` item 6** still recommended planting
  `/mnt/backup/OS_UPGRADE_FLAG`. Struck: it resolves to `/mnt/systemrw`
  (trap 9). The mask half of that item is marked done (34 units), and the item
  now records that `fw-usb-update-service.{service,path}` **does not exist on
  this unit** (checked: no unit file, `is-enabled` errors) - so it belongs in a
  "not here" note, not on the list.
- **P3s:** the test lock now names all ten additions including the four
  triggers (`.timer`/`.path`), the debloat AGENTS 24/24 paragraph is labelled
  as the first acceptance rather than "the standing state", and the LOGGUIDE
  example is labelled as the 14:05 24-unit run (a current boot prints 34).

No behaviour change; docs and locks only. `test_all` 14/14, sanitize clean.

## 2026-10-30 — the OTA stack joins the durable mask list (24 -> 34 units)

After v42 made the list durable, adding a unit is a one-line change, so the
whole software-update path went in - and it found a **second restart loop**:

| Unit | Was | Why it matters |
|---|---|---|
| `vdsystem-update-manager.service` | `activating (auto-restart)`, `Restart=always`, `ExecMainStatus=0` | the same bug class as easysetup, live since 14:15 |
| `was-background-update.service` | `active running` (`WantedBy=starter.target`, path-triggered) | background updater alive every boot |
| `swu-verifier-tv.service` | `active running` (`WantedBy=multi-user.target` + two bootseq targets) | the SWU verifier |
| `vdca-update.service`, `swu-auto-upgrade.timer` | `failed` | update path retrying into nothing |
| `swu-core-tv.service`, `swu-service.service` | `disabled/inactive` | **correction:** SWUCoreTV/SWUService/SWUVerifierTV are NOT unit-less - they had units all along |
| the timers/paths (`vdsystem-update-manager.timer`, `was-background-update.path`, `swu-verifier-tv.timer`) | active/inactive | the triggers, so they stop firing instead of failing |

**Gate (q3deps predicate run inline over every unit file):** the only hard
reverse edges are `swu-core-tv`/`swu-service` `Requisite=swu-verifier-tv` and
`swu-factory-usb-upgrade.target` `Requires=swu-verifier-tv` - all three
disabled and off the boot path, and masking the verifier only makes the SWU
core/service/factory-USB paths un-startable, which is the intent. No
`PartOf`/`Conflicts`/`BindsTo` on any added unit; nothing `Wants` them.

**Rejected lever:** the vendor's own OTA switch is
`ConditionPathExists=!/mnt/backup/OS_UPGRADE_FLAG` on the SWU cores. It looks
free, but `/mnt/backup` is a symlink to `/mnt/systemrw` - the trap-9 zone - so
the flag was NOT planted; the units are masked instead.

Lists are now **34 units / 26 binaries** (`+2` kill-list names:
`was_background_update`, `vdsystem-update-manager`; the three SWU binaries were
already there). Tests lock the new counts and the new names.

Applied live without a reboot (an app restart re-runs v42): the lists were
installed on `/opt/usr/data` from the server-rendered committed copies, the
payload process was killed, and 2 s later:

    masks=34 stopped=34 killed=1 fail=0 missing=0 activating=0
    listed-activating=0 loop-check=ok newhome=set(0),loop-active

All ten new units are `masked-runtime` and none is active; zero processes under
the two new binaries; `vdsystem-update-manager` is `failed` with its restart
refused. **The global `activating` count fell 2 -> 0** because that loop was
the remaining one. The boot-time re-application mechanism is already
cold-boot proven; a future power cycle will simply read 34 instead of 24.

## 2026-10-30 — review fixes: the current state is 24/24, and the mask beacons decode

Three findings from the post-acceptance review, all docs/tooling — the boot
itself was fine.

- **The "current state" leads still described the session-only era.**
  `debloat/AGENTS.md` opened with "a 24-unit mask LIST, not 24 masks that are up
  now", and `docs/OPEN-ISSUES.md` with "only that one mask is up right now" —
  true at 12:35, false from 14:05. Both now lead with **24/24 masked, durable
  via v42** (acceptance numbers inline) and keep the 12:35 reading as an
  explicitly labelled History paragraph, so the next reader cannot mistake it
  for the present.
- **The beacon dictionary had no entries for the v42 lines**, although
  `docs/LOGGUIDE.md` claims every beacon is decoded: `beacons.py` would show a
  `fail=` or `loop-check=failed` line as unclassified noise. Added `MASK-BEGIN`,
  `MASK-OK`, `MASK-FAIL`, `MASK-SKIP`, `MASK-UNVERIFIED`, `MASK-CRASH` and
  `MASK-DEADLINE` (the retired v42.0 stop loop, so old logs still explain
  themselves), a "Service masks (v42)" section in the guide with the healthy
  cold-boot shape, and fixtures in `test_logs.py` (healthy -> OK; the 13:07 boot
  -> FAIL + DEADLINE; a missing list -> SKIP; a failed dump + thrown thread ->
  UNVERIFIED + CRASH). Writing the tests caught a defect in the new dictionary:
  `^masks=\d+` matched the clean line too, so every healthy boot reported both
  MASK-OK and MASK-FAIL. `MASK-FAIL` now fires only on
  `fail=[1-9]`/`missing=[1-9]`/`loop-check=failed`.
- **Two smaller truths:** the §1 Boot-to-root row now quotes v42's own number
  (48 s, attempt 1 `direct-patch`, mask step done at t=51 s) instead of leaving
  v41 as the newest datapoint; and the stale local `payload/out/` copy (v41,
  gitignored) was refreshed from `server/payload.dll` — the tracked artifact
  was always right, but a hand-copy would have picked up the old DLL.

`test_all` 14/14, sanitize clean.

## 2026-10-30 — v42 deployed; the first run found (and fixed) the stop pass

Deployed over the 31337 channel with `deploy.sh`: `PREV_IL=1ab4343e..` (the v41
rollback copy), `ALLOW`/`HOST_FILE`/`TOKEN` written, `MASKFILE=debloat-masks.txt
24 entries` + `MASKFILE=debloat-kill.txt 24 entries`, `BOOT_ROW_COUNT=1`,
`COPY=ok`, `DEPLOY_DONE`. The restart rooted in ~1 s.

**The first mask step was wrong, and the beacon said so.** It stopped the units
one `systemctl stop` at a time and gave up at a 45 s deadline:

    masks=24 stopped=2 killed=16 fail=22 missing=0 activating=1
    listed-activating=0 loop-check=ok newhome=set(0),loop-active
    (masks deadline after 4/24 stops)

`masks=24` was right (all symlinks up) and `listed-activating=0` was right, but
22 units were counted "failed" because the loop ran out of time: each
`systemctl stop` serialises behind the previous unit's ExecStop, ~11 s on this
set, so four calls ate the budget while 16 binaries were still alive. The kill
pass then took those 16 down; `pushd.socket` and `fw-update-service.path` have
no process to kill and were left *active* (masked and running) until a manual
stop — measured 0 s for both.

Fix (v42.1, redeployed the same day): **one** `systemctl --no-block stop
<all 24>` (measured 0 s to queue) followed by a bounded `list-units` poll (ten
dumps, 2 s apart) that also produces the counters. `stopped` is now the number
of listed units that the dump confirms are not active/activating; a listed unit
still up after the window is a real `fail`; an unreadable dump is
`loop-check=failed` plus a `masks counters unverified` line instead of a clean
zero. The per-unit stopwatch/deadline is gone.

Redeployed result, in 2 s:

    masks=24 stopped=24 killed=0 fail=0 missing=0 activating=1
    listed-activating=0 loop-check=ok newhome=set(0),loop-active

and a `/proc` scan afterwards found **zero** processes under the 24 listed
binaries; `newhome-fix` is active, all 20 `app_disable` rows still true, both
sentinels present, uid 0. The lesson is in `AGENTS.md` §9 and the brief: the
stop pass must be one batched non-blocking call confirmed from the dump, never a
loop of blocking calls.

**Cold-boot acceptance (2026-10-30 14:05:40, mains cycle, no PC involved):**
rooted direct-patch at t=48 s, `ROOTCHAN` t=48, and three seconds later

    masks=24 stopped=24 killed=3 fail=0 missing=0 activating=2
    listed-activating=0 loop-check=ok newhome=set(0),loop-started

- the masks came back from `/opt` on their own, all 24 confirmed stopped, the
three stragglers killed, nothing missing, no listed unit looping, and the
picture loop started fresh (`loop-started`, because the transient unit dies at
reboot). Live after that boot: 24/24 listed units `masked-runtime` and none
active (18 `inactive` + 6 `failed`), zero processes under the 24 listed binaries,
all 20 `app_disable` rows true, both sentinels present, uid 0, the same v42
artifact. **v42 is done.**

## 2026-10-30 — v42: the payload re-asserts the service masks at every boot

The last piece of the debloat design. The 24-unit mask list only ever lived in
`/run` (tmpfs), so every mains cycle silently restored 23 services — the biggest
remaining debloat win (~192 MB sum-RSS at idle) was session-only, and the one
manual re-run per reboot is exactly the kind of step that decays.

`payload/Program.cs` gains `MaskServices()`, run on its own background thread
after SUCCESS-R00T + `CloseDevice()` (never in front of `RootChannel()`, so a
slow `systemctl` cannot delay the listener): read the root-owned
`/opt/usr/data/debloat-masks.txt` → symlink `/dev/null` into
`/run/systemd/system` → **one** `daemon-reload` → `systemctl stop` each (45 s
budget) → kill stragglers from the optional `/opt/usr/data/debloat-kill.txt` by
`/proc/<pid>/exe` → `SetNewHome` + verify, then start the persistent
`newhome-fix` 30 s loop → restart-loop check → one beacon:
`masks= stopped= killed= fail= missing= activating= listed-activating=
loop-check= newhome=`.

Deliberate properties (each one is load-bearing, see `AGENTS.md` §9):

- **Policy on `/opt`, root-owned — never `share/`.** `share/` is writable by the
  browser app (uid 5001) and this step executes what it reads; a missing list
  skips the step, which is also the documented revert.
- **A name with no unit file is skipped and counted (`missing=`), not fatal** —
  the opposite of `mask.sh`, which aborts because a human is watching. An
  unattended boot step must survive a vendor rename in an OTA.
- **`loop-check=failed` when `list-units` itself fails** — an unmeasured check
  never beacons a clean number.
- **Picture guard is the persistent loop**, not a one-shot: the avocd flag can
  be re-set mid-session (tcc).

Shipped alongside: `server.py` serves `/debloat-masks.txt` and
`/debloat-kill.txt` from the committed `debloat/lists/` files (no generated
copy to go stale), `deploy.sh` installs both under `/opt/usr/data` 0644
root-owned (a failed fetch is a warning, not a deploy failure), and
`uninstall.sh` deletes them.

Offline coverage: `test_shell` (deploy installs both, `MASKFILE=` lines,
uninstall removes them), `test_gateway` (both routes serve the committed lists
byte-identically), `test_constants` (payload, deploy and uninstall name the same
two paths; the list must not be under `share/`), `test_all` 14/14. The
payload-level shell constructs were also exercised on the live TV before the
build: `__OK`/`__FAIL` wrapper, `list-units … ; echo __RC=$?` (920 lines,
`__RC=0`), the loop-start chain (`__ACTIVE`) and `SetNewHome` + verify
(`__OK`, `st=0` on Home — expected).

Build: `34710b0e69ccd54d54715c16bf43f183`, 39,936 B. **Not deployed yet**;
the mains-cycle acceptance is the remaining step.

## 2026-10-30 — review residuals: one live-state truth, one beacon shape, TESTING 4c

Three P3 consistency residuals from the second review:

- **One live-state sentence everywhere.** `debloat/AGENTS.md`,
  `docs/OPEN-ISSUES.md` and `debloat/README.md` now all say the same thing,
  checked live at 12:35: the mask list is 24, **exactly one mask is up**
  (`org.tizen.easysetup-daemon.service`, the targeted test) with `newhome-fix`
  running, and the 2026-10-30 mains cycle cleared the other 23. (AGENTS.md said
  "nothing is masked except the targeted test", the other two said "no masks
  are up" — both were half-true.)
- **Beacon shape has one definition.** `fail=<m>` is now in all three places
  that define it (v42 brief step 6, the brief's acceptance line, parent
  `AGENTS.md` §11): `masks= stopped= fail= missing= activating=
  listed-activating= loop-check= newhome=`.
- **`docs/TESTING.md` 4c matches the layer**: five TV-side scripts (the four
  plus `q3deps.sh`), the q3deps list contract (comment-only list → `FAIL:` +
  exit 2), the documented `cat script | sh -s <list>` form, the piped-list
  refusal, and the fail-closed loop check (`loop-check=failed` on an
  unreadable `list-units`, not "no loops").

## 2026-10-30 — bt-monitor forensic answer: it restores the saved BT state at boot

Owner question: what does `bluetooth-monitor.service` do, and should we block
it too? Read-only forensics (run-log round 7) answered it: the **stack** is a
separate unit (`bluetooth-frwk-service.service` → `/usr/bin/bt-service`,
`sysinit.target`, untouched), and the **helper** (`bt-monitor`) reads the saved
state from `vconf db/bluetooth/status` (currently **1 = on**) plus the
adapter's `Powered` property (196 `Powered` strings, 25 `vconf` refs, two dbus
sockets) and re-applies it after boot — its unit comment says exactly that.
Decision recorded, not changed: it stays excluded from the mask list and the
kill list (a runtime kill only respawns it in 2 s; the boot-time restore is the
piece that matters, and it is the owner's remote). Any future test must be a
mains-cycle test after v42. Also recorded: `dbus-send ListNames` hangs on this
set (two 30 s timeouts) — use `/proc/<pid>/fd`, `grep -a` and `vconftool`
instead.

## 2026-10-30 — second external review: q3deps contract, fail-closed loop check, truth pass

The reviewer accepted the three commits and returned two P2 "do not copy this
into v42" items plus doc drift. All fixed before v42 starts:

- **`q3deps.sh` got the list contract too** (it was the fifth script and was
  missed). It used to answer `q3: 0 coupled of 0 checked (0 = mask list is
  dependency-safe)` and exit 0 for a no-arg or empty/comment-only list — the
  same silent-success class closed in `apply/restore/mask/unmask`, on the gate
  that cleared v42. Now: exit 2 with a usage line, and exit 2 with
  `FAIL: … no valid unit names` when it checked zero units. Tests cover the
  no-arg case (in the shared loop) and the comment-only list.
- **The loop check fails closed.** If `systemctl list-units` itself fails,
  `mask.sh` used to leave `loops/ourloops=0`, print a clean summary and could
  exit 0. Now that is `loop-check=failed`, a `loop-check: FAILED` line, a
  `loop-check=failed` summary field and a non-zero exit; v42 will beacon the
  failed state instead of `listed-activating=0`. The check's counter and its
  `LOOP:` lines now come from the same sanitized reader (an `awk` pass over the
  raw list could disagree on CR/comment lines).
- **Picture-guard readback aligned** between `apply.sh` and `mask.sh`: 0 is not
  a failure while Samsung Home is in front, so only an empty answer warns.
- **v42 spec hardened** before coding: the missing-unit policy is written down
  (payload **skips** and beacons `missing=<n>`; `mask.sh` stays strict — a
  human is there and a typo must be loud; an OTA rename must not fail the boot
  step), the beacon fields are pinned to
  `masks=… stopped=… fail=… missing=… activating=… listed-activating=…
  loop-check=ok|failed newhome=…` (the ambiguous `loops=` is gone), and the Q3
  table explicitly says it covers the 23-entry run only — the 24th unit was
  checked with the same predicate inline on the TV, not by `q3deps.sh` over 24.
- **Truth pass on "how many are masked":** `debloat/AGENTS.md`,
  `debloat/README.md` and `docs/OPEN-ISSUES.md` now say the list is 24, only 23
  were masked live (round 4), the 24th was a targeted remask, and **nothing is
  masked right now** — the 2026-10-30 mains cycle cleared `/run`, which is the
  whole point of v42. `docs/TESTING.md` says 24-unit lock; the stale "3 of 25"
  kill-list comment is 24; `unmask.sh`'s header documents that the picture loop
  (`newhome-fix`) is deliberately left running.
- **Bluetooth claim softened** everywhere (AGENTS rule 4 + state, README, both
  list headers, the v42 brief, OPEN-ISSUES, parent `AGENTS.md` §11): it is
  excluded **on the owner's instruction**, not because it is proven to break
  the remote — tcc blocks `bt-monitor` and reports the remote still works, but
  that is unverified here and ~5.8 MB is not worth the experiment.

## 2026-10-30 — two tcc lessons folded in: persistent picture loop, loop detector

Cross-read of both reference trees before writing v42. Nothing in
tizen-tv-control-center or Vetro blocked v42 (tcc's `systemctl mask --runtime`
is the mechanism we already proved; their `parseinfo.sh` boot hook is the one
our unit falsified; Vetro is app-level only, and its two extra verified ids
`com.samsung.tv.acr` / `vision-data-recognition-service` do not exist on
QNX1D). Two tcc findings did change the code, so they landed first:

- **The picture guard is now persistent, not one-shot.** tcc documents that
  `avocd`'s `new_home` flag can be re-set by Samsung code at any time, so a
  single `SetNewHome` at boot/session start is not enough. `mask.sh` keeps
  the immediate set + `CheckAutoMotionPlus` verify and then starts tcc's
  proven 30 s loop as a transient unit:
  `systemd-run --unit=newhome-fix /usr/bin/awk '…SetNewHome int32:0…sleep 30…'`.
  Idempotent (a second run reports `newhome=active`), `NEWHOME_LOOP=0` keeps
  the one-shot only, `systemctl stop newhome-fix` removes it (transient,
  dies at reboot anyway). The v42 spec now says the same. Verified live the
  same day (`systemd-run` unit active; a throwaway transient unit's
  `dbus-send` returns rc=0, so SMACK does not block it). **Readback trap
  recorded:** `CheckAutoMotionPlus` reads 0 while Samsung Home is on screen
  (Home keeps motion processing off regardless of the flag), so the 0→1
  check is only meaningful with content showing — v42's acceptance says so.
- **Restart-loop detector (tcc's "trap").** A unit whose app is disabled
  restarts every 2–5 s forever. `mask.sh` now reads
  `systemctl list-units --all --no-legend --plain` once, reports the global
  `activating` count for context and **fails the run if any listed unit is
  activating**. First live run of the check found
  `org.tizen.easysetup-daemon.service` at **`NRestarts=654`** and climbing,
  `activating (auto-restart)`, from our own tier-2a app disable
  (`app_launcher -s org.tizen.easysetup-daemon` fails under
  `Restart=on-failure`). No reverse deps (checked live), so it is now the
  **24th unit** in `lists/services-units.txt` — the completion of an app
  disable, not a new decision. Audit of every other `app_launcher` unit of a
  disabled app: `NRestarts=0`. Live-verified by masking just that unit:
  `masked-runtime`, `NRestarts` frozen (759 → 759 over 25 s), state `failed`
  (it had hit its start limit); v42's acceptance therefore counts
  `inactive` **or** `failed` as stopped.
- Beacon/summary parity for v42: `mask.sh` now prints
  `activating=… listed-activating=… newhome=…`, and the brief's beacon shape
  is `masks=… stopped=… fail=… missing=… activating=… listed-activating=…
  loop-check=ok|failed newhome=…` (final shape, pinned in the review-residual
  entry above).
- Tests: `systemctl` stub learns `is-active`/`list-units`/unknown-unit
  `start`; new `systemd-run` stub; assertions for the loop start, its
  idempotency, the fail-on-listed-loop, the report-only-global-loop case,
  and the 24-unit lock. Docs: v42 brief (steps, acceptance, counts,
  root-owned policy path `/opt/usr/data/debloat-masks.txt`), `debloat/AGENTS.md`
  (rule 14 records both traps), README, run-log round 6, parent `AGENTS.md` §11.

## 2026-10-30 — cold-boot readback closes the disable store; Bluetooth excluded

The owner power-cycled the set and the readback settled both debloat questions.

- **All 20 disabled app rows are cold-boot verified.** After the mains cycle:
  channel answers with `id -u` = 0, `select count(*) ... where
  app_disable='true'` = **20**, and both vendor sentinels
  (`/opt/usr/share/systemd/system/canalysis-daemon`, `pisa-service`) are still
  present with their 2026-10-29 timestamps. So the 9 tier-2a rows are no longer
  "inferred from the same store" — the whole store is durable as-is and v42
  does not need to re-assert app disables. Docs updated (`debloat/AGENTS.md`,
  `debloat/README.md`, `docs/OPEN-ISSUES.md`, parent `AGENTS.md` §11).
- **`bluetooth-monitor.service` is excluded, not deferred.** Live inspection
  answers "what does it do": `systemctl cat` shows
  `ExecStart=/bin/sh -c '/bin/fms_bt_monitor_launch.sh ... /usr/bin/bt-monitor'`
  and the unit's own comment is *"bt-service check previous BT-connection
  status and re-activate BT when boot"*; it is wanted by `starter.target`
  **and** `swu-standalone.target`, so it starts at every boot even though
  `is-enabled` says disabled; `Restart=on-abnormal`, `RestartSec=2`; and the
  running process (seen after the reboot; it holds `/dev/micom-msg` and
  `/dev/eeprom`) is the power/standby side of the BT state machine. Masking it
  risks the BLE remote not reconnecting after a power cycle, so it is **out of
  the mask list and out of the kill list** — the kill pass was in any case a
  2 s respawn loop (`on-abnormal` restarts on SIGKILL), not a suppression.
- **`lists/services-bind.txt` is 24 active binaries** (was 25): `bt-monitor`
  removed with the reason recorded in the file, `test_debloat.py` now locks
  both "24 active" and "bt-monitor is not an active entry", and the README,
  `debloat/AGENTS.md` rule 4, the v42 brief and the Q3/Q5 notes say
  DO NOT MASK instead of "candidate, verify first".

## 2026-10-30 — review pass: list contract, mask evidence, 23-unit truth, docs

A third independent review of `debloat/` (after the two 2026-10-30 fix
rounds) found three things that would bite on the next live run, and a set of
doc claims the earlier "all stale docs reconciled" commit had missed.

- **The list is a file argument now — every script.** `apply.sh`,
  `restore.sh`, `mask.sh` and `unmask.sh` all read the list with
  `done < "${LIST:--}"`; `-` is a *literal filename*, not stdin. A no-arg run
  therefore printed `0 of 0` and exited **0**, and the documented
  `cat lists/x.txt | sh restore.sh` form silently activated nothing
  (reproduced). All four now require an existing list file (exit 2 with a
  usage line) and exit 2 when the list yields no valid ids. The stdin form is
  not "fixed" but removed on purpose: the usual invocation is
  `cat script | sh -s <list>`, so stdin already carries the script.
- **The dry run is a gate.** `APPLY=0` exits 1 on a refused entry (it used to
  exit 0), so the discipline-1 dry run can actually stop a bad batch.
  `screen-analysis-dbmgr` joined the `apply.sh` denylist: tcc measured
  picture-processing breakage, and it was only excluded by a list comment.
- **`mask.sh` no longer accepts a unit that does not exist.** A listed name
  with no unit file is `MISSING`, gets no `/run` symlink, and fails the run —
  v42 replays this list at every boot, so a typo would otherwise be reported
  "masked" while the service kept running. The start-refusal is now evidence:
  it runs only after a good `daemon-reload` **and** only when the `/run` mask
  is ours, so a failed symlink can never start the service it was meant to
  suppress (15/15 → 23/23 counters reworked: `missing-units=`,
  `kill-refused=`, `absent-binaries=` added, `bad` no longer doubles as the
  kill-pass error count).
- **Kill pass is testable.** `PROCDIR` (default `/proc`) lets the test point
  the pass at a fake tree; the pass also skips and counts binaries this unit
  does not ship (3 of 25 on QNX1D) instead of treating them as killed.
- **`bluetooth-monitor.service` demoted to a commented candidate.** It was
  added to the mask list *after* the only verified run, was never masked
  live, was not in the Q3 reverse-dependency gate, and the brief says never
  disable Bluetooth. The list is **23** again (what was measured), and
  everything that said 22/23/24 now agrees. `bt-monitor` stays on the kill
  list (it already was in round 4), so only "block restart" is withheld.
- **Claims scoped to the evidence.** `README`/`AGENTS` no longer call all 20
  disabled packages "cold-boot verified": the 11 tier-1 rows are, the 9
  tier-2a rows were read back after their run but not after a boot (both texts
  say so, and `docs/OPEN-ISSUES.md` carries the readback as pending).
- **The quick start can reach the TV.** `debloat/README.md` told you to run
  `python -m http.server 8090`; this PC's firewall has inbound Block rules for
  `python.exe` and Allow rules for `pysrv.exe`, so the TV could never fetch
  the script (the parent `AGENTS.md` documents exactly this trap). It now uses
  `pysrv.exe -m http.server` on Windows and notes why.
- **Tests.** `tools/test_debloat.py` grew the coverage the fixes needed: the
  no-arg/piped-list contract on all four scripts, the dry-run gate, sentinel
  planting/stopping/removal and an unplantable sentinel aborting, `MISSING`
  units, unmakeable masks (zero starts), and the kill pass (a real POSIX kill
  of a process whose `/proc/<pid>/exe` is the listed binary; the platform
  guard is printed as SKIP because Git Bash cannot resolve native symlinks).
  The fixture now materialises unit files and rewrites `/prd`, `/usr/bin`,
  `/lib/systemd/system` and `/etc/systemd/system` in one pass (the old
  `rewrite_binaries` flag was never passed and would have mangled `/prd`).
  Merge determinism also asserts the package count and that the summary
  differs only by the two documented overrides (`zip()` used to truncate
  silently). Git Bash is found at its standard install path instead of
  skipping the whole layer, and `test_all.py` prints `SKIP` (not `PASS`) for
  a skipped layer.
- **Docs drift fixed where the docs gate cannot see it** (`test_docs.py`
  covers parent docs only): `lists/services-bind.txt` now says it is the kill
  list, not a bind-mount list; `docs/REFERENCES.md` drops the falsified
  bind-mount recommendation, the wrong inventory filename and the placeholder
  URL; `qnx1d-disable-plan.md` paths/counts/status; `resource-math.md` is
  titled as what it is (pre-run upper bounds) instead of a duplicated
  "measured" title; the v42 brief points the Q5 vendor switches at the
  optional menu (where they are) instead of "services-units.txt era notes".
  `NOTICE.md` lists the vendored Vetro (MIT) files and stops claiming
  "everything else is original"; parent `AGENTS.md` gains the `debloat/` +
  `test_debloat.py` rows and the v42 item in §11; `docs/TESTING.md` documents
  the new layer (4c); `docs/OPEN-ISSUES.md` gets the debloat/v42 item.

## 2026-10-30 — apply/mask holes: sentinels, reload-safe refusal, kill pass

The script-level bug hunt found apply/mask incomplete against the live
run: canalysis/pisa units ignore `app_disable`, a failed daemon-reload
plus start-refusal would start the service, mask.sh never killed
launchpad copies, undo said `sh $file` (UEP), and a failed apply skipped
picture-guard. Fixed:

- **apply.sh** plants the two vendor sentinels (and stops those units)
  when canalysis/pisa are disabled; undo log is under `/opt/usr/data/`
  with `cat file | sh`; sqlite uses `.timeout 5000`; denylist now
  includes `org.tizen.menu`, `home.sidebar`, and `unified-drm-*`;
  picture-guard runs on the sqlite-false abort too.
- **restore.sh** skips whitespace-only lines, stops at the first flag
  failure, removes the matching sentinels, sqlite timeout.
- **mask.sh** does not `systemctl start` unless daemon-reload succeeded;
  symlink failures and a failed reload fail the script; optional bind
  list kills `/usr/bin/<name>` (and `/prd/usr/bin/<name>`) leftovers;
  tests lock reload-before-stop and "reload fail ⇒ zero starts".

## 2026-10-30 — third review: unit count, Vetro license link, apply failure test

The re-review found bluetooth-monitor on the mask list while every count
still said 13/22/23, a broken `THIRD_PARTY_NOTICES.md` link, and an apply
failure test that reused another fixture's list path (exit 2 "list not
found" plus `0 == 0` calls) so it could not catch a real sqlite-false
stop. Fixed:

- **Mask list is 24**: `lists/services-units.txt`, README, AGENTS, and
  the v42 brief/acceptance now agree. Round-4 run log stays 23/23 (what
  was measured); bluetooth-monitor was added after that run and after
  the Q3 reverse-dep gate (noted, not rewritten as if it had been there).
- **Vetro license**: debloat README/AGENTS point at
  `debloat/third_party/vetro/LICENSE` (that file exists; parent
  `NOTICE.md` does not mention Vetro).
- **apply failure test**: writes its own list, asserts exit != 0, a
  single `pkgcmd -D` (discipline #2 stop-at-first), and undo lines in
  the undo log file (undo is script text, not a live `pkgcmd -A`).
- **Count lock**: `test_debloat.py` requires 24 entries including
  `bluetooth-monitor.service`.
- v42 list-gaps no longer call bt-monitor unresolved; the dangling
  "do not implement line below" parenthetical is gone.

## 2026-10-29 (late) — second review fixes: mask ordering, docs one story

The re-review of the previous fix batch found the mask.sh rewrite landed
without its ordering fix (the file edit was staged but never executed) and
several doc corrections lost. All applied and verified:

- **mask.sh ordering fixed and test-enforced**: pass 1 creates ALL /run
  symlinks, ONE daemon-reload, THEN stop + start-refusal per unit. The
  previous single-loop form ran the refusal test while the mask was still
  inert (reload came after the loop), which could start the service from
  the original file. The test stub now models the reload marker, so a
  misordered mask.sh fails the suite.
- **mask.sh idempotency completed**: a second run in the same boot still
  stops every listed unit (already-masked units were previously skipped
  from the stop pass, leaving running units up). Test-enforced.
- **apply.sh test assertion fixed**: asserts `-D --global`, not just `-D`.
- **Move completed**: parent README points at debloat/ in-repo; debloat
  README is in-repo wording; LICENSE/SECURITY/NOTICE links point at parent
  files; leftover _fix3b.py removed.
- **Docs one story**: AGENTS current state no longer contradicts rule 11
  (cold-boot durability confirmed, holdouts resolved); README no longer
  documents the deleted bindapply or lists the resolved holdouts as
  unit-less; services-units.txt header maps bt-monitor (=
  bluetooth-monitor.service, now on the mask list) and records the DLNA
  trade-off; the v42 brief's self-contradiction resolved (Q5 harvest + Q3
  couplings both recorded, cleared for implementation) and the Q5
  vendor-switch names are annotated in the optional menu.

## 2026-10-29 (late) — debloat/ completed in-repo; sibling repo retired

The independent review of the merged debloat folder found the move
incomplete and several scripts not matching their claims. All fixed:

- **Parent pointers**: README now points at `debloat/` in this repository;
  debloat/README no longer describes itself as a separate repo or curls a
  sibling URL (documented flow: any static server, e.g.
  `python -m http.server 8090 -d debloat/`).
- **mask.sh rewritten to match its claims**: mask + `systemctl stop` +
  start-refusal test per unit (a masked unit keeps running until stopped);
  idempotent (already-masked units counted, same-boot re-apply safe);
  dry-run counters fixed.
- **apply.sh**: stops at the first unexpected failure (discipline #2);
  dead owner-uid resolution removed (`--global` needs no uid);
  `vetrotvapp*` denied by prefix.
- **q3deps.sh**: dots in unit names escaped (was over-matching), searches
  `/prd/usr/lib/systemd/system` and `*.path` too.
- **bindapply.sh/bindrestore.sh deleted** — runtime bind-mounts are
  falsified on this firmware (respawner bypass, run log round 1) and
  bindrestore could not see its own overlays (`/proc/mounts` blind).
  `lists/services-bind.txt` stays as the kill-pass binary list; the
  technique lives in the run log + AGENTS rule 13.
- **Working mechanism landed as tooling**: `tools/mask.sh` uses `/run`
  masks + start-refusal tests — 17/17 masked in the live session, 13/13
  held through respawn. Durable suppression = v42.
- **New test layer** `tools/test_debloat.py` (14 offline layers now):
  apply/restore/mask/unmask under a POSIX sh with rewritten paths and
  stubbed pkgcmd/sqlite3/systemctl/mount — dry-run, undo ordering,
  denylist, injection refusal, failure paths, /run mask lifecycle +
  idempotency, list hygiene, merge determinism (exactly the 2 documented
  Vetro-catalog overrides may flip).
- **Docs one story**: AGENTS current state matches rule 11 (cold-boot
  durability confirmed); disable-plan rows corrected to `--global`;
  REFERENCES records that "Failed to get appinfo" is the
  already-disabled signal, not a reason to avoid `--global`; the DLNA
  trade-off lives in the list header; the v42 brief records both gates
  closed (Q5 harvest + Q3 couplings) and is cleared for implementation.
- **Sibling repo retired** (clean tree at e29336e, parity verified by the
  reviewer; content fully merged into debloat/).

## 2026-10-29 — first live debloat run through the toolkit channel

The samsung-tv-debloat project (separate repo, sibling folder) ran its first
real disable batch through this toolkit's root channel: 11 tracking/ad
packages disabled, ~25.9 MB of running ACR/ad processes freed (distinct
processes), undo log on the TV. The run validated the toolkit-as-enabler role and surfaced two
findings recorded there: UEP blocks script files exactly as `FAILED.md`
documents (`cat | sh` workaround), and the toolkit's HTTP server doubles as
the file-push path for TV-side scripts (temporary files under `server/`,
removed after the run). Tooling and run log: `samsung-tv-debloat/models/
qnx1d/run-2026-10-29-tier1.md`.

## 2026-10-27 (publication prep) — sanitize the live credential, drop agent scaffolding

Audit of the tree against a public push (the working tree was clean; the history
is a separate problem, see `docs/PUBLISHING.md`).

- **`sanitize_for_public.py` now detects per-deploy credentials by shape**, not
  only the known-token list: `tok=<8 hex>` and `"beacon_token": "<8 hex>"`.
  Before this, `--check` passed while the live beacon token sat in
  `AGENTS.md`, `docs/OPEN-ISSUES.md` and `docs/state.json` — exactly the class
  the tool exists to catch. `tok=deadbeef` (the documented forged-token
  negative test) is explicitly allowed. `test_sanitize.py` covers both.
- **The live/historical beacon and pairing tokens were placeholdered** out of
  AGENTS (the generated row is regenerated from `state.json`), CHANGELOG,
  OPEN-ISSUES and state.json. The tokens were dead after the last deploy, but a
  public tree has no reason to carry any of them.
- **`.zcode/agents/*` were tracked despite `.gitignore` saying `.zcode/` is
  scaffolding** (six stale agent prompts, one still claiming "v37-on-TV /
  v39.1-in-repo"). Removed from the index; the directory stays local.
- `.gitignore`'s payload comment still described the v39.2 33,280-byte artifact
  and omitted `SIZE_WANT`/`@BEACON_TOKEN@`; corrected.
- **New `docs/PUBLISHING.md`** — the pre-flight gate plus the history-reset
  procedure. The private history (`git log -S '<TV_IP>'`, and commit
  messages with tokens) must not be pushed; publish an orphan commit or a
  filter-repo rewrite.
- Verified: `test_all.py` green (12 layers), `sanitize_for_public.py --check`
  clean, `update_state.py --check` clean.

## 2026-10-27 (late) — docs-consistency gate: stale claims now fail the suite

The two sweeps showed doc drift is enumerable: the same claim classes broke in
three-plus files each.  `tools/test_docs.py` (new `test_all.py` layer
`docs-consistency`, 12 offline layers now) turns them into checks:

- **Banned patterns** (one per past incident): "update WANT=" / "update the
  deploy constants" (rendered gate since v39), "cycles videoNN / three nodes"
  (the v39.1 EBUSY-retry invariant), "binds 0.0.0.0:31337" (route-derived since
  v16), ".NET SDK 6+" (global.json pins 10.0.x), "ARM32 LPAE" (VMSPLIT_3G).
- **Required tokens**: the current mechanisms must stay documented -
  `0xF0400000` (zoneinfo boundary), `tok=`, `rootchan.token`, `POST /pair`,
  `ENOENT/ENODEV`, `EBUSY`, `errors="replace"` - each mapped to the files that
  describe it.
- **Artifact hygiene**: md5s and byte sizes are single-sourced in the AGENTS.md
  generated STATE block (+ state.json, + dated history); living prose must point
  at the state row, not hand-copy numbers.  The offenders found on the first
  run were de-hardcoded: README's payload table row, TESTING's md5/size
  mentions, and three places in AGENTS.md outside the STATE block.  The
  OPEN-ISSUES current-state header is exempt by design (a per-session snapshot,
  refreshed by hand).

Matching is backtick-insensitive; dated-history files (CHANGELOG, archives,
REVIEW-HISTORY) are exempt - they are records, not claims.  When a future
change makes a check wrong, the fix is to update the doc AND the check, with
the incident named.

## 2026-10-27 (late) — docs sweep completion: the six partially-read files done in full

The earlier sweep had read eight docs fully and only grep/section-checked six.
Those six are now read end to end and fixed:

- **EXPLOIT.md had a real internal contradiction:** the address-space section
  measured `high_memory = 0xF0400000` (zoneinfo) two paragraphs above a
  "high-half" section that still claimed "those VAs are not translations of the
  frames that were meant" and "still unmeasured: the exact high_memory value".
  Rewritten to the current model: `0xE0000000` is inside the map, the failures
  are the video40 DMA window, and the remaining falsifiable checks are the
  deliberate high-PA read and the v38 verdict re-read. The stub hello
  description now matches the v40 wire (`PGDB`+token before the device open,
  client-facing 12-byte hello reconstituted).
- **SCRIPT-REVIEW.md:** three stale claims from the v13-era audit - "cycles
  video40/30/60" (now the EBUSY-retry semantics), "binds 0.0.0.0:31337" (v16
  route-derived single address), and "hardcoded hashes / update the deploy
  constants" (rendered per request since v39) - plus a date-context header.
- **ROOT-METHODS.md:** "Binding 0.0.0.0 means..." contradicted the v16 bind two
  lines above; recovery timing updated to ~2 s on v41.
- **PORTABILITY.md:** the read-limit section said the cause was "still unproven
  between pfn limit and cache visibility" - cache was ruled out in v28 and the
  DMA window is the suspect against the measured boundary; "cycles three nodes"
  fixed; deploy render includes TOKEN=.
- **AGENTS.md:** §4 ".NET SDK 6+" now matches the global.json 10.0.x pin, and
  §9's preserve-list header is "v39.x hardening (v41 additions at the end)"
  instead of mislabeling the whole list v41.

`AGENTS.md` (all 750 lines), `EXPLOIT.md`, `FAILED.md`, `ROOT-METHODS.md`,
`PORTABILITY.md` and `SCRIPT-REVIEW.md` have now each had a full linear read;
with the eight files from the previous pass, every doc in the repo has been
read against the v41 state. Suite + sanitizer green.

## 2026-10-27 (night) — full docs sweep: every file checked against v41 state

All 19 docs read one by one; EXPLOIT/FAILED/ROOT-METHODS/BOOT-REGRESSION/
NOTICE/OPEN-ISSUES/REFERENCE-MATERIALS were already current (the hardware-
session agent had corrected EXPLOIT/FAILED to the zoneinfo boundary). Eight
files needed fixes:

- **README.md:** the safety bullet claimed the payload "cycles video30/video60
  if the node is busy" - contradicts the v39.1 invariant (retry video40 on
  EBUSY, advance only on ENOENT/ENODEV). Read-limit paragraph updated to the
  zoneinfo boundary + DMA-window suspect. ".NET SDK 6+" now states the
  global.json 10.0.x pin. Docs table gained TESTING/LOGGUIDE/
  REFERENCE-MATERIALS/REVIEW-HISTORY rows; deploy markers mention TOKEN=.
- **SECURITY.md:** still said the DSHROOT beacon half was open - now records
  v41 closing it and names the deliberate residue (token-less log content,
  legacy unauthenticated PGDB window).
- **TESTING.md:** porting step 3 said "update WANT=/SIZE_WANT= in deploy.sh" -
  that constant no longer exists (rendered per request). Layer list now counts
  11; sim wording for the high half matches the DMA-window explanation.
- **LOGGUIDE.md:** documents the tok= wire prefix, rootchan.token in the proof
  files, the high-alloc row per zoneinfo, and five new server console lines
  ([pair], stub token mismatch, unknown beacon token, sent-no-token).
- **SERVER-HOSTING.md:** hardening list gains the v40/v41 token gates; deploy
  render list gains TOKEN=.
- **USAGE.md:** deploy render description includes the token and rootchan.token.
- **SCRIPT-REVIEW.md / PORTABILITY.md:** dwarf_offsets now points at the ported
  tools/dwarf_offsets.py (was "only in the reference tree"); SDK guidance via
  global.json.

## 2026-10-27 (evening) — codreview.md mined and retired

`docs/codreview.md` (the 2026-10-26 first-review scratch report, git-ignored)
was checked item by item against the repo: every P1/P2 and doc correction in
it had already landed and is recorded in `CHANGELOG.md` /
`docs/REVIEW-HISTORY.md`.  Three pieces existed nowhere durable and were
extracted before deleting the file:

- `browser_payload.js`: a comment warning that `wasm_builder.js` owns hundreds
  of script-scope names (`kExpr*`, ...) - a redeclaration in the payload is a
  parse-time SyntaxError that kills the whole page.  (The `Array.isArray` and
  implicit-global fixes from the same list landed in v39.2.)
- `docs/EXPLOIT.md`: a "shelf life" section - CVE-2024-2887 is fixed in
  Chrome 123, but this firmware's Chromium 120 will never receive it, so the
  renderer primitive stays viable for the firmware's life (and stays a known
  browser hole: keep the set off untrusted networks).
- `docs/OPEN-ISSUES.md` splits bullet: the refactor guidance (wire bytes and
  log tokens identical, `test_gateway.py` the oracle, framework migration
  explicitly out).

## 2026-10-27 (later) — review fixes + self-updating state docs

- **Second reviewer's fixes landed (`7e2a711`):** `dwarf_offsets.py --check`
  walked every DIE of the 123 MB sim vmlinux (>3 min, hanging the suite
  timeout); kernel structs live at CU top level, so it now scans top-level
  children and stops when done (1.3 s), and `test_listwalk.py` treats a DWARF
  timeout as SKIP. Docs were brought to v41 / the zoneinfo boundary
  (`high_memory = 0xF0400000`) everywhere.
- **Self-updating state docs (`tools/update_state.py`).** The Payload row in
  `AGENTS.md` §1 is now a generated block between STATE markers, rendered from
  the artifacts (payload md5/size, blob size - never hand-written) plus
  `docs/state.json` (tracked; the operator-session facts: version labels,
  deploy date, live beacon token, owed items, memory facts). `--check` runs as
  a `test_all.py` layer (11 offline layers now) and fails the suite on drift -
  the same discipline `test_constants.py` applies to code constants; `--fix`
  rewrites the block. After a deploy session: update `docs/state.json`, run
  `--fix`, done.

## 2026-10-27 (verification session) — cold boot, kill -9, uninstall/recover

The three owed hardware gates, run against the live set.

- **v41 cold boot: 36 s.** Attempt 1 `fast-exit` at t=29, attempt 2
  `direct-parent+2f0` at t=36, `SUCCESS`/`ROOTCHAN` t=36; every beacon carried
  `tok=<BEACON_TOKEN>`.
- **`kill -9` recovery: ~2 s.** New pid rooted via `self-patch`, `uid=0`, channel
  serving again.
- **Uninstall verified end-to-end.** `uninstall.sh`: IL back to stock
  `f61f60dd..`, AOT `6c9bdcc4..`, `BOOT_ROW=removed remain=0`, `ALLOW=removed`.
  After a mains cold boot: 31337 stayed closed, no beacons, stock 9197 back.
- **Recover verified, and it exposed two real bugs in `recover.sh`.**
  (1) It grepped `@HOST@/@WANT@` anywhere; the rendered template's guard line
  legitimately contains them, so every rendered script was misread as unrendered
  and then failed the same check. The check is now anchored to the assignment
  lines and knows `@BEACON_TOKEN@` (which a static server cannot render).
  (2) `sh "$SCRIPT_FILE"` is refused by Tizen UEB (`the file is NOT signed!!`);
  the script is now fed through stdin (`cat file | sh`), the same path that
  `curl ... | sh` always used. With both fixed, `recover.sh` with the PC URL
  completed `DEPLOY_DONE`/`RECOVER_DONE` (token `<TOKEN>`).
  `auto_root.py` gained `--script-args` so the browser lane can pass that URL too.
- **Post-recovery cold boot: 49 s.** AUL launched late (first beacon at t=49), so
  attempt 1 direct-patched with no fast-exit; token `<TOKEN>`, v41 md5 unchanged.
  This is the second v41 cold boot (the first was 36 s with attempt 1 fast-exit),
  and it proves the boot row that `recover.sh` re-added actually fires.
- `docs/state.json` (and therefore the generated AGENTS state row) now records
  both cold boots, kill -9 and the closed uninstall/recover cycle.

## 2026-10-27 (unattended session) — v41 live, release pass, porting seeds

Everything below was done with the TV unattended, through the live 31337
channel; the only manual steps still owed are a cold boot on the next visit
and the uninstall/recover cycle.

- **v41 deployed and the beacon token is live.** The payload
  (`1ab4343e…`, 33,792 B) restart-rooted in ~1 s (`self-patch`); every beacon
  now carries `tok=<BEACON_TOKEN>` and the server admits it. Live negative tests
  from the PC: a forged `tok=deadbeef` beacon is refused ("unknown beacon
  token"), a token-less one is logged but never admitted to the shell slot.
  First deploy beached token-less — `rootchan.token` landed 0600 root-owned
  and the uid-5001 payload could not read it; deploy.sh now chmods 644 and the
  fix was applied on the TV before the restart that proved the path.
- **Kernel memory model corrected again (zoneinfo is ground truth).**
  `/proc/zoneinfo`: Normal `start_pfn 0x20000`, HighMem `start_pfn 0x50400`
  → `max_low_pfn = 0x50400`, `high_memory = VA 0xF0400000`. HighTotal
  (303,104 pages) exceeds HighMem present (198,656): Samsung's `si_meminfo`
  is vendor-adjusted, so the earlier meminfo-derived `0xE4E42000` boundary was
  wrong. The observed 0xE0000000 read failures sit INSIDE the linear map —
  the V4L2 node's DMA window (~512 MiB, matching the "past 0x46000000 hangs"
  evidence) is now the prime suspect, not the CPU map.
- **Item 11 closed: the tree passes `sanitize_for_public.py --check`.** The 13
  real tokens (TV/PC IPs, LAN/Wi-Fi/VPN prefixes, firmware and internal
  platform strings) replaced with RFC 5737/TEST-NET placeholders; a rebuild
  proved the Program.cs edit comment-only (md5 unchanged, byte-identical to
  the deployed artifact).
- **Item 4 closed: `tools/dwarf_offsets.py`** (research-tree port). Reads
  kernel struct member offsets from a DWARF vmlinux; `--check` is a
  fingerprint gate (comm 0x400, cred 0x3f8, real_cred 0x3f4) and it PASSES on
  the research sim build — independently reproducing `tasks +0x23c`,
  `real_parent +0x2f0/0x2f4` and the rest of the measured layout. Porting a
  second model is now: get a DWARF vmlinux, run `--check`, trust or re-measure.
- **Item 5 closed: `tools/listwalk.py`** (research-tree port). Back-link
  validated list-head candidates near init_task plus a comm-tag walk with no
  struct-offset assumption — the layout-shift-proof locator for a second
  model. Offline-tested (`tools/test_listwalk.py`, planted sim memory: valid
  ring accepted, broken back-link and unlinked decoys rejected, non-aligned
  task found); registered in `test_all.py` (now 10 offline layers).

- **Verification of this batch found two issues, both fixed here.** (1)
  `dwarf_offsets.py` walked every DIE of the 123 MB sim vmlinux, so `--check`
  hung (>3 min) and `test_listwalk.py` failed by subprocess timeout; it now scans
  CU top-level children and stops once all wanted structs are found (`--check` in
  2 s, fingerprint MATCH), and the gate treats a DWARF timeout as SKIP so it can
  never hang the suite. (2) The state docs still said v39.2 and the meminfo-derived
  memory boundary; AGENTS/README/OPEN-ISSUES/EXPLOIT/FAILED now say v41 and the
  zoneinfo boundary (`high_memory` VA `0xF0400000`).

## 2026-10-26 (deferred-work session) — pairing token, sanitizer, EOL pin

Working the deferred list in `docs/OPEN-ISSUES.md` (token, research ports, EOL
pin). The splits and the payload-side token stay deferred (rationale updated
there); `high_memory` was already measured from the root shell in the hardware
session below.

- **Per-run stub pairing token (v40, PGDB half of the review P1).** The page
  generates a random token per load, announces it to the server (`POST /pair`,
  same-origin checked) and patches it into the stub (`TOK1` placeholder in
  `tools/physrpc.S`, pattern-unique, page aborts on drift). The stub now sends
  `PGDB` + token (8 B) **immediately after connect, before the device open**,
  and `prctl_ret`/`open_ret` (8 B) after it — a slow open no longer looks like
  a silent raw peer to the classifier. The accept loop token-checks and only
  then queues the stub and admits the peer to `TV_PEERS`; the gateway
  reconstitutes the client-facing 12-byte hello, so `physmap.py` and every
  other RPC client is unchanged. A mismatch is refused with a "reload the
  page" log line; with nothing announced (tests, pre-upgrade page) the pairing
  is accepted and logged loudly (a working channel beats a closed one). Blob
  7,696 → 7,720 B, rebuilt and re-embedded, both `--check` modes green.
  **Still open (documented, not fixed):** a forged `DSHROOT` beacon still
  joins `TV_PEERS` and `beacons.log` forgery — both need a payload-side
  token (`rootchan.token` rendered by `deploy.sh`, read by `Beacon()`), i.e. a
  payload change, not a server change.
- **`tools/sanitize_for_public.py` (research-tree port).** Copy mode redacts
  the device/host tokens into a fresh directory (binaries pass through
  byte-exact); `--check` walks the tree (including git-ignored hand-written
  notes) and exits 1 on any private token — it is the pre-publication gate
  OPEN-ISSUES asked for, and currently reports 13 real hits. Seed list from
  this repo (TV/PC IPs, LAN/Wi-Fi/VPN prefixes, firmware/platform/DUID);
  `198.51.100.30.` keeps its trailing dot so the pinned SDK `10.0.301` never
  matches. Covered offline by `tools/test_sanitize.py` (registered in
  `test_all.py`).
- **`.gitattributes` EOL pin.** `*.bin` is now `binary` — the shellcode blob
  was only protected by git's binary *detection* under `* text=auto`, and a
  normalization would have silently broken page == blob == source;
  `*.txt` is pinned LF. Both `--check` modes re-verified after the pin.
- **The gateway test grew the token cases** (announce ok / wrong token
  refused / matching token pairs with the 12-byte hello intact) and the fake
  stubs speak the new 16-byte wire. Server log lines: `[pair] token announced`,
  `[rpc] stub token mismatch …`, `[rpc] no pairing token announced …`.
- **No payload change.** The TV stays on v39.2 (`010946ff…`, 33,280 B); the
  next session needs one fresh page load (new stub) and
  `python tools/test_all.py --tv` to validate the live token path.

## 2026-10-26 (hardware session) — v39.2 deployed and rooted

The TV came back on the network, so v39.2 got its first hardware run.

- **The first deploy was refused with `NEED_RENDER`** even though the script was
  rendered: `deploy_script()` replaced `@HOST@`/`@WANT@` globally, which also
  rewrote the template's own guard (`*@HOST@*|*@WANT@*)`) into
  `*http://<host>*` - a pattern that matches every valid render. Fixed to
  replace only the three assignment lines; `test_gateway` now asserts the guard
  stays literal and the rendered `H` cannot match it.
- **Deploy then succeeded:** `SIZE=33280 MD5=010946ff…`, `BACKUP_IL=exists`,
  `BACKUP_NI=exists`, `PREV_IL=968e1154…` (v37 saved), `BOOT_ROW_COUNT=1`,
  `AUL_RELOAD=ok`, `COPY=ok`, `DEPLOY_DONE`.
- **Restart-root in ~6 s:** attempt 1 `fast-exit` at t=86013, attempt 2
  `self-patch` at t=86021, `SUCCESS-R00T`, `ROOTCHAN 31337`; `id -u` = 0,
  `CapEff=0x3fffffffff`, installed md5 `010946ff…`.
- **New guards verified on hardware:** `sleep 130` returned
  `[timeout: killed after 120s]` (122 s) and the channel kept serving; `dd` into
  `/tmp` died with "File size limit exceeded" at exactly **2 MiB** (`ulimit -f
  2048` is 1024-byte blocks in this busybox).
- **Backups confirmed** in `/opt/usr/home/owner/share` (not the app dir):
  `mcs_orig.dll` (stock IL, f61f60dd…), `mcs_ni_orig.dll` (94,208 B),
  `payload_backup.dll` = v37 (968e1154…).
- **Memory model measured** (`/proc/meminfo`): `MemTotal 1,816,840 kB`,
  `LowTotal 604,424 kB`, `HighTotal 1,212,416 kB` → lowmem ends at phys
  `0x44E42000`, so `high_memory` is ~VA `0xE4E42000`. The old "read limit at
  0xE0000000" was a prediction, not the map end; AGENTS/EXPLOIT/FAILED corrected.
- **Browser-chain log strings are English now.** The vendored upstream payload
  (`hdbreaker` chain) logs in Spanish (`CAMINO A - fase de ESCRITURA`), and the
  page mirrors `console.log` into `#log`, so a correct run showed Spanish. The
  user-facing strings were translated (comments stay upstream-Spanish for
  provenance); nothing functional changed.
- The stale `pysrv.exe` from the previous day (pre-render server, `H=@HOST@`)
  was replaced with the v39.2 server before deploying.

- **Cold boot verified the same evening** (22:54:46): attempt 1 high-exit at
  t=29, attempt 2 `self-patch` at t=38, `SUCCESS-R00T` t=39, `ROOTCHAN` t=40 -
  the boot hook and AUL relaunch both work on v39.2.
- **`tools/test_all.py --tv` passed 9/9** against a fresh page load (hello,
  kernel image read, normal read, oversized READ refused, cross-page WRITE
  refused, stub alive after each).

- **Gateway tests poisoned the production beacon log** (found while asking why
  AUL seemed to relaunch every ~2 min): the two new v39.2 gateway tests send
  `DSHROOT t=1s start uid=5001`, and `server.py` computed `logs/beacons.log`
  unconditionally, so every test run appended them to the operator's log; they
  then read as a phantom boot. Fixed: `server.py` honours `DSH_LOGS_DIR` (the
  gateway test points it at a temp dir and asserts the production log size did
  not change), `beacons.py` drops a `start uid=` line without `pid=` (which the
  payload always emits) and reports the count, and the 16 already-injected lines
  were moved to `logs/beacons.log.testnoise-2026-10-26`. **There was no AUL
  churn on the TV.**

- **The first live token run was refused - reversed bytes.** The page generated
  the token, wrote it little-endian into the blob, but announced
  `tok.toString(16)` (big-endian hex); the stub's load/store preserves the bytes,
  so the server saw the reverse (`<TOKEN>` vs announced `<TOKEN>`) and refused
  every stub. The page now announces the exact wire bytes (with a
  `test_constants` check), so the announced hex is what PGDB carries. Hardware
  validation was still pending at the end of this session.

- **The vtable trigger was flaky on fresh loads** (`nodeName` stayed `'DIV'`):
  the wrapper address captured before ~20 console lines can be stale after a
  V8 scavenge. The page now re-captures `addrOf(el)` immediately before the
  single `cw`, verifies `wrapper+0x10 == backing`, and retries once; that made
  the live pairing work. This is independent of the token and affects any page
  load that allocates between wrapper capture and the write.
Still pending: one uninstall/`recover.sh` cycle (the undo path).

## 2026-10-26 (third pass) — second code review

An independent re-review (`docs/codreview.md`, kept out of git: it is a review
note, not a repo doc) agreed v39.1 was fit to deploy and found two P1s in
`server.py`, a P2 in the stub's FILE op, a P2 in `Run()`'s tmpfs redirect, and
documentation that had the kernel's memory model wrong. Fixed offline; the
payload is now **v39.2** (`010946ff…`, 33,280 B) and the shellcode blob 7,696 B.
Nothing is hardware-verified (TV still disconnected).

### Server (P1/P2)

- **Every post-peek read is bounded.** The accept loop reset the socket to
  `None` after the 1.5 s peek, so a peer that sent `DSHROOT`/`GET ` and stalled
  could hold the single accept thread (and with it the page, `/deploy.sh`,
  `/save`, beacons and the shell slot). Accept now sets 2 s; `serve_http` keeps
  its 10 s body timeout; the shell branch restores blocking reads only because
  its reader is a dedicated thread; the gateway bounds its hello read.
- **The interactive shell slot can no longer be evicted by a different peer.**
  Two TCP connects used to be enough (send `PGDB`, then open a silent
  connection) to take the operator's shell; now a different peer is refused and
  logged, and the same TV may still replace its own (page reload). The token-less
  `PGDB` handshake remains the open item.
- **`tv_sock` is only aimed at a stub after op5/op7.** Setting it at hello meant
  a keystroke on 9999 could be parsed as the next 16-byte RPC header and desync
  the in-flight operation.
- **`RSET` is matched across split TCP segments** (`RSE` then `T`): one peek
  used to send the client into the 30-minute BUSY wait, in exactly the
  wedged-stub case RSET exists for.
- **`handle_shell` advances `output_dropped`** before clearing the buffer, so a
  shell-log reader at a saved absolute offset no longer silently misses output.
- **`beacons.log` rotates at 16 MiB** (`beacons.log.1`): any LAN peer can append
  a 4 KB line per connection, so the file was a disk-fill vector and a way to
  bury a real boot verdict.
- **The renderer rewrote the template's own guard.** `deploy_script()` replaced
  `@HOST@`/`@WANT@` globally, which turned the guard
  `*@HOST@*|*@WANT@*)` into `*http://<host>*` — a pattern that matches every
  valid render — so the first real deploy refused with `NEED_RENDER`. Found only
  when the TV was finally connected (2026-10-26, first v39.2 deploy attempt);
  the renderer now replaces only the three assignment lines, and the gateway test
  asserts the guard stays literal.

### Stub (P2)

`op_file` ignored `write(2)`'s return, so a short write (ENOSPC on `/opt`)
silently truncated a 4 KB chunk. New `write_full()` loops on partial writes,
retries `EINTR`, reports `-EIO` on a zero write, and op8 sends its status. The
blob was rebuilt and re-embedded (7,600 → 7,696 B); both `--check` modes pass.

### Payload v39.2 (P2 + nits)

- `Run()`'s wrapper now runs `ulimit -f 2048`: the 1 MiB cap bounded only what
  the payload read, while `/tmp` is tmpfs, so a `yes` could fill RAM until the
  120 s kill.
- The first "still waiting on the device" beacon fires at 30 s (it fired at
  ~1 s because the state started at `-30000`); a failed reopen names `_node`
  instead of a hardcoded video40; the scan loop's indentation matches its block;
  the `Kptr` comment now explains VMSPLIT_3G instead of LPAE.
- `payload/global.json` pins SDK 10.0.301 (`latestPatch`): the artifact is
  reproducible only against a known SDK.

### Documentation (actively wrong before this)

- **"ARM32 LPAE" was wrong.** The reference tree's kernel `.config` has
  `# CONFIG_ARM_LPAE is not set`, `CONFIG_VMSPLIT_3G=y`,
  `CONFIG_PAGE_OFFSET=0xC0000000`, `CONFIG_HIGHMEM=y`. The linear map therefore
  covers **lowmem only**; with `PHYS_OFFSET 0x20000000`, `VA = PA + 0xA0000000`
  and `high_memory` at VA `0xE0000000` if lowmem is capped at 512 MiB. A
  pointer at/above that is vmalloc/module space where the subtraction is not a
  translation: a **garbage read**, not a high task/cred. Corrected in
  `AGENTS.md` (§1, §2, traps 5/16), `docs/EXPLOIT.md` (the address-space table
  and the high-half note), `docs/FAILED.md`, `docs/PORTABILITY.md`,
  `README.md`, `docs/TESTING.md` and the `Kptr` comment.
- The high-half item is now two falsifiable checks (read
  `high_memory`/`max_low_pfn`; one deliberate high-PA read against the recon
  claim), not "two causes open".
- `docs/OPEN-ISSUES.md`: removed the stale "update `WANT=`/size" instruction
  (the deploy gate is rendered), added the second review's deferred items, and
  fixed the state block (v39.2, blob size).
- `AGENTS.md` §5 gained `payload/global.json`; `docs/SERVER-HOSTING.md` and
  `SECURITY.md` describe the new server bounds; `.gitignore` ignores `.zcode/`
  (agent scaffolding, not part of the toolkit) and names the 33,280-byte v39.2
  artifact.

### Tools and tests

- `test_constants.py`: a check no longer passes when **both** regexes miss
  (sentinel `None`), and new checks cover the stub caps and `write_full`, the
  payload's `ulimit`/beacon/node fixes, and each server hardening token.
- `test_gateway.py`: stalled beacon sender, split `RSET`, and cross-peer shell
  refusal.
- `root_shell.py` / `run_root.py` / `auto_root.py` reconfigure stdout with
  `errors="replace"` (a TV byte can kill a cp1252 console); `find_task.py`
  closes a desynced reconnect instead of leaking it; `root.ps1` /
  `uninstall.ps1` require IPv4 (TryParse also accepts IPv6), `-DryRun` no longer
  calls a working server "DIFFERENT", and uninstall's manual wait hint is 120 s
  (was 30, while the script needs far longer); `wasm_builder.js` fixes
  `typeof x == "array"` → `Array.isArray`, removes an implicit global `flags`,
  and notes the shared script scope.

All of this is offline: `python tools/test_all.py` → 8/8 layers pass, both
shellcode checks green, two clean builds byte-identical.

## 2026-10-26 (later) — independent review, v39 hardening

A full-repo review (payload, stub, server, tools, scripts, page/WASM, tests, docs)
produced ~60 findings; this batch is the code half, and includes the follow-up
fixes from the review pass itself (§ "Review follow-up (v39.1)" below). **TV was
disconnected**, so nothing here is hardware-verified: the offline suite is green
(sim, gateway, shell, constants, logs, blob↔source↔page) and the on-TV checks are
listed in `docs/OPEN-ISSUES.md` → Pending. Payload v39.1 = `bc05cf51…`, 33,280 B,
reproducible; the shellcode blob is 7,600 B.

### Structural: deploy.sh is a template, rendered per request

The stale `server/deploy_local.sh` (a v37 gate against a v38 payload) broke both
manual deploy and `recover.sh`; the copy existed only because `root.ps1` had to
rewrite `H=`. Replaced the mechanism: `server/deploy.sh` now ships
`H=@HOST@`, `WANT=@WANT@`, `SIZE_WANT=@SIZE@` and `server.py` renders them at
request time from (a) the IPv4 `Host` the TV used and (b) the md5/size of the
`payload.dll` actually served. A static file server leaves the markers in place
and the script refuses with `NEED_RENDER`. Consequences: no generated copy to go
stale, the payload hash can never disagree with the artifact, a non-IPv4 `Host`
is refused with 409 instead of installing a channel that locks the PC out, and
`root.ps1` no longer writes or injects anything (the app-label relabel moved into
`deploy.sh`, where it is a no-op on the 31337 lane).

### Structural: deploy is transactional with rollback

`deploy.sh` used to replace the IL, disable the AOT, and only then write the boot
row — so a failure (or the channel's command timeout) after the swap left the
payload installed, the AOT disabled and **no boot row**: no payload at boot, no
channel, no stock app. Now a `trap` handles EXIT/INT/TERM and the irreversible
steps come last.

- boot row → readback → `aulctl reload` first (harmless while the stock app is
  still in place); the AOT move and the DLL swap after, each rolled back on
  failure (restore the previous DLL from `payload_backup.dll`, re-enable the AOT,
  delete the row) with `ROLLBACK=…` tokens.
- `payload_backup.dll` now really is the DLL that was live before the deploy (it
  used to be a second copy of the new payload, contradicting AGENTS §10).
- AOT-disable failure, a failed `mv`, or a bad installed md5 now aborts —
  `mv … && echo AOT=disabled` was silent, and `COPY=ok` printed before three
  fatal checks.
- the stock-IL snapshot is taken for **any** readable non-payload build, not only
  the retail hash; the old non-retail branch printed `BACKUP_IL=skip` and
  replaced the only stock copy (uninstall then impossible forever).
- `umask 077` + `mktemp -d` for the download, and `cp -p` for snapshots, keep the
  predictable `/tmp` names and the file mode out of play; the DLL is explicitly
  `chmod 0644` before the label check.

`uninstall.sh` mirrors it: relabel **before** `mv` (a relabel failure used to
leave an unreadable stock DLL in `bin/`), refuse a missing DB instead of letting
`sqlite3` create one, `.timeout` on every query, and delete `rootchan.allow`
**last** (it fails closed, so removing it before a step that can fail locked the
channel while the payload was still running).

### Payload v39

- **`Run()`**: 120 s budget (15 s was shorter than the documented deploy waits)
  with output capped at 1 MiB (a `yes`/`cat /dev/zero` filled tmpfs and was then
  read into RAM), a unique temp file per call (auto-update-off now runs on a
  background thread and would have collided on `/tmp/.dsh_cmd.out`), and the
  command passed as an **argument** to `sh -c` instead of spliced into it (a `}`,
  `;` or quote could break the wrapper).
- **Device open** cycles `{video40, video30, video60}` with a per-node errno
  beacon; exclusivity is per instance, so this also removes the payload↔browser
  deadlock. One node was retried 120 times even for `EACCES`/`ENOENT`.
- **`Write32`** splits a page-crossing word byte-wise instead of writing past the
  mapping (the stub already rejected it; the payload did not).
- **Failure paths close the node** (`no kernel image`, `no init_task`, `no task
  offsets`, reopen failure, long-mode idle) — a failed long-mode run held the
  opener for the whole 120 s sleep, blocking the browser lane.
- **`RootChannel` retries a failed bind** instead of falling out to `Exit(0)` and
  discarding a successful root.
- 15 `cand off=` beacons became one `cand n=… offs=…` line (each beacon costs up
  to 500 ms with the PC off); the dead `FindCommNearTail` was removed; the glued
  comment at `ChildParentUid` was fixed.
- Compiled `Host` and the stub's sockaddr are now **TEST-NET placeholders**
  (`192.0.2.1`), not a private LAN IP.

### Stub (physrpc.S) → blob 7,600 B

`op 7` wrote `-c\0<cmd>` with **no terminator**, so a second, shorter command on
the same stub executed the tail of the previous one; `op 8` had the same bug at a
256-byte path. Both buffers are now NUL-terminated with the length clamped to
leave room (511/255), `op 7` rejects a body shorter than `-c\0`, and the stale
`/dev/video40` comment in the `open` block is corrected. Rebuilt, re-embedded and
both `--check` modes are green.

### PC server (server.py)

- **HTTP method gate**: a request line that is not a served method now gets 405.
  Any LAN client sending `PATCH /` used to be treated as the reverse shell and
  took the operator's root-shell slot (proven live with a scratch server).
- **Shell slot is TV-only**: the raw stream is accepted only from a peer that has
  sent `PGDB` or a `DSHROOT` beacon since server start.
- **`PGDB` queue is capped** (8, oldest dropped) — every page load used to leave
  a dead stub socket queued forever.
- **`/save`** refuses a cross-origin POST (Origin vs Host) and still caps at 1 MB;
  beacon lines are capped at 4 KB.
- `deploy.sh`/`deploy_local.sh` are served **rendered** (above).

### Tools

- `physmap.patch_cred` now honours the uid-5001 gate and writes capabilities
  (`root2` used to yield uid 0 **without** CAP_DAC_OVERRIDE); `OFF_INIT_TASK`
  includes `DATA_SHIFT` (it pointed 0x12000 low, so `root2` could never find
  `swapper`); `RAM_HI` defaults to the proven 0x40000000 band (`TVPHYS_HI`
  overrides); a `BUSY`/short hello raises a clear `TimeoutError`; the docstring
  lists ops 6/7/8 and the real page/node; dump output goes to `server/logs/`.
- `kernel_root`: forks **once** and retries the walk (the loop used to fork up to
  12 children, against trap 8); `_sane_cred`'s gid bound matches the payload's
  `SaneCred`; the legacy `root()` no longer prints "uid patch applied" when it
  found only an already-uid-0 cred; the unused `_find_tag_near_tail` is gone.
- `beacons.py` parses the **on-TV marker file** (`--file share/root_boot.txt`
  used to report "no DSHROOT lines"), knows `cred-miss` and the new `open … node`
  / `chan fail … retrying` lines, and says "end of marker file" instead of an
  empty timestamp.
- `tv_rootwatch`: liveness is "the stub served a read", not "init_task is at the
  hardcoded offset" (that RSET a good stub on any other firmware); the server's
  log handles are closed; the cred scan is capped at 8 like the payload's.
- `auto_root`/`run_root`/`write_root`: 508-byte command limit (the stub now needs
  the NUL), `deploy.sh` as the default script (it renders), stale usage/docstrings
  fixed; `root_shell` honours `ROOT_SHELL_TIMEOUT` (the .ps1 wrappers set 180).
- `test_constants.py` (new layer): the same offsets/limits/node names are checked
  across `Program.cs`, `sim_rpc.py`, `kernel_root.py`, `physmap.py`, `physrpc.S`,
  the page and `deploy.sh` — payload/sim drift can no longer pass silently.
- `sim_rpc`: `patch_gate` includes `SaneCred` (the sim rooted memory the payload
  refuses), `high_alloc_probe` emits `cred-miss` and models the 2.5 s sweep
  budget, `high_alloc_gate` mirrors the payload's highCred back-fill; new
  self-tests for each.

### Browser page

- the callback patcher rewrites **the port as well as the IP** (serving on :8080
  dialled :80 and died silently) and **aborts** when served by hostname (the old
  fallback sent the TV to a foreign LAN).
- payload output is bridged into the `#log` textarea, so `/save` finally carries
  `elf_base`/`backing`/`chk`/abort reasons instead of the loader preamble.
- aborts `throw` (the page reports `THREW`, not `RETURNED`); `reserve()` aborts on
  an unexpected exception instead of continuing with a shifted type-id counter;
  the vtable-first gate requires the RELRO segment and 4-byte alignment; the
  shellcode copy is bounds-checked; `_spray`/`_big` are documented as heap
  shaping; the FIRE=false hint no longer names a port nothing listens on.
- `probe.html`: the GC module bytes were malformed (field-count 0 plus two stray
  bytes) so it always said "rejected"; fixed, and the impossible
  `WebAssembly.gc` probe was removed.
- `index.html` retries a failed script load once with a fresh cache-buster.

### Scripts / PowerShell

- `recover.sh`: IPv4-only host, strips any `*://`, fetches the **rendered**
  `deploy.sh` (falls back to rewriting `H=` for a static server), `mktemp` dir,
  and no longer shares one `/tmp/recover.out`.
- `root.ps1`: `-Force` on an already-rooted TV deploys over 31337 (no page load
  needed — a hunting payload may hold every node), host address from
  `Find-NetRoute` with IPv4 validation (the old heuristic could pick the VPN
  adapter), `TvIp`/`HostIp` validated, server child killed on a bind timeout,
  `deploy_local.sh` generation removed.
- `uninstall.ps1`: the server is started **before** the "no channel" message it
  tells you to use; DryRun prints the real command (with the `keep_boot` prefix);
  `Test-TvPort`'s dead `CancelConnectAsync` call removed (the only overload takes
  `SocketAsyncEventArgs`; `Close()` is the real cancel); loopback-only listeners
  no longer count as "server up".
- `run_server.cmd`: `-u`, interpreter/port pre-checks.

### Tests

`tools/test_all.py` gained the constants layer and reports SKIP distinctly
(exit 77) instead of counting a missing `sh` as PASS. Shell tests now cover the
rollback, AOT failure, non-retail snapshot, unrendered template, DB failure,
missing DB and every leftover `uninstall.sh` removes (the old "leftovers removed"
check never created the files). Gateway tests cover the rendered script, the 409,
the 405, the refused stranger and the accepted known peer.

### Docs

`AGENTS.md`, `README.md`, and `docs/{OPEN-ISSUES,LOGGUIDE,TESTING,USAGE,EXPLOIT,PORTABILITY,FAILED,SERVER-HOSTING,SECURITY}.md`
updated for v39, the rendered deploy, `/dev/video30` (stub) vs `/dev/video40`
(payload), the 120 s command budget, `cred-miss`, the new beacons, and the
`PHYS_OFF` (VA−PA delta) vs `PHYS_OFFSET` distinction. Deferred items (per-run
`PGDB` token, per-run task tags, `high_memory`/`max_low_pfn` measurement, OTA
masks, DWARF reader) are listed in `docs/OPEN-ISSUES.md`.

---

### Review follow-up (v39.1) — the reviewer's seven

An independent pass over the v39 batch found three deploy-blockers and four smaller
defects. All are fixed; the payload/stub were rebuilt (v39.1 = `bc05cf51…`,
33,280 B) and the sim/tests extended to cover each.

- **The payload must not leave video40 just because it is busy.** v39 cycled
  `{video40, video30, video60}` one second after any failed open, so a browser
  stub holding video40 pushed the boot payload onto **video30**, whose reads hang
  at phys `0x46000000` while the payload's scans reach `0x60000000`. `OpenDevice`
  now retries the **same** node on EBUSY (the whole budget) and advances only on
  `ENOENT`/`ENODEV`. The v39 beacon also fired once per attempt (the index
  cycles); it now fires on a state change plus one "still waiting" line per 30 s.
- **No capability writes without a uid-5001 ids write.** `physmap.patch_cred`
  returns True for a cred that already reads uid 0, and both `physmap.patch_full`
  and `kernel_root.patch_full` took that as permission to write
  `cap_permitted`/`cap_effective` — which a stale task pointer can aim at init's
  cred. `patch_ids` now reports whether *it* wrote, and caps are written only
  after a write that started from 5001 (`kernel_root.patch_full` uses it; the
  sim has a test that a uid-0 cred's caps stay untouched).
- **`cred-elsewhere` is not a high-half answer.** The low-parent branch scanned
  for the ids pattern and reported the *first* match — the child's own fork-copy
  cred when it was low. The probe and its sim twin now skip the whole child-cred
  object (the pattern repeats every 8 bytes), and the docs/heuristics state the
  real semantics: `at=`/`cred=` are physical, `C=`/`P=` virtual, `verdict=linear`
  means the translated frame was readable, and `cred-elsewhere` says nothing
  about the high half.
- **`root_via_fork` no longer claims success (or sends EXEC) on "already uid 0".**
  That was the stale-task case: a freed `PHYSRPC1` pointing at init's cred hid a
  live stub outside the walked range. It now warns and returns False so the
  caller reloads the page. The legacy non-`--fork` `root()` path had the same
  bug and got the same treatment (it is the path a human runs by hand; `auto_root`
  uses `root_via_fork`).
- **No second landmark.** The loop used to fork again after two misses, and also
  when a fork succeeded but the walk could not find the new `PHYRFORK` - leaving
  the first one paused (trap 8). It now forks exactly once whenever a pid comes
  back: a failed fork (no pid) may be retried, a created-but-unfound landmark ends
  the attempt with "reload the page".
- **`recover.sh`'s static-server fallback rewrites all three markers.** It used
  to rewrite `H=` only, leaving `@WANT@`/`@SIZE@` to exit `NEED_RENDER`; it now
  fetches `payload.dll`, computes md5/size, rewrites all three, refuses if any
  marker survives, and its message no longer overclaims.
- **The `Main` exception path and the channel retry release what they held.** The
  catch slept 20 s holding the physmap node; `RootChannel`'s retry left the
  listener that threw un-`Stop()`ped, so the next bind could fail until the
  socket was collected. Both now clean up first.

---

## 2026-10-26

### Agent-facing logging: beacons.py, LOGGUIDE.md, self-diagnosing tool errors

The log knowledge (what each `DSHROOT` line means, what normal looks like,
what to do next) lived scattered across history docs. Consolidated so the next
agent can decode a boot in one command:

- **`tools/beacons.py`** (new) — beacon-log analyzer: groups `beacons.log`
  into boots on the kernel-uptime reset, splits each boot into AUL launches,
  and prints a verdict per boot (`ROOTED at t=…s` / `NOT rooted - last line: …`)
  plus findings with hints for the known signatures (`HIGH-ALLOC` lottery
  normal-since-v33, `HIGH-SCAN` verdict decoding, `VID40-HELD`, `WIN-OFF`,
  `BIND-FALLBACK`, `STALE-SELFCRED`, `CRASH`, `CHAN-DENY`, auto-update, …).
  `--json` for machines, `--last N` for the recent boots, exit 2 with a
  pysrv/boot-row hint when there is no log at all. Verified against the real
  log: the three 2026-10-25 boots decode to exactly the recorded history
  (fast-exit attempt 1, rooted at t≈35–37).
- **`docs/LOGGUIDE.md`** (new) — the dictionary `beacons.py` points to: every
  beacon line (lifecycle / hunt / patch paths / channel / housekeeping), the
  healthy boot shape, the sick shapes, a tool-error table and the TV-side
  proof files.
- **`root_shell.py` connection failures now diagnose themselves** (exit codes
  unchanged): refused vs. nobody-answered each print a cause-ordered
  checklist pointing at `beacons.log`, the LAN/VPN preconditions and the
  video40 holder case — plus the trap-17 reminder that ping proves nothing.
  A missing `__END__` now says a foreign service or a mid-reply death is the
  likely cause instead of exiting silently.
- **`run_root.py`**: the 509 B refusal now carries the curl-script hint; the
  "no status" path explains op 7's single-use nature and the
  RSET → reload → re-root recovery.
- **`tools/test_logs.py`** (new) + a `logs-and-errors` layer in
  `test_all.py`: fixture logs for the analyzer (boot splitting, verdicts,
  findings, JSON, missing-log hint), offline tests for the new root_shell
  error branches (refused on loopback, black-hole timeout, no-address) and
  the run_root refusal, and a PowerShell parse guard for `root.ps1` /
  `uninstall.ps1` (skipped where PowerShell is absent). Writing the tests
  caught three real bugs before they shipped: the analyzer matched nothing
  on real lines (every line carries the `t=<n>s ` prefix the regexes
  anchored away from), the fast-exit attempt classifier missed the
  `high-alloc … fast-exit` spelling, and the timeout branch was dead on
  Windows (`socket.timeout` arrives with `errno=None` — the winerror
  spellings are handled now).

`docs/TESTING.md` and the `AGENTS.md` files/logs tables updated. Context7 was
not needed: the work is stdlib parsing/sockets.

### Payload v38 — high-scan: the high-half open question is now one measurement

An external review of the pending "high-half read mechanism" item argued the
framing ("video40 pfn-mapping limit vs cache-visibility effect") was the wrong
pair of causes. Checking it against the repo's own evidence confirmed the
review and sharpened it:

- Cache visibility is closed for good: the v28 probe already measured `uid ==
  plain` garbage through two different VA geometries, and a fork-fresh,
  sleeping child's *low* cred reads `cuid=5001` on every boot while a *high*
  one never does — waiting cannot help (v31 measured that too).
- ~~By construction on this kernel …~~ **[retracted same day — see v38.1
  below]** this bullet derived the `0xE0000000`/`0xE0800000` split from a
  stale recon-tree comment; the split was never measured on this TV.
- The review's read of the logs was verbatim-accurate: `parent=e2df7300` stable
  across retries while `cred=b09aa3b5`/`phead=` junk, with the child's own cred
  coherent (`cuid=5001`), is in `server/logs/beacons.log`; and video40
  point-read safety at high phys is established (v28/v35: the 0x46000000 hang
  is the video30 stub; video40 read phys 0x60000000).

`HighAllocProbe` in `payload/Program.cs` (read-only; twin `high_alloc_probe`
in `tools/sim_rpc.py`, self-tested) runs once in the fast-mode gate branch,
right before the unchanged v33 fast-exit:

- Point-reads the translated parent page for `PHYSRPT1` + the child pointer
  (the task itself or `&task->tasks`, the member address children/sibling
  lists store): `verdict=linear` means the page held the parent task — the
  read path returned wrong bytes for a frame it can address.
- Otherwise sweeps proven RAM `0x20000000..0x40000000` (±16 MiB around the
  child's task page, 2.5 s stopwatch): `verdict=elsewhere` (wrong translation;
  `at=` names the true frame and `cuid=` says whether it reads 5001 — which
  would enable a locate-and-patch read path without touching the gate),
  `comm-only` or `miss` (inconclusive; `cov=` states coverage, and coverage
  below `0x40000000` cannot rule out a highmem true frame).
- When the parent is low but the cred is the high object (the 19:00 v32 boot
  shape), the same sweep locates the ids pattern: `cred-elsewhere` /
  `cred-miss`.

Safety bounds: no writes (`Write32`/`PatchCred` untouched); the sweep never
leaves `0x20000000..0x40000000`, the band `LocateInit`/`CredScanNear`/the tail
walks already cover; the translated page (`0x40000000..0x5FFFFFFF`) is only
ever point-read — the exact access the direct-probe `phead=`/`pplain=` lines
have done on every high-allocation boot since v28. Gate, `Kptr` and timings
untouched (trap 16). The twin caught a real bug before deploy: when the
child's cred is itself the high object (`ccred=e2c35300`), the cred-scan
anchor translated above the sweep ceiling and could never sweep — both sides
now fall back to the child's task page.

New artifact: `81b5f5a5…` (31,744 B); `server/deploy.sh` gate updated.

### Payload v38.1 — probe fixed (code review) and the memory-split retracted

A code review of the staged probe found it could never return `linear` or
`elsewhere` on a real boot, and that the docs treated a stale comment as a
measurement. All confirmed and fixed; **do not deploy any earlier v38 build**:

- **Tasks are not page-aligned.** `0xe2df7300` sits at page offset 0x300, so
  the first cut's page+0x400/page+0x3F8 probes and its 0..0x480 page search
  missed every real task — the beacon would always have been
  `verdict=miss`. The probe now works on task addresses: `pc=` reads the comm
  at the translated parent address itself; the sweep finds the comm at any
  offset and derives the task as hit-0x400.
- **The back-pointer member was wrong.** fork() links `&child->sibling`
  into `&parent->children`, not `&child->tasks`. The pontusml DWARF confirms
  children=0x2F8 / sibling=0x300 right beside the TV-measured
  0x2F0/0x2F4/0x3F8/0x400 (and tasks=0x23C matching the walk). A candidate
  parent is accepted only when its children list (next OR prev) contains
  child+0x300, so freed look-alikes fail.
- **A page-edge straddle is covered order-independently.** The first fix used
  an 8-byte carry, but the outward ±step sweep does not visit physically
  adjacent pages consecutively, so the carry lost straddling comms — caught
  by a dedicated fixture (task at page+0xBF8). The search now checks the NUL
  follow-byte at hit+8 with one cross-page byte read on candidate hits only.
- **`cred-elsewhere` beaconed `cuid=unread` forever**: CredUid wants a kernel
  VA and got a physical address. The physical cred is now converted
  (`+PHYS_OFF`) before CredUid, matching the twin. An offset-0..3 ids hit no
  longer abandons the rest of the page (as CredScanNear does).
- **The sim fixtures hid all of it** (page-aligned tasks, an invented 0x2C0
  pointer). The new scenes place tasks at page offset 0x300 with real
  sibling linkage and add the straddle and offset-0 cases; the review
  demanded the old tests fail on that layout, and against the fixed probe
  they do.
- **`0xE0000000`/`0xE0800000` retracted as a measurement.** The split traces
  to a comment in `samsungtv/publish/recon/tvphys.py` that a later revision
  (`samsungtv/recon/tvphys.py`) contradicts; `high_memory` (`c0a2f490` in the
  sim map) was never read on this TV. The pending item is back to the two
  open causes — wrong translation vs video40 wrong bytes — with cache
  visibility still closed. `docs/EXPLOIT.md`, `docs/OPEN-ISSUES.md`,
  `AGENTS.md` §11 and the probe comments now mark the linear map's end as
  unmeasured.
- Unchanged on review's advice: `Kptr`, the v33 fast-exit, every round
  timing; the 2.5 s stopwatch; read-only (no `Write32`/`PatchCred`).

New artifact: `adc2b27c…` (31,744 B); `server/deploy.sh` gate updated
(supersedes `81b5f5a5…`, which never left the repo). `beacons.py`'s
`HIGH-SCAN` hint and the `LOGGUIDE` row updated for the new beacon shape
(`pC=` dropped, `at=` = task address).

### Docs — the v31 "read-reliability" note and the pending item rewritten

`docs/EXPLOIT.md`'s high-half note claimed the failures are "a property of the
read path, not of pointer validity" — unproven, and now phrased as the two
remaining causes with the beacon that decides. `docs/OPEN-ISSUES.md` pending
item 1 is rewritten as that measurement (what fires it, how to read each
verdict, what each verdict would and would not justify).

### root.ps1 / uninstall.ps1 — ICMP is no longer a liveness signal

Deploying v38 was correctly skipped (the TV is off), but the check that
informed it was wrong for an interesting reason: `ping 192.0.2.175`
reported **0% loss** while the PC was not even on the TV's LAN any more
(Ethernet without IPv4, Wi-Fi on 198.51.100.30.x, NordVPN tunnel up) — the tunnel
gateway (198.51.100.1) answers "Destination net unreachable" and Windows
`ping` counts that as a reply (0% loss, exit 0). A proxy-ARP router can
likewise answer for an offline set. Both failure worlds make ICMP useless
here, and `root.ps1`/`uninstall.ps1` still trusted it:

- `Test-TvPort` (both scripts) is now a raw `TcpClient` connect with a 1.5 s
  cap, replacing `Test-NetConnection` (slow on failure, walks its own ICMP
  path). Verified offline: open → true, closed → fast false, off-LAN → false
  in ~1.5 s.
- `root.ps1`'s "TV does not answer ping" warning is replaced by a stock-port
  probe (8001/8002/7676/9197) whose failure message names the actual
  preconditions (PC on the TV's LAN, VPN off) instead of implying ping means
  anything.
- `uninstall.ps1`'s post-reboot "TV came back" wait no longer gates on
  `Test-Connection`: it waits for `Test-StockTv` (a stock Samsung service
  answering TCP) and its timeout message says the decision was made by those
  probes and why ping is not evidence. A negative is honestly inconclusive —
  same exit-2 semantics as before, no false success.

Docs: new trap 17 in `AGENTS.md` §8 and a "do not use ping" note in
`docs/USAGE.md` → Talking to the TV, both recording the 198.51.100.1
signature (0% loss + exit 0 while off-LAN) and the honest alternatives
(TCP probes, fresh `DSHROOT` beacons, `arp -a` having no TV entry).
