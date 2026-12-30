# Samsung TV Plus opens at power-on — how to stop it

Symptom: the set opens **Samsung TV Plus** (app id
`HEPsqFNie0.tvplusstandalone`, package `HEPsqFNie0`) at power-on. Three
different mechanisms have been found on this TV; the old two-key fix is not
enough after the TV Plus 8.3.x update.

**Status 2026-12-30: no confirmed fix.** The two keys are still needed, and
the manifest change described below did **not** stop the prelaunch (observed
on a boot from 2026-12-28). The only guaranteed option remains disabling the
app.

## The original two settings (still needed)

| Control | Buxton key (system + user) | What it does |
|---|---|---|
| Autorun Samsung TV Plus | `db/menu/autorun_tv_plus` (bool, set `0`) | Creates/removes the marker `/opt/usr/apps/tvplus_autorun_enable`. It does not choose the boot screen. |
| Start with Smart Hub Home | `db/menu/smart_hub/ontvsetting/auto_start` (int, set `1`) | `app-boot-manager` uses it to pick the cold-boot target: `0` last source, `1` Smart Hub Home. |

```sh
buxton2ctl set-bool  system db/menu/autorun_tv_plus 0
buxton2ctl set-bool  user   db/menu/autorun_tv_plus 0
buxton2ctl set-int32 system db/menu/smart_hub/ontvsetting/auto_start 1
buxton2ctl set-int32 user   db/menu/smart_hub/ontvsetting/auto_start 1
```

These were applied on 2026-11-13 and read back correctly on 2026-12-20:
`False` and `1` in both layers, `tvplus_autorun_enable` absent. They still do
not prevent the updated TV Plus from starting.

## Why the two-key fix stopped being sufficient

`HEPsqFNie0` updated after the original acceptance:
8.2.008 -> 8.3.016 (2026-11-25) -> 8.3.025 (2026-12-02). The 2026-11-13
acceptance was against 8.2.008.

On a 2026-12-20 cold boot with the two settings correct:

- Home (`com.samsung.tv.csfs`) and the TV Plus process both started within the
  first seconds of boot. TV Plus was foreground by about t=38.9 s.
- The TV Plus process command line carried:
  `caller_process=org.tizen.litewebappservice`,
  `caller_pid=835`, `launch_mode=backgroundAtStartup`.
- That is Tizen **prelaunch**, not the `autorun_tv_plus` marker or
  `app-boot-manager`'s `auto_start` choice. `org.tizen.litewebappservice`
  contains `backgroundAtStartup`, the preload path, and
  `was_inner_check_recently_used_app`.
- The installed TV Plus manifest contains
  `<tizen:metadata key="http://samsung.com/tv/metadata/prelaunch.support" value="true"/>`
  (TV Plus also sets `background-support="enable"` in its widget settings).

Two earlier hypotheses were tested and were **not sufficient**:

- **Stale boot-source flag.** `/opt/usr/apps/bstr_tvplus_mode` (mtime
  2026-11-05) and `bstr_csfs_mode` (2026-11-13) both existed. The boot helper
  prefers the TV Plus file when both exist. Moving `bstr_tvplus_mode` to
  `/opt/usr/data/bstr_tvplus_mode.bak-20261220` and removing
  `/tmp/tvplus_ready` did not stop the next cold boot; only `bstr_csfs_mode`
  remained. Leave the file clear, but it is not the whole cause.
- **Recent-use prelaunch state.** `widgetinfo` in `/opt/dbspace/.webappservice.db`
  had `use_count=67` and a launch date for TV Plus. Clearing `use_count` and
  `launch_date` for `HEPsqFNie0.tvplusstandalone` and
  `com.samsung.tv.tvPlusDeeplinker` (backup:
  `/opt/usr/data/webappservice.db.bak-20261220-recent`) did not stop the next
  cold boot. The service prelaunched TV Plus anyway.

Resetting `db/boot/last_service` (was `vc-service`), clearing
`db/bms-service/current_serviceid`, and setting
`db/appfw/current_fullscreen_appid_backup` to Home was also not enough: TV Plus
overwrote them again on the next boot. The originals are saved in
`/opt/usr/data/tvplus-autostart-state-20261220.bak`.

## Targeted change tried 2026-12-20 — it did not stop the prelaunch

With TV Plus stopped (not disabled), its runtime manifest was changed from
`prelaunch.support=true` to `false`:

```sh
# what was changed (already backed up on 2026-12-20)
# /opt/usr/apps/HEPsqFNie0/res/config.xml
#   ... prelaunch.support ... value="true"  -> value="false"
# backup: /opt/usr/data/tvplus-prelaunch-res-config.bak
```

The inner package copy
`/opt/usr/apps/HEPsqFNie0/res/wgt/config.xml` is on read-only storage and still
says `true` (backup: `/opt/usr/data/tvplus-prelaunch-wgt-config.bak`). It is
not known whether `litewebappservice` reads the patched runtime copy or the
read-only package copy. A TV Plus update can overwrite the edited manifest.

**Observation 2026-12-30 (read-only, over the root channel).** The set had
been up since 2026-12-28 about 14:35 local. The edited runtime manifest still
read `prelaunch.support ... value="false"` and `bstr_tvplus_mode` was absent —
and TV Plus was running: a `/usr/bin/wrt` process (pid 7993 at the time) whose
command line is `HEPsqFNie0.tvplusstandalone`, started about 37 minutes after
boot (field 22 of `/proc/<pid>/stat` = 558821 ticks at `CLK_TCK` 250), with
the app-control extra `http://samsung.com/appcontrol/data/launch_mode` =
`backgroundAtStartup` (base64 in the command line) — the same prelaunch mode
as on 2026-12-20. Its parent is `launchpad-process-pool`, so the requester is
not visible from the process tree. The runtime-manifest edit is therefore
**not sufficient**; whether the read-only package copy is what counts is
still open. Not observed: whether it took the foreground (on the failing
2026-12-20 boots it was fullscreen by t≈39 s; here it started 37 minutes in)
and what triggered the launch at that moment. The `widgetinfo` recent-use
record did **not** change in that boot (standalone `launch_date`
2026-12-24 21:54:48, `use_count` 3; deeplinker `launch_date`
2026-12-20 20:20:58, `use_count` 1), so that record is not an indicator of a
prelaunch.

The guaranteed fallback is to disable the app with `pkgcmd -D`; the owner
declined that because it also blocks manual launching (`pkgcmd -A` re-enables
it). Do not disable it without a fresh decision.

## Verify

- Both layers: `Boolean: False` for `autorun_tv_plus`, `Int32: 1` for
  `auto_start`; `/opt/usr/apps/tvplus_autorun_enable` absent.
- `/opt/usr/apps/bstr_tvplus_mode` absent; `bstr_csfs_mode` present.
- After a mains cold boot, no TV Plus process should exist, and the current
  fullscreen app should be `com.samsung.tv.csfs`. A TV Plus process is a
  `/usr/bin/wrt` process whose **command line** names
  `HEPsqFNie0.tvplusstandalone` — its executable is the web runtime, *not*
  under `/opt/usr/apps/HEPsqFNie0`, so a scan by executable path finds
  nothing even while the app runs (found 2026-12-30):

  ```sh
  for p in /proc/[0-9]*; do
    case "$(xargs -0 echo < $p/cmdline 2>/dev/null)" in
      *HEPsqFNie0.tvplusstandalone*) echo "TV PLUS pid=${p#/proc/}";;
    esac
  done
  ```

  Its start time is field 22 of `/proc/<pid>/stat` in clock ticks
  (`getconf CLK_TCK` = 250 here), and the base64 `launch_mode` extra in its
  command line decodes to `backgroundAtStartup` when the prelaunch path
  started it.
- Check the first seconds after boot, not minutes later: on a failed cold boot
  TV Plus was already started well before `tv_health` or the root channel
  appeared. On the 2026-12-28 boot it started 37 minutes in, so also check
  again within the first hour.
- The `widgetinfo` recent-use record is not an indicator: the 2026-12-28
  prelaunch did not update it.

## Revert

- Manifest: copy `/opt/usr/data/tvplus-prelaunch-res-config.bak` back over
  `/opt/usr/apps/HEPsqFNie0/res/config.xml`.
- bstr flag: copy `/opt/usr/data/bstr_tvplus_mode.bak-20261220` back to
  `/opt/usr/apps/bstr_tvplus_mode`.
- Source keys: restore from `/opt/usr/data/tvplus-autostart-state-20261220.bak`.
- Recent-use DB: restore with sqlite3 `.restore` from
  `/opt/usr/data/webappservice.db.bak-20261220-recent` (stop
  `litewebappservice` first if practical).

`tools/tv_health.py` is the debloat oracle and does not check any of these
keys, files or prelaunch state. They must be checked by hand.
