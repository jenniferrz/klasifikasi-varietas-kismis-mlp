"""
Komponen interaktif animasi arsitektur Multilayer Perceptron (7 -> 128 -> 64 -> 1)
menggunakan Streamlit Custom Components v2 (st.components.v2.component).

Seluruh bobot, bias, aktivasi tanh, dan keluaran sigmoid dihitung langsung dari
artefak model asli (scaler.joblib & mlp_best_model.joblib).
"""

from __future__ import annotations

import numpy as np
import streamlit as st

_HTML = """
<div class="nn-wrap">
  <div class="nn-toolbar">
    <div class="nn-filters" id="nn-filters">
      <button type="button" data-layer="all" class="nn-chip active">Semua layer</button>
      <button type="button" data-layer="input" class="nn-chip">Input (7)</button>
      <button type="button" data-layer="h1" class="nn-chip">Hidden 1 (128)</button>
      <button type="button" data-layer="h2" class="nn-chip">Hidden 2 (64)</button>
      <button type="button" data-layer="output" class="nn-chip">Output (1)</button>
    </div>
    <div class="nn-modes" id="nn-modes">
      <button type="button" data-mode="fwd" class="nn-btn active-fwd">Forward pass</button>
      <button type="button" data-mode="bwd" class="nn-btn">Backward pass</button>
      <button type="button" data-mode="pause" class="nn-btn">Jeda</button>
    </div>
  </div>

  <div class="nn-legend-bar">
    <div class="nn-legend-items">
      <span><i class="swatch pos"></i>Bobot positif (W &ge; 0)</span>
      <span><i class="swatch neg"></i>Bobot negatif (W &lt; 0)</span>
      <span>Klik neuron mana saja untuk inspeksi rumus &amp; bobot asli</span>
    </div>
    <span class="nn-param-pill" id="nn-param-pill">9.345 parameter</span>
  </div>

  <div class="nn-grid">
    <div class="nn-canvas-box">
      <svg id="nn-svg" viewBox="0 0 790 475" preserveAspectRatio="xMidYMid meet">
        <g id="nn-edges"></g>
        <g id="nn-pulses"></g>
        <g id="nn-nodes"></g>
      </svg>
    </div>

    <div class="nn-inspector">
      <div class="insp-head">
        <div>
          <div class="insp-title" id="insp-title">Output Layer — Neuron O1</div>
          <div class="insp-sub" id="insp-sub">Klik neuron pada diagram untuk melihat perhitungan detail</div>
        </div>
        <span class="insp-badge" id="insp-badge">Sigmoid</span>
      </div>
      <div class="insp-body" id="insp-body"></div>
    </div>
  </div>
</div>
"""

_CSS = """
:host {
  display: block;
  font-family: var(--st-font, 'Inter', -apple-system, BlinkMacSystemFont, sans-serif);
  color: #0F172A;
}
* { box-sizing: border-box; }
.nn-wrap {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
}
.nn-toolbar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
}
.nn-filters, .nn-modes {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
}
.nn-chip, .nn-btn {
  border: 1px solid #DDE3DA;
  background: #F8FAF7;
  color: #334155;
  font-size: 0.76rem;
  font-weight: 600;
  padding: 0.32rem 0.7rem;
  border-radius: 999px;
  cursor: pointer;
  transition: all 0.15s ease;
}
.nn-chip:hover, .nn-btn:hover {
  border-color: #059669;
  color: #0F172A;
}
.nn-chip.active {
  background: #ECFDF5;
  color: #047857;
  border-color: #A7F3D0;
}
.nn-btn.active-fwd {
  background: #059669;
  color: #FFFFFF;
  border-color: #059669;
}
.nn-btn.active-bwd {
  background: #E11D48;
  color: #FFFFFF;
  border-color: #E11D48;
}
.nn-btn.active-pause {
  background: #0F172A;
  color: #FFFFFF;
  border-color: #0F172A;
}
.nn-legend-bar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.73rem;
  color: #64748B;
  padding-bottom: 0.45rem;
  border-bottom: 1px solid #EEF2EC;
}
.nn-legend-items {
  display: flex;
  flex-wrap: wrap;
  gap: 0.9rem;
  align-items: center;
}
.swatch {
  display: inline-block;
  width: 12px;
  height: 3px;
  border-radius: 2px;
  margin-right: 5px;
  vertical-align: middle;
}
.swatch.pos { background: #059669; }
.swatch.neg { background: #E11D48; }
.nn-param-pill {
  background: #F1F5F0;
  color: #0F172A;
  font-weight: 600;
  padding: 0.18rem 0.65rem;
  border-radius: 999px;
  border: 1px solid #DDE3DA;
}
.nn-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr);
  gap: 0.85rem;
  align-items: stretch;
}
@media (max-width: 900px) {
  .nn-grid { grid-template-columns: 1fr; }
}
.nn-canvas-box {
  background: #F8FAF7;
  border: 1px solid #E2E8DF;
  border-radius: 0.9rem;
  padding: 0.45rem;
  display: flex;
  align-items: center;
}
#nn-svg {
  width: 100%;
  height: auto;
  user-select: none;
}
@keyframes nnFlowFwd {
  to { stroke-dashoffset: -24; }
}
@keyframes nnFlowBwd {
  to { stroke-dashoffset: 24; }
}
.edge-fwd {
  stroke-dasharray: 6 6;
  animation: nnFlowFwd 1.15s linear infinite;
}
.edge-bwd {
  stroke-dasharray: 6 6;
  animation: nnFlowBwd 1.15s linear infinite;
}
.nn-node {
  cursor: pointer;
}
.nn-node circle.outer {
  transition: stroke-width 0.15s ease;
}
.nn-node:hover circle.outer {
  stroke-width: 3.2px;
}
.nn-inspector {
  background: #F8FAF7;
  border: 1px solid #E2E8DF;
  border-radius: 0.9rem;
  padding: 0.85rem;
  display: flex;
  flex-direction: column;
  min-height: 360px;
}
.insp-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 0.5rem;
  padding-bottom: 0.55rem;
  border-bottom: 1px solid #E2E8DF;
  margin-bottom: 0.6rem;
}
.insp-title {
  font-size: 0.88rem;
  font-weight: 700;
  color: #0F172A;
}
.insp-sub {
  font-size: 0.72rem;
  color: #64748B;
  margin-top: 0.12rem;
}
.insp-badge {
  background: #ECFDF5;
  color: #047857;
  border: 1px solid #A7F3D0;
  font-size: 0.72rem;
  font-weight: 700;
  padding: 0.18rem 0.6rem;
  border-radius: 999px;
  white-space: nowrap;
}
.insp-body {
  font-size: 0.76rem;
  color: #334155;
  display: flex;
  flex-direction: column;
  gap: 0.48rem;
}
.stat-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.4rem;
}
.stat-tile {
  background: #FFFFFF;
  border: 1px solid #E2E8DF;
  border-radius: 0.6rem;
  padding: 0.42rem 0.5rem;
}
.stat-lbl {
  font-size: 0.66rem;
  color: #64748B;
  margin-bottom: 0.1rem;
}
.stat-val {
  font-size: 0.82rem;
  font-weight: 700;
  color: #0F172A;
  font-variant-numeric: tabular-nums;
}
.stat-val.pos { color: #047857; }
.stat-val.neg { color: #BE123C; }
.stat-val.amb { color: #B45309; }
.formula-box {
  background: #FFFFFF;
  border: 1px solid #E2E8DF;
  border-radius: 0.6rem;
  padding: 0.45rem 0.6rem;
  font-size: 0.73rem;
  line-height: 1.45;
}
.w-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.72rem;
  font-variant-numeric: tabular-nums;
}
.w-table th {
  text-align: left;
  color: #64748B;
  font-weight: 600;
  padding: 0.25rem 0.3rem;
  border-bottom: 1px solid #DDE3DA;
}
.w-table td {
  padding: 0.24rem 0.3rem;
  border-bottom: 1px solid #EEF2EC;
}
.mono-pos { color: #047857; font-weight: 600; }
.mono-neg { color: #BE123C; font-weight: 600; }
"""

_JS = """
const INSTANCES = new WeakMap();

function fmtSigned(v, d = 4) {
  const n = Number(v) || 0;
  return (n >= 0 ? "+" : "") + n.toFixed(d);
}

export default function (component) {
  const { data, parentElement } = component;
  if (!data || !data.inputs) return;

  let st = INSTANCES.get(parentElement);
  if (!st) {
    st = {
      mode: "fwd",
      selected: { type: "node", id: "O1" },
      rafId: null,
      pulses: [],
      data: data,
    };
    INSTANCES.set(parentElement, st);
  }
  st.data = data;

  const svgEdges = parentElement.querySelector("#nn-edges");
  const svgPulses = parentElement.querySelector("#nn-pulses");
  const svgNodes = parentElement.querySelector("#nn-nodes");
  const paramPill = parentElement.querySelector("#nn-param-pill");
  const filterWrap = parentElement.querySelector("#nn-filters");
  const modeWrap = parentElement.querySelector("#nn-modes");

  if (paramPill && data.param_summary) {
    paramPill.textContent = `${data.param_summary.total.toLocaleString("id-ID")} parameter (7 → 128 → 64 → 1)`;
  }

  function getPositions() {
    const d = st.data;
    const yStart = 76;
    const yStep = 49;
    const inputs = d.inputs.map((item, i) => ({ ...item, x: 145, y: yStart + i * yStep }));
    const h1 = d.h1.map((item, i) => ({ ...item, x: 335, y: yStart + i * yStep }));
    const h2 = d.h2.map((item, i) => ({ ...item, x: 525, y: yStart + i * yStep }));
    const out = { ...d.out, x: 680, y: 223 };
    return { inputs, h1, h2, out };
  }

  function isHighlighted(srcId, dstId, stage) {
    const sel = st.selected;
    if (sel.type === "layer") {
      if (sel.id === "all") return true;
      if (sel.id === "input") return stage === 0;
      if (sel.id === "h1") return stage === 0 || stage === 1;
      if (sel.id === "h2") return stage === 1 || stage === 2;
      if (sel.id === "output") return stage === 2;
    }
    return sel.id === srcId || sel.id === dstId;
  }

  function startPulses(activeEdges) {
    if (st.rafId) {
      cancelAnimationFrame(st.rafId);
      st.rafId = null;
    }
    if (!svgPulses) return;
    if (st.mode === "pause" || activeEdges.length === 0) {
      svgPulses.innerHTML = "";
      return;
    }
    const step = Math.max(1, Math.floor(activeEdges.length / 26));
    const chosen = activeEdges
      .filter((_, idx) => idx % step === 0)
      .slice(0, 28)
      .map((e, i) => ({ ...e, offset: (i * 0.11 + e.stage * 0.25) % 1 }));

    svgPulses.innerHTML = chosen
      .map((_, i) => `<circle data-p="${i}" r="3.1" opacity="0.92"></circle>`)
      .join("");
    const circles = Array.from(svgPulses.querySelectorAll("circle"));

    let last = performance.now();
    function tick(now) {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      const speed = 0.58;
      for (let i = 0; i < chosen.length; i++) {
        const p = chosen[i];
        p.offset = (p.offset + dt * speed) % 1;
        const t = st.mode === "fwd" ? p.offset : 1 - p.offset;
        const cx = p.x1 + (p.x2 - p.x1) * t;
        const cy = p.y1 + (p.y2 - p.y1) * t;
        const c = circles[i];
        if (c) {
          c.setAttribute("cx", cx.toFixed(1));
          c.setAttribute("cy", cy.toFixed(1));
          c.setAttribute("fill", st.mode === "bwd" ? "#E11D48" : p.color);
        }
      }
      if (st.mode !== "pause") {
        st.rafId = requestAnimationFrame(tick);
      }
    }
    st.rafId = requestAnimationFrame(tick);
  }

  function updateToolbar() {
    filterWrap.querySelectorAll("button").forEach((btn) => {
      const lyr = btn.getAttribute("data-layer");
      btn.classList.toggle("active", st.selected.type === "layer" && st.selected.id === lyr);
    });
    modeWrap.querySelectorAll("button").forEach((btn) => {
      const m = btn.getAttribute("data-mode");
      btn.classList.remove("active-fwd", "active-bwd", "active-pause");
      if (m === st.mode) {
        btn.classList.add(m === "fwd" ? "active-fwd" : m === "bwd" ? "active-bwd" : "active-pause");
      }
    });
  }

  function renderInspector(pos) {
    const d = st.data;
    const titleEl = parentElement.querySelector("#insp-title");
    const subEl = parentElement.querySelector("#insp-sub");
    const badgeEl = parentElement.querySelector("#insp-badge");
    const bodyEl = parentElement.querySelector("#insp-body");
    if (!titleEl || !bodyEl) return;

    const sel = st.selected;
    if (sel.type === "node" && sel.id.startsWith("I")) {
      const idx = d.inputs.findIndex((x) => x.id === sel.id);
      const inp = d.inputs[idx >= 0 ? idx : 0];
      titleEl.textContent = `Input ${inp.id} — ${inp.name}`;
      subEl.textContent = "Fitur distandardisasi dengan StandardScaler dari 720 data latih";
      badgeEl.textContent = `z = ${fmtSigned(inp.z, 2)}`;
      const rows = d.h1
        .map((h, j) => {
          const w = d.w_ih1[inp.idx][j];
          const prod = inp.z * w;
          return `<tr><td>${inp.id} &rarr; ${h.label}</td><td class="${w >= 0 ? "mono-pos" : "mono-neg"}">${fmtSigned(w)}</td><td>${fmtSigned(prod)}</td></tr>`;
        })
        .join("");
      bodyEl.innerHTML = `
        <div class="stat-grid">
          <div class="stat-tile"><div class="stat-lbl">Nilai input</div><div class="stat-val">${Number(inp.raw).toFixed(2)}</div></div>
          <div class="stat-tile"><div class="stat-lbl">Mean latih</div><div class="stat-val">${Number(inp.mean).toFixed(2)}</div></div>
          <div class="stat-tile"><div class="stat-lbl">Skor-z</div><div class="stat-val ${inp.z >= 0 ? "amb" : "pos"}">${fmtSigned(inp.z, 3)}</div></div>
        </div>
        <div class="formula-box">Rumus standardisasi: <b>z = (x &minus; mean) / std</b>. Sinyal <b>z</b> dikirim ke seluruh 128 neuron Hidden 1.</div>
        <table class="w-table">
          <thead><tr><th>Koneksi (7 utama)</th><th>Bobot W1</th><th>z &middot; W1</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>`;
      return;
    }

    if (sel.type === "node" && sel.id.startsWith("H1_")) {
      const j = d.h1.findIndex((x) => x.id === sel.id);
      const h = d.h1[j >= 0 ? j : 0];
      titleEl.textContent = `Hidden Layer 1 — ${h.label} (dari 128)`;
      subEl.textContent = "Menerima 7 fitur z-score, menjumlahkan bias b1, lalu aktivasi tanh";
      badgeEl.textContent = `a = ${fmtSigned(h.a, 3)}`;
      const rows = d.inputs
        .map((inp, i) => {
          const w = d.w_ih1[i][j];
          return `<tr><td>${inp.short} (${fmtSigned(inp.z, 2)})</td><td class="${w >= 0 ? "mono-pos" : "mono-neg"}">${fmtSigned(w)}</td><td>${fmtSigned(inp.z * w)}</td></tr>`;
        })
        .join("");
      bodyEl.innerHTML = `
        <div class="stat-grid">
          <div class="stat-tile"><div class="stat-lbl">Bias (b1)</div><div class="stat-val">${fmtSigned(h.b)}</div></div>
          <div class="stat-tile"><div class="stat-lbl">Net z1</div><div class="stat-val">${fmtSigned(h.z)}</div></div>
          <div class="stat-tile"><div class="stat-lbl">tanh(z1)</div><div class="stat-val ${h.a >= 0 ? "pos" : "neg"}">${fmtSigned(h.a)}</div></div>
        </div>
        <div class="formula-box">Aktivasi <b>a1 = tanh(&Sigma; z_i &middot; W1 + b1)</b> menghasilkan rentang [-1, +1] yang terpusat di nol.</div>
        <table class="w-table">
          <thead><tr><th>Input (z)</th><th>Bobot W1</th><th>z &middot; W1</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>`;
      return;
    }

    if (sel.type === "node" && sel.id.startsWith("H2_")) {
      const k = d.h2.findIndex((x) => x.id === sel.id);
      const h = d.h2[k >= 0 ? k : 0];
      titleEl.textContent = `Hidden Layer 2 — ${h.label} (dari 64)`;
      subEl.textContent = "Menggabungkan 128 sinyal Hidden 1 dan mengirim kontribusi ke Output O1";
      badgeEl.textContent = `a = ${fmtSigned(h.a, 3)}`;
      const rows = d.h1
        .map((h1n, j) => {
          const w = d.w_h1h2[j][k];
          return `<tr><td>${h1n.label} (a=${fmtSigned(h1n.a, 2)})</td><td class="${w >= 0 ? "mono-pos" : "mono-neg"}">${fmtSigned(w)}</td><td>${fmtSigned(h1n.a * w)}</td></tr>`;
        })
        .join("");
      bodyEl.innerHTML = `
        <div class="stat-grid">
          <div class="stat-tile"><div class="stat-lbl">Net z2</div><div class="stat-val">${fmtSigned(h.z)}</div></div>
          <div class="stat-tile"><div class="stat-lbl">tanh(z2)</div><div class="stat-val ${h.a >= 0 ? "pos" : "neg"}">${fmtSigned(h.a)}</div></div>
          <div class="stat-tile"><div class="stat-lbl">Ke O1 (a&middot;W3)</div><div class="stat-val ${h.contrib_out >= 0 ? "amb" : "pos"}">${fmtSigned(h.contrib_out)}</div></div>
        </div>
        <div class="formula-box">Bobot ke Output O1: <b>W3 = ${fmtSigned(h.w_out)}</b>. Kontribusi positif mendorong prediksi ke <b>Besni (1)</b>, negatif ke <b>Kecimen (0)</b>.</div>
        <table class="w-table">
          <thead><tr><th>Hidden 1 (7 utama)</th><th>Bobot W2</th><th>a1 &middot; W2</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>`;
      return;
    }

    if (sel.type === "layer" && sel.id !== "output") {
      const lid = sel.id;
      titleEl.textContent =
        lid === "input" ? "Ringkasan Input Layer (7 fitur)" :
        lid === "h1" ? "Ringkasan Hidden Layer 1 (128 neuron tanh)" :
        lid === "h2" ? "Ringkasan Hidden Layer 2 (64 neuron tanh)" :
        "Ringkasan Arsitektur MLP Tuned (7 → 128 → 64 → 1)";
      subEl.textContent = "Semua nilai dihitung langsung pada sampel input aktif saat ini";
      badgeEl.textContent = lid.toUpperCase();
      const rows = d.h2
        .map(
          (h) =>
            `<tr><td>${h.label}</td><td>${fmtSigned(h.a, 3)}</td><td class="${h.w_out >= 0 ? "mono-pos" : "mono-neg"}">${fmtSigned(h.w_out, 3)}</td><td>${fmtSigned(h.contrib_out, 3)}</td></tr>`
        )
        .join("");
      bodyEl.innerHTML = `
        <div class="stat-grid">
          <div class="stat-tile"><div class="stat-lbl">Bobot (W)</div><div class="stat-val">${d.param_summary.w_total.toLocaleString("id-ID")}</div></div>
          <div class="stat-tile"><div class="stat-lbl">Bias (b)</div><div class="stat-val">${d.param_summary.b_total}</div></div>
          <div class="stat-tile"><div class="stat-lbl">P(Besni)</div><div class="stat-val">${(d.out.y_hat * 100).toFixed(2)}%</div></div>
        </div>
        <div class="formula-box">Diagram menampilkan <b>7 neuron paling dominan</b> pada masing-masing hidden layer agar aliran sinyal tetap terbaca jelas tanpa menumpuk 8.192 garis sekaligus.</div>
        <table class="w-table">
          <thead><tr><th>Top-7 Hidden 2</th><th>a2</th><th>W3</th><th>a2 &middot; W3</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>`;
      return;
    }

    // Default: Output O1
    const out = d.out;
    titleEl.textContent = "Output Layer — Neuron O1 (Sigmoid)";
    subEl.textContent = "Menggabungkan seluruh 64 neuron Hidden 2 menjadi probabilitas P(Besni)";
    badgeEl.textContent = `${out.pred_label} (${(Math.max(out.y_hat, 1 - out.y_hat) * 100).toFixed(1)}%)`;
    const rows = d.h2
      .map(
        (h) =>
          `<tr><td>${h.label} (a=${fmtSigned(h.a, 2)})</td><td class="${h.w_out >= 0 ? "mono-pos" : "mono-neg"}">${fmtSigned(h.w_out)}</td><td>${fmtSigned(h.contrib_out)}</td></tr>`
      )
      .join("");
    bodyEl.innerHTML = `
      <div class="stat-grid">
        <div class="stat-tile"><div class="stat-lbl">Bias (b3)</div><div class="stat-val">${fmtSigned(out.b)}</div></div>
        <div class="stat-tile"><div class="stat-lbl">Logit z_out</div><div class="stat-val">${fmtSigned(out.z_out, 3)}</div></div>
        <div class="stat-tile"><div class="stat-lbl">&sigma;(z_out)</div><div class="stat-val ${out.pred_class === 1 ? "amb" : "pos"}">${out.y_hat.toFixed(4)}</div></div>
      </div>
      <div class="formula-box">
        <b>z_out</b> = ${fmtSigned(out.top7_sum, 3)} <i>(7 neuron utama)</i> + ${fmtSigned(out.rest57_sum, 3)} <i>(57 neuron lainnya)</i> + ${fmtSigned(out.b, 3)} <i>(bias)</i> = <b>${fmtSigned(out.z_out, 3)}</b>.<br>
        Keputusan: <b>${out.pred_label} (Kelas ${out.pred_class})</b>.
      </div>
      <table class="w-table">
        <thead><tr><th>Top-7 Hidden 2</th><th>Bobot W3</th><th>Kontribusi</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>`;
  }

  function render() {
    const d = st.data;
    const pos = getPositions();
    const maxW1 = Math.max(...d.w_ih1.flat().map(Math.abs), 0.1);
    const maxW2 = Math.max(...d.w_h1h2.flat().map(Math.abs), 0.1);
    const maxW3 = Math.max(...d.w_h2o.map(Math.abs), 0.1);

    let edgesHtml = `
      <text x="145" y="24" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">Input Layer (7)</text>
      <text x="145" y="39" text-anchor="middle" font-size="9.5" fill="#64748B">Skor-z StandardScaler</text>
      <text x="335" y="24" text-anchor="middle" font-size="11.5" font-weight="700" fill="#047857">Hidden 1 (128)</text>
      <text x="335" y="39" text-anchor="middle" font-size="9.5" fill="#64748B">Top-7 aktif &bull; tanh</text>
      <text x="525" y="24" text-anchor="middle" font-size="11.5" font-weight="700" fill="#B45309">Hidden 2 (64)</text>
      <text x="525" y="39" text-anchor="middle" font-size="9.5" fill="#64748B">Top-7 dominan &bull; tanh</text>
      <text x="680" y="24" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F172A">Output (1)</text>
      <text x="680" y="39" text-anchor="middle" font-size="9.5" fill="#64748B">Sigmoid P(Besni)</text>
    `;

    const activeEdges = [];
    const animCls = st.mode === "pause" ? "" : st.mode === "fwd" ? "edge-fwd" : "edge-bwd";

    // Stage 0: Input -> H1
    pos.inputs.forEach((src, i) => {
      pos.h1.forEach((dst, j) => {
        const w = d.w_ih1[i][j];
        const hl = isHighlighted(src.id, dst.id, 0);
        const col = w >= 0 ? "#059669" : "#E11D48";
        const sw = (0.65 + (Math.abs(w) / maxW1) * 2.1).toFixed(2);
        const op = hl ? (st.selected.id === "all" ? 0.34 : 0.82) : 0.06;
        edgesHtml += `<line x1="${src.x}" y1="${src.y}" x2="${dst.x}" y2="${dst.y}" stroke="${col}" stroke-width="${sw}" stroke-opacity="${op}" class="${hl ? animCls : ""}" />`;
        if (hl) activeEdges.push({ x1: src.x, y1: src.y, x2: dst.x, y2: dst.y, color: col, stage: 0 });
      });
    });

    // Stage 1: H1 -> H2
    pos.h1.forEach((src, j) => {
      pos.h2.forEach((dst, k) => {
        const w = d.w_h1h2[j][k];
        const hl = isHighlighted(src.id, dst.id, 1);
        const col = w >= 0 ? "#059669" : "#E11D48";
        const sw = (0.65 + (Math.abs(w) / maxW2) * 2.1).toFixed(2);
        const op = hl ? (st.selected.id === "all" ? 0.34 : 0.82) : 0.06;
        edgesHtml += `<line x1="${src.x}" y1="${src.y}" x2="${dst.x}" y2="${dst.y}" stroke="${col}" stroke-width="${sw}" stroke-opacity="${op}" class="${hl ? animCls : ""}" />`;
        if (hl) activeEdges.push({ x1: src.x, y1: src.y, x2: dst.x, y2: dst.y, color: col, stage: 1 });
      });
    });

    // Stage 2: H2 -> Out
    pos.h2.forEach((src, k) => {
      const dst = pos.out;
      const w = d.w_h2o[k];
      const hl = isHighlighted(src.id, dst.id, 2);
      const col = w >= 0 ? "#059669" : "#E11D48";
      const sw = (1.0 + (Math.abs(w) / maxW3) * 2.7).toFixed(2);
      const op = hl ? 0.88 : 0.08;
      edgesHtml += `<line x1="${src.x}" y1="${src.y}" x2="${dst.x}" y2="${dst.y}" stroke="${col}" stroke-width="${sw}" stroke-opacity="${op}" class="${hl ? animCls : ""}" />`;
      if (hl) activeEdges.push({ x1: src.x, y1: src.y, x2: dst.x, y2: dst.y, color: col, stage: 2 });
    });

    // Summary pills for remaining hidden neurons
    edgesHtml += `
      <rect x="275" y="405" width="120" height="22" rx="11" fill="#FFFFFF" stroke="#DDE3DA" />
      <text x="335" y="420" text-anchor="middle" font-size="9.5" font-weight="600" fill="#475569">+121 neuron lainnya</text>
      <rect x="468" y="405" width="114" height="22" rx="11" fill="#FFFFFF" stroke="#DDE3DA" />
      <text x="525" y="420" text-anchor="middle" font-size="9.5" font-weight="600" fill="#475569">+57 neuron lainnya</text>
    `;

    const flowTxt =
      st.mode === "bwd"
        ? "Backward Pass (Pelatihan): Gradien galat dL/dW dirambatkan mundur Output -> Hidden 2 -> Hidden 1 -> Input"
        : st.mode === "pause"
        ? "Animasi dijeda — klik neuron mana saja untuk memeriksa nilai aktivasi & bobot"
        : "Forward Pass (Inferensi): z -> tanh(W1·z + b1) -> tanh(W2·a1 + b2) -> sigmoid(W3·a2 + b3)";
    const flowCol = st.mode === "bwd" ? "#BE123C" : st.mode === "pause" ? "#475569" : "#047857";
    edgesHtml += `<text x="395" y="458" text-anchor="middle" font-size="10.2" font-weight="600" fill="${flowCol}">${flowTxt}</text>`;
    svgEdges.innerHTML = edgesHtml;

    let nodesHtml = "";
    pos.inputs.forEach((n) => {
      const sel = (st.selected.type === "node" && st.selected.id === n.id) || (st.selected.type === "layer" && st.selected.id === "input");
      nodesHtml += `
        <g class="nn-node" data-node="${n.id}">
          <text x="${n.x - 22}" y="${n.y + 3.5}" text-anchor="end" font-size="10" font-weight="600" fill="#0F172A">${n.short} (${fmtSigned(n.z, 2)})</text>
          <circle class="outer" cx="${n.x}" cy="${n.y}" r="15.5" fill="${sel ? "#ECFDF5" : "#FFFFFF"}" stroke="${sel ? "#059669" : "#475569"}" stroke-width="${sel ? 3 : 1.8}" />
          <text x="${n.x}" y="${n.y + 3.5}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0F172A">${n.id}</text>
        </g>`;
    });

    pos.h1.forEach((n) => {
      const sel = (st.selected.type === "node" && st.selected.id === n.id) || (st.selected.type === "layer" && st.selected.id === "h1");
      const op = (0.14 + Math.min(1, Math.abs(n.a)) * 0.55).toFixed(2);
      const fillCol = n.a >= 0 ? "#10B981" : "#F43F5E";
      nodesHtml += `
        <g class="nn-node" data-node="${n.id}">
          <circle class="outer" cx="${n.x}" cy="${n.y}" r="15.5" fill="#FFFFFF" stroke="${sel ? "#0F172A" : "#059669"}" stroke-width="${sel ? 3 : 1.7}" />
          <circle cx="${n.x}" cy="${n.y}" r="13.2" fill="${fillCol}" fill-opacity="${op}" />
          <text x="${n.x}" y="${n.y + 3.3}" text-anchor="middle" font-size="8.7" font-weight="700" fill="#0F172A">${n.label}</text>
        </g>`;
    });

    pos.h2.forEach((n) => {
      const sel = (st.selected.type === "node" && st.selected.id === n.id) || (st.selected.type === "layer" && st.selected.id === "h2");
      const op = (0.14 + Math.min(1, Math.abs(n.a)) * 0.55).toFixed(2);
      const fillCol = n.a >= 0 ? "#F59E0B" : "#F43F5E";
      nodesHtml += `
        <g class="nn-node" data-node="${n.id}">
          <circle class="outer" cx="${n.x}" cy="${n.y}" r="15.5" fill="#FFFFFF" stroke="${sel ? "#0F172A" : "#D97706"}" stroke-width="${sel ? 3 : 1.7}" />
          <circle cx="${n.x}" cy="${n.y}" r="13.2" fill="${fillCol}" fill-opacity="${op}" />
          <text x="${n.x}" y="${n.y + 3.3}" text-anchor="middle" font-size="8.7" font-weight="700" fill="#0F172A">${n.label}</text>
        </g>`;
    });

    const out = pos.out;
    const isBesni = out.pred_class === 1;
    const outCol = isBesni ? "#B45309" : "#047857";
    const outFill = isBesni ? "#FFFBEB" : "#ECFDF5";
    const outSel = (st.selected.type === "node" && st.selected.id === "O1") || (st.selected.type === "layer" && st.selected.id === "output");
    const confPct = (Math.max(out.y_hat, 1 - out.y_hat) * 100).toFixed(1);
    nodesHtml += `
      <g class="nn-node" data-node="O1">
        <circle class="outer" cx="${out.x}" cy="${out.y}" r="23" fill="${outFill}" stroke="${outCol}" stroke-width="${outSel ? 3.4 : 2.2}" />
        <text x="${out.x}" y="${out.y + 4}" text-anchor="middle" font-size="11.5" font-weight="700" fill="${outCol}">O1</text>
        <text x="${out.x + 30}" y="${out.y - 3}" text-anchor="start" font-size="12" font-weight="700" fill="${outCol}">${confPct}%</text>
        <text x="${out.x + 30}" y="${out.y + 12}" text-anchor="start" font-size="10.2" font-weight="600" fill="#334155">${out.pred_label}</text>
      </g>`;
    svgNodes.innerHTML = nodesHtml;

    svgNodes.querySelectorAll(".nn-node").forEach((g) => {
      g.onclick = () => {
        st.selected = { type: "node", id: g.getAttribute("data-node") };
        render();
      };
    });

    updateToolbar();
    renderInspector(pos);
    startPulses(activeEdges);
  }

  filterWrap.querySelectorAll("button").forEach((btn) => {
    btn.onclick = () => {
      st.selected = { type: "layer", id: btn.getAttribute("data-layer") };
      render();
    };
  });

  modeWrap.querySelectorAll("button").forEach((btn) => {
    btn.onclick = () => {
      st.mode = btn.getAttribute("data-mode");
      render();
    };
  });

  render();

  return () => {
    const cur = INSTANCES.get(parentElement);
    if (cur && cur.rafId) {
      cancelAnimationFrame(cur.rafId);
      cur.rafId = null;
    }
  };
}
"""

_MLP_COMPONENT = st.components.v2.component(
    "mlp_network_explorer",
    html=_HTML,
    css=_CSS,
    js=_JS,
)

SHORT_NAMES = {
    "Area": "Area",
    "MajorAxisLength": "MajorAxis",
    "MinorAxisLength": "MinorAxis",
    "Eccentricity": "Eccentricity",
    "ConvexArea": "ConvexArea",
    "Extent": "Extent",
    "Perimeter": "Perimeter",
}


def build_mlp_payload(raw_row: np.ndarray, features: list[str], scaler, mlp_model) -> dict:
    """Menghitung forward propagation asli dari MLPClassifier dan memilih 7 neuron paling dominan per layer."""
    z_in = (raw_row - scaler.mean_) / scaler.scale_
    w1, w2, w3 = mlp_model.coefs_
    b1, b2, b3 = mlp_model.intercepts_

    z1 = z_in @ w1 + b1
    a1 = np.tanh(z1)
    z2 = a1 @ w2 + b2
    a2 = np.tanh(z2)
    contribs_h2 = a2 * w3[:, 0]
    z_out = float(contribs_h2.sum() + b3[0])
    y_hat = float(1.0 / (1.0 + np.exp(-z_out)))
    pred_class = int(y_hat >= 0.5)

    # Pilih 7 neuron Hidden 2 dengan kontribusi absolut terbesar ke z_out
    top_h2 = np.argsort(np.abs(contribs_h2))[::-1][:7]
    top_h2 = np.sort(top_h2)

    # Pilih 7 neuron Hidden 1 dengan pengaruh terbesar ke 7 neuron Hidden 2 utama
    h1_score = np.abs(a1) * np.abs(w2[:, top_h2]).sum(axis=1)
    top_h1 = np.argsort(h1_score)[::-1][:7]
    top_h1 = np.sort(top_h1)

    top7_sum = float(contribs_h2[top_h2].sum())
    rest57_sum = float(contribs_h2.sum() - top7_sum)

    inputs = [
        {
            "id": f"I{i + 1}",
            "idx": i,
            "name": feat,
            "short": SHORT_NAMES.get(feat, feat),
            "raw": float(raw_row[i]),
            "mean": float(scaler.mean_[i]),
            "z": float(z_in[i]),
        }
        for i, feat in enumerate(features)
    ]
    h1_nodes = [
        {
            "id": f"H1_{pos + 1}",
            "orig_idx": int(idx),
            "label": f"H{int(idx) + 1}",
            "b": float(b1[idx]),
            "z": float(z1[idx]),
            "a": float(a1[idx]),
        }
        for pos, idx in enumerate(top_h1)
    ]
    h2_nodes = [
        {
            "id": f"H2_{pos + 1}",
            "orig_idx": int(idx),
            "label": f"H{int(idx) + 1}",
            "b": float(b2[idx]),
            "z": float(z2[idx]),
            "a": float(a2[idx]),
            "w_out": float(w3[idx, 0]),
            "contrib_out": float(contribs_h2[idx]),
        }
        for pos, idx in enumerate(top_h2)
    ]

    w_total = int(sum(w.size for w in mlp_model.coefs_))
    b_total = int(sum(b.size for b in mlp_model.intercepts_))

    return {
        "inputs": inputs,
        "h1": h1_nodes,
        "h2": h2_nodes,
        "out": {
            "id": "O1",
            "b": float(b3[0]),
            "z_out": z_out,
            "y_hat": y_hat,
            "pred_class": pred_class,
            "pred_label": "Besni" if pred_class == 1 else "Kecimen",
            "top7_sum": top7_sum,
            "rest57_sum": rest57_sum,
        },
        "w_ih1": w1[:, top_h1].round(5).tolist(),
        "w_h1h2": w2[np.ix_(top_h1, top_h2)].round(5).tolist(),
        "w_h2o": w3[top_h2, 0].round(5).tolist(),
        "param_summary": {
            "total": w_total + b_total,
            "w_total": w_total,
            "b_total": b_total,
        },
    }


def render_mlp_network_explorer(
    raw_row: np.ndarray,
    features: list[str],
    scaler,
    mlp_model,
    *,
    key: str = "mlp_net_viz",
):
    payload = build_mlp_payload(raw_row, features, scaler, mlp_model)
    return _MLP_COMPONENT(data=payload, key=key)
