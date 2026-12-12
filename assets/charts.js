(function () {
  const NS = "http://www.w3.org/2000/svg";
  const el = (n, a, t) => {
    const e = document.createElementNS(NS, n);
    for (const k in a || {}) e.setAttribute(k, a[k]);
    if (t != null) e.textContent = t;
    return e;
  };
  const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const fmt = (v, d) => (d == null ? String(+v.toPrecision(4)) : v.toFixed(d));
  const SERIES = ["--s1", "--s2", "--s3", "--s4"];

  function niceTicks(lo, hi, n) {
    if (lo === hi) hi = lo + 1;
    const step0 = (hi - lo) / (n || 5);
    const mag = Math.pow(10, Math.floor(Math.log10(step0)));
    const r = step0 / mag;
    const step = (r < 1.5 ? 1 : r < 3 ? 2 : r < 7 ? 5 : 10) * mag;
    const out = [];
    for (let v = Math.floor(lo / step) * step; v <= Math.ceil(hi / step) * step + step * 1e-6; v += step) out.push(+v.toFixed(12));
    return out;
  }

  let tip;
  function tooltip(html, x, y) {
    if (!tip) {
      tip = document.createElement("div");
      tip.className = "viz-tip";
      document.body.appendChild(tip);
    }
    if (html == null) { tip.style.display = "none"; return; }
    tip.innerHTML = html;
    tip.style.display = "block";
    const w = tip.offsetWidth, h = tip.offsetHeight;
    const px = Math.min(x + 14, window.innerWidth - w - 8);
    tip.style.left = Math.max(8, px) + "px";
    tip.style.top = Math.max(8, y - h - 10) + "px";
  }

  function frame(host, spec, w, h, m) {
    const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, width: "100%", role: "img", "aria-label": spec.title || "chart" });
    svg.style.maxHeight = h + "px";
    return svg;
  }

  function yAxis(svg, scale, ticks, m, w, f) {
    ticks.forEach((t) => {
      const y = scale(t);
      svg.appendChild(el("line", { x1: m.l, x2: w - m.r, y1: y, y2: y, stroke: css("--grid"), "stroke-width": 1 }));
      svg.appendChild(el("text", { x: m.l - 8, y: y + 4, "text-anchor": "end", fill: css("--ink2"), "font-size": 11 }, f(t)));
    });
  }

  function legend(host, items) {
    if (items.length < 2) return;
    const d = document.createElement("div");
    d.className = "viz-legend";
    items.forEach((it) => {
      const s = document.createElement("span");
      s.innerHTML = `<i style="background:${it.color}"></i>${it.name}`;
      d.appendChild(s);
    });
    host.appendChild(d);
  }

  function table(host, head, rows) {
    const d = document.createElement("details");
    d.className = "viz-table";
    const t = `<table><thead><tr>${head.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows
      .map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`)
      .join("")}</tbody></table>`;
    d.innerHTML = `<summary>Data table</summary><div class="tbl">${t}</div>`;
    host.appendChild(d);
  }

  function lines(host, spec) {
    const w = Math.max(host.clientWidth || 640, 320), h = spec.h || 260;
    const m = { l: 52, r: 18, t: 12, b: 30 };
    const svg = frame(host, spec, w, h, m);
    const xs = spec.x;
    let lo = Infinity, hi = -Infinity;
    spec.series.forEach((s) => {
      s.y.forEach((v) => { lo = Math.min(lo, v); hi = Math.max(hi, v); });
      if (s.band) { s.band.lo.forEach((v) => (lo = Math.min(lo, v))); s.band.hi.forEach((v) => (hi = Math.max(hi, v))); }
    });
    (spec.refs || []).forEach((r) => { lo = Math.min(lo, r.y); hi = Math.max(hi, r.y); });
    const yt = niceTicks(lo, hi, 5);
    const x0 = xs[0], x1 = xs[xs.length - 1];
    const sx = (v) => m.l + ((v - x0) / (x1 - x0)) * (w - m.l - m.r);
    const sy = (v) => h - m.b - ((v - yt[0]) / (yt[yt.length - 1] - yt[0])) * (h - m.t - m.b);
    yAxis(svg, sy, yt, m, w, (t) => fmt(t, spec.yd));
    niceTicks(x0, x1, 6).filter((t) => t >= x0 && t <= x1).forEach((t) => {
      svg.appendChild(el("text", { x: sx(t), y: h - 10, "text-anchor": "middle", fill: css("--ink2"), "font-size": 11 }, (spec.xf || fmt)(t)));
    });
    svg.appendChild(el("line", { x1: m.l, x2: w - m.r, y1: sy(yt[0]), y2: sy(yt[0]), stroke: css("--axis"), "stroke-width": 1 }));
    (spec.refs || []).forEach((r) => {
      svg.appendChild(el("line", { x1: m.l, x2: w - m.r, y1: sy(r.y), y2: sy(r.y), stroke: css("--ink2"), "stroke-width": 1.5, "stroke-dasharray": "6 4" }));
      svg.appendChild(el("text", { x: w - m.r, y: sy(r.y) - 5, "text-anchor": "end", fill: css("--ink2"), "font-size": 11 }, r.label));
    });
    const cols = spec.series.map((s, i) => css(SERIES[i]));
    spec.series.forEach((s, i) => {
      if (s.band) {
        const up = s.band.hi.map((v, k) => `${sx(xs[k])},${sy(v)}`);
        const dn = s.band.lo.map((v, k) => `${sx(xs[k])},${sy(v)}`).reverse();
        svg.appendChild(el("polygon", { points: up.concat(dn).join(" "), fill: cols[i], opacity: 0.12 }));
      }
      svg.appendChild(el("polyline", { points: s.y.map((v, k) => `${sx(xs[k])},${sy(v)}`).join(" "), fill: "none", stroke: cols[i], "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }));
      const k = s.y.length - 1;
      svg.appendChild(el("circle", { cx: sx(xs[k]), cy: sy(s.y[k]), r: 4, fill: cols[i], stroke: css("--surface"), "stroke-width": 2 }));
    });
    const cross = el("line", { y1: m.t, y2: h - m.b, stroke: css("--axis"), "stroke-width": 1, opacity: 0 });
    svg.appendChild(cross);
    const dots = spec.series.map((s, i) => { const c = el("circle", { r: 4, fill: cols[i], stroke: css("--surface"), "stroke-width": 2, opacity: 0 }); svg.appendChild(c); return c; });
    const hit = el("rect", { x: m.l, y: m.t, width: w - m.l - m.r, height: h - m.t - m.b, fill: "transparent" });
    hit.addEventListener("mousemove", (e) => {
      const r = svg.getBoundingClientRect();
      const px = ((e.clientX - r.left) / r.width) * w;
      const t = x0 + ((px - m.l) / (w - m.l - m.r)) * (x1 - x0);
      let k = 0, best = Infinity;
      xs.forEach((v, j) => { const dd = Math.abs(v - t); if (dd < best) { best = dd; k = j; } });
      cross.setAttribute("x1", sx(xs[k])); cross.setAttribute("x2", sx(xs[k])); cross.setAttribute("opacity", 1);
      dots.forEach((d, i) => { d.setAttribute("cx", sx(xs[k])); d.setAttribute("cy", sy(spec.series[i].y[k])); d.setAttribute("opacity", 1); });
      tooltip(`<b>${(spec.xf || fmt)(xs[k])}</b>` + spec.series.map((s, i) => `<div><i style="background:${cols[i]}"></i>${s.name}: ${fmt(s.y[k], spec.yd)}</div>`).join(""), e.clientX, e.clientY);
    });
    hit.addEventListener("mouseleave", () => { cross.setAttribute("opacity", 0); dots.forEach((d) => d.setAttribute("opacity", 0)); tooltip(null); });
    svg.appendChild(hit);
    host.appendChild(svg);
    legend(host, spec.series.map((s, i) => ({ name: s.name, color: cols[i] })));
    const step = Math.max(1, Math.floor(xs.length / 40));
    const idx = xs.map((_, k) => k).filter((k) => k % step === 0 || k === xs.length - 1);
    table(host, [spec.xlabel || "x"].concat(spec.series.map((s) => s.name)), idx.map((k) => [(spec.xf || fmt)(xs[k])].concat(spec.series.map((s) => fmt(s.y[k], spec.yd)))));
  }

  function bars(host, spec) {
    const rows = spec.rows;
    const w = Math.max(host.clientWidth || 640, 320);
    const rh = 34, m = { l: Math.min(190, 14 + Math.max(...rows.map((r) => r.label.length)) * 6.4), r: 64, t: 8, b: 26 };
    const h = m.t + m.b + rows.length * rh;
    const svg = frame(host, spec, w, h, m);
    let lo = Math.min(0, ...rows.map((r) => r.value)), hi = Math.max(0, ...rows.map((r) => r.value));
    const t = niceTicks(lo, hi, 5);
    const sx = (v) => m.l + ((v - t[0]) / (t[t.length - 1] - t[0])) * (w - m.l - m.r);
    t.forEach((v) => {
      svg.appendChild(el("line", { x1: sx(v), x2: sx(v), y1: m.t, y2: h - m.b, stroke: css("--grid"), "stroke-width": 1 }));
      svg.appendChild(el("text", { x: sx(v), y: h - 8, "text-anchor": "middle", fill: css("--ink2"), "font-size": 11 }, fmt(v, spec.d)));
    });
    svg.appendChild(el("line", { x1: sx(0), x2: sx(0), y1: m.t, y2: h - m.b, stroke: css("--axis"), "stroke-width": 1 }));
    rows.forEach((r, i) => {
      const yc = m.t + i * rh + rh / 2, bh = 18;
      const col = r.color ? css(r.color) : spec.diverge ? css(r.value >= 0 ? "--s1" : "--s8") : css("--s1");
      const x0 = sx(0), x1 = sx(r.value);
      const left = Math.min(x0, x1), width = Math.max(Math.abs(x1 - x0), 1);
      const rr = Math.min(4, width / 2);
      const pos = r.value >= 0;
      const d = pos
        ? `M${left},${yc - bh / 2}H${left + width - rr}Q${left + width},${yc - bh / 2} ${left + width},${yc - bh / 2 + rr}V${yc + bh / 2 - rr}Q${left + width},${yc + bh / 2} ${left + width - rr},${yc + bh / 2}H${left}Z`
        : `M${left + width},${yc - bh / 2}H${left + rr}Q${left},${yc - bh / 2} ${left},${yc - bh / 2 + rr}V${yc + bh / 2 - rr}Q${left},${yc + bh / 2} ${left + rr},${yc + bh / 2}H${left + width}Z`;
      const bar = el("path", { d, fill: col });
      svg.appendChild(bar);
      svg.appendChild(el("text", { x: m.l - 8, y: yc + 4, "text-anchor": "end", fill: css("--ink"), "font-size": 12 }, r.label));
      svg.appendChild(el("text", { x: pos ? left + width + 6 : left - 6, y: yc + 4, "text-anchor": pos ? "start" : "end", fill: css("--ink"), "font-size": 12, "font-weight": 600 }, (r.text != null ? r.text : fmt(r.value, spec.d))));
      const hit = el("rect", { x: 0, y: yc - rh / 2, width: w, height: rh, fill: "transparent" });
      hit.addEventListener("mousemove", (e) => tooltip(`<b>${r.label}</b><div>${spec.vlabel || "value"}: ${fmt(r.value, spec.d)}</div>${r.note ? `<div>${r.note}</div>` : ""}`, e.clientX, e.clientY));
      hit.addEventListener("mouseleave", () => tooltip(null));
      svg.appendChild(hit);
    });
    host.appendChild(svg);
    table(host, ["Item", spec.vlabel || "Value", "Note"], rows.map((r) => [r.label, fmt(r.value, spec.d), r.note || ""]));
  }

  function forest(host, spec) {
    const rows = spec.rows;
    const w = Math.max(host.clientWidth || 640, 320);
    const rh = 38, m = { l: Math.min(220, 14 + Math.max(...rows.map((r) => r.label.length)) * 6.4), r: 22, t: 10, b: 38 };
    const h = m.t + m.b + rows.length * rh;
    const svg = frame(host, spec, w, h, m);
    const lo = Math.min(0, ...rows.map((r) => r.lo)), hi = Math.max(0, ...rows.map((r) => r.hi));
    const t = niceTicks(lo, hi, 6);
    const sx = (v) => m.l + ((v - t[0]) / (t[t.length - 1] - t[0])) * (w - m.l - m.r);
    t.forEach((v) => {
      svg.appendChild(el("line", { x1: sx(v), x2: sx(v), y1: m.t, y2: h - m.b, stroke: css("--grid"), "stroke-width": 1 }));
      svg.appendChild(el("text", { x: sx(v), y: h - 20, "text-anchor": "middle", fill: css("--ink2"), "font-size": 11 }, fmt(v, spec.d)));
    });
    svg.appendChild(el("line", { x1: sx(0), x2: sx(0), y1: m.t, y2: h - m.b, stroke: css("--ink2"), "stroke-width": 1.5, "stroke-dasharray": "6 4" }));
    svg.appendChild(el("text", { x: sx(0), y: h - 6, "text-anchor": "middle", fill: css("--ink2"), "font-size": 11 }, spec.zeroLabel || "no difference"));
    rows.forEach((r, i) => {
      const yc = m.t + i * rh + rh / 2;
      svg.appendChild(el("text", { x: m.l - 10, y: yc + 4, "text-anchor": "end", fill: css("--ink"), "font-size": 12 }, r.label));
      svg.appendChild(el("line", { x1: sx(r.lo), x2: sx(r.hi), y1: yc, y2: yc, stroke: css("--s1"), "stroke-width": 2, "stroke-linecap": "round" }));
      svg.appendChild(el("circle", { cx: sx(r.value), cy: yc, r: 5, fill: css("--s1"), stroke: css("--surface"), "stroke-width": 2 }));
      const hit = el("rect", { x: 0, y: yc - rh / 2, width: w, height: rh, fill: "transparent" });
      hit.addEventListener("mousemove", (e) => tooltip(`<b>${r.label}</b><div>${fmt(r.value, spec.d)} [${fmt(r.lo, spec.d)}, ${fmt(r.hi, spec.d)}]</div>`, e.clientX, e.clientY));
      hit.addEventListener("mouseleave", () => tooltip(null));
      svg.appendChild(hit);
    });
    host.appendChild(svg);
    table(host, ["Comparison", "Estimate", "95% CI low", "95% CI high"], rows.map((r) => [r.label, fmt(r.value, spec.d), fmt(r.lo, spec.d), fmt(r.hi, spec.d)]));
  }

  function columns(host, spec) {
    const w = Math.max(host.clientWidth || 640, 320), h = spec.h || 270;
    const m = { l: 48, r: 14, t: 12, b: 34 };
    const svg = frame(host, spec, w, h, m);
    const all = spec.series.flatMap((s) => s.values);
    const lo = Math.min(0, ...all), hi = Math.max(spec.max != null ? spec.max : 0, ...all, ...(spec.refs || []).map((r) => r.y));
    const yt = niceTicks(lo, hi, 5);
    const sy = (v) => h - m.b - ((v - yt[0]) / (yt[yt.length - 1] - yt[0])) * (h - m.t - m.b);
    yAxis(svg, sy, yt, m, w, (t) => fmt(t, spec.yd));
    svg.appendChild(el("line", { x1: m.l, x2: w - m.r, y1: sy(Math.max(0, yt[0])), y2: sy(Math.max(0, yt[0])), stroke: css("--axis"), "stroke-width": 1 }));
    const nC = spec.cats.length, nS = spec.series.length;
    const band = (w - m.l - m.r) / nC;
    const bw = Math.min(24, (band * 0.8) / nS - 2);
    const cols = spec.series.map((s, i) => css(SERIES[i]));
    spec.cats.forEach((c, ci) => {
      const cx = m.l + band * (ci + 0.5);
      const total = nS * bw + (nS - 1) * 2;
      svg.appendChild(el("text", { x: cx, y: h - 12, "text-anchor": "middle", fill: css("--ink2"), "font-size": 11 }, c));
      spec.series.forEach((s, si) => {
        const v = s.values[ci], x = cx - total / 2 + si * (bw + 2);
        const y0 = sy(Math.max(0, yt[0])), y1 = sy(v);
        const top = Math.min(y0, y1), ht = Math.max(Math.abs(y0 - y1), 1), rr = Math.min(4, ht / 2);
        const d = v >= 0
          ? `M${x},${y0}V${top + rr}Q${x},${top} ${x + rr},${top}H${x + bw - rr}Q${x + bw},${top} ${x + bw},${top + rr}V${y0}Z`
          : `M${x},${y0}V${top + ht - rr}Q${x},${top + ht} ${x + rr},${top + ht}H${x + bw - rr}Q${x + bw},${top + ht} ${x + bw},${top + ht - rr}V${y0}Z`;
        const bar = el("path", { d, fill: cols[si] });
        svg.appendChild(bar);
        const hit = el("rect", { x: x - 1, y: m.t, width: bw + 2, height: h - m.t - m.b, fill: "transparent" });
        hit.addEventListener("mousemove", (e) => tooltip(`<b>${c}</b><div><i style="background:${cols[si]}"></i>${s.name}: ${fmt(v, spec.yd)}</div>`, e.clientX, e.clientY));
        hit.addEventListener("mouseleave", () => tooltip(null));
        svg.appendChild(hit);
      });
    });
    (spec.refs || []).forEach((r) => {
      svg.appendChild(el("line", { x1: m.l, x2: w - m.r, y1: sy(r.y), y2: sy(r.y), stroke: css("--ink2"), "stroke-width": 1.5, "stroke-dasharray": "6 4" }));
      svg.appendChild(el("text", { x: w - m.r, y: sy(r.y) - 5, "text-anchor": "end", fill: css("--ink2"), "font-size": 11 }, r.label));
    });
    host.appendChild(svg);
    legend(host, spec.series.map((s, i) => ({ name: s.name, color: cols[i] })));
    table(host, [spec.xlabel || "Group"].concat(spec.series.map((s) => s.name)), spec.cats.map((c, ci) => [c].concat(spec.series.map((s) => fmt(s.values[ci], spec.yd)))));
  }

  const types = { lines, bars, forest, columns };

  function figure(slot, spec) {
    slot.innerHTML = "";
    const fig = document.createElement("figure");
    fig.className = "viz";
    if (spec.title) {
      const c = document.createElement("figcaption");
      c.innerHTML = `<h3>${spec.title}</h3>${spec.sub ? `<p>${spec.sub}</p>` : ""}`;
      fig.appendChild(c);
    }
    const plot = document.createElement("div");
    plot.className = "viz-plot";
    fig.appendChild(plot);
    slot.appendChild(fig);
    types[spec.type](fig, spec, plot);
    if (spec.note) { const n = document.createElement("p"); n.className = "viz-note"; n.innerHTML = spec.note; fig.appendChild(n); }
  }

  window.Viz = { figure, niceTicks, css };
})();
