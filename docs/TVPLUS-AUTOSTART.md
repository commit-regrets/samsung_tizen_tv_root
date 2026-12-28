# Samsung TV Plus opens at power-on — how to stop it

Symptom: the set opens **Samsung TV Plus** (app id
`HEPsqFNie0.tvplusstandalone`, package `HEPsqFNie0`) at power-on. Three
different mechanisms have been found on this TV; the old two-key fix is not
enough after the TV Plus 8.3.x update.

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

## Current targeted change (cold-boot verification pending)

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
not yet known whether `litewebappservice` reads the patched runtime copy or the
read-only package copy. **No cold boot has been done after this manifest edit.**
If the change works, TV Plus remains installed and should still launch
manually; it simply no longer opts into prelaunch. A TV Plus update can
overwrite the edited manifest.

The guaranteed fallback is to disable the app with `pkgcmd -D`; the owner
declined that because it also blocks manual launching (`pkgcmd -A` re-enables
it). Do not disable it without a fresh decision.

## Verify

- Both layers: `Boolean: False` for `autorun_tv_plus`, `Int32: 1` for
  `auto_start`; `/opt/usr/apps/tvplus_autorun_enable` absent.
- `/opt/usr/apps/bstr_tvplus_mode` absent; `bstr_csfs_mode` present.
- After a mains cold boot, no process whose executable is under
  `/opt/usr/apps/HEPsqFNie0` should exist, and the current fullscreen app
  should be `com.samsung.tv.csfs`.
- Check the first seconds after boot, not minutes later: on a failed cold boot
  TV Plus was already started well before `tv_health` or the root channel
  appeared.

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
