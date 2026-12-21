import maya.cmds as mc

kt = mc.keyTangent
mc.undoInfo(openChunk=True)
try:
    done = {}
    for c in set(mc.keyframe(q=True, sl=True, n=True) or []):
        ts = sorted(set(mc.keyframe(c, q=True, sl=True, tc=True)))
        if len(ts) < 2:
            continue
        a, b = ts[0], ts[-1]
        if set(a + b - t for t in ts) & (set(mc.keyframe(c, q=True, tc=True)) - set(ts)):
            mc.warning("Flop Keys: skipped %s, an unselected key is in the way." % c)
            continue
        w = kt(c, q=True, wt=True)[0]
        info = {}
        for t in ts:
            q = lambda **f: kt(c, q=True, t=(t, t), **f)[0]
            info[t] = [q(ia=True), q(oa=True), q(itt=True), q(ott=True), q(l=True),
                       q(iw=True) if w else 0, q(ow=True) if w else 0, q(wl=True) if w else 0]
        # park past the curve end, then drop each key on its mirrored frame
        park = max(mc.keyframe(c, q=True, tc=True)) - a + 1000
        for t in reversed(ts):
            mc.keyframe(c, e=True, t=(t, t), tc=t + park, a=True, o="over")
        for t in reversed(ts):
            mc.keyframe(c, e=True, t=(t + park, t + park), tc=a + b - t, a=True, o="over")
        for t in ts:
            ia, oa, it, ot, lk, iw, ow, wl = info[t]
            n = (a + b - t,) * 2
            kt(c, e=True, t=n, l=False)
            kt(c, e=True, t=n, itt=ot, ott=it)
            if ot == "fixed":
                kt(c, e=True, t=n, ia=-oa)
            if it == "fixed":
                kt(c, e=True, t=n, oa=-ia)
            if w:
                kt(c, e=True, t=n, wl=False)
                kt(c, e=True, t=n, iw=ow, ow=iw)
                kt(c, e=True, t=n, wl=wl)
            kt(c, e=True, t=n, l=lk)
        done[c] = ts
    mc.selectKey(cl=True)
    for c, ts in done.items():
        for t in ts:
            mc.selectKey(c, add=True, k=True, t=(t, t))
finally:
    mc.undoInfo(closeChunk=True)
