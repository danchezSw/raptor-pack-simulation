"""Raptors vs 100 people — the same game of tag as the T. rex video, with a pack of smaller, faster, more agile hunters.

Everything the narration says about outcomes comes from this file.
Run:  python raptor_sim.py      (prints the tables, writes raptor_results.json and replay_*.json)

MODEL (assumptions are marked; facts and sources are in SOURCES_AND_ASSUMPTIONS.md)
- Open flat plain with no edge, time step 0.05 s, the hunt lasts 5 minutes (300 s).
- The raptor is Deinonychus-sized (73-100 kg, ~3 m long): the size of the "movie raptors". Real Velociraptor was ~15-20 kg.
  Top speed is the scenario variable (assumption; no published estimate exists for Deinonychus):
    8 m/s  (~29 km/h)  "slow"
    11 m/s (~40 km/h)  "model"  — close to the 10.8 m/s that Sellers & Manning 2007 computed for Velociraptor
    14 m/s (~50 km/h)  "fast"
  Acceleration: 1.0 s time constant (a 80 kg animal starts quickly; assumption).
  Turning: up to 120°/s (small, agile body; assumption; also tested at 60°/s).
  Senses everyone within 300 m, goes after the nearest person, steers at where that person will be in 0.5 s.
  A tag is a touch within 1.5 m; then that raptor pauses 3 s.
- A pack: n raptors start together, 4 m apart. "mob": each one chases its own nearest person, even if another raptor
  already is (Komodo-dragon style). "team": a raptor never picks a person another raptor is already chasing.
- The same 100 adults as the T. rex video (same random crowds, same seeds), "YOU" 60 m away, 24 km/h for 8 s, then a jog.
- Strategies (everyone uses the same one in a run):
    straight   : run directly away from the nearest raptor
    freeze     : stand perfectly still
    zigzag     : when the nearest raptor is within 12 m, cut 75° for 0.8 s, alternating sides
    door       : run to your own doorway 10-60 m away and shut the door (raptors can't turn a doorknob)
    door_open  : run inside but the door stays open: a raptor can follow you in (you stop moving once inside)
- Getting away: more than 300 m from every raptor, safely behind a shut door, or lasting the 5 minutes.
- Each configuration is run 400 times with different random crowds.
"""
import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).parent
DT, T_END = 0.05, 300.0
N, TRIALS = 100, 400
SENSE_R, CATCH_R, PAUSE = 300.0, 1.5, 3.0
TAU = 1.0
ZIG_D = 12.0
SPEEDS = {"slow": 8.0, "model": 11.0, "fast": 14.0}


def crowd(rng, trials):   # identical to the T. rex video's crowd (same draws, same order)
    shp = (trials, N)
    vmax = np.clip(rng.normal(6.0, 0.9, shp), 3.5, 9.0)
    react = rng.uniform(0.8, 3.0, shp)
    hold = rng.uniform(6.0, 14.0, shp)
    jog = np.clip(0.45 * vmax + rng.normal(0, 0.2, shp), 1.8, 4.0)
    r = rng.uniform(25, 200, shp)
    a = rng.uniform(0, 2 * np.pi, shp)
    pos = np.stack([r * np.cos(a), r * np.sin(a)], -1)
    dr = rng.uniform(10, 60, shp); da = rng.uniform(0, 2 * np.pi, shp)
    door = pos + np.stack([dr * np.cos(da), dr * np.sin(da)], -1)
    side = np.where(rng.random(shp) < 0.5, -1.0, 1.0)
    vmax[:, 0], react[:, 0], hold[:, 0] = 6.67, 1.5, 8.0
    jog[:, 0] = 3.0
    ang0 = rng.uniform(0, 2 * np.pi, trials)
    pos[:, 0] = np.stack([60 * np.cos(ang0), 60 * np.sin(ang0)], -1)
    door[:, 0] = pos[:, 0] + np.stack([35 * np.cos(ang0 + 2.0), 35 * np.sin(ang0 + 2.0)], -1)
    return dict(vmax=vmax, react=react, hold=hold, jog=jog, pos=pos, door=door, side=side)


def run(speed, strat, n=1, coord=False, trials=TRIALS, seed=1, turn_deg=120.0, record=False):
    rng = np.random.default_rng(seed)
    c = crowd(rng, trials)
    pos = c["pos"].copy()
    R, ti = n, np.arange(trials)
    state = np.zeros((trials, N), np.int8)          # 0 active, 1 tagged, 2 got away
    inside = np.zeros((trials, N), bool)            # door_open: inside but still reachable
    t_caught = np.full((trials, N), np.nan)
    ang = np.arange(R) * 2 * np.pi / R
    off = 0.0 if R == 1 else 4.0
    rex = np.broadcast_to(np.stack([off * np.cos(ang), off * np.sin(ang)], -1), (trials, R, 2)).copy()
    rex_h = np.broadcast_to(ang if R > 1 else np.zeros(1), (trials, R)).copy()
    rex_v = np.zeros((trials, R)); pause = np.zeros((trials, R))
    cut = np.full((trials, N), -1.0)
    omega = math.radians(turn_deg)
    frames = []
    for k in range(int(T_END / DT)):
        t = k * DT
        active = state == 0
        tt = np.maximum(t - c["react"], 0.0)
        ramp = 1 - np.exp(-tt / 1.0)
        tired = np.where(tt > c["hold"], c["jog"] + (c["vmax"] - c["jog"]) * np.exp(-(tt - c["hold"]) / 12.0), c["vmax"])
        v = np.where(t > c["react"], tired * ramp, 0.0)
        rel = pos[:, :, None, :] - rex[:, None, :, :]
        dist = np.linalg.norm(rel, axis=-1) + 1e-9
        near = dist.argmin(-1)
        away = np.take_along_axis(rel, near[..., None, None], 2)[:, :, 0, :]
        dn = np.take_along_axis(dist, near[..., None], 2)[..., 0]
        u = away / dn[..., None]
        if strat in ("door", "door_open"):
            to_door = c["door"] - pos
            dd = np.linalg.norm(to_door, axis=-1) + 1e-9
            u = to_door / dd[..., None]
        elif strat == "zigzag":
            trig = (dn < ZIG_D) & (cut <= -0.6) & active
            cut = np.where(trig, 0.8, cut)
            c["side"] = np.where(trig, -c["side"], c["side"])
            th = np.where(cut > 0, math.radians(75) * c["side"], 0.0)
            cs, sn = np.cos(th), np.sin(th)
            u = np.stack([u[..., 0] * cs - u[..., 1] * sn, u[..., 0] * sn + u[..., 1] * cs], -1)
            cut = np.maximum(cut - DT, -5.0)
        if strat == "freeze":
            v = np.zeros_like(v)
        v = np.where(inside, 0.0, v)
        step = np.where(active[..., None], u * (v * DT)[..., None], 0.0)
        if strat in ("door", "door_open"):
            step = np.where((dd < v * DT)[..., None], to_door, step)
        pos = pos + step
        if strat in ("door", "door_open"):
            reached = active & (np.linalg.norm(c["door"] - pos, axis=-1) < 1.0)
            if strat == "door":
                state[reached] = 2
            else:
                inside |= reached
        dmin = np.linalg.norm(pos[:, :, None, :] - rex[:, None, :, :], axis=-1).min(-1)
        state[active & (dmin > SENSE_R)] = 2
        active = state == 0
        # ---- raptors ----
        d_now = np.linalg.norm(pos[:, :, None, :] - rex[:, None, :, :], axis=-1)
        taken = np.zeros((trials, N), bool)
        for j in range(R):
            ok = active & (d_now[:, :, j] < SENSE_R)
            if coord:
                ok &= ~taken
            cand = np.where(ok, d_now[:, :, j], np.inf)
            tgt = cand.argmin(1)
            has = np.isfinite(cand[ti, tgt])
            if coord:
                taken[ti[has], tgt[has]] = True
            moving = (pause[:, j] <= 0) & has
            tp = pos[ti, tgt] + step[ti, tgt] / DT * 0.5
            want = np.arctan2(tp[:, 1] - rex[:, j, 1], tp[:, 0] - rex[:, j, 0])
            dh = (want - rex_h[:, j] + np.pi) % (2 * np.pi) - np.pi
            rex_h[:, j] = rex_h[:, j] + np.clip(dh, -omega * DT, omega * DT)
            rex_v[:, j] = np.where(moving, rex_v[:, j] + (speed - rex_v[:, j]) * DT / TAU, 0.0)
            rex[:, j] = rex[:, j] + np.stack([np.cos(rex_h[:, j]), np.sin(rex_h[:, j])], -1) * (rex_v[:, j] * DT)[:, None]
        pause = np.maximum(pause - DT, 0.0)
        for j in range(R):
            active = state == 0
            d_after = np.linalg.norm(pos - rex[:, j][:, None, :], axis=-1)
            caught = active & (d_after < CATCH_R) & (pause[:, j] <= 0)[:, None]
            first = np.where(caught, d_after, np.inf).argmin(1)
            idx = np.nonzero(caught[ti, first])[0]
            state[idx, first[idx]] = 1
            t_caught[idx, first[idx]] = t
            pause[idx, j] = PAUSE
            rex_v[idx, j] = 0.0
        if record and k % 10 == 0:
            frames.append({"t": round(t, 2), "rex": [[round(float(x), 1), round(float(y), 1)] for x, y in rex[0]],
                           "p": [[round(float(x), 1), round(float(y), 1), int(s)] for (x, y), s in zip(pos[0], state[0])]})
        if not (state == 0).any():
            break
    if record:
        frames.append({"t": round(t, 2), "rex": [[round(float(x), 1), round(float(y), 1)] for x, y in rex[0]],
                       "p": [[round(float(x), 1), round(float(y), 1), int(s)] for (x, y), s in zip(pos[0], state[0])]})
    surv = state != 1
    res = {"speed_ms": speed, "strategy": strat, "raptors": R, "team": coord, "turn_deg_s": turn_deg,
           "survival_pct": round(float(surv.mean() * 100), 1),
           "survival_pct_p10_p90": [round(float(np.percentile(surv.mean(1) * 100, 10)), 1), round(float(np.percentile(surv.mean(1) * 100, 90)), 1)],
           "you_survival_pct": round(float(surv[:, 0].mean() * 100), 1),
           "tagged_mean": round(float((state == 1).sum(1).mean()), 1),
           "tagged_per_raptor": round(float((state == 1).sum(1).mean() / R), 1),
           "median_time_to_tag_s": round(float(np.nanmedian(t_caught)), 1) if np.isfinite(t_caught).any() else None}
    bands = [(0, 5.0), (5.0, 6.0), (6.0, 7.0), (7.0, 99)]
    res["survival_by_top_speed"] = {f"{lo:g}-{hi:g} m/s": round(float(surv[(c['vmax'] >= lo) & (c['vmax'] < hi)].mean() * 100), 1) for lo, hi in bands}
    if record:
        res["_frames"] = frames
        res["_crowd0"] = {"vmax": [round(float(x), 2) for x in c["vmax"][0]], "door": [[round(float(x), 1), round(float(y), 1)] for x, y in c["door"][0]]}
    return res


def solo(speed, d0=60.0, vmax=6.67, hold=8.0, jog=3.0, react=1.5):
    """One raptor, one person, straight line. Returns (time of the tag or None, metres you ran)."""
    x, r, rv, t = d0, 0.0, 0.0, 0.0
    while t < T_END:
        tt = max(t - react, 0.0)
        v = 0.0 if t < react else (vmax if tt <= hold else jog + (vmax - jog) * math.exp(-(tt - hold) / 12.0)) * (1 - math.exp(-tt / 1.0))
        x += v * DT; rv += (speed - rv) * DT / TAU; r += rv * DT; t += DT
        if x - r < CATCH_R:
            return round(t, 1), round(x - d0, 0)
    return None, round(x - d0, 0)


def main():
    results = {"solo": [], "runs": []}
    print("ONE ON ONE, 60 m head start:")
    for name, sp in SPEEDS.items():
        ct, ran = solo(sp); results["solo"].append({"speed_ms": sp, "caught_s": ct, "you_ran_m": ran}); print(f"  {sp:4.1f} m/s -> tagged after {ct} s, you ran {ran} m")
    hdr = f"{'speed':>5} {'strat':>9} {'n':>2} {'team':>5} {'turn':>4} {'survive%':>8} {'p10-p90':>13} {'YOU%':>6} {'tagged':>6} {'/raptor':>7} {'t_tag':>6}"
    print(hdr)

    def go(**kw):
        r = run(**kw); results["runs"].append(r)
        print(f"{r['speed_ms']:5.1f} {r['strategy']:>9} {r['raptors']:2d} {str(r['team']):>5} {r['turn_deg_s']:4.0f} {r['survival_pct']:8.1f} {str(r['survival_pct_p10_p90']):>13} {r['you_survival_pct']:6.1f} {r['tagged_mean']:6.1f} {r['tagged_per_raptor']:7.1f} {str(r['median_time_to_tag_s']):>6}", flush=True)

    for sp in SPEEDS.values():                       # one raptor, three speeds
        go(speed=sp, strat="straight", n=1)
    for n in (3, 6):                                 # packs at the model speed: mob vs team
        for team in (False, True):
            go(speed=11.0, strat="straight", n=n, coord=team)
    for st in ("freeze", "zigzag", "door", "door_open"):   # strategies vs a mob of 3
        go(speed=11.0, strat=st, n=3)
    for sp in (8.0, 14.0):                           # doors and freezing at the other speeds
        go(speed=sp, strat="door", n=3); go(speed=sp, strat="freeze", n=3)
    go(speed=11.0, strat="straight", n=3, turn_deg=60.0)    # sensitivity: agility
    go(speed=11.0, strat="zigzag", n=3, turn_deg=60.0)
    for st in ("door", "door_open", "freeze"):       # worst case: a team of 6
        go(speed=11.0, strat=st, n=6, coord=True)
    (HERE / "raptor_results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    for name, kw in {"straight1": dict(strat="straight", n=1), "mob3": dict(strat="straight", n=3), "team6": dict(strat="straight", n=6, coord=True),
                     "freeze3": dict(strat="freeze", n=3), "door3": dict(strat="door", n=3), "dooropen3": dict(strat="door_open", n=3)}.items():
        r = run(11.0, trials=1, seed=7, record=True, **kw)
        (HERE / f"replay_{name}.json").write_text(json.dumps(r, separators=(",", ":")), encoding="utf-8")
    print("wrote raptor_results.json and replays", flush=True)


if __name__ == "__main__":
    main()
