"""How sure are we of the headline skill number?

Reads data/ledger.csv (one row per boundary, ticker and model) and reports
  - skill = 1 - mean CRPS(DEX forecast) / mean CRPS(frozen oracle), with a cluster bootstrap 95% interval
    (events are resampled by calendar day, because the ten stocks wake together and are not independent);
  - a paired test on the per-day CRPS difference (Diebold-Mariano style, clustered by day);
  - PIT calibration: how the forecast CDF value is spread over ten bins (flat = well calibrated).
Output: data/significance.json
"""

from __future__ import annotations

import json
import math
import random
from collections import defaultdict
from pathlib import Path

import polars as pl

DATA = Path(__file__).resolve().parents[2] / "data"
B = 4000


def _by_day(df: pl.DataFrame) -> list[tuple[float, float, int]]:
    """Per calendar day: sum of DEX CRPS, sum of frozen-oracle CRPS, and number of events."""
    dex = df.filter(pl.col("model") == "dex")
    nc = df.filter(pl.col("model") == "no_change")
    j = dex.join(nc, on=["ticker", "wake_ts"], suffix="_nc")
    days: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0])
    for r in j.iter_rows(named=True):
        d = days[str(r["wake_ny"])[:10]]
        d[0] += r["crps_bp"]
        d[1] += r["crps_bp_nc"]
        d[2] += 1
    return [(a, b, int(n)) for a, b, n in days.values()]


def skill(days: list[tuple[float, float, int]]) -> float:
    n = sum(d[2] for d in days)
    return 1 - (sum(d[0] for d in days) / n) / (sum(d[1] for d in days) / n)


def analyse(df: pl.DataFrame, seed: int = 7) -> dict:
    days = _by_day(df)
    rng = random.Random(seed)
    boots = sorted(skill([days[rng.randrange(len(days))] for _ in days]) for _ in range(B))
    # paired per-day mean CRPS difference (frozen minus DEX), t statistic over days
    diffs = [(d[1] - d[0]) / d[2] for d in days]
    m = sum(diffs) / len(diffs)
    sd = math.sqrt(sum((x - m) ** 2 for x in diffs) / (len(diffs) - 1))
    t = m / (sd / math.sqrt(len(diffs)))
    p = math.erfc(abs(t) / math.sqrt(2))  # normal approximation, two-sided
    pit = df.filter(pl.col("model") == "dex")["pit"].drop_nulls().to_list()
    bins = [0] * 10
    for x in pit:
        bins[min(9, max(0, int(x * 10)))] += 1
    return {
        "events": sum(d[2] for d in days),
        "days": len(days),
        "skill": round(skill(days), 4),
        "skill_ci95": [round(boots[int(0.025 * B)], 4), round(boots[int(0.975 * B)], 4)],
        "mean_crps_gain_bp": round(m, 2),
        "t_stat": round(t, 2),
        "p_two_sided": p,
        "pit_deciles": [round(b / len(pit), 4) for b in bins],
        "pit_n": len(pit),
        "method": "cluster bootstrap by calendar day (4000 resamples, seed 7); paired t over days; PIT of the DEX Laplace forecast",
    }


def main() -> None:
    df = pl.read_csv(DATA / "ledger.csv")
    out = {"overall": analyse(df)}
    by_kind = {}
    for k in sorted(df["kind"].unique().to_list()):
        sub = df.filter(pl.col("kind") == k)
        if sub.filter(pl.col("model") == "dex").height >= 30:
            by_kind[k] = analyse(sub)
    out["by_kind"] = by_kind
    (DATA / "significance.json").write_text(json.dumps(out, indent=2) + "\n")
    o = out["overall"]
    print(f"skill {o['skill']:+.1%}  95% CI {o['skill_ci95'][0]:+.1%} to {o['skill_ci95'][1]:+.1%}  over {o['events']} events on {o['days']} days; t={o['t_stat']}, p={o['p_two_sided']:.2g}")
    print("PIT deciles:", " ".join(f"{x:.2f}" for x in o["pit_deciles"]))
    for k, v in by_kind.items():
        print(f"  {k:15s} skill {v['skill']:+.1%}  CI {v['skill_ci95'][0]:+.1%} to {v['skill_ci95'][1]:+.1%}  n={v['events']}")


if __name__ == "__main__":
    main()
