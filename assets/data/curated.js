window.DATA = window.DATA || {};
Object.assign(window.DATA, {
  // sources: alpha-factor-research/README.md
  alphaIC: [
    { label: "Momentum 12-1", value: 0.007, t: 1.74 },
    { label: "Reversal 1m", value: 0.010, t: 3.71 },
    { label: "Low volatility", value: -0.012, t: -3.10 },
    { label: "Vol-adjusted momentum", value: -0.015, t: -5.25 },
    { label: "Residual momentum", value: -0.014, t: -4.99 },
  ],
  alphaPort: [
    { label: "Equal-weight", ret: -33.0, sharpe: -1.96, dd: -97.0 },
    { label: "IC-weighted", ret: 1.0, sharpe: -0.23, dd: -43.3 },
    { label: "Ledoit-Wolf min-var", ret: -37.9, sharpe: -2.28, dd: -98.2 },
  ],
  // sources: rl-market-maker/README.md
  rl: {
    ppo: { pnl: 31.8, std: 1.1, sharpe: 30, inv: 0.4 },
    as: { pnl: 24.4, std: 11.8, sharpe: 2.1, inv: 16.4 },
  },
  // sources: sde-risk-pipeline/results/*.log
  sdeForest: [
    { label: "Posterior-mean drift", value: 0.0120, lo: 0.0051, hi: 0.0193 },
    { label: "Robust drift (shrunk 2 sd)", value: 0.0069, lo: 0.0029, hi: 0.0109 },
    { label: "Gated posterior-mean drift", value: 0.0057, lo: 0.0003, hi: 0.0114 },
    { label: "Gated robust drift", value: 0.0034, lo: 0.0005, hi: 0.0062 },
  ],
  sdeR2: [
    { label: "2023", value: 0.0112 },
    { label: "2024", value: 0.0428 },
    { label: "2025", value: -0.0337 },
    { label: "2026", value: 0.0215 },
    { label: "All test years", value: 0.0106 },
  ],
  sdeCoverage: {
    cats: ["2023", "2024", "2025", "2026"],
    static: [0.988, 0.988, 0.932, 0.970],
    rolling: [0.928, 0.889, 0.836, 0.936],
    aci: [0.904, 0.873, 0.872, 0.940],
  },
  sdeKappa: [
    { label: "0.001", value: 0.270 },
    { label: "0.1", value: 0.256 },
    { label: "1", value: 0.304 },
    { label: "10", value: 0.541 },
    { label: "100", value: 0.819 },
  ],
});
