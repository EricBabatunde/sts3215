"""Assembly pictures: the limb from +Z at five poses, both long links side by side, a section per pin stack."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg.pictures import plt, cq, shot, sheet, COLOURS, OUT
from leg import leg_interface as L, limb as M

HUB_C = dict(cover=(0.42, 0.43, 0.46), kit=(0.62, 0.64, 0.68))
SECTION_C = {"LG-01": (0.85, 0.33, 0.10), "LG-02": (0.20, 0.45, 0.70), "LG-03": (0.75, 0.15, 0.12),
             "LG-04": (0.30, 0.55, 0.80), "LG-05": (0.90, 0.55, 0.20), "LG-06": (0.55, 0.20, 0.50),
             "LG-07": (0.95, 0.80, 0.25), "LG-08": (0.25, 0.50, 0.75), "LG-09": (0.20, 0.70, 0.85), "LB": (0.80, 0.64, 0.25), "BR": (0.35, 0.65, 0.40), "LF": (0.55, 0.56, 0.58),
             "MH": (0.70, 0.72, 0.76)}


def limb_items(variant, pose, hub=True):
    loc = M.pose_locs(pose)
    items = [(b.shape.moved(loc[b.group]), COLOURS[b.mod.MAT]) for b in M.leg_bodies(variant)]
    if hub:
        static, disc = M.hub_bodies()
        items += [(b.shape.moved(loc[b.group]), HUB_C["cover"] if b.name[:2] == "MH" else COLOURS[b.mod.MAT])
                  for b in static + disc]
    return items


def named_poses():
    P = dict(M.poses())
    g = M.gait_extremes()
    # stand-up extremes: the lowest and the highest foot depth, at the foot positions with the smallest clearances
    return [("reference pose", P["ref"]), (f"gait, foot furthest back ({g[1][0]})", g[1][1]),
            (f"gait, foot furthest forward ({g[2][0]})", g[2][1]),
            ("stand-up, lowest: foot 160 below H, dx 20", P["stand dx20 h160"]),
            ("stand-up, highest: foot 250 below H, dx 67.5", P["stand dx67.5 h250"])]


def poses_sheet(variant):
    ps = named_poses()
    fig, ax = plt.subplots(1, 5, figsize=(20, 6.4))
    for a, (n, p) in zip(ax, ps):
        a.imshow(shot(limb_items(variant, p), (0, 0, 1), (0, 1, 0), size=(760, 1140), focus=(55, -62, 60), scale=180))
        for k in "HCAQPBKF":                                       # pin letters: 1140 px = 2 x 180 mm
            s = 1140 / 360.0
            a.annotate(k, (380 + (p[k][0] - 55) * s, 570 - (p[k][1] + 62) * s), color="white", fontsize=7, ha="center",
                       va="center", bbox=dict(boxstyle="circle,pad=0.12", fc="#204a87", ec="white", lw=0.5))
        a.axis("off"); a.set_title(n, fontsize=10)
    fig.suptitle(f"Right front limb with {variant}, seen from +Z (outboard). X forward is to the right.", fontsize=12)
    path = os.path.join(OUT, f"LIMB_POSES_{variant}.png")
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
    return path


def iso_sheet():
    fig, ax = plt.subplots(1, 3, figsize=(18, 7.2))
    p = L.ref_pose()
    for a, (n, v, d) in zip(ax, (("outboard, LG-04", "LG-04", (0.6, 0.35, 1.0)), ("outboard, LG-04B", "LG-04B", (0.6, 0.35, 1.0)),
                                 ("from the front, LG-04", "LG-04", (1, 0, 0)))):
        a.imshow(shot(limb_items(v, p), d, (0, 1, 0), size=(1000, 1100), zoom=1.35)); a.axis("off"); a.set_title(n)
    path = os.path.join(OUT, "LIMB_VIEWS.png")
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
    return path


def section(ax, variant, pin, half=21.0):
    """cut on the plane X = pin.x (parallel to YZ), seen from -X, Z (outboard) up, +Y to the left."""
    x, y = L.PINS[pin]
    static, disc = M.hub_bodies()
    zc = 47.0 if pin != "K" else 49.0
    keep = cq.Solid.makeBox(60, 4 * half, 4 * half, cq.Vector(x, y - 2 * half, zc - 2 * half))
    items, names = [], []
    bodies = M.leg_bodies(variant) + (static + disc if pin in "HAQP" else [])
    for b in bodies:
        bb = b.shape.BoundingBox()
        if bb.xmin > x - 1e-6 or bb.xmax < x + 1e-6 or bb.ymin > y + half or bb.ymax < y - half or bb.zmax < zc - half:
            continue
        s = b.shape.intersect(keep)
        if not s.Solids():
            continue
        key = b.name[:5] if b.name[:5] in SECTION_C else b.name[:2]
        items.append((s, SECTION_C.get(key, HUB_C["kit"])))
        if b.name[:2] in ("LG", "BR", "LB", "LF") and b.name[:5] not in names:
            names.append(b.name[:5])
    n = 900
    im = shot(items, (-1, 0, 0), (0, 0, 1), size=(n, n), focus=(x, y, zc), scale=half)
    # seen from -X with Z up, +Y points to the left
    ax.imshow(im, extent=(y + half, y - half, zc - half, zc + half))
    ax.set_title(f"pin {pin} ({variant}): " + ", ".join(sorted(names)), fontsize=8)
    ax.set_xlabel("Y (mm)", fontsize=8); ax.set_ylabel("Z (mm)", fontsize=8); ax.tick_params(labelsize=7)
    ax.set_yticks(range(int(zc - half) + 1, int(zc + half) + 1, 4)); ax.grid(lw=0.3, alpha=0.5)


def sections_sheet():
    todo = [("LG-04", k) for k in "AQPBHK"] + [("LG-04B", k) for k in "PB"]
    fig, ax = plt.subplots(2, 4, figsize=(22, 11.5))
    for a, (v, k) in zip(ax.flat, todo):
        section(a, v, k)
    fig.suptitle("Sections on the plane through each pin, parallel to YZ, reference pose. Outboard is up.", fontsize=12)
    path = os.path.join(OUT, "SECTIONS_PIN_STACKS.png")
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
    return path


def retainer_sheet():
    """the rocker with its bearing and retainer, and a section through H and the 130 deg screw."""
    import math
    leg = M.leg_bodies("LG-04B")
    (hx, hy), col = L.PINS["H"], lambda b: SECTION_C.get(b.name[:5], SECTION_C.get(b.name[:2], HUB_C["kit"]))
    sel = [(b.shape, col(b)) for b in leg if b.group == "ROCKER" or b.name.startswith("BR-03")]
    fig, ax = plt.subplots(1, 3, figsize=(21, 7.4))
    ax[0].imshow(shot(sel, (0, 0, 1), (0, 1, 0), size=(1000, 1000), focus=(98, 36, 42), scale=44))
    ax[1].imshow(shot(sel, (-0.5, -0.9, 1.1), (0, 0, 1), size=(1000, 1000), focus=(98, 36, 42), scale=44))
    box = cq.Solid.makeBox(120, 60, 60, cq.Vector(-60, 0, 20)).rotate(cq.Vector(), cq.Vector(0, 0, 1), 130)
    box = box.moved(cq.Location(cq.Vector(hx, hy, 0)))
    static, disc = M.hub_bodies()
    cut = [(b.shape.intersect(box), col(b)) for b in leg + static + disc]
    a = math.radians(130)
    ax[2].imshow(shot([c for c in cut if c[0].Solids()], (math.sin(a), -math.cos(a), 0), (0, 0, 1), size=(1400, 1000),
                      focus=(hx, hy, 43), scale=20))
    for x, n in zip(ax, ("rocker, 61705 and LG-09 retainer (blue), outboard", "from outboard and below",
                         "section through H and the 130 deg screw, outboard is up")):
        x.axis("off"); x.set_title(n)
    path = os.path.join(OUT, "BEARING_RETAINER_FITTED.png")
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
    return path


def foot_sheet():
    """LG-08 on the ankle: two sections with the contact range, the worst pose on the ground, the tread and the bare rail."""
    from leg import foot_checks as FC, lg08_foot as lg08
    leg = [b for b in M.leg_bodies("LG-04B") if b.name[:5] in ("LG-06", "LG-08") or b.name.endswith("@F")]
    (x, y), z = L.PINS["F"], L.Z_LEG_MID
    col = lambda b: SECTION_C.get(b.name[:5], (0.80, 0.64, 0.25) if b.name[:5] == "LF-08" else SECTION_C["LF"])
    real = lambda b: COLOURS[b.mod.MAT]
    half, yc = 17.0, y + 5.0
    fig, ax = plt.subplots(2, 3, figsize=(21, 14.5))
    ax = ax.flat

    def cut(box):
        return [(s, col(b)) for b in leg for s in [b.shape.intersect(box)] if s.Solids()]

    im = shot(cut(cq.Solid.makeBox(60, 120, 120, cq.Vector(x, y - 60, z - 60))), (-1, 0, 0), (0, 1, 0), size=(1000, 1000),
              focus=(x, yc, z), scale=half)
    ax[0].imshow(im, extent=(z - half, z + half, yc - y - half, yc - y + half))
    ax[0].set_xlabel("Z, limb frame (mm), outboard to the right"); ax[0].set_title("section on the plane through F parallel to YZ")
    im = shot(cut(cq.Solid.makeBox(120, 120, 60, cq.Vector(x - 60, y - 60, z - 60))), (0, 0, 1), (0, 1, 0), size=(1000, 1000),
              focus=(x, yc, z), scale=half)
    ax[1].imshow(im, extent=(-half, half, yc - y - half, yc - y + half))
    ax[1].set_xlabel("X from F (mm), forward to the right"); ax[1].set_title("section in the leg plane, Z 51.00")
    rows = FC.contact(next(b.shape for b in leg if b.name.startswith("LG-08")))
    e = L.FOOT_CROWN_R - L.FOOT_R
    for a, c, top, lim, what in ((ax[0], z, e, 20.0, "roll"), (ax[1], 0.0, 0.0, max(abs(r[2]) for r in rows), "tilt")):
        a.plot([c], [0], "k+", ms=12, mew=1.6); a.text(c + 0.5, 0.5, "F", fontsize=12, weight="bold")
        for ang, st in ((lim, "-"), (lim + FC.MARGIN, "--")):
            for sg in (-1, 1):
                t = math.radians(ang)
                r = 11.0 + top
                a.plot([c + sg * (r - 4) * math.sin(t), c + sg * r * math.sin(t)], [top - (r - 4) * math.cos(t), top - r * math.cos(t)], color="#c0392b", lw=1.6, ls=st)
        a.text(c, -11.6, f"{what} {lim:.1f} deg (solid), +{FC.MARGIN:g} deg (dashed)", color="#c0392b", ha="center", fontsize=10)
        a.set_ylabel("height above F (mm)"); a.grid(lw=0.3, alpha=0.5)
    w = max(rows, key=lambda r: abs(r[2]) + abs(r[3]))
    p, r = dict(M.poses())[w[0]], w[1]
    T = L.roll_about_axis(r) * L.placement("TIBIA", p)
    f = cq.Vertex.makeVertex(x, y, z).moved(T).Center()
    slab = cq.Solid.makeBox(60, 0.6, 60, cq.Vector(f.x - 30, f.y - w[6] - 0.6, f.z - 30))
    it = [(b.shape.moved(T), real(b)) for b in leg] + [(slab, (0.80, 0.82, 0.80))]
    ax[2].imshow(shot(it, (0.75, 0.16, 0.65), (0, 1, 0), size=(1000, 1000), focus=(f.x, f.y + 5, f.z), scale=22))
    ax[2].set_title(f"steepest contact: {w[0]}, roll {r:+.0f} deg, on the ground plane")
    foc = (x, y + 3, z)
    ax[3].imshow(shot([(b.shape, real(b)) for b in leg], (0.7, 0.3, 1), (0, 1, 0), size=(1000, 1000), focus=foc, scale=19))
    ax[3].set_title("fitted, from outboard: slides on, one M3x8 through the ear")
    ax[4].imshow(shot([(b.shape, real(b)) for b in leg], (0.8, -1.3, 0.45), (0, 1, 0), size=(1000, 1000), focus=foc, scale=19))
    ax[4].set_title("tread from below")
    ax[5].imshow(shot([(b.shape, real(b)) for b in leg if b.name[:5] == "LG-06"], (0.6, -0.8, -1), (0, 1, 0), size=(1000, 1000), focus=foc, scale=19))
    ax[5].set_title("bare rail from below: sensor pocket and cable channel")
    for k in (2, 3, 4, 5):
        ax[k].axis("off")
    path = os.path.join(OUT, "FOOT_SECTION.png")
    fig.suptitle("LG-08 soft slide-on sole on the T-rail of LG-06", fontsize=14)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)
    return path


def links_sheet():
    from leg import lg04_long_link as a, lg04b_long_link_623zz as b, rev4
    old = rev4.on_pins(a.OLD, a.PART)
    return sheet(os.path.join(OUT, "LG-04_AND_LG-04B.png"),
                 [("LG-04 (bushings)", [(a.build(), COLOURS[a.MAT])]), ("LG-04B (623ZZ)", [(b.build(), COLOURS[b.MAT])]),
                  ("rev4 body 22", [(old, (0.55, 0.60, 0.68))])], dpi=150)


ALL = dict(links=links_sheet, foot=foot_sheet, retainer=retainer_sheet, iso=iso_sheet, sections=sections_sheet, poses=lambda: poses_sheet("LG-04"),
           posesB=lambda: poses_sheet("LG-04B"))


def main(which=None):
    for k in ([which] if which else ALL):
        print("     picture:", os.path.basename(ALL[k]()))
    return True


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
