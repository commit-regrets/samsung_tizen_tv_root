"""Cross-check the measured constants shared by the four implementations.

    python tools/test_constants.py

The exploit is driven by the same numbers in four places that no other test
compares:

  payload/Program.cs   the boot payload (what actually runs on the TV)
  tools/sim_rpc.py     the offline twin used to test logic changes
  tools/kernel_root.py the browser-lane end-game
  tools/physmap.py     the RPC client (init task offset, RAM bounds)
  tools/physrpc.S      the ARM stub (device node, buffer clamps)

A drift here is silent: the simulator goes green while the TV refuses to root,
or the client reads the wrong frame.  This layer greps the sources and fails on
any disagreement.  It caught two real divergences when it was added (v39):
SaneCred's gid bound in the sim, and physmap's missing DATA_SHIFT.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROG = ROOT / "payload" / "Program.cs"
STUB = HERE / "physrpc.S"
SIM = HERE / "sim_rpc.py"
KROOT = HERE / "kernel_root.py"
PHYSMAP = HERE / "physmap.py"
DEPLOY = ROOT / "server" / "deploy.sh"
RECOVER = ROOT / "server" / "recover.sh"
PS1 = ROOT / "root.ps1"

FAILS = 0


def check(name, ok, note=""):
    global FAILS
    print(("PASS" if ok else "FAIL"), name, ("- " + note if note else ""), flush=True)
    if not ok:
        FAILS += 1


def grab(text, pattern, conv=int, default=None):
    m = re.search(pattern, text, re.M)
    return conv(m.group(1), 0) if m else default


def main() -> int:
    prog = PROG.read_text(encoding="utf-8")
    sim = SIM.read_text(encoding="utf-8")
    kroot = KROOT.read_text(encoding="utf-8")
    physmap = PHYSMAP.read_text(encoding="utf-8")
    stub = STUB.read_text(encoding="ascii")
    deploy = DEPLOY.read_text(encoding="utf-8")
    recover = RECOVER.read_text(encoding="utf-8")
    ps1 = PS1.read_text(encoding="utf-8")
    server = (ROOT / "server" / "server.py").read_text(encoding="utf-8")
    run_root = (HERE / "run_root.py").read_text(encoding="utf-8")
    auto_root = (HERE / "auto_root.py").read_text(encoding="utf-8")
    write_root = (HERE / "write_root.py").read_text(encoding="utf-8")
    uninstall = (ROOT / "server" / "uninstall.sh").read_text(encoding="utf-8")

    # --- the payload's own offsets -----------------------------------------
    want = {
        "PHYS_OFF": 0xA0000000, "O_COMM": 0x400, "O_CRED": 0x3F8,
        "O_REAL": 0x3F4, "O_CHILDREN": 0x2F8, "O_SIBLING": 0x300,
        "O_PID": 0x2E8, "O_TGID": 0x2EC,
        "SlotStride": 0x8000, "SlotCount": 2048,
    }
    for name, val in want.items():
        got = grab(prog, rf"const int {name}\s*=\s*(0x[0-9A-Fa-f]+|\d+)")
        if got is None:
            got = grab(prog, rf"const uint {name}\s*=\s*(0x[0-9A-Fa-f]+|\d+)")
        check(f"Program.cs {name} == {val:#x}", got == val, f"got {got}")

    # --- the simulator mirrors the payload ---------------------------------
    sim_want = {"O_TASKS": 0x23C, "O_REAL_PARENT": 0x2F0, "O_PARENT": 0x2F4,
                "O_REAL_CRED": 0x3F4, "O_CRED": 0x3F8, "O_COMM": 0x400,
                "O_CHILDREN": 0x2F8, "O_SIBLING": 0x300,
                "O_PID": 0x2E8, "O_TGID": 0x2EC,
                "PHYS_OFF": 0xA0000000}
    for name, val in sim_want.items():
        got = grab(sim, rf"^{name}\s*=\s*(0x[0-9A-Fa-f]+|\d+)")
        check(f"sim_rpc {name} == {val:#x}", got == val, f"got {got}")
    check("sim_rpc sweep band == proven RAM (0x20000000-0x40000000)",
          grab(sim, r"^SWEEP_LO\s*=\s*(0x[0-9A-Fa-f]+)") == 0x20000000
          and grab(sim, r"^SWEEP_HI\s*=\s*(0x[0-9A-Fa-f]+)") == 0x40000000)
    sim_span = grab(sim, r"^PROBE_SPAN_PAGES\s*=\s*(\d+)")
    prog_span = grab(prog, r"const int SpanPages\s*=\s*(\d+)")
    check("sim_rpc probe span mirrors SpanPages",
          sim_span is not None and sim_span == prog_span,
          f"sim={sim_span} payload={prog_span}")
    check("sim_rpc CAP_FULL == payload caps (0x3fffffffff)",
          grab(sim, r"^CAP_FULL\s*=\s*(0x[0-9A-Fa-f]+)") == 0x3FFFFFFFFF)

    # --- limits the tests pin ----------------------------------------------
    check("payload MaxPatched == 8",
          grab(prog, r"const int MaxPatched\s*=\s*(\d+)") == 8)
    check("payload MaxSteps == 256",
          grab(prog, r"const int MaxSteps\s*=\s*(\d+)") == 256)
    check("payload probe budget == 2500 ms",
          grab(prog, r"const int BudgetMs\s*=\s*(\d+)") == 2500)
    check("payload Run timeout == 120 s",
          grab(prog, r"const int RunTimeoutMs\s*=\s*(\d+)") == 120000)
    check("payload fast rounds == {0,0,5000,5000}",
          "new int[] { 0, 0, 5000, 5000 }" in prog)
    check("payload allows four fast attempts",
          "attempt <= 4" in prog)

    # --- v42: the mask policy paths must agree across the three places that
    # name them (payload reads, deploy installs, uninstall removes) -----------
    deploy_sh = (ROOT / "server" / "deploy.sh").read_text(encoding="utf-8")
    uninstall_sh = (ROOT / "server" / "uninstall.sh").read_text(encoding="utf-8")
    for f in ("debloat-masks.txt", "debloat-kill.txt"):
        path = "/opt/usr/data/" + f
        check(f"v42 policy {f}: payload, deploy and uninstall agree",
              f'"{path}"' in prog and f in deploy_sh and path in uninstall_sh,
              f"prog={path in prog} deploy={f in deploy_sh} "
              f"uninstall={path in uninstall_sh}")
    check("v42 refuses a policy path under the browser-writable share/",
          "share" not in re.search(r'const string MaskList\s*=\s*"([^"]+)"', prog).group(1))

    # --- v47: the mask dump must ask for full unit names --------------------
    # list-units clips the UNIT column at the terminal width without --full, and
    # a clipped name can never match the policy list - the loop check would then
    # report a clean 0 while a listed unit was restarting (the same bug fixed in
    # mask.sh on 2026-11-01; the payload had the identical line).
    dump_cmd = re.search(r'const string ListUnitsCmd\s*=\s*"([^"]+)"', prog)
    mask_sh = (ROOT / "debloat" / "tools" / "mask.sh").read_text(encoding="utf-8")
    check("v47 payload list-units dump passes --full",
          dump_cmd is not None and "--full" in dump_cmd.group(1),
          dump_cmd.group(1) if dump_cmd else "ListUnitsCmd not found")
    check("v47 mask.sh and the payload dump agree on --full",
          "--full" in mask_sh,
          "mask.sh lost --full")

    # --- v49: the app-repair step must agree across the payload, deploy.sh,
    # server.py, apply.sh and restore.sh.  One missing name disables the repair
    # silently (the beacon says "skip", never "fail"), so lock the wiring. -----
    apply_sh = (ROOT / "debloat" / "tools" / "apply.sh").read_text(encoding="utf-8")
    restore_sh = (ROOT / "debloat" / "tools" / "restore.sh").read_text(encoding="utf-8")
    sentinels = ROOT / "debloat" / "sentinels.txt"
    for f in ("debloat-apps.txt", "debloat-sentinels.txt"):
        path = "/opt/usr/data/" + f
        check(f"v49 policy {f}: payload, deploy and server agree",
              f'"{path}"' in prog and f in deploy_sh and f in server,
              f"prog={path in prog} deploy={f in deploy_sh} server={f in server}")
    check("v49 app list is generated from the registry ledger",
          "registry.tsv" in server and '"/debloat-apps.txt"' in server)
    check("v49 armed marker: apply arms it, restore disarms it, payload reads it",
          "debloat-enforce" in apply_sh and "debloat-enforce" in restore_sh
          and '"/opt/usr/data/debloat-enforce"' in prog)
    check("v49 payload gates on the marker before touching rows",
          re.search(r"if \(!File\.Exists\(EnforceFile\)\)", prog) is not None)
    check("v49 payload DB read has a lock timeout (cold boot can hold it)",
          ".timeout 5000" in prog)
    check("v49 payload never writes the package DB (read-only repair)",
          re.search(r"update\s+package_app_info", prog, re.I) is None)
    check("v49 sentinel map has the canalysis/pisa rules",
          sentinels.is_file()
          and "canalysis-daemon" in sentinels.read_text(encoding="utf-8")
          and "pisa-service" in sentinels.read_text(encoding="utf-8"))
    # v49.1 (independent-review fixes): a missing sqlite3 must not read as
    # "all rows absent"; stopped must count only units that were up; disabled
    # must come from a re-read of the rows, never pkgcmd's exit code.
    check("v49 DB failure catches a missing sqlite3 (never absent=n)",
          '"not found"' in prog and '"No such file"' in prog)
    check("v49 stopped counts only units that were active",
          "systemctl is-active --quiet" in prog)
    check("v49 disabled is re-read from the DB (not pkgcmd exit codes)",
          prog.count("Run(query)") >= 2)
    check("v49 uninstall removes the marker and all four policy files",
          "debloat-enforce" in uninstall_sh and "debloat-apps.txt" in uninstall_sh
          and "debloat-sentinels.txt" in uninstall_sh)

    # --- kernel_root / physmap offsets -------------------------------------
    check("kernel_root O_COMM/O_CRED/O_REAL match the payload",
          grab(kroot, r"^O_COMM\s*=\s*(0x[0-9A-Fa-f]+)") == 0x400
          and grab(kroot, r"^O_CRED\s*=\s*(0x[0-9A-Fa-f]+)") == 0x3F8
          and grab(kroot, r"^O_REAL\s*=\s*(0x[0-9A-Fa-f]+)") == 0x3F4)
    check("kernel_root DATA_SHIFT matches the payload's measured shift",
          grab(kroot, r"^DATA_SHIFT\s*=\s*(0x[0-9A-Fa-f]+)") == 0x12000)
    check("physmap OFF_INIT_TASK includes DATA_SHIFT (the root2 bug)",
          "0x93D180 + DATA_SHIFT" in physmap)
    check("physmap RAM default bound is the proven band",
          'TVPHYS_HI", hex(0x40000000)' in physmap)
    check("physmap patch_cred keeps the owner-uid gate",
          "if ids[0] != OWNER_UID" in physmap)

    # --- stub vs payload device nodes --------------------------------------
    stub_node = re.search(r'path:\s*\.ascii "([^"]+)"', stub)
    node = stub_node.group(1).replace("\\0", "") if stub_node else "?"
    check("stub opens /dev/video30 (the documented browser node)",
          node == "/dev/video30", node)
    for n in ("/dev/video40", "/dev/video30", "/dev/video60"):
        check(f"payload node list contains {n}", n in prog)
    check("stub NUL-terminates the op7 command buffer", "NUL after the received" in stub)
    check("stub NUL-terminates the op8 path buffer", "NUL-terminate: open() needs" in stub)

    # --- browser page vs the blob ------------------------------------------
    page = (ROOT / "server" / "payloads" / "browser_payload.js").read_text(
        encoding="utf-8", errors="replace")
    blob = (HERE / "physrpc_shellcode.bin").read_bytes()
    path_at = blob.find(b"/dev/video30")
    sa = blob[path_at - 0x10:path_at - 0x08] if path_at > 0x10 else b""
    m = re.search(r"const pat = \[([^\]]+)\]", page)
    js_pat = bytes(int(x, 16) for x in re.findall(r"0x([0-9a-fA-F]{2})", m.group(1))) if m else b""
    check("page callback pattern == blob sockaddr bytes",
          sa and js_pat == sa, f"blob={sa.hex()} js={js_pat.hex()}")
    check("page patches the callback PORT, not just the IP",
          "arr[i + 2] = (port >> 8) & 0xff" in page)
    check("page aborts when served by hostname", "page served as hostname" in page)
    check("page forwards console output to /save", "b.value += s" in page)
    check("page aborts throw (index.html reports THREW)",
          "throw new Error(\"abort: \" + why)" in page)
    probe = (ROOT / "server" / "probe.html").read_text(encoding="utf-8", errors="replace")
    check("probe.html GC module is well-formed (struct{ i32 })",
          "1, 5, 1, 0x5f, 1, 0x7f, 0" in probe)
    check("probe.html no longer probes WebAssembly.gc", 'feature("gc")' not in probe)
    index = (ROOT / "server" / "index.html").read_text(encoding="utf-8", errors="replace")
    check("index.html retries a failed script load", "RETRY " in index and "retry=" in index)

    # --- v39.1 follow-up guards -------------------------------------------
    check("payload retries the same node on EBUSY (advances only when absent)",
          "busy, retrying this node" in prog and "ENOENT" in prog
          and "ENODEV" in prog)
    check("payload node order starts with video40",
          prog.find('"/dev/video40"') < prog.find('"/dev/video30"')
          < prog.find('"/dev/video60"'))
    check("payload node beacon is state-change + 30 s, not per attempt",
          "still errno=" in prog and "lastWaitBeacon" in prog)
    check("physmap separates the ids write from patch_cred",
          "def patch_ids(" in physmap and "if not patch_ids(" in physmap)
    check("kernel_root writes caps only after a 5001 ids write",
          "T.patch_ids" in kroot)
    check("root_via_fork does not EXEC on the already-uid-0 path",
          "not sending EXEC" in kroot)
    check("legacy root() refuses the already-uid-0 path too (no EXEC)",
          kroot.count("not sending EXEC") >= 2)
    check("a created-but-unfound landmark is not re-forked",
          "not forking a second landmark" in kroot)
    check("recover.sh rewrites WANT and SIZE as well as H",
          "WANT=$want" in recover and "SIZE_WANT=$size" in recover)
    check("v43: the payload tags itself and the landmark per run (pid in hex)",
          'TagFor("PHYSRPT"' in prog and 'TagFor("PHYRFORK"' in prog
          and 'WriteTag(childName, "PHYRFORK"' in prog)
    check("v43/v44: a cred is patched only when cred == real_cred",
          "SameCredPair" in prog
          and prog.count("SameCredPair(") >= 3)
    check("high-scan skips the child's own cred object",
          "childCredPhys" in prog and "child_cred_phys" in sim)

    # --- v44: the v43 accept rules were too coarse -------------------------
    # v43 folded "the page did not read" and "it read a different pid" into -1,
    # so a freed landmark whose pid/tgid read ZERO took the legacy parent-uid
    # latch; and both `ours` and `self` were assigned unconditionally, so a
    # weaker accept later in the prev-chain replaced an exact one.
    check("v44: TaskPid is tri-state (read failure vs readable-but-not-ours)",
          "enum PidRead { Unreadable, Ours, NotOurs }" in prog
          and "catch { return PidRead.Unreadable; }" in prog
          and "return (int)w == want ? PidRead.Ours : PidRead.NotOurs;" in prog)
    check("v44: a readable pid of 0 / a mismatch is refused, not latched",
          "if (w == 0 || w != g || w > 0x7FFFFFFF) return PidRead.NotOurs;" in prog
          and "else if (pr == PidRead.NotOurs)" in prog
          and "staleTags++;" in prog)
    check("v44: accepts are ranked, only a strictly better rank overwrites",
          "int oursRank = 0, selfRank = 0;" in prog
          and "if (rank > oursRank)" in prog
          and "if (selfRank < 3)" in prog)
    check("v44: staleTags resets per poll like seenFork/skipOrphan",
          "seenFork = 0; skipOrphan = 0; staleTags = 0;" in prog)
    check("v44: the high-scan NUL check follows the per-run tag, not a fixed +8",
          "hitPa + (uint)commPat.Length" in prog
          and "if (ReadPhys((uint)hitPa + 8" not in prog)
    check("v44: payload TagFor and the sim probe tag both use uppercase hex",
          'return prefix + pid.ToString("X");' in prog
          and 'format(PROBE_PID, "X")' in sim)
    # --- v45: a rootless LONG-mode pass exits for a fresh process ----------
    check("v45: long mode exits for a fresh process, capped per boot",
          'const string LongFile = "/tmp/.dsh_long";' in prog
          and "const int LongExitMax = 3;" in prog
          and 'Beacon("long-exit attempt="' in prog
          and "if (longExits < LongExitMax)" in prog)
    check("v45: the exit releases the device and children first",
          prog.index('Beacon("long-exit attempt="')
          > prog.index("if (longExits < LongExitMax)")
          and "CloseDevice();" in prog[prog.index("if (longExits < LongExitMax)"):
                                         prog.index('Beacon("long-exit attempt="')])
    # --- v48: retry counters are written, read back, and a failed LONG write
    #     must not exit (2026-11-04: the count is only a cap if it persisted) --
    check("v48: both retry counters go through the read-back helper",
          "static bool WriteCounter(string path, int value)" in prog
          and "WriteCounter(TryFile, attempt)" in prog
          and "WriteCounter(LongFile, longExits + 1)" in prog
          and "File.WriteAllText(TryFile" not in prog
          and "File.WriteAllText(LongFile" not in prog)
    check("v48: a failed fast-counter write forces long mode (no fast loop)",
          "if (!WriteCounter(TryFile, attempt) && attempt <= 4)" in prog
          and "attempt = 5;" in prog)
    check("v48: a failed long-counter write suppresses the exit",
          'if (WriteCounter(LongFile, longExits + 1))' in prog
          and 'Beacon("long-exit suppressed (counter write failed)")' in prog
          and 'Beacon("counter-write-failed file="' in prog)
    check("sim_rpc mirrors the v44 tri-state pid read",
          "PID_UNREADABLE = 0" in sim and "def task_pid" in sim
          and "if w == 0 or w != g or w > 0x7FFFFFFF:" in sim
          and "stale += 1" in sim)
    check("sim_rpc hunt keeps only a strictly better accept (v44 rank)",
          "if rank > ours_rank:" in sim and "if r > rank:" in sim)
    check("sim_rpc mirrors the v44 ranked self selection",
          "def hunt_self" in sim and "self_tag" in sim)
    check("sim_rpc probe comm is a real per-run tag, not the 8-byte constant",
          'PROBE_COMM = b"PHYSRPT" + format(PROBE_PID, "X").encode()' in sim
          and "hit_pa + len(comm_pat)" in sim
          and 'PROBE_COMM = b"PHYSRPT1"' not in sim)

    # --- v39.2 hardening tokens (review 2026-10-26, third pass) ------------
    check("stub op8 checks write(2) through write_full",
          "write_full:" in stub and "bl      write_full" in stub)
    cmd_cap = grab(stub, r"movw\s+r2, #(\d+)\s+@ cmdbuf")
    path_cap = grab(stub, r"movw\s+r2, #(\d+)\s+@ pathbuf")
    check("stub cmdbuf cap == 511 (508-byte command + NUL)",
          cmd_cap == 511, f"got {cmd_cap}")
    check("stub pathbuf cap == 255", path_cap == 255, f"got {path_cap}")
    check("run_root refuses commands over 508 B", "> 508" in run_root)
    check("auto_root refuses buffers over 511 B", "> 511" in auto_root)
    check("write_root refuses paths over 255 B", "> 255" in write_root)
    check("payload caps the Run() redirect file (ulimit -f)",
          "ulimit -f 2048" in prog)
    check("payload's first still-waiting beacon is at 30 s",
          "long lastWaitBeacon = 0" in prog)
    check("payload names the actual node on a failed reopen",
          'fail reopen " + _node' in prog)
    check("server bounds every post-peek read", "conn.settimeout(2.0)" in server)
    check("server keeps output_dropped on shell connect",
          "output_dropped += len(output)" in server)
    check("server refuses a different peer while a shell is attached",
          "a shell from" in server and "is already" in server)
    check("server accepts RSET split across TCP segments",
          'b"RSET".startswith(head)' in server)
    check("server rotates beacons.log", "beacons.log.1" in server)
    check("server only aims tv_sock at op5/op7", "in (5, 7)" in server)
    check("server renders only the deploy assignment lines",
          'r"(?m)^H=@HOST@$"' in server and 'r"(?m)^WANT=@WANT@$"' in server)
    page = (ROOT / "server" / "payloads" / "browser_payload.js").read_text(
        encoding="utf-8")
    check("page announces the stub token in wire byte order",
          "[arr[at], arr[at + 1], arr[at + 2], arr[at + 3]]" in page
          and ('"00000000" + tok.toString(16)') not in page,
          "big-endian announce vs little-endian stub bytes (2026-10-27)")

    check("deploy.sh keeps its literal NEED_RENDER guard",
          "*@HOST@*|*@WANT@*|*@BEACON_TOKEN@*)" in deploy)

    # --- v41 beacon token (shell-slot gate on DSHROOT) ----------------------
    check("payload reads the deploy-rendered beacon token",
          'TokenFile = Share + "/rootchan.token"' in prog
          and '"DSHROOT tok=" + tok' in prog)
    check("deploy.sh renders the beacon token and validates it",
          "TOKEN=@BEACON_TOKEN@" in deploy and "rootchan.token" in deploy
          and "BAD_TOKEN" in deploy)
    check("server renders, stores and gates on the beacon token",
          "TOKEN=@BEACON_TOKEN@$" in server and "BEACON_TOKENS" in server
          and "secrets.token_hex(4)" in server
          and "_beacon_token_status(tok)" in server and "NOT admitted" in server)
    # 2026-11-14 review: a rotation must REVOKE, not just age out.  Lock the
    # denylist file, the status helper and its precedence over the used set.
    check("server revokes retired beacon tokens (rotation revokes)",
          "BEACON_TOKENS_REVOKED" in server
          and "beacon-tokens.revoked" in server
          and 'return "revoked"' in server)
    check("uninstall removes the beacon token file",
          '"$S/rootchan.token"' in uninstall)
    # --- v46 artifact md5 beacon (stale-process proof) ----------------------
    check("payload reads the deploy-rendered artifact md5 and beacons it",
          'ArtFile = Share + "/rootchan.art"' in prog
          and 'ArtSuffix()' in prog and '" art=" + a' in prog)
    check("deploy.sh writes rootchan.art AFTER the installed-file md5 verify",
          'printf \'%s\\n\' "$WANT" > "$S/rootchan.art"' in deploy
          and deploy.index("md5sum \"$D\" | grep")
          < deploy.index('printf \'%s\\n\' "$WANT" > "$S/rootchan.art"'))
    check("deploy.sh routes the restart subshell to restart.log, not /dev/null",
          "RESTART_LOG=$S/restart.log" in deploy
          and ') > "$S/restart.log" 2>&1 &' in deploy)
    check("uninstall removes rootchan.art and restart.log",
          '"$S/rootchan.art"' in uninstall and '"$S/restart.log"' in uninstall)
    check("the analyzer captures art= on start lines",
          "art=" in open(HERE / "beacons.py", encoding="utf-8").read())
    # --- v46.1: the two review fixes ---------------------------------------
    check("rollback removes only evidence THIS attempt wrote",
          'if [ "$ART_WRITTEN" = 1 ]' in deploy
          and 'if [ "$RESTART_ARMED" = 1 ]' in deploy
          and 'rm -f "$S/rootchan.art" "$S/restart.log"' not in deploy,
          "a failure before the marker write used to delete the previous "
          "deploy's accurate marker (2026-11-01 second review)")
    check("root.ps1 proves freshness with the deploy token AND the artifact",
          'TOKEN_FILE=([0-9a-fA-F]{8})' in ps1
          and 'ART_FILE=([0-9a-f]{32})' in ps1,
          "the md5 alone cannot tell a survivor from a relaunch when the same "
          "bits are redeployed")
    check("root.ps1 asks beacons.py for the newest launch instead of rescanning",
          "--newest-start" in ps1 and 'pid=\\d+ art=' not in ps1,
          "the v46 duplicate kept an older art when a newer launch had none")

    check("deploy.sh makes rootchan.host/allow readable by the pre-root payload",
          'chmod 644 "$A" "$HOSTF"' in deploy,
          "umask 077 + no chmod left them 0600 and every pre-root beacon was "
          "dropped (2026-10-31 review)")
    check("uninstall.sh takes the app label before writing bin/",
          'APP_LABEL=User::Pkg::com.samsung.tv.MultiControl-Service' in uninstall
          and '/proc/self/attr/current' in uninstall,
          "the browser-lane fallback cannot write bin/ without it")

    # --- deploy is a template (structural fix) -----------------------------
    check("deploy.sh H/WANT/SIZE come from the server",
          "H=@HOST@" in deploy and "WANT=@WANT@" in deploy
          and "SIZE_WANT=@SIZE@" in deploy)
    check("deploy.sh refuses an unrendered template", "NEED_RENDER" in deploy)
    check("deploy.sh has a rollback trap", "trap cleanup 0" in deploy and "ROLLBACK=1" in deploy)

    # --- recover.sh: rendered-template and Tizen-UEB regressions (2026-10-27) --
    check("recover.sh checks only assignment markers, not the guard line",
          "grep -Eq '^(H=@HOST@|WANT=@WANT@|SIZE_WANT=@SIZE@)$'" in recover
          and "grep -Eq '^(H=@HOST@|WANT=@WANT@|SIZE_WANT=@SIZE@|TOKEN=@BEACON_TOKEN@)$'" in recover
          and "@WANT@\\|@HOST@" not in recover,
          "substring grep misread every rendered deploy.sh as unrendered")
    check("recover.sh refuses an unrendered v41 token",
          "grep -Eq '^TOKEN=@BEACON_TOKEN@$'" in recover
          and "beacon token must come from server.py" in recover)
    check("recover.sh feeds deploy.sh through stdin (Tizen UEB)",
          '(cat "$SCRIPT_FILE" | sh)' in recover
          and 'sh "$SCRIPT_FILE"' not in recover,
          "UEB refuses to execute unsigned files in /tmp")
    check("auto_root can pass recover.sh its PC URL",
          "--script-args" in auto_root and "-s -- " in auto_root)

    # --- v50: generated busname units for masked services ------------------
    mask_sh = (ROOT / "debloat" / "tools" / "mask.sh").read_text(encoding="utf-8")
    check("v50 payload scans generator.late for masked-service busname units",
          'GeneratorLateDir = "/run/systemd/generator.late"' in prog
          and "GeneratedBusNamesFor" in prog and "*.busname" in prog)
    check("v50 payload stops and verifies generated busname units and beacons",
          'systemctl --no-block stop " + busList' in prog
          and 'systemctl is-active " + busList' in prog
          and '" busnames="' in prog)
    check("v50 mask.sh stops generated busname units too",
          "/run/systemd/generator.late/*.busname" in mask_sh
          and 'systemctl stop "$_bm_unit"' in mask_sh
          and "dbus-busnames:" in mask_sh)

    print()
    if FAILS:
        print(f"{FAILS} constant check(s) failed")
        return 1
    print("constant cross-check ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
