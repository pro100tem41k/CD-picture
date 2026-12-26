"""geo ladder for a burned Mode 1 data CD, on top of discprobe-macos (GPL-3.0, NaiveTomcat / Ashley-QwQ).

Only the geometry helpers change; every drive command is the same read as in `timing`.
CD position model from upstream disc-probe cd.read_end_bits: a READ of sector L completes at
channel bit ((L + 1) * 98 + 108) * 588 (its last CIRC frame), counted from LBA 0.

Usage: DP_REPO=<discprobe-macos> DISCPROBE_SPT=<helper> python3.12 -I geo_cd.py --drive disk4 [--reps 24]
"""
import argparse, json, math, os, sys, time

repo = os.environ["DP_REPO"]
sys.path.insert(0, repo)
import discprobe.timing as timing
timing.CACHE_HIT_US = float(os.environ.get("DP_CACHE_US", "10000"))  # SuperDrive cache hits take ~3.3 ms over USB
from discprobe import geo, macscsi

FRAME_BITS, FRAMES, TAIL = 588, 98, 108
CD_BITS = FRAME_BITS * FRAMES
BIT_NM = 1200e6 / 4321800  # 277.66 nm: 1.2 m/s at 4.3218 MHz (only scales mm, not angles)


class CdLadder(geo.Ladder):
    def _n_end(self, lba):
        return float(((lba + 1) * FRAMES + TAIL) * FRAME_BITS)

    def _lba_at_turns(self, turns):
        th = geo.theta(self.n_ref, self.u, self.v) + 2 * math.pi * turns
        s = self.u + self.v * th / (2 * math.pi)
        n = math.pi * (s * s - self.u * self.u) / self.v
        return int((n - TAIL * FRAME_BITS) // CD_BITS) - 1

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--drive", required=True)
    ap.add_argument("--reps", type=int, default=24)
    ap.add_argument("--max-targets", type=int, default=22)
    ap.add_argument("--r0-mm", type=float, default=24.9216)    # prior: Ritek 97:15:17 preset (loose, 1 %)
    ap.add_argument("--pitch-um", type=float, default=1.4865)  # prior (loose, 3 %)
    ap.add_argument("--ranges", help="a-b LBA range (default 3-85 %% of the recorded area)")
    ap.add_argument("--out", default=os.path.join(repo, "results"))
    a = ap.parse_args()
    ranges = [tuple(int(x) for x in p.split("-")) for p in a.ranges.split(",")] if a.ranges else None
    dev = macscsi.open_device(a.drive)
    lad = CdLadder(dev, ranges=ranges, r0_mm=a.r0_mm, pitch_um=a.pitch_um, bit_nm=BIT_NM, reps=a.reps,
                   max_targets=a.max_targets, speed_kbs=None)
    out = os.path.join(a.out, "geocd-" + a.drive + "-" + time.strftime("%Y%m%d-%H%M%S"))
    res = None
    try:
        res = lad.run()
    except RuntimeError as e:
        print("stopped:", e)
    finally:
        dev.close()
        if lad.targets and lad.cov is not None:
            geo.write_outputs(lad, out)
    if res:
        u, v = res["u"], res["v"]
        dtr = 2 * math.pi * v * 24 / 588
        tr0 = 2 * math.pi * u * 24 / 588 + dtr / 2
        res.update(tr0=tr0, dtr=dtr)
        with open(os.path.join(out, "cd_numbers.json"), "w") as f:
            json.dump({"tr0": tr0, "dtr": dtr, "u": u, "v": v, "fit": res}, f, indent=2, default=float)
        print(f"\nu={u:.3f} v={v:.7f} chi2/dof={res['chi2_per_dof']:.2f} rms={res['residual_rms_deg']:.3f} deg")
        print(f"span {res['measured_span_mm']} mm, angle sigma over span {res['angle_sigma_measured_span_deg']:.3f} deg")
        print(f"r0={res['r0_mm_at_bit']:.4f} mm  pitch={res['pitch_um_at_bit']:.5f} um")
        print(f"FOR CD RISUNOK:  tr0 = {tr0:.3f}   dtr = {dtr:.7f}")
    print("results:", out)


if __name__ == "__main__":
    main()
