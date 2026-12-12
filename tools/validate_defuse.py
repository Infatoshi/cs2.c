"""Check a CT defuse-range rule against engine-observed defuse attempts (CS2 dedicated server, de_dust2).
Each row: player origin (feet), C4 origin, duck amount, and whether the engine began a defuse.
usage: python validate_defuse.py defuse_probes_de_dust2.json"""
import json, sys
H, R, BOX = 8.0, 62.05, 8.0          # point = origin + (0,0,H); C4 box = [c4, c4+BOX]^3; begin iff dist <= R

def box_dist(o, c):
    s = 0.0
    for a in range(3):
        q = o[a] + (H if a == 2 else 0.0); lo, hi = c[a], c[a] + BOX
        e = lo - q if q < lo else (q - hi if q > hi else 0.0); s += e * e
    return s ** 0.5

def feet_dist(o, c): return sum((o[a] - c[a]) ** 2 for a in range(3)) ** 0.5

rows = [r for r in json.load(open(sys.argv[1])) if r["kind"] in ("range", "range4")]
ok_new = sum((box_dist(r["origin"], r["c4"]) <= R) == bool(r["began"]) for r in rows)
ok_old = sum((feet_dist(r["origin"], r["c4"]) < 64.0) == bool(r["began"]) for r in rows)
acc = [box_dist(r["origin"], r["c4"]) for r in rows if r["began"]]; ref = [box_dist(r["origin"], r["c4"]) for r in rows if not r["began"]]
print(f"range rows {len(rows)} | box rule agrees {ok_new}/{len(rows)} | current 64u-from-feet rule agrees {ok_old}/{len(rows)}")
print(f"box distance: largest accepted {max(acc):.3f}  smallest refused {min(ref):.3f}  (threshold {R})")
