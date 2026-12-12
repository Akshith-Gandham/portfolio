(function () {
  const D = window.DATA;
  const root = document.documentElement;
  const saved = (() => { try { return localStorage.getItem("theme"); } catch (e) { return null; } })();
  if (saved) root.setAttribute("data-theme", saved);

  const pct = (v) => (100 * v).toFixed(1) + "%";
  const L = D.lob;
  const series = L.series;
  const stepK = (v) => (v >= 1000 ? (v / 1000).toFixed(0) + "k" : v);

  const charts = {
    "lob-price": () => ({ type: "lines", title: "Mid price and true price", sub: "One 50,000-step run of the default configuration, averaged in 100-step buckets.", x: series.step, xf: stepK, xlabel: "Step", yd: 2,
      series: [{ name: "Mid price", y: series.mid }, { name: "True price", y: series.true }] }),
    "lob-inv": () => ({ type: "lines", title: "Market maker inventory", sub: "Average inventory per 100-step bucket. Over this run it ranged from about −152 to +54 units.", x: series.step, xf: stepK, xlabel: "Step", yd: 1,
      series: [{ name: "Inventory", y: series.inv }], refs: [{ y: 0, label: "flat" }] }),
    "lob-pnl": () => ({ type: "lines", title: "Mark-to-market P&L", sub: "Realized plus unrealized, average-cost accounting.", x: series.step, xf: stepK, xlabel: "Step", yd: 1,
      series: [{ name: "P&L", y: series.pnl }] }),
    "lob-adverse": () => {
      const s = L.summary.adverse_selection, hs = ["10", "100", "1000"];
      return { type: "columns", title: "Mid-price drift after a fill, by counterparty", sub: "Average change in mid price after the market maker's fills. Positive means the mid moved in the counterparty's favour.", cats: hs.map((h) => h + " steps"), yd: 3, xlabel: "Horizon",
        series: [{ name: "Informed counterparty", values: hs.map((h) => s.informed[h]) }, { name: "Uninformed counterparty", values: hs.map((h) => s.uninformed[h]) }] };
    },
    "rl-curve": () => {
      const rows = D.rl_train.filter((r) => r[0] >= 100000);
      return { type: "lines", title: "Evaluation reward during PPO training", sub: "Mean evaluation-episode reward with one standard deviation band, 2 million steps. The first evaluation at 50k steps scored −132 and is left off the axis.",
        x: rows.map((r) => r[0]), xf: (v) => (v / 1e6).toFixed(1) + "M", xlabel: "Timesteps", yd: 1,
        series: [{ name: "Eval reward", y: rows.map((r) => r[1]), band: { lo: rows.map((r) => r[1] - r[2]), hi: rows.map((r) => r[1] + r[2]) } }] };
    },
    "rl-pnl": () => ({ type: "bars", title: "Mean final P&L", d: 1, vlabel: "P&L", rows: [{ label: "PPO", value: D.rl.ppo.pnl, color: "--s1" }, { label: "Avellaneda-Stoikov", value: D.rl.as.pnl, color: "--s2" }] }),
    "rl-std": () => ({ type: "bars", title: "Std of final P&L (lower is steadier)", d: 1, vlabel: "Std", rows: [{ label: "PPO", value: D.rl.ppo.std, color: "--s1" }, { label: "Avellaneda-Stoikov", value: D.rl.as.std, color: "--s2" }] }),
    "rl-inv": () => ({ type: "bars", title: "Mean absolute inventory at the end", d: 1, vlabel: "Inventory", rows: [{ label: "PPO", value: D.rl.ppo.inv, color: "--s1" }, { label: "Avellaneda-Stoikov", value: D.rl.as.inv, color: "--s2" }] }),
    "rl-sharpe": () => ({ type: "bars", title: "Sharpe of final P&L", d: 1, vlabel: "Sharpe", rows: [{ label: "PPO", value: D.rl.ppo.sharpe, color: "--s1", text: "~30" }, { label: "Avellaneda-Stoikov", value: D.rl.as.sharpe, color: "--s2", text: "~2.1" }] }),
    "alpha-ic": () => ({ type: "bars", title: "Mean information coefficient by signal", sub: "Sector-neutralized, S&P 500, 2015 to 2024. Blue is positive, red is negative.", d: 3, diverge: true, vlabel: "Mean IC",
      rows: D.alphaIC.map((r) => ({ label: r.label, value: r.value, note: "IC t-stat " + (r.t > 0 ? "+" : "") + r.t.toFixed(2) })) }),
    "alpha-dd": () => ({ type: "bars", title: "Maximum drawdown (%)", d: 1, diverge: true, vlabel: "Max drawdown %", rows: D.alphaPort.map((r) => ({ label: r.label, value: r.dd, color: "--s8", note: "Sharpe " + r.sharpe + ", annual return " + r.ret + "%" })) }),
    "alpha-sharpe": () => ({ type: "bars", title: "Sharpe ratio", d: 2, diverge: true, vlabel: "Sharpe", rows: D.alphaPort.map((r) => ({ label: r.label, value: r.sharpe, color: "--s8", note: "Max drawdown " + r.dd + "%" })) }),
    "sde-forest": () => ({ type: "forest", title: "Cost relative to a no-drift policy refined the same way", sub: "Paired difference in the risk-adjusted liquidation objective on 985 test windows (2023 to 2026), seed-averaged, with block-bootstrap 95% intervals. Below zero would mean the drift helps.", d: 3, rows: D.sdeForest, zeroLabel: "same cost as no-drift" }),
    "sde-block": () => ({ type: "forest", title: "Does the block length change the answer?", sub: "Posterior-mean drift minus the refined no-drift control, circular block bootstrap with 2000 resamples. The interval stays right of zero from 1 to 40 day blocks.", d: 3, rows: D.sde_block, zeroLabel: "same cost as control" }),
    "sde-impact": () => ({ type: "forest", title: "Does heavier market impact rescue the drift signal?", sub: "Same trained policies re-scored under other impact levels (alpha 0.6, policies not retrained). The penalty shrinks as impact grows and becomes a tie at eta 4. It never turns into a gain.", d: 3, rows: D.sde_impact, zeroLabel: "same cost as control" }),
    "sde-r2": () => ({ type: "bars", title: "Out-of-sample R² of the next-day relative return", sub: "Kalman-filter signal, parametric Bayesian drift, test years only.", d: 3, diverge: true, vlabel: "R²", rows: D.sdeR2 }),
    "sde-cov": () => ({ type: "columns", title: "Coverage of 90% prediction intervals for the 5-day relative return", sub: "Fixed Gaussian intervals against rolling conformal and adaptive conformal calibration.", cats: D.sdeCoverage.cats, yd: 2, max: 1, xlabel: "Year",
      series: [{ name: "Fixed Gaussian", values: D.sdeCoverage.static }, { name: "Rolling conformal", values: D.sdeCoverage.rolling }, { name: "Adaptive conformal", values: D.sdeCoverage.aci }], refs: [{ y: 0.9, label: "90% target" }] }),
    "sde-kappa": () => ({ type: "bars", title: "Coverage of nominal 95% bands against the KL weight", sub: "Synthetic problem with known drift. Small weights give confident, narrow bands that miss the truth.", d: 2, vlabel: "Coverage", rows: D.sdeKappa.map((r) => ({ label: "KL weight " + r.label, value: r.value })) }),
    "sde-solver": () => ({ type: "lines", title: "Solver error against the exact solution", sub: "Relative L2 error of the control at each outer iteration. The liquidation run uses value and policy networks with the known dependence on price built in.", x: D.sde_liq.map((r) => r.iter), xf: (v) => v.toFixed(0), xlabel: "Iteration", yd: 3,
      series: [{ name: "Liquidation, control", y: D.sde_liq.map((r) => r.u) }] }),
    "sde-lq": () => ({ type: "lines", title: "Linear-quadratic benchmark", sub: "Relative L2 error against the Riccati solution.", x: D.sde_lq.map((r) => r.iter), xf: (v) => v.toFixed(0), xlabel: "Iteration", yd: 3,
      series: [{ name: "Value function", y: D.sde_lq.map((r) => r.v) }, { name: "Control", y: D.sde_lq.map((r) => r.u) }] }),
  };

  function render() {
    document.querySelectorAll("[data-chart]").forEach((slot) => {
      const f = charts[slot.dataset.chart];
      if (f) Viz.figure(slot, f());
    });
  }

  function toggle() {
    const cur = root.getAttribute("data-theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    const next = cur === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem("theme", next); } catch (e) {}
    render();
    window.dispatchEvent(new Event("themechange"));
  }

  document.addEventListener("DOMContentLoaded", () => {
    render();
    const b = document.getElementById("theme");
    if (b) b.addEventListener("click", toggle);
    const ac = document.getElementById("demo-ac"), bs = document.getElementById("demo-bs");
    if (ac) Demos.demoAC(ac);
    if (bs) Demos.demoBS(bs);
    let t;
    window.addEventListener("resize", () => { clearTimeout(t); t = setTimeout(render, 150); });
    matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { render(); window.dispatchEvent(new Event("themechange")); });
  });
})();
