import csv
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parents[1] / "assets"


COLLECT = {}


def dump(name, obj):
    COLLECT[name.replace(".json", "")] = obj


rows = list(csv.DictReader(open(ROOT / "lob-simulator/results/history.csv")))
n = len(rows)
bucket = 100
series = {k: [] for k in ("step", "mid", "true", "pnl", "inv", "spread")}
for i in range(0, n, bucket):
    chunk = rows[i:i + bucket]
    series["step"].append(int(chunk[-1]["step"]))
    series["mid"].append(round(sum(float(r["mid"]) for r in chunk) / len(chunk), 4))
    series["true"].append(round(sum(float(r["true_price"]) for r in chunk) / len(chunk), 4))
    series["pnl"].append(round(float(chunk[-1]["pnl"]), 3))
    series["inv"].append(round(sum(float(r["inventory"]) for r in chunk) / len(chunk), 3))
    series["spread"].append(round(sum(float(r["spread_ticks"]) for r in chunk) / len(chunk), 3))
summ = json.load(open(ROOT / "lob-simulator/results/summary.json"))
dump("lob.json", {"series": series, "summary": summ, "steps": n, "bucket": bucket,
                  "inv_range": [min(float(r["inventory"]) for r in rows), max(float(r["inventory"]) for r in rows)]})

ev = []
for line in open(ROOT / "rl-market-maker/results/train_log.txt", errors="ignore"):
    m = re.search(r"Eval num_timesteps=(\d+), episode_reward=(-?[\d.]+) \+/- ([\d.]+)", line)
    if m:
        ev.append([int(m.group(1)), float(m.group(2)), float(m.group(3))])
dump("rl_train.json", ev)


def parse_iters(path, keys):
    out = []
    for line in open(path, errors="ignore"):
        m = re.search(r"iter\s+(\d+)", line)
        if not m:
            continue
        rec = {"iter": int(m.group(1))}
        for k, pat in keys.items():
            mm = re.search(pat, line)
            if mm:
                rec[k] = float(mm.group(1))
        out.append(rec)
    return out


sde = ROOT / "sde-risk-pipeline/results"
dump("sde_lq.json", parse_iters(sde / "gpi_pinn_lq.log", {"v": r"relL2\(V\)=([\d.]+)", "u": r"relL2\(u\)=([\d.]+)"}))
dump("sde_liq.json", parse_iters(sde / "validate_liquidation_30.log", {"u": r"relL2\(u\)=([\d.]+)"}))

bt = json.load(open(sde / "backtest_refined.json"))["metrics"]
COLLECT["sde_block"] = [{"label": f"{b}-day blocks", "value": bt[f"kft-nft_block{b}"]["mean"], "lo": bt[f"kft-nft_block{b}"]["lo"], "hi": bt[f"kft-nft_block{b}"]["hi"]} for b in (1, 5, 10, 20, 40)]
im = json.load(open(sde / "impact_sensitivity.json"))["metrics"]
COLLECT["sde_impact"] = [{"label": f"{nm}, eta {e}", "value": im[f"eta{e}_alpha0p6".replace(".", "p", 1) if False else "eta" + str(e).replace(".", "p") + "_alpha0p6"][k]["mean"], "lo": im["eta" + str(e).replace(".", "p") + "_alpha0p6"][k]["lo"], "hi": im["eta" + str(e).replace(".", "p") + "_alpha0p6"][k]["hi"]} for k, nm in (("kft-nft", "Posterior-mean"), ("kft2-nft", "Robust")) for e in (0.5, 1.0, 2.0, 4.0)]

for f in ("adverse_selection", "inventory", "pnl", "prices", "spread"):
    shutil.copy(ROOT / f"lob-simulator/results/{f}.png", OUT / "img" / f"lob_{f}.png")
for f in ("ic_heatmap", "portfolio_performance", "regime_analysis", "signal_analysis"):
    shutil.copy(ROOT / f"alpha-factor-research/charts/{f}.png", OUT / "img" / f"alpha_{f}.png")

(OUT / "data" / "generated.js").write_text("window.DATA=window.DATA||{};Object.assign(window.DATA," + json.dumps(COLLECT, separators=(",", ":")) + ");")
print("lob points", len(series["step"]), "final pnl", series["pnl"][-1], "inv range", min(series["inv"]), max(series["inv"]))
print("rl eval points", len(ev), ev[:2], ev[-1] if ev else None)
print("lq iters", len(COLLECT["sde_lq"]), "liq iters", len(COLLECT["sde_liq"]))
