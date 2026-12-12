(function () {
  function erf(x) {
    const s = x < 0 ? -1 : 1;
    x = Math.abs(x);
    const t = 1 / (1 + 0.3275911 * x);
    const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
    return s * y;
  }
  const N = (x) => 0.5 * (1 + erf(x / Math.SQRT2));
  const n = (x) => Math.exp(-0.5 * x * x) / Math.sqrt(2 * Math.PI);

  function bs(S, K, T, sig, r, call) {
    if (T <= 0 || sig <= 0) {
      const v = call ? Math.max(S - K, 0) : Math.max(K - S, 0);
      return { price: v, delta: call ? (S > K ? 1 : 0) : (S < K ? -1 : 0), gamma: 0, vega: 0, theta: 0 };
    }
    const d1 = (Math.log(S / K) + (r + 0.5 * sig * sig) * T) / (sig * Math.sqrt(T));
    const d2 = d1 - sig * Math.sqrt(T);
    const price = call ? S * N(d1) - K * Math.exp(-r * T) * N(d2) : K * Math.exp(-r * T) * N(-d2) - S * N(-d1);
    const delta = call ? N(d1) : N(d1) - 1;
    const gamma = n(d1) / (S * sig * Math.sqrt(T));
    const vega = (S * n(d1) * Math.sqrt(T)) / 100;
    const thetaYear = -(S * n(d1) * sig) / (2 * Math.sqrt(T)) + (call ? -r * K * Math.exp(-r * T) * N(d2) : r * K * Math.exp(-r * T) * N(-d2));
    return { price, delta, gamma, vega, theta: thetaYear / 365 };
  }

  function ac(kappa, t) {
    if (kappa < 1e-6) return 1 - t;
    return Math.sinh(kappa * (1 - t)) / Math.sinh(kappa);
  }

  function slider(label, id, min, max, step, val, fmt) {
    return `<label class="ctl" for="${id}"><span>${label}</span><input id="${id}" type="range" min="${min}" max="${max}" step="${step}" value="${val}"><output id="${id}-o">${fmt(val)}</output></label>`;
  }

  function demoAC(host) {
    host.innerHTML = `<div class="demo">${slider("Risk aversion κ", "ac-k", -2, 1, 0.01, 0.3, (v) => Math.pow(10, v).toFixed(2))}<div id="ac-plot"></div><p class="viz-note" id="ac-read"></p></div>`;
    const input = host.querySelector("#ac-k"), out = host.querySelector("#ac-k-o"), read = host.querySelector("#ac-read");
    function draw() {
      const k = Math.pow(10, +input.value);
      out.textContent = k.toFixed(2);
      const xs = Array.from({ length: 101 }, (_, i) => i / 100);
      Viz.figure(host.querySelector("#ac-plot"), {
        type: "lines", title: "Remaining position over the trading window", sub: "Closed form x(t) = sinh(κ(T−t)) / sinh(κT), with T = 1 and the starting position set to 1. Computed live in this page.",
        x: xs, xf: (v) => v.toFixed(1), xlabel: "t / T", yd: 2, h: 250,
        series: [{ name: "Almgren-Chriss", y: xs.map((t) => ac(k, t)) }, { name: "TWAP (κ → 0)", y: xs.map((t) => 1 - t) }],
      });
      read.textContent = `At κ = ${k.toFixed(2)}, ${(100 * (1 - ac(k, 0.5))).toFixed(0)}% of the position is sold by the halfway point. TWAP sells 50%.`;
    }
    input.addEventListener("input", draw);
    window.addEventListener("themechange", draw);
    draw();
  }

  function demoBS(host) {
    host.innerHTML = `<div class="demo"><div class="ctls">
      ${slider("Spot S", "bs-s", 50, 150, 1, 100, (v) => v)}
      ${slider("Strike K", "bs-k", 50, 150, 1, 100, (v) => v)}
      ${slider("Maturity T (years)", "bs-t", 0.05, 2, 0.05, 1, (v) => (+v).toFixed(2))}
      ${slider("Volatility σ", "bs-v", 0.05, 0.8, 0.01, 0.2, (v) => (+v).toFixed(2))}
      ${slider("Rate r", "bs-r", 0, 0.1, 0.005, 0.05, (v) => (+v).toFixed(3))}
      <div class="seg" role="group" aria-label="Option type"><button type="button" id="bs-call" aria-pressed="true">Call</button><button type="button" id="bs-put" aria-pressed="false">Put</button></div>
      </div><div class="tiles small" id="bs-out"></div><div id="bs-plot"></div></div>`;
    let call = true;
    const q = (id) => host.querySelector(id);
    function val(id) { return +q(id).value; }
    function draw() {
      ["bs-s", "bs-k", "bs-t", "bs-v", "bs-r"].forEach((id) => {
        const v = val("#" + id);
        q("#" + id + "-o").textContent = id === "bs-t" || id === "bs-v" ? v.toFixed(2) : id === "bs-r" ? v.toFixed(3) : v;
      });
      const S = val("#bs-s"), K = val("#bs-k"), T = val("#bs-t"), sg = val("#bs-v"), r = val("#bs-r");
      const g = bs(S, K, T, sg, r, call);
      q("#bs-out").innerHTML = [["Price", g.price.toFixed(2)], ["Delta", g.delta.toFixed(3)], ["Gamma", g.gamma.toFixed(4)], ["Vega per vol pt", g.vega.toFixed(3)], ["Theta per day", g.theta.toFixed(3)]]
        .map(([a, b]) => `<div class="tile"><span class="tl">${a}</span><span class="tv">${b}</span></div>`).join("");
      const xs = Array.from({ length: 101 }, (_, i) => 50 + i);
      Viz.figure(q("#bs-plot"), {
        type: "lines", title: "Option value against spot", sub: "Black-Scholes value today and the payoff at expiry. Closed form, computed live in this page.",
        x: xs, xf: (v) => v.toFixed(0), xlabel: "Spot", yd: 2, h: 250,
        series: [{ name: "Value today", y: xs.map((s) => bs(s, K, T, sg, r, call).price) }, { name: "Payoff at expiry", y: xs.map((s) => (call ? Math.max(s - K, 0) : Math.max(K - s, 0))) }],
      });
    }
    host.querySelectorAll("input").forEach((i) => i.addEventListener("input", draw));
    q("#bs-call").addEventListener("click", () => { call = true; q("#bs-call").setAttribute("aria-pressed", true); q("#bs-put").setAttribute("aria-pressed", false); draw(); });
    q("#bs-put").addEventListener("click", () => { call = false; q("#bs-put").setAttribute("aria-pressed", true); q("#bs-call").setAttribute("aria-pressed", false); draw(); });
    window.addEventListener("themechange", draw);
    draw();
  }

  const api = { demoAC, demoBS, bs, ac, N };
  if (typeof module !== "undefined") module.exports = api;
  else window.Demos = api;
})();
