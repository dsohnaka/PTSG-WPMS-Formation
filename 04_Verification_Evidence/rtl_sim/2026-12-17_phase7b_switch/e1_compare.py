"""E1: compare a case's bench events (res.txt) with the baseline's: everything identical except the
ROM's staging writes (port 3), which move by one ROM transaction (phase7b_switch.md §0 D1), and
CONFIG's [31:24], which now reads N_MIN (brief §2.3; the baseline's reads are mapped before comparing)."""
import sys
CFG = {"0003f081": "2003f081", "00080081": "20080081"}     # CONFIG gains N_MIN in [31:24] (brief §2.3)
def load(p, new=False):
    ev = [l.split() for l in open(p) if l.strip()]
    if not new:                                              # the baseline's CONFIG reads, as RH004 answers them
        for e in ev:
            if e[0] == "X" and e[4] == "002" and e[3] == "0":
                e[6] = CFG.get(e[6], e[6])
            if e[0] == "Q" and e[2] == "002":
                e[3] = CFG.get(e[3], e[3])
            if e[0] == "W" and e[2] == "002":
                e[4] = CFG.get(e[4], e[4])
    return ev
def go_all_clock(ev):
    x3 = [e for e in ev if e[0] == "X" and e[2] == "3" and e[4] == "008"]
    return [int(e[1]) for e in x3]
base, new = load(sys.argv[1]), load(sys.argv[2], True)
out = []
ok = True
# 1. every event kind except X (port 3) and I (inbox writes) identical, in order
keep = lambda e: e[0] not in ("X", "I")
a, b = [e for e in base if keep(e)], [e for e in new if keep(e)]
same = a == b
ok &= same
out.append(f"events other than transactions and inbox writes: {len(b)} identical: {same}")
# 2. port-0 transactions identical
a, b = [e for e in base if e[0] == "X" and e[2] == "0"], [e for e in new if e[0] == "X" and e[2] == "0"]
same = a == b; ok &= same
out.append(f"port-0 transactions: {len(b)} identical: {same}")
# 3. port-3: the GO_ALL's EXEC clocks identical; the same writes and answers as a multiset per ROM play
ga, gb = go_all_clock(base), go_all_clock(new)
same = ga == gb; ok &= same
out.append(f"ROM GO_ALL EXEC clocks {gb}: identical: {same}")
a = sorted(tuple(e[3:]) for e in base if e[0] == "X" and e[2] == "3")
b = sorted(tuple(e[3:]) for e in new if e[0] == "X" and e[2] == "3")
same = a == b; ok &= same
out.append(f"port-3 writes and answers (as a set): {len(b)} identical: {same}")
# 4. inbox writes: hand-overs identical; every write identical from each ROM GO_ALL on; before, the same set
ha = [e for e in base if e[0] == "I" and e[4] == "1"]; hb = [e for e in new if e[0] == "I" and e[4] == "1"]
same = ha == hb; ok &= same
out.append(f"hand-overs (clock, items, GO_SEQ): {len(hb)} identical: {same}")
def plays(ev):                                            # [start, GO_ALL] clock windows of each ROM play
    w, start = [], None
    for e in ev:
        if e[0] == "X" and e[2] == "3":
            if start is None:
                start = int(e[1])
            if e[4] == "008":
                w.append((start, int(e[1]) + 2)); start = None
    return w
win = plays(new) + plays(base)
inside = lambda e: any(lo <= int(e[1]) <= hi for lo, hi in win)
a = [e for e in base if e[0] == "I" and not inside(e)]; b = [e for e in new if e[0] == "I" and not inside(e)]
same = a == b; ok &= same
out.append(f"inbox writes outside the ROM's plays: {len(b)} identical: {same}")
a = sorted(tuple(e[2:]) for e in base if e[0] == "I"); b = sorted(tuple(e[2:]) for e in new if e[0] == "I")
same = a == b; ok &= same
out.append(f"inbox writes (address, data) as a set: {len(b)} identical: {same}")
strict = base == new                                       # with D1' the ROM is unchanged: all of it
out.insert(0, f"every event of the run ({len(new)}), CONFIG mapped: identical: {strict}")
ok &= strict
print("\n".join("  " + l for l in out))
print("E1 compare:", "IDENTICAL" if ok else "DIFFERENT")
sys.exit(0 if ok else 1)
