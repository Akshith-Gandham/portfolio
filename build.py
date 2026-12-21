import os, html

GH = "https://github.com/Akshith-Gandham"
LI = "https://www.linkedin.com/in/akshith-gandham-4a0647354/"
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">'


def tiles(items, small=False):
    cls = "tiles small" if small else "tiles"
    out = "".join(f'<div class="tile"><span class="tl">{a}</span><span class="tv">{b}</span><span class="tn">{c}</span></div>' for a, b, c in items)
    return f'<div class="{cls}">{out}</div>'


def figs(ids, two=False):
    inner = "".join(f'<div data-chart="{i}"></div>' for i in ids)
    return f'<div class="figs{" two" if two else ""}">{inner}</div>'


def gallery(items):
    return '<div class="gallery">' + "".join(
        f'<a href="@R@assets/img/{f}" target="_blank" rel="noopener"><img src="@R@assets/img/{f}" alt="{html.escape(c)}" loading="lazy"><span>{c}</span></a>'
        for f, c in items) + "</div>"


def callout(title, body, warn=False):
    return f'<div class="callout{" warn" if warn else ""}"><b>{title}</b>{body}</div>'


def timeline(items):
    return '<ul class="timeline">' + "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in items) + "</ul>"


WF = '''<div class="diagram"><svg viewBox="0 0 720 150" role="img" aria-label="Walk-forward folds: 252 day formation window followed by 63 day trading window, rolled forward 63 days">
<g font-size="12">
<rect x="10" y="20" width="360" height="26" rx="4" fill="var(--s1)" opacity=".85"/><text x="190" y="37" text-anchor="middle" style="fill:#fff">Fold 1 formation, 252 days</text>
<rect x="374" y="20" width="90" height="26" rx="4" fill="var(--s2)"/><text x="419" y="37" text-anchor="middle" style="fill:#fff">trade 63</text>
<rect x="100" y="58" width="360" height="26" rx="4" fill="var(--s1)" opacity=".85"/><text x="280" y="75" text-anchor="middle" style="fill:#fff">Fold 2 formation</text>
<rect x="464" y="58" width="90" height="26" rx="4" fill="var(--s2)"/><text x="509" y="75" text-anchor="middle" style="fill:#fff">trade 63</text>
<rect x="190" y="96" width="360" height="26" rx="4" fill="var(--s1)" opacity=".85"/><text x="370" y="113" text-anchor="middle" style="fill:#fff">Fold 3 formation</text>
<rect x="554" y="96" width="90" height="26" rx="4" fill="var(--s2)"/><text x="599" y="113" text-anchor="middle" style="fill:#fff">trade 63</text>
<text x="10" y="144" style="fill:var(--ink2)">Cointegration is re-tested, sigma_z recalibrated and the Kalman state reset at the start of every fold.</text>
</g></svg></div>'''


def sde_body():
    return (tiles([("Solver vs exact LQ", "0.30%", "value error; control 0.65%"),
                   ("Liquidation control error", "5.5%", "after 30 iterations, vs closed form"),
                   ("Learned-drift cost", "0.711", "optimal 0.698, no-drift 0.758 (synthetic OU)"),
                   ("Real-price test", "985", "overlapping windows, 2023 to 2026"),
                   ("From-scratch rebuild", "16 min", "29 of 29 claims verified")]) + '''
<section><h2>Pipeline</h2><div class="prose"><ol>
<li><b>Estimate.</b> A mean-field Bayesian neural network predicts drift and gives a posterior spread. A B-spline baseline and a Kalman-filter hedge ratio act as simpler rivals.</li>
<li><b>Calibrate.</b> Posterior bands are rescaled and checked with conformal and adaptive conformal intervals.</li>
<li><b>Control.</b> A GPI-PINN actor-critic solves the HJB equation for a two-asset Almgren-Chriss liquidation, then policy refinement through simulated paths removes seed noise.</li>
<li><b>Backtest.</b> The EWA/EWC pair was picked on training data only. 985 overlapping five-day windows are scored with block-bootstrap intervals.</li>
</ol></div></section>
<section><h2>Does the network estimate honestly?</h2><p class="sub">With a small weight on the KL term the Bayesian network is overconfident. Rescaling its spread restores coverage.</p>'''
            + figs(["sde-kappa", "sde-cov"]) + '''
<div class="prose"><p>After rescaling, the 95% bands on the synthetic problem cover 94.6%, 96.7% and 95.3% across three runs. On real prices, fixed Gaussian intervals over-cover at 97.0% (width 3.23), while rolling and adaptive conformal sit near 89.6% with widths of about 2.33.</p></div></section>
<section><h2>Can the solver be trusted?</h2><p class="sub">Both benchmarks have a closed-form answer, so the neural solver can be scored against it.</p>'''
            + figs(["sde-lq", "sde-solver"]) + '''
<div class="prose"><p>A plain network reached only 77% control error on liquidation. Building the known structure V = -q*r + W(t, z, q) into the networks cut it to 13% at 12 iterations and 5.5% at 30.</p></div></section>
<section><h2>Is there a signal to exploit?</h2><p class="sub">The Kalman hedge-ratio signal is faint and unstable across years.</p>'''
            + figs(["sde-r2"], two=True) + '''</section>
<section><h2>The real-price result</h2><p class="sub">Each policy is compared with a no-drift policy refined the same way, so only the drift information differs.</p>'''
            + figs(["sde-forest"])
            + callout("Reading the chart", "Every interval sits above zero, so every drift-aware policy costs slightly more than the control. Inside the fitted model the same drift information would save 0.011 if drift were real, and cost 0.040 if there were none. Against naive TWAP, the no-drift Almgren-Chriss policy is better by 0.186 [0.148, 0.232]. The execution model is worth using. The drift estimate is not.")
            + '''</section>
<section><h2>Does it survive stress tests?</h2><p class="sub">Two things could have produced the result by accident: overlapping windows that make intervals look tighter than they are, and an assumed market-impact level.</p>'''
            + figs(["sde-block", "sde-impact"])
            + '''<div class="prose"><p>Resampling in blocks up to 40 days long, eight times the window length, leaves the interval clear of zero. Re-scoring the trained policies under impact from 0.5 to 4 times the baseline never turns the drift signal into a gain. At the heaviest impact the policies tie with the control. The heavier-impact result is a tie, not a reversal.</p></div></section>
<section><h2>How the conclusion formed</h2>'''
            + timeline([("Noise floor", "Seed-to-seed solver error of 0.039 hid every effect, so differences of 0.01 were unmeasurable."),
                        ("Refinement", "Gradient descent through simulated paths cut the floor to about 0.002. This departs from the original paper's training scheme."),
                        ("Control arm", "A no-drift policy refined under zero drift isolates the drift effect from refinement itself."),
                        ("Result", "Drift-aware policies slightly worse than control on 2023 to 2026 data. Documented, not hidden.")])
            + '''</section>
<section><h2>Reproducibility</h2><div class="prose"><p>One command rebuilds the result from raw prices: drift fit, Kalman signal, neural benchmark, policy training for two seeds, refinement, backtest and impact sweep. It takes about 16 minutes on a CPU, and all 29 headline numbers in the project's claims ledger match the rebuilt outputs, including the 0.0376 seed noise floor. Training is seeded and deterministic, so the match is exact. Each result file records the git commit, data checksums and seeds, and the checker fails if any claim drifts.</p></div></section>
<section><h2>Caveats</h2><div class="prose"><ul><li>The robust drift here is a soft-threshold stand-in, not the exact KL-ball algorithm of the cited robust-control papers.</li><li>One pair and one liquidation horizon. The negative result is about this setup, not about drift in general.</li><li>Source papers are cited by arXiv ID in the README and are not redistributed.</li><li>The block bootstrap resamples windows only. It does not capture solver-seed variance (two seeds) or regimes outside 2023 to 2026.</li></ul></div></section>''')


def lob_body():
    return (tiles([("Steps simulated", "50,000", "one default run"), ("Final P&L", "508", "Avellaneda-Stoikov, mark-to-market"),
                   ("Informed drift, 1000 steps", "0.060", "uninformed: -0.032"), ("Cancel cost", "O(1)", "doubly linked list per price level")]) + '''
<section><h2>Design</h2><div class="prose"><ul>
<li>Integer tick prices avoid floating-point equality bugs in the book.</li>
<li>Two flow types: noise traders and informed traders who know the true price direction. The informed fraction sets adverse selection intensity.</li>
<li>Agents: Avellaneda-Stoikov market maker (inventory-adjusted reservation price, optimal half-spread), a naive fixed-spread maker, and a Kyle informed trader used to estimate price impact.</li>
</ul></div></section>
<section><h2>One run</h2><p class="sub">Hover for values. Each chart has a data table underneath.</p>'''
            + figs(["lob-price", "lob-inv", "lob-pnl", "lob-adverse"]) + '''</section>
<section><h2>Plots from the repository</h2>'''
            + gallery([("lob_prices.png", "Mid price against true price"), ("lob_inventory.png", "Inventory over time"), ("lob_pnl.png", "P&amp;L over time"),
                       ("lob_spread.png", "Quoted spread"), ("lob_adverse_selection.png", "Adverse selection by horizon")])
            + '</section><section>' + callout("Data note", "Charts use the committed results files, so numbers here come from those files and may differ from rounded figures quoted in older notes.", warn=True) + '</section>')


def rl_body():
    return (tiles([("Mean final P&L", "31.8", "A-S: 24.4"), ("Std of final P&L", "1.1", "A-S: 11.8"),
                   ("Mean |inventory|", "0.4", "A-S: 16.4"), ("Training", "2M steps", "8 parallel environments")]) + '''
<section><h2>Setup</h2><div class="prose"><ul>
<li>State: mid change, order imbalance, normalized inventory, time remaining, spread.</li>
<li>Action: bid and ask offset in ticks, six choices each.</li>
<li>Reward: change in mark-to-market P&amp;L minus a quadratic inventory penalty. Episode ends at |inventory| above 20 or at the horizon.</li>
<li>Baseline uses the exact A-S formulas under arithmetic Brownian motion, since GBM would break the closed form.</li>
</ul></div></section>
<section><h2>Training curve</h2>''' + figs(["rl-curve"]) + '''</section>
<section><h2>Against Avellaneda-Stoikov</h2>'''
            + figs(["rl-pnl", "rl-std", "rl-inv", "rl-sharpe"], two=True)
            + callout("What explains the gap", "A-S offsets are continuous and get rounded to a six-tick action grid, which blunts its inventory skew. The agent learns to work within the grid. This is a statement about discretization, not a claim that learning beats the closed form in general.")
            + callout("Chart note", "The training curve is evaluation-episode reward. It is not the same quantity as final P&amp;L in the bar charts.", warn=True) + '</section>')


def pairs_body():
    return (tiles([("Net Sharpe", "~1.01", "EWA/EWC, 2010 to 2024, 5 bps"), ("Round trips", "~26", "over the period"),
                   ("Hit rate", "~77%", ""), ("Breakeven cost", "~17 bps", "per round trip")]) + '''
<section><h2>Walk-forward design</h2><p class="sub">252-day formation windows, 63-day trading windows, rolled by 63 days.</p>''' + WF + '''</section>
<section><h2>Five leaks closed</h2>'''
            + timeline([("1. Z-score scale", "Uses the formation-window sigma_z, never the full sample."), ("2. Cointegration test", "Run on the formation window only."),
                        ("3. OU parameters", "Frozen during trading and used as diagnostics."), ("4. Signal timing", "Positions shifted one day: signal at t-1, return at t."),
                        ("5. Filter state", "Kalman state resets at every fold boundary.")]) + '''</section>
<section><h2>Method notes</h2><div class="prose"><ul><li>Engle-Granger tests run inside sector buckets (financials, energy, commodity ETFs), which avoids the multiple-testing inflation of all-against-all screening.</li><li>Calibrating sigma_z on the formation window matters. Without it the z-score never reaches the entry thresholds.</li><li>The 5 bps cost assumption is tested in the Execution TCA project.</li></ul></div></section>''')


def tca_body():
    return (tiles([("Std vs TWAP", "3.5x lower", "1000 shares, 10 intervals, 50 sims"), ("Mean cost vs TWAP", "2.2x higher", "the price of lower risk"),
                   ("Kyle lambda", "6x", "from 10% to 80% informed flow"), ("Decomposition", "3 parts", "spread, timing, impact")]) + '''
<section><h2>Try the trajectory</h2><p class="sub">Move the risk aversion. The optimal schedule front-loads as aversion grows and flattens to TWAP as it falls to zero.</p><div class="demo" id="demo-ac"></div>
<div class="prose"><p><code>x(t) = X * sinh(k(T-t)) / sinh(kT)</code> with <code>k = sqrt(lambda sigma^2 / eta)</code>. TWAP is the lambda to 0 limit and immediate execution is lambda to infinity. Each point on the frontier is Pareto-optimal.</p></div></section>
<section><h2>Three pillars</h2><div class="prose"><ol>
<li><b>Post-trade analysis.</b> Perold implementation shortfall split into spread cost, timing cost and an impact residual.</li>
<li><b>Impact models.</b> Kyle linear impact calibrated from simulated order flow, a square-root law, and the Almgren-Chriss permanent plus temporary split.</li>
<li><b>Optimal execution.</b> Monte Carlo comparison of TWAP, VWAP and the Almgren-Chriss schedule on the LOB simulator.</li>
</ol></div></section>''')


def alpha_body():
    return (tiles([("Best signal", "Reversal 1m", "IC +0.010, t = 3.71"), ("Worst signal", "Vol-adj mom.", "IC -0.015, t = -5.25"),
                   ("IC-weighted Sharpe", "-0.23", "-1.61 after a 5-day purge"), ("Bias found", "1", "full-sample IC used as weight")]) + '''
<section><h2>Signals</h2><p class="sub">Winsorized at 5/95, ranked cross-sectionally, then demeaned within GICS sector.</p>''' + figs(["alpha-ic"]) + '''
<div class="prose"><p>Low volatility has negative IC in both bull (-0.006) and bear (-0.032) regimes, which points to crowding from smart-beta funds after 2015 more than a single-regime story.</p></div></section>
<section><h2>Portfolios</h2>''' + figs(["alpha-sharpe", "alpha-dd"], two=True) + '''
<div class="prose"><p>Ledoit-Wolf minimum variance helps only when selection is right. With negative-IC signals the concentration amplifies losses.</p></div></section>
<section><h2>Look-ahead audit</h2>'''
            + callout("The bug", "Signal weights used <code>ic.mean()</code>, a full-sample number that includes the future. The fix is <code>ic.shift(1).rolling(63).mean()</code>. A later audit (see CausalFrame) found the -97% to -43% change compares equal-weight with IC-weighted portfolios, so it does not size this leak. Under a five-day purge the IC-weighted Sharpe is -1.61.")
            + '''</section><section><h2>Plots from the repository</h2>'''
            + gallery([("alpha_signal_analysis.png", "Signal analysis"), ("alpha_ic_heatmap.png", "IC heatmap"),
                       ("alpha_portfolio_performance.png", "Portfolio performance"), ("alpha_regime_analysis.png", "Regime analysis")]) + '</section>')


def options_body():
    return (tiles([("Models", "BS, MC, Heston", ""), ("Paths", "100k x 252", "European, Asian, down-and-out"),
                   ("Surface", "8 expiries", "1 week to 2 years, SPX"), ("Arbitrage tests", "2", "calendar and butterfly")]) + '''
<section><h2>Black-Scholes explorer</h2><p class="sub">Runs in your browser with the standard closed-form formulas.</p><div class="demo" id="demo-bs"></div></section>
<section><h2>Beyond Black-Scholes</h2><div class="prose"><ul>
<li><b>Heston.</b> The Little Heston Trap formulation avoids branch-cut jumps in the complex log. Gil-Pelaez inversion prices all strikes of a maturity in one vectorized pass. Calibration minimizes price error rather than IV error to avoid double-inversion noise.</li>
<li><b>Calendar arbitrage.</b> Total variance IV^2 * T must not decrease with maturity.</li>
<li><b>Butterfly arbitrage.</b> Weighted convexity check for uneven strikes, flagged only above 2% of the middle price, roughly twice the SPX bid-ask spread, to filter mid-price noise.</li>
</ul></div></section>''')


def qsa_body():
    return (tiles([("Sources", "27", "evidence snapshot Oct 2026"), ("Claims tracked", "23", ""), ("Directions", "6", ""), ("Experiment", "EXP-SYN-001", "20 instances")]) + '''
<section><h2>What was verified</h2><div class="prose"><p>A basket-selection problem was encoded as a QUBO and as an Ising model. On 20 synthetic instances, exact enumeration, MILP, a greedy heuristic and simulated annealing agree, and the two mappings were checked against each other.</p></div>'''
            + callout("Scope", "No financial data, backtest or quantum simulation was used. This shows the formulation is correct, not that quantum hardware offers an advantage.", warn=True) + '</section>')


def mnist_body():
    return ('<section><div class="prose"><p>Related quantum work: First Place at the IBM Qiskit Fall Fest (Fall 2025) and Treasurer of the ASU Quantum Club. See the quantum stat arb report for a second, finance-oriented quantum project.</p></div></section>')


def causal_body():
    return (tiles([("My test split", "47/50", "canary recall, Wilson 95% [0.84, 0.98]; 0 of 15 clean controls flagged"),
                   ("Independent corpus", "40/47", "canary; peekahead 41, futureleak 39; written by a separate agent"),
                   ("Pre-registered hybrid", "Failed", "50/50 recall but 2 of 15 false alarms"),
                   ("Autopsy IC fix", "-0.24 to -1.61", "Sharpe, repo lag vs 5-day purge"),
                   ("Claims verified", "141/141", "numbers checked against result files")]) + '''
<section><h2>What it is</h2><div class="prose"><p>CausalFrame checks whether a pandas feature or backtest function leaks future data. It perturbs rows after a cut date (NaN, a large shock, a shuffle, a blanked gap) and checks whether outputs at or before the cut change. A static AST linter, a cross-validation splitter check and an experimental runtime taint tracker sit alongside it.</p>
<p>The counterfactual probe is not new. freqtrade, futureleak and peekahead use the same idea, and the write-up says so. The contribution is the measurement: seeded mutants, tricky clean controls, pre-registered hypotheses, confidence intervals, and a comparison with the public tools.</p></div></section>
<section><h2>Benchmark on my own test split</h2><p class="sub">50 seeded leak mutants in seven classes and 15 clean controls built to look suspicious. The split was scored once, after the detectors were frozen.</p>
<div class="prose"><p>The canary found 47 of 50 with no false alarms. A static AST baseline found 30 of 50 and flagged 2 controls. The pre-registered hybrid (static plus canary plus splitter) caught 50 of 50 but also flagged 2 clean controls, so the pre-registered false-positive criterion <b>failed</b>. A post-hoc canary-plus-splitter variant caught 50 of 50 with 0 false alarms; it is labelled post hoc. The canary misses were mostly down to which cut date was drawn: over 30 audit seeds its mean recall was 95.1%.</p></div>
<div class="figs"><a href="@R@assets/img/detector_comparison.png" target="_blank" rel="noopener"><img src="@R@assets/img/detector_comparison.png" alt="Detector recall and false alarms on the test split" loading="lazy" style="width:100%"></a></div></section>
<section><h2>Independent held-out corpus</h2><p class="sub">A separate agent wrote 47 mutants and 15 controls without seeing the detectors. Third-party tools were run on the same code.</p>
<div class="prose"><p>peekahead caught 41 of 47, the canary 40 and futureleak 39, all with zero false alarms. Static AST caught 21 with 6 of 15 false alarms. quant-backtest-guard caught 7 and qtype caught 3. On the 37 non-adversarial mutants the three counterfactual tools tied at 37 of 37. On the 10 hard class-H mutants they caught between 2 and 4. <b>This tool does not beat the published ones.</b> It matches them.</p></div>
<div class="figs"><a href="@R@assets/img/heldout_comparison.png" target="_blank" rel="noopener"><img src="@R@assets/img/heldout_comparison.png" alt="Held-out corpus detector comparison" loading="lazy" style="width:100%"></a></div></section>
<section><h2>Run on real open-source code</h2><p class="sub">Pre-registered, detector unchanged: 81 indicator functions from the <code>ta</code> library and 8 signal functions from a public strategy repository.</p>
<div class="prose"><p>One real look-ahead matters for a backtest. A Shooting Star strategy conditions its entries on the next day's High and Close. With relaxed parameters, changing only the next day's High removed 13 of 13 SPY entries and 8 of 8 AAPL entries. With the script's defaults it never fires on SPY or AAPL.</p>
<p>Seven <code>ta</code> functions (KST, KST signal, KAMA, and DPO, TRIX and Vortex with <code>fillna=True</code>) have early rows that depend on the whole series, through a full-sample mean fill or an <code>np.roll</code> wrap-around. The effect is confined to warm-up rows, roughly the first 1 to 50. Ichimoku with <code>visual=True</code> is a documented forward shift. The other functions were clean in this audit, which is not proof, because the canary missed hard leaks before. I have not checked whether the <code>ta</code> issues are already known, and I have not reported them.</p></div></section>
<section><h2>Runtime taint</h2><div class="prose"><p>The experimental tracker follows the latest source row behind every cell. It raises an explicit error on any operation it cannot follow, so coverage is low: on the held-out corpus it flagged 3 mutants and raised 43 explicit gaps, with one silent miss and no false alarms. Median overhead was about 2.2 times. It is a prototype, not a replacement for the canary.</p></div></section>
<section><h2>Autopsy of my own alpha project</h2><p class="sub">The same audit run on the alpha factor research repository above.</p>
<div class="prose"><p>The IC-weighted Sharpe is -1.07 with full-sample weights, -0.24 with the repo's one-day lag, and -1.61 with a five-day purge. The forward label spans five days, so a one-day lag is not enough. A point-in-time membership gate and partially recovered removed names move it to -1.25. Survivorship is reported as a bound from a partial reconstruction. Its net sign is not established, because the recovered set is itself survivor-biased. A filing-date check on an added ROA factor found a median 54-day lag between period end and filing, with no measurable effect.</p></div>
<div class="figs"><a href="@R@assets/img/alpha_pit_waterfall.png" target="_blank" rel="noopener"><img src="@R@assets/img/alpha_pit_waterfall.png" alt="Alpha Sharpe across audit layers" loading="lazy" style="width:100%"></a></div></section>
<section><h2>Limits</h2>'''
            + callout("Read this before citing the numbers", "The mutant corpora are partly written by me or by an agent, so recall measures coverage of those leak types, not leakage in the wild. The pre-registered hybrid failed its false-positive test. Every number in the repository is tied to a result file by a claims checker.", warn=True) + '</section>')


def replay_body():
    return (tiles([("Engine vs exchange book", "0 / 25.3M", "mismatches across Cython, reference and an independent dict book, 5 test days"),
                   ("Best strategy, tight names", "-13 ticks", "per 1,000 s episode; PPO -21, A-S -36; nothing profitable"),
                   ("Queue cost, tight names", "0.62", "fills under exact FIFO vs optimistic touch model; I predicted under 0.5"),
                   ("Missed predictions", "4 of 12", "plus one undefined; all kept in the write-up"),
                   ("Claims verified", "112/112", "numbers checked against result files")]) + '''
<section><h2>What it is</h2><div class="prose"><p>LOBReplay replays Nasdaq TotalView-ITCH order flow (7 days, 5 tickers) through the Cython matching engine from the LOBsimulator project, then through a one-share virtual market maker, to ask how much of the synthetic RL market maker's edge survives realistic queue position and latency.</p>
<p>Hypotheses, queue models and kill criteria were written down before the experiments and amended only with dated entries. Two days were used for tuning and five for scoring.</p></div></section>
<section><h2>Does the engine match the exchange?</h2><div class="prose"><p>On 25.3 million messages from the five test days, the Cython engine, the Python reference and an independently written dictionary book agree on the top ten levels and order counts after every message: no mismatches and no mishandled executions. About 715,000 executions went through the engine's matching path. This only exercises limit-versus-limit matching, because exchange data has no self-trade prevention, fill-or-kill or post-only cases; those are covered by unit tests and a frozen held-out case set instead.</p>
<p>One prediction missed: I expected executions to hit the head of the queue on at least 98.5% of messages for every ticker-day. Pooled it is 99.1%, but 5 of 25 ticker-days sit between 96.9% and 97.5%.</p></div></section>
<section><h2>Does the market maker transfer?</h2><div class="prose"><p>No strategy makes money on these names. On tight-spread stocks (AAPL, MSFT, INTC) under an exact-FIFO queue, mean marked P&amp;L per 1,000-second episode is -21 ticks for the PPO agent, -36 for Avellaneda-Stoikov and -13 for a dev-tuned inventory-skew strategy. PPO minus A-S is +14 ticks with an interval of -4 to +37, so five days cannot separate them. On wide-spread stocks (AMZN, GOOGL) PPO is worse than every baseline on every test day. Net profit per fill is negative for every strategy at zero latency, so there is no latency collapse point to report. The queue assumption moves the level, not the sign.</p></div>
<div class="figs"><a href="@R@assets/img/lobreplay_queue_models.png" target="_blank" rel="noopener"><img src="@R@assets/img/lobreplay_queue_models.png" alt="Episode P&amp;L under five queue models" loading="lazy" style="width:100%"></a></div></section>
<section><h2>A bug the audit found</h2><div class="prose"><p>A blind audit, given only the code, results and hypotheses, found that quote prices were rounded asymmetrically on one-tick spreads, which made the one-tick strategies buy-biased. I withdrew the first test run, fixed it, reran the tuning and the test, and kept the superseded results in the repository. The test days were therefore scored twice, and the write-up says so.</p></div></section>
<section><h2>Executable spec, sanitizers and execution schedules</h2><div class="prose"><p>A Quint specification of the matching rules was replayed against both engines over 240,000 transitions with no mismatches; a deliberately broken spec was caught by the replay only at that scale. An AddressSanitizer and UBSan build of the engine passed its 71 tests and 600,000 random operations. Replay timing put the Cython engine at about three times faster than the reference at the median (2.996, missing my registered threshold of 3 by a hair). Almgren-Chriss schedules replayed on the recorded book cost slightly more the more they front-load (1.09 to 1.16 bps), a small effect because the replay has no market impact.</p></div>
<div class="figs"><a href="@R@assets/img/lobreplay_latency.png" target="_blank" rel="noopener"><img src="@R@assets/img/lobreplay_latency.png" alt="Net P&amp;L per fill against latency" loading="lazy" style="width:100%"></a></div></section>
<section><h2>Limits</h2>'''
            + callout("Read this before citing the numbers", "Seven days and five large-cap tickers that share a market factor; one-share orders with no market impact and hidden liquidity ignored; PPO applied zero-shot at a volatility it was not trained for; baselines were tuned on two noisy dev days. The specification author is the engine author, so it checks consistency, not agreement with an exchange. The symbolic model check found no counterexample up to depth 6, on a small instance (at most 3 resting orders), so it is a bounded result.", warn=True) + '</section>')


def attention_body():
    return (tiles([("Norm vs direction", "+6.1 pts", "restoring the early norm raises accuracy [5.6, 6.8]; the direction effect is -1.3 pts; 40 fresh seeds"),
                   ("Threshold check", "within 0.5%", "derived feasibility threshold vs LP boundaries; all six 99% intervals include 0"),
                   ("Label-free rescaling", "+8.5 pts", "vs +8.9 for a validation-selected scale; worsens log loss at strong signal"),
                   ("Order book", "3 of 6", "pre-specified baseline predictions held; the per-ticker prior removed most of the apparent gain"),
                   ("Claims verified", "1719/1719", "numbers checked against result files")]) + '''
<section><h2>What it is</h2><div class="prose"><p>A study of when optimization pushes one-layer softmax attention to be more concentrated than the data justify, in a Gaussian planted-token model with weak signal and few samples. It asks three things: when does a max-margin token selector exist, what does the growing norm of the attention vector do to test accuracy, and does the same effect show up in Nasdaq order-book data.</p>
<p>Predictions, thresholds and kill criteria were written to a version-controlled log before each run and amended only with dated entries. The log has no outside timestamp. Misses are kept: 7 of 9, 4 of 4, 7 of 7, 4 of 5, 7 of 8 and 3 of 6 predictions held across the six studies.</p></div></section>
<section><h2>Norm, not direction</h2><div class="prose"><p>At signal strength 2, restoring the early-training norm onto the late-training direction raises test accuracy by 6.1 points (99% interval 5.6 to 6.8, all 40 seeds), while the direction effect is -1.3 points [-2.1, -0.5]. Population accuracy depends on the attention vector only through its norm and two components, which gives a first-order criterion: more concentration helps only if the key direction is positively aligned. A label-free rescaling rule gains 8.5 points against 8.9 for a validation-tuned scale, but worsens log loss at strong signal, so it is an accuracy rule, not a calibration rule.</p></div>
<div class="figs two"><a href="@R@assets/img/am_fig4_direction_norm.png" target="_blank" rel="noopener"><img src="@R@assets/img/am_fig4_direction_norm.png" alt="Direction versus norm intervention" loading="lazy" style="width:100%"></a><a href="@R@assets/img/am_fig5_concentration.png" target="_blank" rel="noopener"><img src="@R@assets/img/am_fig5_concentration.png" alt="Optimal concentration" loading="lazy" style="width:100%"></a></div></section>
<section><h2>A feasibility threshold</h2><div class="prose"><p>With a nonzero signal, I derived the sample-size threshold at which the max-margin selector exists using the Convex Gaussian Min-Max Theorem. Fresh linear-programming scans in two cells at three dimensions agree with it within 0.5%, and every 99% interval includes zero. Two cells only, and the proof was checked by me and one reader, not refereed. A finite-dimension correction I proposed was refuted by my own pre-registered check.</p></div>
<div class="figs"><a href="@R@assets/img/am_fig1_phase.png" target="_blank" rel="noopener"><img src="@R@assets/img/am_fig1_phase.png" alt="Feasibility boundary" loading="lazy" style="width:100%"></a></div></section>
<section><h2>Order books, and a baseline that was too weak</h2><div class="prose"><p>On Nasdaq ITCH snapshots for five tickers, the first version appeared to show that a last-snapshot model and then window history beat a class prior. A review pointed out that the prior was pooled over tickers. Adding a per-ticker prior removed nearly all of the last-snapshot model's gain (0.062 of 0.068 nats at 16 messages). History still beat the per-ticker prior at 16 messages (a plain window mean about 0.044 nats, attention about 0.051), but not at longer horizons, and the margin over a spread-adjusted prior touches zero. Position-only attention matches content attention, so this is recent-activity pooling, not content selection.</p></div>
<div class="figs"><a href="@R@assets/img/am_fig6_order_book.png" target="_blank" rel="noopener"><img src="@R@assets/img/am_fig6_order_book.png" alt="Order-book results" loading="lazy" style="width:100%"></a></div></section>
<section><h2>Limits</h2>'''
            + callout("Read this before citing the numbers", "A synthetic one-layer model with a fixed head and one planted token; nothing here is a statement about trained transformers on real data. The order-book study is exploratory because its test days had been inspected before, and its 25 ticker-days share five calendar days, so intervals are probably too narrow. No trading result or profitability is claimed. The threshold proof has not been refereed. The closest prior work I found (Barnfield, Cui and Lu) studies a different object, and I claim no priority.", warn=True) + "</section>")


PROJECTS = [
    dict(slug="sde-risk-pipeline", title="SDE risk pipeline", kick="Stochastic control / Bayesian ML", status="Finished, negative result", repo="sde-risk-pipeline",
         blurb="Posterior drift estimates feeding a learned optimal-liquidation policy. The honest finding: the drift information does not pay for itself on real prices.",
         big="Extra cost vs no-drift control: +0.012 [+0.005, +0.019]", tags=["PyTorch", "Bayesian NN", "HJB / PINN", "Conformal"],
         search="Pipeline that combines a Bayesian neural drift estimator, a GPI-PINN solver for Hamilton-Jacobi-Bellman control and Almgren-Chriss liquidation on real ETF prices. Reports a negative result with bootstrap intervals.",
         lead="Three recent papers combined into one risk pipeline: estimate drift with a Bayesian network, quantify its uncertainty, and use it inside a neural solver for optimal liquidation of a two-asset book. The question was whether drift information improves execution on real data. With proper controls, it does not.",
         body=sde_body),
    dict(slug="lob-simulator", title="LOBsimulator", kick="Market microstructure", status="Finished", repo="lob-simulator",
         blurb="A limit order book with a Cython matching engine, informed and uninformed flow, and market-making agents that expose adverse selection.",
         big="Informed fills move the mid 0.060 at 1000 steps", tags=["Cython", "Python", "Microstructure"],
         search="Limit order book simulator with a Cython matching engine, price-time priority, Poisson order flow with informed and uninformed traders and Avellaneda-Stoikov market making. Charts from a 50,000-step run.",
         lead="The foundation for two other projects. A price-time-priority matching engine in Cython, Poisson order flow from noise traders and informed traders, and pluggable agents so market-making ideas can be tested against realistic adverse selection.",
         body=lob_body),
    dict(slug="rl-market-maker", title="RL market maker", kick="Reinforcement learning", status="Finished", repo="rl-market-maker",
         blurb="PPO agent trained to quote in the LOB simulator, benchmarked against the Avellaneda-Stoikov closed form.",
         big="Std of final P&amp;L 1.1 vs 11.8", tags=["PPO", "Gymnasium", "Stable-Baselines3"],
         search="PPO market-making agent trained for 2 million steps in a limit order book environment and compared with the Avellaneda-Stoikov analytical solution on P&L, risk and inventory.",
         lead="A PPO agent learns bid and ask offsets in the LOB environment and is compared with the analytical Avellaneda-Stoikov policy under identical conditions.",
         body=rl_body),
    dict(slug="pairs-trading", title="Statistical arbitrage", kick="Signal research", status="Finished", repo="pairs-trading",
         blurb="Kalman-filter pairs trading on cointegrated ETFs with a walk-forward design that closes five look-ahead leaks.",
         big="Net Sharpe ~1.01, breakeven cost ~17 bps", tags=["Kalman filter", "Cointegration", "Walk-forward"],
         search="Pairs trading on EWA and EWC with a Kalman-filter dynamic hedge ratio, Engle-Granger screening inside sector buckets, walk-forward validation and five documented look-ahead fixes.",
         lead="A pairs strategy where the hedge ratio adapts through a Kalman filter instead of staying fixed at an OLS estimate, built so that every number is out of sample.",
         body=pairs_body),
    dict(slug="execution-tca", title="Execution TCA", kick="Execution / transaction costs", status="Finished", repo="execution-tca",
         blurb="Measures what trading costs: implementation shortfall, market impact calibration and the Almgren-Chriss frontier.",
         big="3.5x lower std than TWAP at 2.2x the mean cost", tags=["Almgren-Chriss", "Kyle lambda", "Implementation shortfall"],
         search="Transaction cost analysis and optimal execution with implementation shortfall decomposition, Kyle lambda calibration, a square-root impact law and an interactive Almgren-Chriss trajectory.",
         lead="The statistical arbitrage project assumes a flat 5 bps cost. This project asks what the order book says it costs, and what the best way to trade is.",
         body=tca_body),
    dict(slug="alpha-factor-research", title="Alpha factor research", kick="Signal research", status="Finished", repo="alpha-factor-research",
         blurb="Five equity signals on the S&amp;P 500, 2015 to 2024. Most of them fail, and the write-up says so.",
         big="Edge disappears under a 5-day purge: Sharpe -0.24 to -1.61", tags=["pandas", "Ledoit-Wolf", "Sector neutral"],
         search="Alpha research on S&P 500 from 2015 to 2024: five sector-neutralized signals, IC-weighted combination, Ledoit-Wolf covariance and a look-ahead audit; a later point-in-time check shows the combined edge disappears.",
         lead="A complete signal pipeline with the uncomfortable results kept in: one signal is clearly significant, three have the wrong sign, and the combined portfolio's apparent edge disappears once its weights respect the 5-day label horizon.",
         body=alpha_body),
    dict(slug="causalframe", title="CausalFrame", kick="Research tooling / leakage detection", status="Finished, mixed result", repo="causalframe",
         blurb="Runtime look-ahead detector and point-in-time audit, benchmarked against public tools, with failures reported.",
         big="Canary 47/50, 0 false alarms; ties published tools", tags=["pandas", "Pre-registered", "Wilson CIs"],
         search="CausalFrame: a counterfactual canary for look-ahead leakage in pandas pipelines, benchmarked on seeded mutants and an independent held-out corpus against public tools, plus a point-in-time audit of an alpha research repository.",
         lead="A leakage detector built the way I wanted other people to build backtests: hypotheses written down first, a held-out corpus, public tools as baselines, and the pre-registered result that failed left in.",
         body=causal_body),
    dict(slug="lob-replay", title="LOBReplay", kick="Market microstructure / validation", status="Finished, negative result", repo="lob-replay",
         blurb="Real exchange order flow replayed through the LOB engine and a market maker, to test how much of a synthetic edge survives queue position.",
         big="No strategy profitable; engine 0 mismatches in 25.3M messages", tags=["Nasdaq ITCH", "Pre-registered", "Quint"],
         search="LOBReplay: Nasdaq ITCH replay through a Cython limit order book engine, queue-position and latency sensitivity for a PPO market maker versus Avellaneda-Stoikov, a Quint specification, sanitizer builds and Almgren-Chriss schedule replay.",
         lead="Verify the order-book engine against real exchange messages, then ask whether a market maker trained on synthetic flow still earns anything once queue position and latency are modelled. Pre-registered, with the missed predictions left in.",
         body=replay_body),
    dict(slug="attention-margin", title="Attention under weak signals", kick="Statistical learning / microstructure", status="Finished, mixed result", repo="attention-margin",
         blurb="When does optimization drive attention past the statistically optimal concentration? A derived threshold, a paired norm-versus-direction test, and an order-book check.",
         big="Norm effect +6.1 pts [5.6, 6.8]; direction -1.3", tags=["CGMT", "Pre-specified", "Nasdaq ITCH"],
         search="Attention under weak signals: a derived feasibility threshold for max-margin token selection, a paired norm versus direction decomposition of late-training degradation, an optimal concentration rule, and an order-book application with per-ticker baselines.",
         lead="One-layer softmax attention in a noisy planted-token model: when a max-margin selector exists, why late training hurts mostly through the norm, and what survives on real order-book data once the baseline is made honest.",
         body=attention_body),
    dict(slug="options-pricing", title="Options pricing", kick="Derivatives", status="Finished", repo="options-pricing",
         blurb="Black-Scholes, Monte Carlo exotics, Heston calibration and arbitrage checks on a live SPX volatility surface.",
         big="Heston via the Little Trap, Gil-Pelaez inversion", tags=["Heston", "Monte Carlo", "Implied vol"],
         search="Derivatives pricing toolkit: Black-Scholes with Greeks and implied volatility, Monte Carlo for Asian and barrier options, Heston calibration and calendar and butterfly arbitrage detection. Includes an interactive explorer.",
         lead="End-to-end pricing from the closed form to a calibrated stochastic-volatility model, with arbitrage checks that decide whether a market surface is usable.",
         body=options_body),
    dict(slug="quantum-stat-arb", title="Quantum stat arb research", kick="Quantum / research report", status="Research package", repo=None,
         blurb="A sourced assessment of where quantum methods could matter for statistical arbitrage, with one verified synthetic experiment.",
         big="20 synthetic instances, all solvers agree", tags=["QUBO", "Ising", "Research"],
         search="Research report on quantum approaches to statistical arbitrage with 27 sources, 23 claims and six directions. One synthetic basket-selection experiment checks QUBO and Ising mappings against exact solvers.",
         lead="A literature-grounded report, not a trading result. It maps which parts of a stat arb workflow could be cast as optimization problems for quantum hardware and tests one such mapping on synthetic data.",
         body=qsa_body),
    dict(slug="quantum-mnist", title="Data re-uploading classifier", kick="Quantum machine learning", status="Resume entry", repo=None,
         blurb="Data re-uploading circuit built in PennyLane to classify MNIST digits.",
         big="IBM Qiskit Fall Fest first place, Fall 2025", tags=["PennyLane", "Quantum ML"],
         search="Quantum data re-uploading classifier for MNIST in PennyLane, plus quantum club leadership and a first-place finish at the IBM Qiskit Fall Fest 2025.",
         lead="A variational quantum classifier that re-encodes the input at several layers of the circuit. Described from the resume entry; the code is not part of this site.",
         body=mnist_body),
]

HEAD = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@TITLE@</title>
<meta name="claude:search" content="@SEARCH@">
<meta name="description" content="@SEARCH@">
<script>try{var t=localStorage.getItem("theme");if(t)document.documentElement.setAttribute("data-theme",t)}catch(e){}</script>
@FONTS@
<link rel="stylesheet" href="@R@assets/style.css"></head><body>
<header class="top"><div class="wrap"><a class="brand" href="@R@index.html">Akshith Gandham</a><nav><a href="@R@index.html#finding">The result</a><a href="@R@index.html#projects">Other work</a><a href="@R@index.html#research">Research</a></nav><button class="ghost" id="theme" type="button">Theme</button></div></header>
<main class="wrap">'''
FOOT = '''</main>
<footer><div class="wrap">Akshith Gandham, ASU. <a href="@GH@">GitHub</a> &middot; <a href="@LI@">LinkedIn</a>. Charts use committed results files; hover any chart for values and open its data table.</div></footer>
<script src="@R@assets/data/generated.js"></script><script src="@R@assets/data/curated.js"></script><script src="@R@assets/charts.js"></script><script src="@R@assets/demos.js"></script><script src="@R@assets/site.js"></script>
</body></html>'''


def page(title, search, body, R):
    out = HEAD + body + FOOT
    out = out.replace("@TITLE@", html.escape(title)).replace("@SEARCH@", html.escape(search, quote=True))
    out = out.replace("@FONTS@", FONTS).replace("@GH@", GH).replace("@LI@", LI)
    return out.replace("@R@", R)


def card(p, R):
    tags = "".join(f"<span>{t}</span>" for t in p["tags"])
    return (f'<a class="card" href="{R}projects/{p["slug"]}.html"><span class="kick">{p["kick"]}</span><h3>{p["title"]}</h3>'
            f'<p>{p["blurb"]}</p><div class="tags">{tags}</div><div class="big">{p["big"]}</div><span class="status">{p["status"]}</span></a>')


MAP = '''<div class="diagram"><svg viewBox="0 0 720 260" role="img" aria-label="Project dependency map">
<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--ink2)"/></marker></defs>
<g stroke="var(--ink2)" stroke-width="1.5" fill="none" marker-end="url(#ar)"><path d="M190 50H298"/><path d="M190 62L298 128"/><path d="M190 140H298"/></g>
<g font-size="13">
<rect x="20" y="25" width="170" height="50" rx="8" fill="var(--surface)" stroke="var(--s1)" stroke-width="2"/><text x="105" y="55" text-anchor="middle">LOB simulator</text>
<rect x="20" y="115" width="170" height="50" rx="8" fill="var(--surface)" stroke="var(--s2)" stroke-width="2"/><text x="105" y="145" text-anchor="middle">Statistical arbitrage</text>
<rect x="300" y="25" width="190" height="50" rx="8" fill="var(--surface)" stroke="var(--s3)" stroke-width="2"/><text x="395" y="55" text-anchor="middle">RL market maker</text>
<rect x="300" y="115" width="190" height="50" rx="8" fill="var(--surface)" stroke="var(--s7)" stroke-width="2"/><text x="395" y="145" text-anchor="middle">Execution TCA</text>
<rect x="540" y="25" width="160" height="50" rx="8" fill="var(--surface)" stroke="var(--axis)" stroke-width="2"/><text x="620" y="55" text-anchor="middle">Alpha factors</text>
<rect x="540" y="95" width="160" height="50" rx="8" fill="var(--surface)" stroke="var(--axis)" stroke-width="2"/><text x="620" y="125" text-anchor="middle">Options pricing</text>
<rect x="540" y="165" width="160" height="50" rx="8" fill="var(--surface)" stroke="var(--axis)" stroke-width="2"/><text x="620" y="195" text-anchor="middle">SDE risk pipeline</text>
<text x="20" y="250" style="fill:var(--ink2)" font-size="12">Arrows: the simulator feeds the RL agent and the cost study; stat arb feeds the cost study. Grey boxes stand alone.</text>
</g></svg></div>'''


def home():
    R = ""
    rows = [
        ("lob-simulator", "LOBsimulator", "Cython limit order book with informed and uninformed flow", "Market microstructure"),
        ("rl-market-maker", "RL market maker", "PPO quoting agent against the Avellaneda-Stoikov closed form", "Reinforcement learning"),
        ("pairs-trading", "Statistical arbitrage", "Kalman pairs trading, walk-forward, five look-ahead leaks closed", "Signal research"),
        ("execution-tca", "Execution TCA", "What trading costs, plus an interactive Almgren-Chriss trajectory", "Execution"),
        ("alpha-factor-research", "Alpha factor research", "Five S&amp;P 500 signals, most of which fail, with a bias audit", "Signal research"),
        ("causalframe", "CausalFrame", "Look-ahead leakage detector benchmarked against public tools, with a point-in-time audit", "Research tooling"),
        ("lob-replay", "LOBReplay", "Real ITCH replay of the engine and a market maker: edge does not survive queue position", "Market microstructure"),
        ("attention-margin", "Attention under weak signals", "Derived threshold, norm-versus-direction test and an order-book check with honest baselines", "Statistical learning"),
        ("options-pricing", "Options pricing", "Black-Scholes explorer, Heston calibration, arbitrage checks", "Derivatives"),
        ("quantum-stat-arb", "Quantum stat arb report", "Sourced assessment with one synthetic QUBO experiment", "Quantum"),
        ("quantum-mnist", "Data re-uploading classifier", "PennyLane circuit for MNIST; Qiskit Fall Fest first place", "Quantum"),
    ]
    rowhtml = "".join(f'<a class="row" href="projects/{a}.html"><span class="rk">{d}</span><span class="rn">{b}</span><span class="rd">{c}</span><span class="ra">&rarr;</span></a>' for a, b, c, d in rows)
    body = f'''<section class="hero"><div class="hero-grid"><div class="hero-text"><div class="eyebrow">Flagship project &middot; SDE risk pipeline</div>
<h1>I tested whether drift forecasts improve trade execution. They do not.</h1>
<p class="lead">Bayesian drift estimates fed a neural optimal-control solver for liquidating a two-asset book on real prices. Against a control that differed only in the drift input, every drift-aware policy cost more. I am Akshith Gandham, a math and CS student at ASU, and this is how I know.</p>
<div class="links"><a href="projects/sde-risk-pipeline.html">Read the full result</a><a href="{GH}/sde-risk-pipeline">Source</a></div></div>
<div class="hero-fig"><div data-chart="sde-forest"></div><p class="viz-note">Every interval sits right of zero: extra cost compared with a no-drift control.</p></div></div></section>
<section id="finding"><h2>How the result was earned</h2><p class="sub">A negative result is only worth reporting if the pipeline underneath it is trustworthy. Each stage was checked against something known.</p>
<div class="steps">
<div class="step"><span class="sn">1</span><h3>Estimates are calibrated</h3><p>The Bayesian network started overconfident (27% coverage of 95% bands). After rescaling, coverage was 95%. Real-price intervals were checked with conformal calibration.</p><b>94.6 to 96.7%</b></div>
<div class="step"><span class="sn">2</span><h3>The solver is right</h3><p>A neural HJB solver was scored against closed forms. Building in the known structure of the value function cut liquidation control error from 77% to 5.5%.</p><b>5.5% error</b></div>
<div class="step"><span class="sn">3</span><h3>Noise is removed first</h3><p>Seed noise of 0.039 was larger than any effect. Policy refinement through simulated paths cut it to about 0.002 before any comparison was made.</p><b>0.039 to 0.002</b></div>
<div class="step"><span class="sn">4</span><h3>The control isolates drift</h3><p>The comparison policy was refined the same way under zero drift, over 985 test windows with block-bootstrap intervals. Only the drift input differs.</p><b>+0.012 cost [+0.005, +0.019]</b></div>
</div></section>
<section id="projects"><h2>Other work</h2><p class="sub">Supporting projects across microstructure, signals, execution and derivatives. The simulator feeds the market-making agent and the cost study.</p><div class="rows">{rowhtml}</div></section>
<section id="research"><h2>Research and recognition</h2><div class="prose"><ul>
<li>First Place, IBM Qiskit Fall Fest (Fall 2025). Treasurer, ASU Quantum Club.</li>
<li>Research on equivariant Nash equilibria.</li>
<li>Research on redesigning public research in a competitive funding environment.</li></ul></div>
<div class="links"><a href="{GH}">GitHub</a><a href="{LI}">LinkedIn</a></div></section>'''
    return page("Akshith Gandham | I tested whether drift forecasts improve execution", "Quantitative research portfolio led by a stochastic control pipeline: Bayesian drift estimates fed a neural optimal-liquidation solver on real prices, and a controlled comparison showed no benefit. Supporting projects in microstructure, signals, execution and derivatives.", body, R)


def proj(i):
    p = PROJECTS[i]
    R = "../"
    repo = f'<a href="{GH}/{p["repo"]}">Source on GitHub</a>' if p["repo"] else ""
    prev = PROJECTS[i - 1] if i > 0 else None
    nxt = PROJECTS[i + 1] if i + 1 < len(PROJECTS) else None
    pn = ('<div class="pn">' + (f'<a href="{prev["slug"]}.html">&larr; {prev["title"]}</a>' if prev else "<span></span>")
          + (f'<a href="{nxt["slug"]}.html">{nxt["title"]} &rarr;</a>' if nxt else "<span></span>") + "</div>")
    body = (f'<div class="page-head"><div class="crumb"><a href="../index.html">Portfolio</a> / {p["title"]}</div><h1>{p["title"]}</h1>'
            f'<p class="lead">{p["lead"]}</p><div class="links">{repo}</div></div>' + p["body"]() + pn)
    return page(p["title"] + " | Akshith Gandham", p["search"], body, R)


if __name__ == "__main__":
    open("index.html", "w", encoding="utf-8").write(home())
    os.makedirs("projects", exist_ok=True)
    for i, p in enumerate(PROJECTS):
        open(f"projects/{p['slug']}.html", "w", encoding="utf-8").write(proj(i))
    print("built", len(PROJECTS) + 1, "pages")
