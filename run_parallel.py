"""Same experiments as raptor_sim.main(), run in parallel processes (one configuration per process).

Run:  python run_parallel.py   -> raptor_results.json, replay_*.json (identical numbers to raptor_sim.py)
"""
import json
import pathlib
import sys
from multiprocessing import Pool

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import raptor_sim as R  # noqa: E402

CONFIGS = ([dict(speed=sp, strat="straight", n=1) for sp in R.SPEEDS.values()]
           + [dict(speed=11.0, strat="straight", n=n, coord=team) for n in (3, 6) for team in (False, True)]
           + [dict(speed=11.0, strat=st, n=3) for st in ("freeze", "zigzag", "door", "door_open")]
           + [dict(speed=sp, strat=st, n=3) for sp in (8.0, 14.0) for st in ("door", "freeze")]
           + [dict(speed=11.0, strat="straight", n=3, turn_deg=60.0), dict(speed=11.0, strat="zigzag", n=3, turn_deg=60.0),
              dict(speed=11.0, strat="door", n=6, coord=True), dict(speed=11.0, strat="door_open", n=6, coord=True),
              dict(speed=11.0, strat="freeze", n=6, coord=True)])
REPLAYS = {"straight1": dict(strat="straight", n=1), "mob3": dict(strat="straight", n=3), "team6": dict(strat="straight", n=6, coord=True),
           "freeze3": dict(strat="freeze", n=3), "door3": dict(strat="door", n=3), "dooropen3": dict(strat="door_open", n=3)}


def one(kw):
    return R.run(**kw)


def rep(item):
    name, kw = item
    r = R.run(11.0, trials=1, seed=7, record=True, **kw)
    (HERE / f"replay_{name}.json").write_text(json.dumps(r, separators=(",", ":")), encoding="utf-8")
    return name


if __name__ == "__main__":
    with Pool(8) as pool:
        runs = pool.map(one, CONFIGS, chunksize=1)
        done = pool.map(rep, list(REPLAYS.items()))
    solo = [{"speed_ms": sp, "caught_s": R.solo(sp)[0], "you_ran_m": R.solo(sp)[1]} for sp in R.SPEEDS.values()]
    (HERE / "raptor_results.json").write_text(json.dumps({"solo": solo, "runs": runs}, indent=1), encoding="utf-8")
    for r in runs:
        print(f"{r['speed_ms']:5.1f} {r['strategy']:>9} {r['raptors']:2d} {str(r['team']):>5} {r['turn_deg_s']:4.0f} {r['survival_pct']:6.1f} {str(r['survival_pct_p10_p90']):>13} YOU {r['you_survival_pct']:5.1f} tagged {r['tagged_mean']:5.1f} /raptor {r['tagged_per_raptor']:4.1f}")
    print("by top speed (1 raptor, 11 m/s):", runs[1]["survival_by_top_speed"])
    print("replays:", done)
