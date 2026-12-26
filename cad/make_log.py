"""Writes out/MEASUREMENT_LOG.md (and caches the vendor shape comparison in cad/compare_results.json)."""
import os, sys, json, io, contextlib, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.common import ROOT
from flags import FLAGS

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "compare_results.json")
REMODEL_BREP = None   # set by run_compares when the remodel housing is needed

# label -> (reference description, reference loader)
def _refs():
    import cadquery as cq
    from compare import vendor_body
    from measure.inspect_step import load_bodies
    from lib.common import VENDOR_C

    def remodel(i, dy):
        sh = [s for _, s in load_bodies(VENDOR_C)][i]
        return cq.Shape.cast(sh).translate(cq.Vector(0, dy, 0))
    return {
        "ST-01_MIDDLE_CASE": ("vendor ST3215.step body 0 ZK", lambda: vendor_body(0)),
        "ST-02_TOP_COVER": ("vendor body 1 SG (voids filled)", lambda: vendor_body(1)),
        "ST-03_BOTTOM_COVER": ("vendor body 2 XG (voids filled)", lambda: vendor_body(2)),
        "ST-04_DRIVE_HORN": ("vendor body 6 driven horn", lambda: vendor_body(6)),
        "ST-05_IDLER_HORN": ("vendor body 7 idler horn", lambda: vendor_body(7)),
        "ST-07_CONNECTOR_HOUSING": ("remodel STS3215_c.step body 3, moved -1.0 Y (F-08)",
                                    lambda: remodel(3, -10.6)),
    }


def run_compares(n=80000):
    from compare import sample_compare
    from registry import load, label
    refs, out = _refs(), {}
    for m, _ in load():
        lb = label(m)
        if lb not in refs:
            continue
        desc, get = refs[lb]
        ref = get()
        cut, add = m.deliberate() if hasattr(m, "deliberate") else (None, None)
        if cut is not None: ref = ref.cut(cut)
        if add is not None: ref = ref.fuse(add)
        new = m.build()
        with contextlib.redirect_stdout(io.StringIO()):
            miss, extra = sample_compare(new, ref, n=n, show=0)
        out[lb] = dict(ref=desc, ref_vol=ref.Volume(), vol=new.Volume(), missing=miss, extra=extra,
                       pct=100 * (miss + extra) / ref.Volume(), n=n,
                       adjusted=cut is not None or add is not None)
        print(f"compare {lb}: missing {miss:.2f} extra {extra:.2f} mm3 ({out[lb]['pct']:.3f}%)")
    json.dump(out, open(CACHE, "w"), indent=1)
    return out


def load_compares():
    return json.load(open(CACHE)) if os.path.exists(CACHE) else {}


def write(results, check_lines, ok, apath, cmp):
    rel = lambda p: os.path.relpath(p, ROOT)
    L = ["# ST3215 servo (12 V) - measurement log", "",
         f"Generated {datetime.date.today().isoformat()} by `cad/build_all.py`.", "",
         "## Sources",
         "- Master geometry: `ST3215.step` (Feetech, AP214, multi-body). Rebuilt natively in CadQuery; no "
         "vendor face is copied.",
         "- Connector housings / pins / screw sizes cross-checked with `STS3215_c.step` (FreeCAD remodel).",
         "- Acceptance dimensions: Waveshare ST3215 size image (docs.waveshare.com/ST3215_Servo).",
         "",
         "## Frame",
         "World = vendor + (25.5, 0, 0) mm: the output (horn) axis is the world Y axis, +Y toward the drive "
         "horn, -Y toward the idler horn / cable side. Every part file is saved in this frame, so the parts "
         "drop into place when inserted at the origin.", "",
         "## Parts", "",
         "| File | Qty | Material | Size X x Y x Z (mm) | Volume (mm3) | Faces | STEP check |",
         "|---|---|---|---|---|---|---|"]
    for r in results:
        sx, sy, sz = r["size"]
        faces = ", ".join(f"{k.lower()} {v}" for k, v in sorted(r["faces"].items()))
        L.append(f"| `{rel(r['path'])}` | {r['n']} | {r['m'].MAT} | {sx:.2f} x {sy:.2f} x {sz:.2f} | "
                 f"{r['vol']:.3f} | {faces} | {'ok' if not r['errs'] else '; '.join(r['errs'])} |")
    L += ["", "STEP check = re-imported: AP214 header, one valid solid, product name, colour, bbox and volume "
          "unchanged. All faces are analytic except 6 (ST-02) and 8 (ST-03) small B-spline faces: the R0.25 "
          "edge rounds where they run around the drafted R2 corners (F-11).", "",
          "## Shape match against the source bodies", "",
          "Monte-Carlo point classification inside the joint bounding box (Booleans against the vendor bodies "
          "fail on its near-coincident drafted faces). Reference adjusted by the logged deviations where "
          "marked.", "",
          "| Part | Reference | Ref volume | Missing | Extra | Total |", "|---|---|---|---|---|---|"]
    for lb, c in cmp.items():
        L.append(f"| {lb} | {c['ref']}{' (adjusted)' if c['adjusted'] else ''} | {c['ref_vol']:.2f} | "
                 f"{c['missing']:.2f} | {c['extra']:.2f} | {c['pct']:.3f} % |")
    L += ["", "ST-06, ST-08, ST-11, ST-12, ST-13 have no one-to-one vendor body (see flags).", "",
          f"## Assembly `{rel(apath)}` - {'all checks pass' if ok else 'FAILURES'}", "", "```"]
    L += check_lines + ["```", "",
                        "## Flags and decisions", "", "| # | Item | What | Recommendation |", "|---|---|---|---|"]
    for f in FLAGS:
        L.append("| " + " | ".join(x.replace("|", "/") for x in f) + " |")
    L += ["", "## Per-part notes (from the part scripts)", ""]
    for r in results:
        L += [f"### {r['label']}", "", "```", (r["m"].__doc__ or "").strip(), "```", ""]
        if r["log"]:
            L += ["Fillet log: " + "; ".join(r["log"]), ""]
    out = os.path.join(ROOT, "out", "MEASUREMENT_LOG.md")
    open(out, "w").write("\n".join(L) + "\n")
    print("log:", rel(out))
    return out


if __name__ == "__main__":
    run_compares()
