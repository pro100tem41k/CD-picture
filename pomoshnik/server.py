#!/usr/bin/env python3
"""CD Risunok helper: lets CD Risunok.html read the optical drive. READ-ONLY.

Runs on http://127.0.0.1:8743 (this computer only). Every drive command goes through
discprobe-spt, which refuses anything but read commands and refuses data-out transfers
before they reach the drive, so this program cannot write to a disc.

Built on discprobe-macos (NaiveTomcat) and disc-probe (Ashley-QwQ), GPL-3.0-or-later.
This file is GPL-3.0-or-later as well; see LICENSE.
"""
from __future__ import annotations

import hashlib
import http.server
import json
import math
import os
import re
import subprocess
import sys
import threading
import time
import traceback
import unicodedata
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("DISCPROBE_SPT", os.path.join(HERE, "discprobe-spt"))

import discprobe.timing as timing  # noqa: E402
# The USB SuperDrive answers from its cache in ~3.3 ms, above discprobe's 3 ms limit,
# so it would wrongly time cache hits. 10 ms makes it read past the cache (FUA).
timing.CACHE_HIT_US = 10000.0
from discprobe import geo, info, macscsi, mmc  # noqa: E402
from discprobe.calib import _dtheta  # noqa: E402

PORT = 8743
VERSION = 2
FRAME_BITS, FRAMES, TAIL = 588, 98, 108
CD_BITS = FRAME_BITS * FRAMES
BIT_MM = 1200.0 / 4321800.0          # channel bit length, mm (1.2 m/s at 4.3218 MHz)
LOCK = threading.Lock()
JOB: dict = {"state": "idle"}


# ---------------------------------------------------------------- drive helpers

def drive_name() -> str:
    drives = macscsi.list_optical_drives()
    if not drives:
        raise RuntimeError("NO_DRIVE")
    return drives[0]["name"]


def unmount(name: str) -> None:
    # The helper needs the drive to itself; this only detaches the disc from Finder.
    subprocess.run(["/usr/sbin/diskutil", "unmountDisk", "/dev/" + name], capture_output=True)


def remount(name: str) -> None:
    """Give the disc back to Finder. The drive takes a few seconds after release."""
    def work():
        for _ in range(10):
            time.sleep(2.0)
            r = subprocess.run(["/usr/sbin/diskutil", "mountDisk", "/dev/" + name], capture_output=True, text=True)
            if r.returncode == 0:
                return
    threading.Thread(target=work, daemon=True).start()


def open_drive():
    name = drive_name()
    unmount(name)
    time.sleep(1.0)
    last = None
    for _ in range(3):
        try:
            dev = macscsi.open_device(name)
            info._run(dev, "TUR", mmc.test_unit_ready(), 0)
            return name, dev
        except OSError as e:   # the drive can take a moment after the disc is detached
            last = e
            time.sleep(1.5)
    raise RuntimeError(f"DRIVE_BUSY: {last}")


def read_info(dev) -> dict:
    run = info._run
    r = {
        "inquiry": run(dev, "INQUIRY", mmc.inquiry(), 96, mmc.parse_inquiry),
        "configuration": run(dev, "GET CONFIGURATION", mmc.get_configuration(), 4096, mmc.parse_configuration),
        "disc": run(dev, "READ DISC INFORMATION", mmc.read_disc_information(), 34, mmc.parse_disc_information),
        "capacity": run(dev, "READ CAPACITY", mmc.read_capacity(), 8, mmc.parse_capacity),
        "toc": run(dev, "READ TOC", mmc.read_toc(0), 2048, mmc.parse_toc),
        "atip": run(dev, "READ ATIP", mmc.read_toc(4, msf=True), 2048, mmc.parse_atip),
    }
    p = {k: v.get("parsed") or {} for k, v in r.items()}
    inq, cfg, disc, cap, toc, atip = (p[k] for k in ("inquiry", "configuration", "disc", "capacity", "toc", "atip"))
    tracks = [t for t in toc.get("tracks", []) if 1 <= (t.get("track") or 0) <= 99]
    leadout = [t for t in toc.get("tracks", []) if t.get("track") == 0xAA]
    last_lba = cap.get("last_lba")
    if last_lba is None and leadout:
        last_lba = leadout[0]["start_lba"] - 1
    return {
        "drive": " ".join(x for x in (inq.get("vendor"), inq.get("product"), inq.get("revision")) if x),
        "profile": cfg.get("current_profile_name"),
        "profile_code": cfg.get("current_profile"),
        "disc_status": disc.get("disc_status"),
        "erasable": disc.get("erasable"),
        "last_lba": last_lba,
        "recorded_mb": round((last_lba + 1) * 2048 / 1048576, 1) if last_lba else 0,
        "tracks": [{"n": t.get("track"), "data": t.get("data"), "start": t.get("start_lba")} for t in tracks],
        "audio": bool(tracks) and not tracks[0].get("data"),
        "atip": {"type": atip.get("disc_type"), "code": atip.get("leadin_start_msf"),
                 "sectors": atip.get("last_leadout_start_lba")} if atip else None,
        "no_disc": r["capacity"].get("sense", "").startswith("2/3A") if r["capacity"].get("sense") else False,
    }


# ---------------------------------------------------------------- the ladder for CD

class Stop(Exception):
    pass


class CdLadder(geo.Ladder):
    """geo.Ladder with CD sector positions (upstream disc-probe cd.read_end_bits).

    Data CD: a read of sector L completes at channel bit ((L+1)*98 + 108)*588 from LBA 0
    (its last CIRC frame). Audio CD: at (L+1)*98*588 (upstream's audio origin, offset 0).
    """
    audio = False
    cancel = False

    def _tail(self):
        return 0 if self.audio else TAIL * FRAME_BITS

    def _n_end(self, lba):
        return float((lba + 1) * CD_BITS + self._tail())

    def _lba_at_turns(self, turns):
        th = geo.theta(self.n_ref, self.u, self.v) + 2 * math.pi * turns
        s = self.u + self.v * th / (2 * math.pi)
        n = math.pi * (s * s - self.u * self.u) / self.v
        return int((n - self._tail()) // CD_BITS) - 1

    def _allowed(self, lba):
        best = None
        for a, b in self.ranges:
            x = min(max(lba, a), b - 1)
            if best is None or abs(x - lba) < abs(best - lba):
                best = x
        return best

    def _candidates(self):
        lo = min(a for a, _ in self.ranges)
        hi = max(b for _, b in self.ranges)
        grid = [int(lo + (hi - 1 - lo) * i / 39) for i in range(40)]
        turns = [s * 2 ** k for k in range(0, 18) for s in (1, -1)]
        out = set()
        for lba in grid + [self._lba_at_turns(t) for t in turns]:
            x = self._allowed(int(lba))
            if x is not None and abs(x - self.ref) >= 16:
                out.add(x)
        return sorted(out)

    def measure(self, lba):
        if self.cancel:
            raise Stop()
        return super().measure(lba)


def angle_sigma(lad, r1, r2) -> float:
    """1-sigma error of the angle between radii r1 and r2 (mm), degrees."""
    u, v = lad.u, lad.v
    n = lambda r: math.pi * ((r / BIT_MM) ** 2 - u * u) / v
    a, b = _dtheta(n(r2), u, v), _dtheta(n(r1), u, v)
    g = [a[0] - b[0], a[1] - b[1]]
    c = lad.cov
    q = sum(g[i] * c[i][j] * g[j] for i in range(2) for j in range(2))
    return math.degrees(math.sqrt(max(q, 0.0)))


def measure_job(reps: int, max_targets: int) -> None:
    name = dev = None
    try:
        JOB["stage"] = "Открываю привод"
        name, dev = open_drive()
        disc = read_info(dev)
        JOB["disc"] = disc
        if not disc["last_lba"] or disc["last_lba"] < 20000:
            raise RuntimeError("NOT_RECORDED")
        # A third near rung (8 turns) pins the rate before the ladder reaches out; the loose
        # prior (25.1 mm, 1.495 um) covers Ritek-type (24.9 mm) and CMC-type (25.3 mm) blanks.
        geo.FIRST_TURNS = (1.5, 4.0, 8.0)
        last = disc["last_lba"]
        # On a whole-turn error, start again from another reference point with more reads
        # (upstream disc-probe does the same: TURN_RETRY_FRACTIONS).
        tries = [(None, reps), (0.435, reps + 8), (0.30, reps + 8)]
        res = None
        for k, (frac, rp) in enumerate(tries):
            ref = int(last * frac) if frac else None
            lad = CdLadder(dev, r0_mm=25.1, pitch_um=1.495, bit_nm=BIT_MM * 1e6, reps=rp,
                           max_targets=max_targets, speed_kbs=None, ref_lba=ref,
                           log=lambda s: JOB["log"].append(str(s)))
            lad.audio = disc["audio"]
            JOB["ladder"] = lad
            JOB["attempt"] = k + 1
            JOB["stage"] = "Измеряю" if k == 0 else f"Измеряю заново (попытка {k + 1} из {len(tries)})"
            try:
                res = lad.run()
                break
            except RuntimeError as e:
                if "whole-turn" not in str(e) or k == len(tries) - 1:
                    raise
                JOB["log"].append(f"retry: {e}")
        u, v = res["u"], res["v"]
        dtr = 2 * math.pi * v * 24 / 588
        tr0 = 2 * math.pi * u * 24 / 588 + dtr / 2
        span = res["measured_span_mm"]
        JOB["result"] = {
            "tr0": tr0, "dtr": dtr,
            "r0_mm": res["r0_mm_at_bit"], "pitch_um": res["pitch_um_at_bit"],
            "chi2": res["chi2_per_dof"], "rms_deg": res["residual_rms_deg"],
            "span_mm": span, "rungs": len(lad.targets),
            "sigma_span_deg": res["angle_sigma_measured_span_deg"],
            "sigma_ring_deg": angle_sigma(lad, 45.0, 58.0),
            "sigma_edge_deg": angle_sigma(lad, span[0], 58.0),
            "rpm": 60000.0 / res["period_ms"], "audio": lad.audio,
        }
        JOB["state"] = "done"
    except Stop:
        JOB["state"], JOB["error"] = "error", "STOPPED"
    except Exception as e:  # report every failure to the page
        JOB["state"], JOB["error"] = "error", str(e)
        JOB["trace"] = traceback.format_exc()[-2000:]
    finally:
        try:
            if dev is not None:
                dev.close()
        finally:
            if name:
                time.sleep(1.0)
                remount(name)
        JOB.pop("ladder", None) if JOB.get("state") != "running" else None


def mount_point(name: str) -> str | None:
    """Where Finder mounted the disc in this drive (first volume), or None."""
    out = subprocess.run(["/sbin/mount"], capture_output=True, text=True).stdout
    for line in out.splitlines():
        m = re.match(r"^/dev/(disk\d+)(s\d+)* on (.+) \(", line)
        if m and m.group(1) == name:
            return m.group(3)
    return None


def verify_files() -> dict:
    """Size and SHA-256 of every file on the mounted disc. Reads files only."""
    name = drive_name()
    mp = mount_point(name)
    if not mp:
        raise RuntimeError("NO_MOUNT")
    files = []
    for root, dirs, names in os.walk(mp):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for fn in sorted(names):
            if fn.startswith("."):
                continue
            p = os.path.join(root, fn)
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            rel = unicodedata.normalize("NFC", os.path.relpath(p, mp).replace(os.sep, "/"))
            files.append({"path": rel, "size": os.path.getsize(p), "sha256": h.hexdigest()})
    return {"volume": os.path.basename(mp), "files": files}


def job_view() -> dict:
    j = {k: v for k, v in JOB.items() if k not in ("ladder",)}
    lad = JOB.get("ladder")
    if lad is not None:
        j["rungs"] = len(lad.targets)
        j["max_rungs"] = lad.max_targets
    j["log"] = JOB.get("log", [])[-8:]
    return j


# ---------------------------------------------------------------- HTTP

ALLOWED_ORIGINS = ("null", f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}")


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "CDRisunokHelper/1"

    def log_message(self, fmt, *args):
        pass

    def _origin_ok(self):
        o = self.headers.get("Origin")
        return o is None or o in ALLOWED_ORIGINS or o.startswith("file://")

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        o = self.headers.get("Origin")
        if o and self._origin_ok():
            self.send_header("Access-Control-Allow-Origin", o)
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        if not self._origin_ok():
            return self._send(403, {"error": "origin"})
        self.send_response(204)
        o = self.headers.get("Origin")
        if o:
            self.send_header("Access-Control-Allow-Origin", o)
        self.send_header("Access-Control-Allow-Methods", "GET")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.end_headers()

    def do_GET(self):
        if not self._origin_ok():     # other web sites may not use the helper
            return self._send(403, {"error": "origin"})
        url = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(url.query)
        try:
            if url.path in ("/", "/index.html"):
                page = os.path.join(HERE, "index.html")
                if os.path.exists(page):
                    with open(page, "rb") as f:
                        return self._send(200, f.read(), "text/html; charset=utf-8")
                return self._send(404, {"error": "no page"})
            if url.path == "/api/status":
                return self._send(200, {"ok": True, "version": VERSION, "job": JOB.get("state")})
            if url.path == "/api/info":
                with LOCK:
                    if JOB.get("state") == "running":
                        return self._send(409, {"error": "BUSY"})
                    name = dev = None
                    try:
                        name, dev = open_drive()
                        return self._send(200, read_info(dev))
                    finally:
                        if dev is not None:
                            dev.close()
                        if name:
                            time.sleep(0.5)
                            remount(name)
            if url.path == "/api/measure":
                with LOCK:
                    if JOB.get("state") == "running":
                        return self._send(409, {"error": "BUSY"})
                    reps = max(12, min(40, int(q.get("reps", ["24"])[0])))
                    rungs = max(8, min(30, int(q.get("rungs", ["22"])[0])))
                    JOB.clear()
                    JOB.update(state="running", log=[], started=time.time(), stage="Запуск")
                    threading.Thread(target=measure_job, args=(reps, rungs), daemon=True).start()
                return self._send(200, {"started": True})
            if url.path == "/api/verify":
                with LOCK:
                    if JOB.get("state") == "running":
                        return self._send(409, {"error": "BUSY"})
                    try:
                        return self._send(200, verify_files())
                    except RuntimeError as e:
                        return self._send(404 if str(e) == "NO_MOUNT" else 500, {"error": str(e)})
            if url.path == "/api/job":
                return self._send(200, job_view())
            if url.path == "/api/stop":
                lad = JOB.get("ladder")
                if lad is not None:
                    lad.cancel = True
                return self._send(200, {"stopping": True})
            return self._send(404, {"error": "not found"})
        except Exception as e:
            return self._send(500, {"error": str(e)})


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Помощник CD Risunok работает / CD Risunok helper is running: http://127.0.0.1:{PORT}")
    print("Только чтение диска. Чтобы выключить, закрой окно или нажми Ctrl+C. / Read-only. Close this window or press Ctrl+C to stop.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
