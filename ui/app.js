const INSTANCES = new WeakMap();

function fmt(n, d = 2) {
  return Number(n || 0).toLocaleString("id-ID", {
    minimumFractionDigits: d,
    maximumFractionDigits: d,
  });
}

function fmtSigned(n, d = 2) {
  const v = Number(n || 0);
  return (v >= 0 ? "+" : "") + v.toFixed(d);
}

function downloadTextFile(filename, content, mime = "text/csv;charset=utf-8") {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 500);
}

function semiGaugeSvg(pct, label, sub, color) {
  const r = 44;
  const circ = Math.PI * r;
  const clamped = Math.max(0, Math.min(1, pct));
  const offset = circ * (1 - clamped);
  return `
    <svg viewBox="0 0 120 74" width="100%" style="max-width:136px; display:block; margin:0 auto;">
      <path d="M 16 62 A ${r} ${r} 0 0 1 104 62" fill="none" stroke="#E9EEE9" stroke-width="9.5" stroke-linecap="round"/>
      <path d="M 16 62 A ${r} ${r} 0 0 1 104 62" fill="none" stroke="${color}" stroke-width="9.5" stroke-linecap="round"
            stroke-dasharray="${circ.toFixed(2)}" stroke-dashoffset="${offset.toFixed(2)}"/>
      <text x="60" y="47" text-anchor="middle" font-size="16" font-weight="700" fill="#0F1712">${(clamped * 100).toFixed(1)}%</text>
      <text x="60" y="62" text-anchor="middle" font-size="8.6" font-weight="600" fill="#647469">${label}</text>
    </svg>
    <div style="font-size:0.7rem; font-weight:700; color:${color}; margin-top:2px;">${sub}</div>
  `;
}

function buildGrainPath(rx, ry, seedShift = 0) {
  // Organic raisin contour based on actual major/minor semi-axes rx, ry
  const pts = [];
  const steps = 28;
  for (let i = 0; i < steps; i++) {
    const th = (i / steps) * Math.PI * 2;
    const ripple =
      1 +
      0.045 * Math.sin(3 * th + seedShift) +
      0.028 * Math.cos(5 * th - seedShift) +
      0.018 * Math.sin(7 * th);
    const x = 230 + Math.cos(th) * rx * ripple;
    const y = 132 + Math.sin(th) * ry * ripple;
    pts.push(`${i === 0 ? "M" : "L"} ${x.toFixed(1)} ${y.toFixed(1)}`);
  }
  return pts.join(" ") + " Z";
}

function renderSpecimenSvg(mode, staticData, live) {
  const means = staticData.class_means;
  const scale = 0.21; // px to SVG units
  const rxK = (means.Kecimen.MajorAxisLength * 0.5) * scale;
  const ryK = (means.Kecimen.MinorAxisLength * 0.5) * scale;
  const rxB = (means.Besni.MajorAxisLength * 0.5) * scale;
  const ryB = (means.Besni.MinorAxisLength * 0.5) * scale;

  if (mode === "overview") {
    const pathB = buildGrainPath(rxB, ryB, 0.4);
    const pathK = buildGrainPath(rxK, ryK, 1.2);
    return `
      <svg class="scanner-svg" viewBox="0 0 460 258">
        <defs>
          <radialGradient id="besniGrad" cx="45%" cy="40%" r="60%">
            <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.58"/>
            <stop offset="100%" stop-color="#B45309" stop-opacity="0.22"/>
          </radialGradient>
          <radialGradient id="kecGrad" cx="45%" cy="40%" r="60%">
            <stop offset="0%" stop-color="#34D399" stop-opacity="0.65"/>
            <stop offset="100%" stop-color="#059669" stop-opacity="0.26"/>
          </radialGradient>
        </defs>

        <!-- Reticle circles & crosshairs -->
        <circle cx="230" cy="132" r="96" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="1"/>
        <circle cx="230" cy="132" r="64" fill="none" stroke="rgba(255,255,255,0.13)" stroke-dasharray="4 4" stroke-width="1"/>
        <line x1="108" y1="132" x2="128" y2="132" stroke="rgba(255,255,255,0.45)" stroke-width="1.2"/>
        <line x1="332" y1="132" x2="352" y2="132" stroke="rgba(255,255,255,0.45)" stroke-width="1.2"/>

        <!-- Besni average silhouette (outer elongated) -->
        <path d="${pathB}" fill="url(#besniGrad)" stroke="#FBBF24" stroke-width="1.8" transform="rotate(-14 230 132)"/>
        <!-- Kecimen average silhouette (inner compact) -->
        <path d="${pathK}" fill="url(#kecGrad)" stroke="#6EE7B7" stroke-width="1.8" transform="rotate(-14 230 132)"/>

        <!-- Floating Callout Pill 1 (Top Right) -->
        <g transform="translate(292, 40)">
          <rect x="0" y="0" width="152" height="28" rx="14" fill="rgba(15,28,19,0.58)" stroke="rgba(255,255,255,0.34)"/>
          <circle cx="15" cy="14" r="5" fill="#FACC15"/>
          <text x="27" y="18" font-size="10.5" font-weight="600" fill="#FFFFFF">Perimeter #1: 0,2650</text>
        </g>

        <!-- Floating Callout Pill 2 (Left Bottom) -->
        <g transform="translate(14, 152)">
          <rect x="0" y="0" width="146" height="28" rx="14" fill="rgba(15,28,19,0.58)" stroke="rgba(255,255,255,0.34)"/>
          <circle cx="15" cy="14" r="5" fill="#34D399"/>
          <text x="27" y="18" font-size="10.5" font-weight="600" fill="#FFFFFF">Kecimen: 848 px</text>
        </g>

        <!-- Floating Callout Pill 3 (Right Bottom) -->
        <g transform="translate(300, 152)">
          <rect x="0" y="0" width="146" height="28" rx="14" fill="rgba(15,28,19,0.58)" stroke="rgba(255,255,255,0.34)"/>
          <circle cx="15" cy="14" r="5" fill="#FB923C"/>
          <text x="27" y="18" font-size="10.5" font-weight="600" fill="#FFFFFF">Besni: 1.483 px</text>
        </g>

        <!-- Corner Brackets + Scanning label -->
        <path d="M 152 212 L 140 212 L 140 238 L 152 238" fill="none" stroke="rgba(255,255,255,0.65)" stroke-width="1.5"/>
        <path d="M 308 212 L 320 212 L 320 238 L 308 238" fill="none" stroke="rgba(255,255,255,0.65)" stroke-width="1.5"/>
        <text x="230" y="229" text-anchor="middle" font-size="12" font-weight="500" fill="rgba(255,255,255,0.92)">Siluet Rerata Varietas</text>
      </svg>
    `;
  }

  // Live sample scanner mode
  const inp = live.inputs;
  const rx = Math.max(22, Math.min(108, inp.MajorAxisLength * 0.5 * scale));
  const ry = Math.max(15, Math.min(72, inp.MinorAxisLength * 0.5 * scale));
  const isBesni = live.mlp.pred_class === 1;
  const activePath = buildGrainPath(rx, ry, 0.75);
  const strokeCol = live.mlp.in_doubt ? "#FB7185" : isBesni ? "#FBBF24" : "#34D399";
  const fillCol = live.mlp.in_doubt ? "rgba(244,63,94,0.38)" : isBesni ? "rgba(245,158,11,0.44)" : "rgba(16,185,129,0.46)";

  return `
    <svg class="scanner-svg" viewBox="0 0 460 250">
      <circle cx="230" cy="126" r="94" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="1"/>
      <ellipse cx="230" cy="126" rx="${rxB.toFixed(1)}" ry="${ryB.toFixed(1)}" fill="none" stroke="rgba(251,191,36,0.32)" stroke-dasharray="4 4" transform="rotate(-12 230 126)"/>
      <ellipse cx="230" cy="126" rx="${rxK.toFixed(1)}" ry="${ryK.toFixed(1)}" fill="none" stroke="rgba(52,211,153,0.35)" stroke-dasharray="3 3" transform="rotate(-12 230 126)"/>

      <!-- Active sample silhouette -->
      <g transform="rotate(-12 230 126)">
        <rect x="${(230 - rx).toFixed(1)}" y="${(126 - ry).toFixed(1)}" width="${(rx * 2).toFixed(1)}" height="${(ry * 2).toFixed(1)}"
              fill="none" stroke="rgba(255,255,255,0.22)" stroke-dasharray="2 3"/>
        <path d="${activePath}" fill="${fillCol}" stroke="${strokeCol}" stroke-width="2.3"/>
        <line x1="${(230 - rx).toFixed(1)}" y1="126" x2="${(230 + rx).toFixed(1)}" y2="126" stroke="rgba(255,255,255,0.55)" stroke-width="1"/>
        <line x1="230" y1="${(126 - ry).toFixed(1)}" x2="230" y2="${(126 + ry).toFixed(1)}" stroke="rgba(255,255,255,0.4)" stroke-width="1"/>
      </g>

      <g transform="translate(288, 34)">
        <rect x="0" y="0" width="156" height="28" rx="14" fill="rgba(15,28,19,0.62)" stroke="rgba(255,255,255,0.36)"/>
        <circle cx="15" cy="14" r="5" fill="${strokeCol}"/>
        <text x="27" y="18" font-size="10.5" font-weight="600" fill="#FFFFFF">z-Perim: ${fmtSigned(live.z_scores.Perimeter)}σ</text>
      </g>
      <g transform="translate(14, 148)">
        <rect x="0" y="0" width="152" height="28" rx="14" fill="rgba(15,28,19,0.62)" stroke="rgba(255,255,255,0.36)"/>
        <circle cx="15" cy="14" r="5" fill="#60A5FA"/>
        <text x="27" y="18" font-size="10.5" font-weight="600" fill="#FFFFFF">Extent: ${live.inputs.Extent.toFixed(3)}</text>
      </g>
      <g transform="translate(296, 148)">
        <rect x="0" y="0" width="148" height="28" rx="14" fill="rgba(15,28,19,0.62)" stroke="rgba(255,255,255,0.36)"/>
        <circle cx="15" cy="14" r="5" fill="${strokeCol}"/>
        <text x="27" y="18" font-size="10.5" font-weight="600" fill="#FFFFFF">${live.mlp.label}: ${(live.mlp.confidence * 100).toFixed(1)}%</text>
      </g>

      <path d="M 150 206 L 138 206 L 138 232 L 150 232" fill="none" stroke="rgba(255,255,255,0.65)" stroke-width="1.5"/>
      <path d="M 310 206 L 322 206 L 322 232 L 310 232" fill="none" stroke="rgba(255,255,255,0.65)" stroke-width="1.5"/>
      <text x="230" y="223" text-anchor="middle" font-size="11.5" font-weight="500" fill="rgba(255,255,255,0.92)">
        ${live.mlp.in_doubt ? "Zona Ragu (0,3–0,7)" : "Siluet proporsional aktif"}
      </text>
    </svg>
  `;
}

function renderModelSmoothChart(models) {
  // Image 1 bottom-right smooth dual-curve comparison across 5 models
  const w = 320;
  const h = 132;
  const padL = 34;
  const padR = 24;
  const padT = 24;
  const padB = 24;
  const xs = models.map((_, i) => padL + (i / (models.length - 1)) * (w - padL - padR));
  const yScale = (v) => padT + (1 - (v - 0.90) / 0.07) * (h - padT - padB);

  const smoothPath = (pts) => {
    let d = `M ${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
    for (let i = 0; i < pts.length - 1; i++) {
      const [x0, y0] = pts[i];
      const [x1, y1] = pts[i + 1];
      const cx = (x0 + x1) / 2;
      d += ` C ${cx.toFixed(1)} ${y0.toFixed(1)}, ${cx.toFixed(1)} ${y1.toFixed(1)}, ${x1.toFixed(1)} ${y1.toFixed(1)}`;
    }
    return d;
  };

  const aucPts = models.map((m, i) => [xs[i], yScale(m.roc_auc)]);
  const accPts = models.map((m, i) => [xs[i], yScale(m.test_acc)]);
  const shortLbls = ["LogReg", "MLP Def", "MLP Tuned", "Voting", "Stacking"];

  return `
    <svg viewBox="0 0 ${w} ${h}" width="100%" style="display:block;">
      <line x1="${padL}" y1="${yScale(0.96).toFixed(1)}" x2="${w - padR}" y2="${yScale(0.96).toFixed(1)}" stroke="#EEF2EE" stroke-dasharray="2 3"/>
      <line x1="${padL}" y1="${yScale(0.92).toFixed(1)}" x2="${w - padR}" y2="${yScale(0.92).toFixed(1)}" stroke="#EEF2EE" stroke-dasharray="2 3"/>
      <text x="2" y="${yScale(0.96) + 3}" font-size="8.5" fill="#6B786E">0,96</text>
      <text x="2" y="${yScale(0.92) + 3}" font-size="8.5" fill="#6B786E">0,92</text>

      <path d="${smoothPath(aucPts)}" fill="none" stroke="#0F1712" stroke-width="2.4" stroke-linecap="round"/>
      <path d="${smoothPath(accPts)}" fill="none" stroke="#22C55E" stroke-width="2.4" stroke-linecap="round"/>

      <circle cx="${aucPts[2][0].toFixed(1)}" cy="${aucPts[2][1].toFixed(1)}" r="3.8" fill="#0F1712" stroke="#FFFFFF" stroke-width="1.5"/>
      <rect x="${(aucPts[2][0] - 34).toFixed(1)}" y="3" width="68" height="17" rx="8.5" fill="#0F1712"/>
      <text x="${aucPts[2][0].toFixed(1)}" y="14.5" text-anchor="middle" font-size="8.2" font-weight="700" fill="#FFFFFF">MLP 0,9569</text>

      ${shortLbls
        .map(
          (lbl, i) =>
            `<text x="${xs[i].toFixed(1)}" y="${h - 6}" text-anchor="middle" font-size="8.3" font-weight="600" fill="#647469">${lbl}</text>`
        )
        .join("")}
    </svg>
    <div style="display:flex; gap:14px; font-size:0.7rem; color:#47554C; font-weight:600; margin-top:3px;">
      <span><span style="display:inline-block;width:7px;height:7px;border-radius:99px;background:#0F1712;margin-right:4px;"></span>ROC-AUC Uji</span>
      <span><span style="display:inline-block;width:7px;height:7px;border-radius:99px;background:#22C55E;margin-right:4px;"></span>Akurasi Uji</span>
    </div>
  `;
}

function renderScatterSvg(points, activePerim, activeMajor) {
  const w = 440;
  const h = 195;
  const pL = 38, pR = 14, pT = 14, pB = 26;
  const minX = 580, maxX = 2750;
  const minY = 200, maxY = 1020;
  const sx = (v) => pL + ((Math.max(minX, Math.min(maxX, v)) - minX) / (maxX - minX)) * (w - pL - pR);
  const sy = (v) => pT + (1 - (Math.max(minY, Math.min(maxY, v)) - minY) / (maxY - minY)) * (h - pT - pB);

  const circles = points
    .filter((_, idx) => idx % 2 === 0)
    .map(([px, py, cls]) => {
      const col = cls === 1 ? "#F59E0B" : "#10B981";
      return `<circle cx="${sx(px).toFixed(1)}" cy="${sy(py).toFixed(1)}" r="2.5" fill="${col}" fill-opacity="0.42"/>`;
    })
    .join("");

  const ax = sx(activePerim).toFixed(1);
  const ay = sy(activeMajor).toFixed(1);

  return `
    <svg viewBox="0 0 ${w} ${h}" width="100%" style="display:block;">
      <line x1="${pL}" y1="${h - pB}" x2="${w - pR}" y2="${h - pB}" stroke="#DDE4DD"/>
      <line x1="${pL}" y1="${pT}" x2="${pL}" y2="${h - pB}" stroke="#DDE4DD"/>
      ${[800, 1400, 2000, 2600]
        .map(
          (t) =>
            `<line x1="${sx(t).toFixed(1)}" y1="${pT}" x2="${sx(t).toFixed(1)}" y2="${h - pB}" stroke="#F1F5F1"/>
             <text x="${sx(t).toFixed(1)}" y="${h - 10}" text-anchor="middle" font-size="8.5" fill="#6B786E">${t}</text>`
        )
        .join("")}
      ${[300, 600, 900]
        .map(
          (t) =>
            `<line x1="${pL}" y1="${sy(t).toFixed(1)}" x2="${w - pR}" y2="${sy(t).toFixed(1)}" stroke="#F1F5F1"/>
             <text x="${pL - 5}" y="${sy(t) + 3}" text-anchor="end" font-size="8.5" fill="#6B786E">${t}</text>`
        )
        .join("")}
      ${circles}
      <circle cx="${ax}" cy="${ay}" r="10" fill="rgba(15,23,18,0.16)"/>
      <circle cx="${ax}" cy="${ay}" r="5.5" fill="#0F1712" stroke="#FFFFFF" stroke-width="2"/>
    </svg>
  `;
}

function renderConvergenceSvg(conv) {
  const loss = conv.loss || [];
  const val = conv.val_acc || [];
  if (!loss.length) return "";
  const w = 560, h = 190, pL = 36, pR = 16, pT = 18, pB = 26;
  const minY = 0.28, maxY = 0.90;
  const sx = (i) => pL + (i / (loss.length - 1)) * (w - pL - pR);
  const sy = (v) => pT + (1 - (v - minY) / (maxY - minY)) * (h - pT - pB);

  const lPath = loss.map((v, i) => `${i === 0 ? "M" : "L"} ${sx(i).toFixed(1)} ${sy(v).toFixed(1)}`).join(" ");
  const vPath = val.map((v, i) => `${i === 0 ? "M" : "L"} ${sx(i).toFixed(1)} ${sy(v).toFixed(1)}`).join(" ");
  const peakIdx = 9; // Epoch 10 (0-based 9)

  return `
    <svg viewBox="0 0 ${w} ${h}" width="100%" style="display:block;">
      ${[0.35, 0.55, 0.75, 0.86]
        .map(
          (t) =>
            `<line x1="${pL}" y1="${sy(t).toFixed(1)}" x2="${w - pR}" y2="${sy(t).toFixed(1)}" stroke="#EEF2EE"/>
             <text x="${pL - 6}" y="${sy(t) + 3}" text-anchor="end" font-size="8.8" fill="#6B786E">${t.toFixed(2)}</text>`
        )
        .join("")}
      <line x1="${sx(peakIdx).toFixed(1)}" y1="${pT}" x2="${sx(peakIdx).toFixed(1)}" y2="${h - pB}" stroke="#16A34A" stroke-dasharray="4 3" stroke-width="1.5"/>
      <rect x="${(sx(peakIdx) + 5).toFixed(1)}" y="${pT + 2}" width="114" height="17" rx="8.5" fill="#DCFCE7"/>
      <text x="${(sx(peakIdx) + 62).toFixed(1)}" y="${pT + 13.5}" text-anchor="middle" font-size="8.5" font-weight="700" fill="#065F46">Puncak Ep 10 (86,11%)</text>

      <path d="${vPath}" fill="none" stroke="#0F1712" stroke-width="2.2"/>
      <path d="${lPath}" fill="none" stroke="#E11D48" stroke-width="2.2"/>
      ${[1, 5, 10, 15, 20, 25, 31]
        .map(
          (ep) =>
            `<text x="${sx(ep - 1).toFixed(1)}" y="${h - 8}" text-anchor="middle" font-size="8.8" fill="#6B786E">Ep ${ep}</text>`
        )
        .join("")}
    </svg>
  `;
}

function renderDonutSvg(accPct) {
  // Image 2 "Farm Performance" segmented donut chart
  const r = 48;
  const c = 2 * Math.PI * r;
  const segMain = c * accPct;
  return `
    <svg viewBox="0 0 150 150" width="142" style="display:block; margin:0 auto;">
      <circle cx="75" cy="75" r="${r}" fill="none" stroke="#E5ECE5" stroke-width="18"/>
      <circle cx="75" cy="75" r="${r}" fill="none" stroke="#588B5C" stroke-width="18"
              stroke-dasharray="${segMain.toFixed(1)} ${c.toFixed(1)}" transform="rotate(-90 75 75)"/>
      <text x="75" y="68" text-anchor="middle" font-size="8.5" font-weight="600" fill="#6B786E">Akurasi Uji</text>
      <text x="75" y="88" text-anchor="middle" font-size="20" font-weight="800" fill="#0F1712">${(accPct * 100).toFixed(1)}%</text>
    </svg>
  `;
}

export default function (component) {
  const { data, parentElement, setStateValue, setTriggerValue } = component;
  if (!data || !data.static || !data.live) return;

  let st = INSTANCES.get(parentElement);
  if (!st) {
    st = {
      tab: "overview",
      edaFeat: "Perimeter",
      presetKey: "besni",
      zCompareTarget: "Besni",
      nnMode: "fwd",
      nnSel: { type: "node", id: "O1" },
      rafId: null,
      draftInputs: { ...data.live.inputs },
      lastSyncedJson: JSON.stringify(data.live.inputs),
    };
    INSTANCES.set(parentElement, st);
  }

  // Sync draftInputs when Python sends updated inputs (from presets or random trigger)
  const incomingJson = JSON.stringify(data.live.inputs);
  if (incomingJson !== st.lastSyncedJson) {
    st.draftInputs = { ...data.live.inputs };
    st.lastSyncedJson = incomingJson;
    if (data.active_preset) st.presetKey = data.active_preset;
  }

  const root = parentElement.querySelector("#app-root");
  if (!root) return;

  const S = data.static;
  const L = data.live;

  function stopNnRaf() {
    if (st.rafId) {
      cancelAnimationFrame(st.rafId);
      st.rafId = null;
    }
  }

  function pushInputsToPython(nextValues, presetTag = "custom") {
    st.presetKey = presetTag;
    st.draftInputs = { ...nextValues };
    setStateValue("inputs", { values: nextValues, preset: presetTag });
  }

  function renderTopBar() {
    const tabs = [
      ["overview", "Overview"],
      ["prediksi", "Prediksi & Scanner"],
      ["mlp", "Arsitektur MLP"],
      ["batch", "Batch CSV/Excel"],
      ["evaluasi", "Evaluasi Model"],
    ];
    return `
      <header class="topbar">
        <div class="brand-cluster">
          <div class="brand-pill">
            <div class="brand-logo">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
                <path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/>
                <path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>
              </svg>
            </div>
            <span class="brand-title">RaisinScan</span>
          </div>
          <span class="dataset-tag">UCI Raisin &bull; 900 Butir</span>
        </div>

        <nav class="nav-capsule" aria-label="Menu utama">
          ${tabs
            .map(
              ([id, lbl]) =>
                `<button type="button" class="nav-btn ${st.tab === id ? "active" : ""}" data-tab="${id}">${lbl}</button>`
            )
            .join("")}
        </nav>

        <div class="profile-cluster">
          <button type="button" class="icon-circle" id="btn-quick-random" title="Ambil sampel acak dari 900 data asli">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="16 3 21 3 21 8"/><line x1="4" y1="20" x2="21" y2="3"/>
              <polyline points="21 16 21 21 16 21"/><line x1="15" y1="15" x2="21" y2="21"/><line x1="4" y1="4" x2="9" y2="9"/>
            </svg>
          </button>
          <div class="author-chip">
            <div class="avatar">KM</div>
            <div class="author-meta">
              <div class="author-name">Kelompok Melati</div>
              <div class="author-role">INF11123 &bull; UMRAH</div>
            </div>
          </div>
        </div>
      </header>
    `;
  }

  function renderOverview() {
    const eda = S.eda_bins[st.edaFeat];
    const maxBin = Math.max(...eda.bins.flatMap((b) => [b.k, b.b]), 1);
    const featPills = [
      ["Perimeter", "Perim"],
      ["Area", "Area"],
      ["ConvexArea", "Convex"],
      ["MajorAxisLength", "Major"],
      ["MinorAxisLength", "Minor"],
      ["Eccentricity", "Eccen"],
      ["Extent", "Extent"],
    ];
    const topPerm = S.permutation.slice(0, 3);

    return `
      <div class="bento-3col">
        <!-- LEFT COLUMN -->
        <div class="col-stack">
          <div class="split-status-bar">
            <div class="split-status-k"><span>Kecimen (0)</span><span>450</span></div>
            <div class="split-status-b"><span>Besni (1)</span><span>450</span></div>
          </div>

          <div class="card">
            <div class="card-head">
              <div>
                <div class="card-title">Ringkasan Eksperimen</div>
                <div class="card-sub">Split stratified 80:20 &bull; random_state = 42</div>
              </div>
              <span class="corner-btn">&nearr;</span>
            </div>
            <div class="tile-grid-2x2">
              <div class="mini-tile">
                <div class="mini-tile-top"><span>Total Sampel</span><span class="mini-tile-dots">&middot;&middot;</span></div>
                <div class="mini-tile-val">900<span class="mini-tile-unit">butir</span></div>
              </div>
              <div class="mini-tile">
                <div class="mini-tile-top"><span>Akurasi MLP</span><span class="mini-tile-dots">&middot;&middot;</span></div>
                <div class="mini-tile-val">91,7<span class="mini-tile-unit">%</span></div>
              </div>
              <div class="mini-tile">
                <div class="mini-tile-top"><span>ROC-AUC Uji</span><span class="mini-tile-dots">&middot;&middot;</span></div>
                <div class="mini-tile-val">0,957</div>
              </div>
              <div class="mini-tile">
                <div class="mini-tile-top"><span>Early Stop</span><span class="mini-tile-dots">&middot;&middot;</span></div>
                <div class="mini-tile-val">31<span class="mini-tile-unit">ep</span></div>
              </div>
            </div>
            <div style="margin-top:11px;">
              <button type="button" class="btn-black" id="cta-go-pred">+ Buka Scanner Prediksi</button>
            </div>
          </div>

          <div class="sage-card">
            <div class="card-head" style="margin-bottom:4px;">
              <div class="card-title">Dominasi Fitur (ROC-AUC Drop)</div>
              <span style="opacity:0.8; font-weight:700;">&middot;&middot;</span>
            </div>
            ${topPerm
              .map((p) => {
                const wPct = Math.max(12, Math.min(100, (p.drop_auc / 0.28) * 100));
                return `
                  <div class="sage-bar-group">
                    <div class="sage-track"><div class="sage-fill" style="width:${wPct.toFixed(1)}%;"></div></div>
                    <div class="sage-ticks"></div>
                    <div class="sage-meta"><span>${p.feature}</span><span>-${p.drop_auc.toFixed(4)}</span></div>
                  </div>
                `;
              })
              .join("")}
          </div>
        </div>

        <!-- CENTER FOCAL COLUMN -->
        <div class="col-stack">
          <div class="specimen-card">
            <div>
              <div class="specimen-top">
                <div>
                  <div class="specimen-title">Pemindaian Morfologi Kismis</div>
                  <div class="specimen-sub">7 fitur kuantitatif CVS &bull; Çınar, Koklu &amp; Taşdemir (2020)</div>
                </div>
                <span class="live-pill"><span class="live-dot"></span>live</span>
              </div>
              <div class="hud-chips">
                <span class="hud-chip">Area Besni +76,9%</span>
                <span class="hud-chip">Perimeter +37,0%</span>
                <span class="hud-chip">0 Missing / Duplikat</span>
              </div>
            </div>

            <div class="scanner-stage">
              ${renderSpecimenSvg("overview", S, L)}
            </div>
          </div>

          <div class="stage-grid-4">
            <div class="stage-card s1" data-jump="overview">
              <span class="stage-tag done">&bull; selesai</span>
              <div class="stage-foot">
                <div class="stage-name">Akuisisi &amp; EDA</div>
                <div class="stage-desc">900 sampel seimbang</div>
              </div>
            </div>
            <div class="stage-card s2" data-jump="prediksi">
              <span class="stage-tag done">&bull; selesai</span>
              <div class="stage-foot">
                <div class="stage-name">Pra-Proses</div>
                <div class="stage-desc">StandardScaler latih</div>
              </div>
            </div>
            <div class="stage-card s3" data-jump="mlp">
              <span class="stage-tag prog">&bull; 64 kombinasi</span>
              <div class="stage-foot">
                <div class="stage-name">MLP (128, 64)</div>
                <div class="stage-desc">tanh &bull; alpha 0,001</div>
              </div>
            </div>
            <div class="stage-card s4" data-jump="evaluasi">
              <span class="stage-tag info">&bull; 180 uji</span>
              <div class="stage-foot">
                <div class="stage-name">Adu 5 Model</div>
                <div class="stage-desc">Target &gt;85% lulus</div>
              </div>
            </div>
          </div>
        </div>

        <!-- RIGHT COLUMN -->
        <div class="col-stack">
          <div class="card-white">
            <div class="card-head" style="margin-bottom:4px;">
              <div>
                <div class="card-title">Distribusi ${st.edaFeat}</div>
                <div class="card-sub">Besni ${eda.pct_diff >= 0 ? "+" : ""}${eda.pct_diff}% vs Kecimen</div>
              </div>
              <span class="corner-btn">&equiv;</span>
            </div>
            <div class="capsule-chart">
              ${eda.bins
                .map((b) => {
                  const hk = Math.max(8, Math.round((b.k / maxBin) * 96));
                  const hb = Math.max(8, Math.round((b.b / maxBin) * 96));
                  return `
                    <div class="cap-col" title="Rentang ~${b.label} | Kecimen: ${b.k}, Besni: ${b.b}">
                      <div class="cap-pair">
                        <div class="cap-pill k" style="height:${hk}px;"></div>
                        <div class="cap-pill b" style="height:${hb}px;"></div>
                      </div>
                    </div>
                  `;
                })
                .join("")}
            </div>
            <div style="display:flex; justify-content:space-between; font-size:0.67rem; color:#647469; margin-top:4px;">
              <span><b style="color:#16A34A;">&bull;</b> Kecimen (${fmt(eda.mean_k, eda.max <= 2 ? 3 : 0)})</span>
              <span><b style="color:#0F1712;">&bull;</b> Besni (${fmt(eda.mean_b, eda.max <= 2 ? 3 : 0)})</span>
            </div>
            <div class="feat-pills-row">
              ${featPills
                .map(
                  ([key, short]) =>
                    `<button type="button" class="feat-mini-pill ${st.edaFeat === key ? "active" : ""}" data-eda="${key}">${short}</button>`
                )
                .join("")}
            </div>
          </div>

          <div class="card-white">
            <div class="card-title" style="margin-bottom:6px;">Temuan Kunci Model</div>
            <div class="rec-stack">
              <div class="rec-pill r1">StandardScaler bebas data leakage</div>
              <div class="rec-pill r2">MLP &amp; LogReg hanya selisih 1 dari 180 sampel &rarr;</div>
              <div class="rec-pill r3">Perimeter fitur penentu #1 (drop 0,2650) &rarr;</div>
            </div>
          </div>

          <div class="card-white">
            <div class="card-title" style="margin-bottom:4px;">Perbandingan Performa 5 Model</div>
            ${renderModelSmoothChart(S.models)}
          </div>
        </div>
      </div>
    `;
  }

  function renderPrediksi() {
    const pK = L.mlp.p_kecimen;
    const pB = L.mlp.p_besni;
    const zTarget = S.z_class_means[st.zCompareTarget];
    const pillCls = L.mlp.in_doubt ? "doubt" : L.mlp.pred_class === 1 ? "" : "kec";

    return `
      <div class="bento-pred">
        <!-- LEFT: 7 INPUT TILES -->
        <div class="col-stack">
          <div class="card">
            <div class="card-head">
              <div>
                <div class="card-title">Input Fitur Morfologi</div>
                <div class="card-sub">Pilih sampel nyata atau ubah angka langsung</div>
              </div>
            </div>

            <div class="preset-bar">
              <button type="button" class="preset-btn ${st.presetKey === "kecimen" ? "active" : ""}" data-preset="kecimen">Kecimen</button>
              <button type="button" class="preset-btn ${st.presetKey === "besni" ? "active" : ""}" data-preset="besni">Besni</button>
              <button type="button" class="preset-btn ${st.presetKey === "doubt345" ? "active" : ""}" data-preset="doubt345">Ragu #345</button>
              <button type="button" class="preset-btn ${st.presetKey === "random" ? "active" : ""}" id="btn-pred-random">Acak 900</button>
            </div>

            <div class="tile-grid-2x2">
              ${S.feature_meta
                .map((m, idx) => {
                  const val = st.draftInputs[m.key];
                  const isFull = idx === 0;
                  return `
                    <div class="input-tile ${isFull ? "full" : ""}">
                      <div class="input-lbl">
                        <span>${m.short}${isFull ? " (Dominan #1)" : ""}</span>
                        <span>${m.unit}</span>
                      </div>
                      <input type="number" class="input-field" data-feat="${m.key}" step="${m.step}" value="${val}"/>
                    </div>
                  `;
                })
                .join("")}
            </div>

            <div style="margin-top:11px;">
              <button type="button" class="btn-black" id="btn-run-predict">Hitung Prediksi MLP &amp; LogReg</button>
            </div>
          </div>

          <div class="card">
            <div class="card-head" style="margin-bottom:8px;">
              <div class="card-title">Status &amp; Peringatan Input</div>
            </div>
            <div class="alert-list">
              ${
                L.mlp.in_doubt
                  ? `<div class="alert-row"><span class="alert-dot" style="background:#E11D48;"></span><div><b>Zona Ragu (P = ${L.mlp.p_besni.toFixed(3)})</b><br><span style="color:#647469;">6 dari 15 salah uji berasal dari rentang 0,30–0,70. Disarankan verifikasi manual.</span></div></div>`
                  : `<div class="alert-row"><span class="alert-dot" style="background:#16A34A;"></span><div><b>Keyakinan Tinggi (${(L.mlp.confidence * 100).toFixed(2)}%)</b><br><span style="color:#647469;">Berada di luar zona ragu 0,30–0,70.</span></div></div>`
              }
              ${
                L.extreme_z
                  ? `<div class="alert-row"><span class="alert-dot" style="background:#D97706;"></span><div><b>Nilai Ekstrem (|z| &gt; 3)</b><br><span style="color:#647469;">Input berada jauh di luar sebaran 720 data latih.</span></div></div>`
                  : `<div class="alert-row"><span class="alert-dot" style="background:#3B82F6;"></span><div><b>Rentang Morfologi Wajar</b><br><span style="color:#647469;">Seluruh 7 fitur berada dalam batas distribusi data latih (|z| &le; 3).</span></div></div>`
              }
            </div>
          </div>
        </div>

        <!-- CENTER: LIVE SPECIMEN SCANNER + 2D SCATTER -->
        <div class="col-stack">
          <div class="specimen-card" style="min-height:348px;">
            <div>
              <div class="specimen-top">
                <div>
                  <div class="specimen-title">Varietas: ${L.mlp.label} (Kelas ${L.mlp.pred_class})</div>
                  <div class="specimen-sub">${data.random_caption || "Visualisasi siluet elips proporsional dari 7 fitur input"}</div>
                </div>
                <span class="live-pill ${pillCls}"><span class="live-dot"></span>${L.mlp.in_doubt ? "ragu" : "aktif"}</span>
              </div>
              <div class="hud-chips">
                <span class="hud-chip">Area: ${fmt(L.inputs.Area, 0)} px²</span>
                <span class="hud-chip">Perimeter: ${fmt(L.inputs.Perimeter, 1)} px</span>
                <span class="hud-chip">Eccen: ${L.inputs.Eccentricity.toFixed(3)}</span>
              </div>
            </div>
            <div class="scanner-stage">
              ${renderSpecimenSvg("live", S, L)}
            </div>
          </div>

          <div class="card-white">
            <div class="card-head" style="margin-bottom:4px;">
              <div>
                <div class="card-title">Posisi Sampel di 900 Data Asli</div>
                <div class="card-sub">Perimeter (X) vs MajorAxisLength (Y) &bull; Titik hitam = input aktif</div>
              </div>
            </div>
            ${renderScatterSvg(S.scatter_pts, L.inputs.Perimeter, L.inputs.MajorAxisLength)}
          </div>
        </div>

        <!-- RIGHT: DUAL GAUGES + VIVID SPLIT BAR + Z-SCORE PROFILE -->
        <div class="col-stack">
          <div class="card">
            <div class="card-head">
              <div>
                <div class="card-title">Perbandingan Keyakinan</div>
                <div class="card-sub">Ambang klasifikasi P(Besni) &ge; 0,50</div>
              </div>
            </div>
            <div class="dual-gauges">
              <div class="gauge-box">
                ${semiGaugeSvg(
                  L.mlp.confidence,
                  "MLP Tuned",
                  L.mlp.label,
                  L.mlp.in_doubt ? "#E11D48" : L.mlp.pred_class === 1 ? "#D97706" : "#16A34A"
                )}
              </div>
              <div class="gauge-box">
                ${semiGaugeSvg(
                  L.logreg.confidence,
                  "Logistic Reg",
                  L.logreg.label,
                  L.logreg.pred_class === 1 ? "#D97706" : "#16A34A"
                )}
              </div>
            </div>
            ${
              L.voting && L.stacking
                ? `<div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:8px; padding-top:8px; border-top:1px dashed #DDE5DF;">
                    <div style="display:flex; align-items:center; justify-content:space-between; background:#FFFFFF; border:1px solid #E4ECE6; border-radius:9px; padding:5px 8px; font-size:0.71rem;">
                      <span style="font-weight:600; color:#4E5E53;">Soft Voting</span>
                      <span class="${L.voting.pred_class === 1 ? "badge-b" : "badge-k"}">${L.voting.label} ${(L.voting.confidence * 100).toFixed(1)}%</span>
                    </div>
                    <div style="display:flex; align-items:center; justify-content:space-between; background:#FFFFFF; border:1px solid #E4ECE6; border-radius:9px; padding:5px 8px; font-size:0.71rem;">
                      <span style="font-weight:600; color:#4E5E53;">Stacking</span>
                      <span class="${L.stacking.pred_class === 1 ? "badge-b" : "badge-k"}">${L.stacking.label} ${(L.stacking.confidence * 100).toFixed(1)}%</span>
                    </div>
                  </div>`
                : ""
            }
          </div>

          <div class="card">
            <div class="card-head" style="margin-bottom:4px;">
              <div class="card-title">Probabilitas Kelas (MLP)</div>
              <span class="${L.agree ? "badge-k" : "badge-d"}">${L.agree ? "Model Sepakat" : "Model Berbeda"}</span>
            </div>
            <div style="font-size:1.45rem; font-weight:800; color:#0F1712;">
              ${(L.mlp.confidence * 100).toFixed(2)}% <span style="font-size:0.8rem; font-weight:600; color:#647469;">${L.mlp.label}</span>
            </div>
            <div class="vivid-split">
              <div class="vivid-k" style="width:${Math.max(8, pK * 100).toFixed(1)}%;">${pK >= 0.16 ? `Kecimen ${(pK * 100).toFixed(1)}%` : ""}</div>
              <div class="vivid-b" style="width:${Math.max(8, pB * 100).toFixed(1)}%;">${pB >= 0.16 ? `Besni ${(pB * 100).toFixed(1)}%` : ""}</div>
            </div>
            <div style="display:flex; justify-content:space-between; font-size:0.7rem; color:#647469; margin-top:5px;">
              <span>P(Kecimen) = ${pK.toFixed(4)}</span>
              <span>P(Besni) = ${pB.toFixed(4)}</span>
            </div>
          </div>

          <div class="card-white">
            <div class="card-title" style="margin-bottom:8px;">Profil Skor-z Sampel</div>
            <div class="seg-pair">
              <button type="button" class="seg-item ${st.zCompareTarget === "Besni" ? "active" : ""}" data-zcmp="Besni">vs Rerata Besni</button>
              <button type="button" class="seg-item ${st.zCompareTarget === "Kecimen" ? "active" : ""}" data-zcmp="Kecimen">vs Rerata Kecimen</button>
            </div>
            <div style="display:flex; flex-direction:column; gap:7px;">
              ${S.feature_meta
                .map((m) => {
                  const zVal = L.z_scores[m.key];
                  const zRef = zTarget[m.key];
                  const pct = Math.max(4, Math.min(96, ((zVal + 2.5) / 5.0) * 100));
                  const refPct = Math.max(4, Math.min(96, ((zRef + 2.5) / 5.0) * 100));
                  return `
                    <div>
                      <div style="display:flex; justify-content:space-between; font-size:0.7rem; font-weight:600; margin-bottom:2px;">
                        <span>${m.short}</span>
                        <span style="color:${zVal >= 0 ? "#B45309" : "#047857"};">${fmtSigned(zVal)}σ</span>
                      </div>
                      <div style="position:relative; height:9px; background:#EFF3EF; border-radius:999px;">
                        <div style="position:absolute; left:${refPct.toFixed(1)}%; top:-2px; bottom:-2px; width:2px; background:#94A398;" title="Rerata ${st.zCompareTarget}: ${fmtSigned(zRef)}σ"></div>
                        <div style="height:100%; width:${pct.toFixed(1)}%; background:${zVal >= 0 ? "#F59E0B" : "#16A34A"}; border-radius:999px;"></div>
                      </div>
                    </div>
                  `;
                })
                .join("")}
            </div>
            <div style="font-size:0.67rem; color:#647469; margin-top:8px;">
              Garis vertikal abu-abu menandai skor-z rerata ${st.zCompareTarget}.
            </div>
          </div>
        </div>
      </div>
    `;
  }

  function renderMlpTab() {
    const N = L.network;
    return `
      <div class="col-stack" style="animation: fadeSlide 0.28s ease both;">
        <div class="card-white">
          <div class="nn-toolbar">
            <div>
              <div class="card-title" style="font-size:1.05rem;">Arsitektur &amp; Aliran Sinyal MLP (7 &rarr; 128 &rarr; 64 &rarr; 1)</div>
              <div class="card-sub">Sampel aktif: <b>${L.mlp.label} (${(L.mlp.confidence * 100).toFixed(2)}%)</b> &bull; ${N.param_summary.total.toLocaleString("id-ID")} parameter terlatih</div>
            </div>
            <div class="chip-group" id="nn-mode-btns">
              <button type="button" class="pill-btn ${st.nnMode === "fwd" ? "fwd" : ""}" data-nnmode="fwd">Forward Pass</button>
              <button type="button" class="pill-btn ${st.nnMode === "bwd" ? "bwd" : ""}" data-nnmode="bwd">Backward Pass</button>
              <button type="button" class="pill-btn ${st.nnMode === "pause" ? "pause" : ""}" data-nnmode="pause">Jeda</button>
            </div>
          </div>

          <div class="nn-toolbar" style="padding-bottom:8px; border-bottom:1px solid #EEF2EE;">
            <div class="chip-group" id="nn-layer-btns">
              ${[
                ["all", "Semua Layer"],
                ["input", "Input (7)"],
                ["h1", "Hidden 1 (128)"],
                ["h2", "Hidden 2 (64)"],
                ["output", "Output (1)"],
              ]
                .map(
                  ([id, lbl]) =>
                    `<button type="button" class="pill-btn ${st.nnSel.type === "layer" && st.nnSel.id === id ? "active" : ""}" data-nnlayer="${id}">${lbl}</button>`
                )
                .join("")}
            </div>
            <div style="font-size:0.72rem; color:#647469;">
              <b style="color:#16A34A;">&mdash;</b> Bobot W &ge; 0 &nbsp;&bull;&nbsp;
              <b style="color:#E11D48;">&mdash;</b> Bobot W &lt; 0 &nbsp;&bull;&nbsp; Klik neuron untuk inspeksi rumus
            </div>
          </div>

          <div style="display:grid; grid-template-columns: 1.45fr 1fr; gap:14px; align-items:start;">
            <div class="card" style="padding:10px;">
              <svg id="nn-svg" viewBox="0 0 780 465" width="100%" style="display:block;">
                <g id="nn-edges"></g>
                <g id="nn-pulses"></g>
                <g id="nn-nodes"></g>
              </svg>
            </div>
            <div class="card" id="nn-inspector-box" style="min-height:390px;"></div>
          </div>
        </div>

        <div class="card-white">
          <div class="card-title" style="margin-bottom:8px;">Tabel Transparansi StandardScaler (z = (x &minus; mean) / std)</div>
          <div style="overflow-x:auto;">
            <table class="clean-table">
              <thead>
                <tr><th>Fitur Morfologi</th><th>Input Mentah (x)</th><th>Mean 720 Data Latih</th><th>Std 720 Data Latih</th><th>Skor-z Input Neuron</th></tr>
              </thead>
              <tbody>
                ${S.features
                  .map(
                    (f, i) => `
                    <tr>
                      <td><b>${f}</b></td>
                      <td>${fmt(L.inputs[f], L.inputs[f] < 5 ? 4 : 2)}</td>
                      <td>${fmt(S.scaler_stats.mean[i], S.scaler_stats.mean[i] < 5 ? 4 : 2)}</td>
                      <td>${fmt(S.scaler_stats.std[i], S.scaler_stats.std[i] < 5 ? 4 : 2)}</td>
                      <td style="font-weight:700; color:${L.z_scores[f] >= 0 ? "#B45309" : "#047857"};">${fmtSigned(L.z_scores[f], 4)}</td>
                    </tr>`
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;
  }

  function renderBatchTab() {
    const B = data.batch;
    return `
      <div class="col-stack" style="animation: fadeSlide 0.28s ease both;">
        <div style="display:grid; grid-template-columns: 1fr 1.6fr; gap:14px;">
          <div class="card">
            <div class="card-title">1. Template Uji Coba (10 Sampel Asli)</div>
            <div class="card-sub" style="margin:6px 0 14px;">5 Kecimen &amp; 5 Besni asli dari Raisin Dataset lengkap dengan kolom Class untuk verifikasi akurasi otomatis.</div>
            <button type="button" class="btn-black" id="btn-dl-template">Unduh Template CSV (10 Sampel)</button>
          </div>

          <div class="card">
            <div class="card-title">2. Unggah Berkas Prediksi Massal (.csv / .xlsx)</div>
            <div class="card-sub" style="margin-bottom:10px;">Wajib memuat 7 kolom numerik: Area, MajorAxisLength, MinorAxisLength, Eccentricity, ConvexArea, Extent, Perimeter.</div>
            <label class="dropzone" style="display:block;">
              <input type="file" id="batch-file-input" accept=".csv,.xlsx,.xls" style="display:none;"/>
              <div style="font-size:0.86rem; font-weight:700; color:#0F1712;">Klik untuk memilih berkas CSV atau Excel</div>
              <div style="font-size:0.73rem; color:#647469; margin-top:3px;">Diproses langsung menggunakan scaler.joblib &amp; mlp_best_model.joblib</div>
            </label>
          </div>
        </div>

        ${
          !B
            ? `<div class="card-white" style="text-align:center; padding:26px; color:#647469; font-size:0.82rem;">Belum ada berkas yang diunggah. Anda dapat mengunduh template di kiri atas lalu mengunggahnya ke kotak di kanan atas.</div>`
            : !B.ok
            ? `<div class="card-white" style="border-color:#FECDD3; background:#FFF1F2; color:#9F1239; font-weight:600; font-size:0.82rem;">${B.error}</div>`
            : `
              <div class="tile-grid-2x2" style="grid-template-columns: repeat(4, 1fr);">
                <div class="mini-tile"><div class="mini-tile-top"><span>Berkas: ${B.filename}</span></div><div class="mini-tile-val">${B.total}<span class="mini-tile-unit">baris</span></div></div>
                <div class="mini-tile"><div class="mini-tile-top"><span>Prediksi Kecimen (0)</span></div><div class="mini-tile-val" style="color:#16A34A;">${B.n_kecimen}<span class="mini-tile-unit">(${((B.n_kecimen / B.total) * 100).toFixed(1)}%)</span></div></div>
                <div class="mini-tile"><div class="mini-tile-top"><span>Prediksi Besni (1)</span></div><div class="mini-tile-val" style="color:#D97706;">${B.n_besni}<span class="mini-tile-unit">(${((B.n_besni / B.total) * 100).toFixed(1)}%)</span></div></div>
                <div class="mini-tile"><div class="mini-tile-top"><span>${B.accuracy ? "Akurasi vs Label Asli" : "Zona Ragu (0,3–0,7)"}</span></div><div class="mini-tile-val">${B.accuracy ? `${B.accuracy.pct}%` : B.n_doubt}</div></div>
              </div>

              <div class="card-white">
                <div class="card-head">
                  <div>
                    <div class="card-title">3. Hasil Klasifikasi Massal MLP Tuned</div>
                    <div class="card-sub">Menampilkan ${B.rows.length} dari ${B.total} baris${B.accuracy ? ` &bull; ${B.accuracy.correct}/${B.accuracy.total} tepat` : ""}</div>
                  </div>
                  <button type="button" class="btn-black" id="btn-dl-batch" style="width:auto; padding:8px 16px;">Unduh Hasil (.csv)</button>
                </div>
                <div style="overflow-x:auto; max-height:360px;">
                  <table class="clean-table">
                    <thead>
                      <tr><th>No</th><th>Perimeter</th><th>Area</th><th>MajorAxis</th><th>Eccentricity</th>${B.rows[0]?.actual ? "<th>Label Asli</th>" : ""}<th>Prediksi</th><th>P(Besni)</th><th>Status</th></tr>
                    </thead>
                    <tbody>
                      ${B.rows
                        .map(
                          (r) => `
                          <tr>
                            <td>${r.no}</td>
                            <td>${fmt(r.Perimeter, 1)}</td>
                            <td>${fmt(r.Area, 0)}</td>
                            <td>${fmt(r.MajorAxis, 1)}</td>
                            <td>${r.Eccentricity.toFixed(4)}</td>
                            ${r.actual ? `<td>${r.actual}</td>` : ""}
                            <td><span class="${r.pred === "Kecimen" ? "badge-k" : "badge-b"}">${r.pred}</span></td>
                            <td><b>${(r.p_besni * 100).toFixed(1)}%</b></td>
                            <td>${r.doubt ? '<span class="badge-d">Ragu</span>' : '<span class="badge-k">Yakin</span>'}</td>
                          </tr>`
                        )
                        .join("")}
                    </tbody>
                  </table>
                </div>
              </div>`
        }
      </div>
    `;
  }

  function renderCm(cm, title, sub) {
    return `
      <div class="card-white">
        <div class="card-title">${title}</div>
        <div class="card-sub" style="margin-bottom:10px;">${sub}</div>
        <div class="cm-grid">
          <div></div>
          <div style="text-align:center; font-weight:700; color:#647469;">Pred. Kecimen</div>
          <div style="text-align:center; font-weight:700; color:#647469;">Pred. Besni</div>
          <div style="text-align:right; font-weight:700; color:#647469; padding-right:6px;">Aktual Kecimen</div>
          <div class="cm-cell cm-ok"><span class="cm-big">${cm.TN}</span>Benar (TN)</div>
          <div class="cm-cell cm-err"><span class="cm-big">${cm.FP}</span>Salah (FP)</div>
          <div style="text-align:right; font-weight:700; color:#647469; padding-right:6px;">Aktual Besni</div>
          <div class="cm-cell cm-err"><span class="cm-big">${cm.FN}</span>Salah (FN)</div>
          <div class="cm-cell cm-ok"><span class="cm-big">${cm.TP}</span>Benar (TP)</div>
        </div>
      </div>
    `;
  }

  function renderEvaluasiTab() {
    const E = S.eval_meta;
    return `
      <div class="col-stack" style="animation: fadeSlide 0.28s ease both;">
        <div style="display:grid; grid-template-columns: 2.8fr 6.2fr 3.0fr; gap:14px;">
          <div class="card">
            <div class="card-title" style="margin-bottom:10px;">Hyperparameter Terbaik</div>
            <div class="tile-grid-2x2">
              <div class="mini-tile"><div class="mini-tile-top"><span>Hidden</span></div><div class="mini-tile-val" style="font-size:1.18rem;">128, 64</div></div>
              <div class="mini-tile"><div class="mini-tile-top"><span>Aktivasi</span></div><div class="mini-tile-val" style="font-size:1.18rem;">tanh</div></div>
              <div class="mini-tile"><div class="mini-tile-top"><span>Alpha L2</span></div><div class="mini-tile-val" style="font-size:1.18rem;">0,001</div></div>
              <div class="mini-tile"><div class="mini-tile-top"><span>5-Fold AUC</span></div><div class="mini-tile-val" style="font-size:1.18rem;">0,9213</div></div>
            </div>
          </div>

          <div class="card-white">
            <div class="card-head" style="margin-bottom:4px;">
              <div>
                <div class="card-title">Kurva Konvergensi Pelatihan (31 Epoch &bull; Artefak Asli)</div>
                <div class="card-sub">Loss turun 0,5351 &rarr; 0,3119 &bull; Validasi puncak 86,11% di Epoch 10</div>
              </div>
              <div style="font-size:0.7rem; font-weight:700;">
                <span style="color:#E11D48;">&mdash; Loss</span> &nbsp;
                <span style="color:#0F1712;">&mdash; Val Acc</span>
              </div>
            </div>
            ${renderConvergenceSvg(S.convergence)}
          </div>

          <div class="card-white" style="display:flex; flex-direction:column; justify-content:space-between; text-align:center;">
            <div class="card-title">Skor Uji MLP Tuned</div>
            ${renderDonutSvg(0.9167)}
            <div style="font-size:0.71rem; color:#647469;">165 benar &bull; 15 salah dari 180 uji</div>
          </div>
        </div>

        <div style="display:grid; grid-template-columns: 1fr 1fr 1.45fr; gap:14px;">
          ${renderCm(E.cm_mlp, "Confusion Matrix · MLP Tuned", "Benar 165/180 (91,67%) · Recall Besni tertinggi 91,11%")}
          ${renderCm(E.cm_logreg, "Confusion Matrix · Logistic Reg", "Benar 166/180 (92,22%) · Selisih hanya 1 sampel")}

          <div class="card-white">
            <div class="card-title" style="margin-bottom:8px;">Tabel Adu Performa 5 Model (180 Sampel Uji)</div>
            <div style="overflow-x:auto;">
              <table class="clean-table">
                <thead>
                  <tr><th>Model</th><th>CV AUC</th><th>Akurasi</th><th>F1</th><th>ROC-AUC</th></tr>
                </thead>
                <tbody>
                  ${S.models
                    .map(
                      (m) => `
                      <tr>
                        <td><b>${m.name}</b></td>
                        <td>${m.cv_auc ? m.cv_auc.toFixed(4) : "&mdash;"}</td>
                        <td>${(m.test_acc * 100).toFixed(2)}%</td>
                        <td>${m.f1.toFixed(4)}</td>
                        <td><b>${m.roc_auc.toFixed(4)}</b></td>
                      </tr>`
                    )
                    .join("")}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-title" style="margin-bottom:10px;">Lampiran Grafik Resmi Notebook Eksperimen</div>
          <div style="display:grid; grid-template-columns: 1fr 1fr; gap:12px;">
            ${S.report_images
              .map(
                (img) => `
                <div class="card-white" style="padding:12px;">
                  <div style="font-size:0.82rem; font-weight:700; margin-bottom:6px;">${img.title}</div>
                  <img src="${img.src}" alt="${img.title}" style="width:100%; border-radius:10px; display:block;"/>
                  <div style="font-size:0.7rem; color:#647469; margin-top:6px;">${img.caption}</div>
                </div>`
              )
              .join("")}
          </div>
        </div>
      </div>
    `;
  }

  function mountNeuralNetworkCanvas() {
    const svgEdges = root.querySelector("#nn-edges");
    const svgPulses = root.querySelector("#nn-pulses");
    const svgNodes = root.querySelector("#nn-nodes");
    const inspBox = root.querySelector("#nn-inspector-box");
    if (!svgEdges || !svgNodes || !inspBox) return;

    const d = L.network;
    const y0 = 72, yStep = 48;
    const inputs = d.inputs.map((x, i) => ({ ...x, x: 140, y: y0 + i * yStep }));
    const h1 = d.h1.map((x, i) => ({ ...x, x: 330, y: y0 + i * yStep }));
    const h2 = d.h2.map((x, i) => ({ ...x, x: 520, y: y0 + i * yStep }));
    const out = { ...d.out, x: 675, y: 216 };

    const isHl = (sId, dId, stage) => {
      const sel = st.nnSel;
      if (sel.type === "layer") {
        if (sel.id === "all") return true;
        if (sel.id === "input") return stage === 0;
        if (sel.id === "h1") return stage === 0 || stage === 1;
        if (sel.id === "h2") return stage === 1 || stage === 2;
        if (sel.id === "output") return stage === 2;
      }
      return sel.id === sId || sel.id === dId;
    };

    const maxW1 = Math.max(...d.w_ih1.flat().map(Math.abs), 0.1);
    const maxW2 = Math.max(...d.w_h1h2.flat().map(Math.abs), 0.1);
    const maxW3 = Math.max(...d.w_h2o.map(Math.abs), 0.1);
    const animCls = st.nnMode === "pause" ? "" : st.nnMode === "fwd" ? "edge-fwd" : "edge-bwd";

    let eHtml = `
      <text x="140" y="24" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F1712">Input (7)</text>
      <text x="140" y="38" text-anchor="middle" font-size="9.5" fill="#647469">Skor-z</text>
      <text x="330" y="24" text-anchor="middle" font-size="11.5" font-weight="700" fill="#047857">Hidden 1 (128)</text>
      <text x="330" y="38" text-anchor="middle" font-size="9.5" fill="#647469">Top-7 aktif &bull; tanh</text>
      <text x="520" y="24" text-anchor="middle" font-size="11.5" font-weight="700" fill="#B45309">Hidden 2 (64)</text>
      <text x="520" y="38" text-anchor="middle" font-size="9.5" fill="#647469">Top-7 dominan &bull; tanh</text>
      <text x="675" y="24" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F1712">Output (1)</text>
      <text x="675" y="38" text-anchor="middle" font-size="9.5" fill="#647469">Sigmoid</text>
    `;

    const activeEdges = [];
    inputs.forEach((src, i) => {
      h1.forEach((dst, j) => {
        const w = d.w_ih1[i][j];
        const hl = isHl(src.id, dst.id, 0);
        const col = w >= 0 ? "#16A34A" : "#E11D48";
        const sw = (0.65 + (Math.abs(w) / maxW1) * 2.0).toFixed(2);
        eHtml += `<line x1="${src.x}" y1="${src.y}" x2="${dst.x}" y2="${dst.y}" stroke="${col}" stroke-width="${sw}" stroke-opacity="${hl ? (st.nnSel.id === "all" ? 0.34 : 0.85) : 0.06}" class="${hl ? animCls : ""}"/>`;
        if (hl) activeEdges.push({ x1: src.x, y1: src.y, x2: dst.x, y2: dst.y, color: col, stage: 0 });
      });
    });
    h1.forEach((src, j) => {
      h2.forEach((dst, k) => {
        const w = d.w_h1h2[j][k];
        const hl = isHl(src.id, dst.id, 1);
        const col = w >= 0 ? "#16A34A" : "#E11D48";
        const sw = (0.65 + (Math.abs(w) / maxW2) * 2.0).toFixed(2);
        eHtml += `<line x1="${src.x}" y1="${src.y}" x2="${dst.x}" y2="${dst.y}" stroke="${col}" stroke-width="${sw}" stroke-opacity="${hl ? (st.nnSel.id === "all" ? 0.34 : 0.85) : 0.06}" class="${hl ? animCls : ""}"/>`;
        if (hl) activeEdges.push({ x1: src.x, y1: src.y, x2: dst.x, y2: dst.y, color: col, stage: 1 });
      });
    });
    h2.forEach((src, k) => {
      const w = d.w_h2o[k];
      const hl = isHl(src.id, "O1", 2);
      const col = w >= 0 ? "#16A34A" : "#E11D48";
      const sw = (1.0 + (Math.abs(w) / maxW3) * 2.6).toFixed(2);
      eHtml += `<line x1="${src.x}" y1="${src.y}" x2="${out.x}" y2="${out.y}" stroke="${col}" stroke-width="${sw}" stroke-opacity="${hl ? 0.88 : 0.08}" class="${hl ? animCls : ""}"/>`;
      if (hl) activeEdges.push({ x1: src.x, y1: src.y, x2: out.x, y2: out.y, color: col, stage: 2 });
    });

    eHtml += `
      <rect x="272" y="396" width="116" height="21" rx="10.5" fill="#FFFFFF" stroke="#DDE4DD"/>
      <text x="330" y="410" text-anchor="middle" font-size="9.2" font-weight="600" fill="#47554C">+121 neuron lainnya</text>
      <rect x="462" y="396" width="116" height="21" rx="10.5" fill="#FFFFFF" stroke="#DDE4DD"/>
      <text x="520" y="410" text-anchor="middle" font-size="9.2" font-weight="600" fill="#47554C">+57 neuron lainnya</text>
      <text x="390" y="446" text-anchor="middle" font-size="10.2" font-weight="700" fill="${st.nnMode === "bwd" ? "#E11D48" : "#047857"}">
        ${st.nnMode === "bwd" ? "Backward Pass: Perambatan gradien dL/dW dari Output -> Hidden 2 -> Hidden 1 -> Input" : "Forward Pass: z -> tanh(W1·z + b1) -> tanh(W2·a1 + b2) -> sigmoid(W3·a2 + b3)"}
      </text>
    `;
    svgEdges.innerHTML = eHtml;

    let nHtml = "";
    inputs.forEach((n) => {
      const sel = st.nnSel.id === n.id;
      nHtml += `
        <g class="nn-node" data-nnode="${n.id}">
          <text x="${n.x - 21}" y="${n.y + 3.5}" text-anchor="end" font-size="9.8" font-weight="600" fill="#0F1712">${n.short} (${fmtSigned(n.z)})</text>
          <circle cx="${n.x}" cy="${n.y}" r="15" fill="${sel ? "#DCFCE7" : "#FFFFFF"}" stroke="${sel ? "#16A34A" : "#47554C"}" stroke-width="${sel ? 3 : 1.8}"/>
          <text x="${n.x}" y="${n.y + 3.5}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0F1712">${n.id}</text>
        </g>`;
    });
    h1.forEach((n) => {
      const sel = st.nnSel.id === n.id;
      nHtml += `
        <g class="nn-node" data-nnode="${n.id}">
          <circle cx="${n.x}" cy="${n.y}" r="15" fill="#FFFFFF" stroke="${sel ? "#0F1712" : "#16A34A"}" stroke-width="${sel ? 3 : 1.8}"/>
          <circle cx="${n.x}" cy="${n.y}" r="12.6" fill="${n.a >= 0 ? "#10B981" : "#F43F5E"}" fill-opacity="${(0.16 + Math.abs(n.a) * 0.5).toFixed(2)}"/>
          <text x="${n.x}" y="${n.y + 3.2}" text-anchor="middle" font-size="8.6" font-weight="700" fill="#0F1712">${n.label}</text>
        </g>`;
    });
    h2.forEach((n) => {
      const sel = st.nnSel.id === n.id;
      nHtml += `
        <g class="nn-node" data-nnode="${n.id}">
          <circle cx="${n.x}" cy="${n.y}" r="15" fill="#FFFFFF" stroke="${sel ? "#0F1712" : "#D97706"}" stroke-width="${sel ? 3 : 1.8}"/>
          <circle cx="${n.x}" cy="${n.y}" r="12.6" fill="${n.a >= 0 ? "#F59E0B" : "#F43F5E"}" fill-opacity="${(0.16 + Math.abs(n.a) * 0.5).toFixed(2)}"/>
          <text x="${n.x}" y="${n.y + 3.2}" text-anchor="middle" font-size="8.6" font-weight="700" fill="#0F1712">${n.label}</text>
        </g>`;
    });
    const outCol = out.pred_class === 1 ? "#B45309" : "#047857";
    nHtml += `
      <g class="nn-node" data-nnode="O1">
        <circle cx="${out.x}" cy="${out.y}" r="22" fill="${out.pred_class === 1 ? "#FEF3C7" : "#DCFCE7"}" stroke="${outCol}" stroke-width="2.6"/>
        <text x="${out.x}" y="${out.y + 4}" text-anchor="middle" font-size="11" font-weight="800" fill="${outCol}">O1</text>
        <text x="${out.x + 28}" y="${out.y - 2}" font-size="11.5" font-weight="800" fill="${outCol}">${(Math.max(out.y_hat, 1 - out.y_hat) * 100).toFixed(1)}%</text>
        <text x="${out.x + 28}" y="${out.y + 12}" font-size="10" font-weight="700" fill="#334139">${out.pred_label}</text>
      </g>`;
    svgNodes.innerHTML = nHtml;

    svgNodes.querySelectorAll(".nn-node").forEach((g) => {
      g.onclick = () => {
        st.nnSel = { type: "node", id: g.getAttribute("data-nnode") };
        renderAll();
      };
    });

    // Inspector content
    const sel = st.nnSel;
    if (sel.type === "node" && sel.id.startsWith("I")) {
      const inp = d.inputs.find((x) => x.id === sel.id) || d.inputs[0];
      inspBox.innerHTML = `
        <div class="card-title">Input ${inp.id} — ${inp.name}</div>
        <div class="card-sub" style="margin-bottom:10px;">Nilai mentah: <b>${fmt(inp.raw, 2)}</b> &rarr; Skor-z: <b>${fmtSigned(inp.z, 4)}</b></div>
        <table class="clean-table">
          <thead><tr><th>Koneksi</th><th>Bobot W1</th><th>z &middot; W1</th></tr></thead>
          <tbody>
            ${d.h1
              .map((h, j) => {
                const w = d.w_ih1[inp.idx][j];
                return `<tr><td>${inp.id} &rarr; ${h.label}</td><td style="color:${w >= 0 ? "#047857" : "#BE123C"};font-weight:700;">${fmtSigned(w, 4)}</td><td>${fmtSigned(inp.z * w, 4)}</td></tr>`;
              })
              .join("")}
          </tbody>
        </table>`;
    } else if (sel.type === "node" && sel.id.startsWith("H1_")) {
      const idx = d.h1.findIndex((x) => x.id === sel.id);
      const h = d.h1[idx >= 0 ? idx : 0];
      inspBox.innerHTML = `
        <div class="card-title">Hidden 1 — Neuron ${h.label}</div>
        <div class="card-sub" style="margin-bottom:10px;">Bias b1 = ${fmtSigned(h.b, 4)} &bull; Net z1 = ${fmtSigned(h.z, 4)} &bull; <b>tanh(z1) = ${fmtSigned(h.a, 4)}</b></div>
        <table class="clean-table">
          <thead><tr><th>Fitur (z)</th><th>Bobot W1</th><th>z &middot; W1</th></tr></thead>
          <tbody>
            ${d.inputs
              .map((inp, i) => {
                const w = d.w_ih1[i][idx];
                return `<tr><td>${inp.short} (${fmtSigned(inp.z)})</td><td style="color:${w >= 0 ? "#047857" : "#BE123C"};font-weight:700;">${fmtSigned(w, 4)}</td><td>${fmtSigned(inp.z * w, 4)}</td></tr>`;
              })
              .join("")}
          </tbody>
        </table>`;
    } else if (sel.type === "node" && sel.id.startsWith("H2_")) {
      const idx = d.h2.findIndex((x) => x.id === sel.id);
      const h = d.h2[idx >= 0 ? idx : 0];
      inspBox.innerHTML = `
        <div class="card-title">Hidden 2 — Neuron ${h.label}</div>
        <div class="card-sub" style="margin-bottom:10px;">tanh(z2) = <b>${fmtSigned(h.a, 4)}</b> &bull; Bobot W3 = <b>${fmtSigned(h.w_out, 4)}</b> &bull; Kontribusi ke O1 = <b>${fmtSigned(h.contrib_out, 4)}</b></div>
        <table class="clean-table">
          <thead><tr><th>Hidden 1</th><th>Bobot W2</th><th>a1 &middot; W2</th></tr></thead>
          <tbody>
            ${d.h1
              .map((h1n, j) => {
                const w = d.w_h1h2[j][idx];
                return `<tr><td>${h1n.label} (${fmtSigned(h1n.a)})</td><td style="color:${w >= 0 ? "#047857" : "#BE123C"};font-weight:700;">${fmtSigned(w, 4)}</td><td>${fmtSigned(h1n.a * w, 4)}</td></tr>`;
              })
              .join("")}
          </tbody>
        </table>`;
    } else {
      inspBox.innerHTML = `
        <div class="card-title">Output Layer — Neuron O1 (Sigmoid)</div>
        <div class="card-sub" style="margin-bottom:8px;">
          z_out = ${fmtSigned(out.top7_sum, 3)} (Top-7) + ${fmtSigned(out.rest57_sum, 3)} (57 lainnya) + ${fmtSigned(out.b, 3)} (bias) = <b>${fmtSigned(out.z_out, 4)}</b> &rarr; <b>&sigma;(z_out) = ${out.y_hat.toFixed(4)}</b>
        </div>
        <table class="clean-table">
          <thead><tr><th>Top-7 Hidden 2</th><th>Aktivasi a2</th><th>Bobot W3</th><th>Kontribusi</th></tr></thead>
          <tbody>
            ${d.h2
              .map(
                (h) =>
                  `<tr><td><b>${h.label}</b></td><td>${fmtSigned(h.a, 3)}</td><td style="color:${h.w_out >= 0 ? "#047857" : "#BE123C"};font-weight:700;">${fmtSigned(h.w_out, 4)}</td><td>${fmtSigned(h.contrib_out, 4)}</td></tr>`
              )
              .join("")}
          </tbody>
        </table>`;
    }

    // Animated signal pulses
    stopNnRaf();
    if (st.nnMode !== "pause" && activeEdges.length > 0 && svgPulses) {
      const step = Math.max(1, Math.floor(activeEdges.length / 24));
      const chosen = activeEdges
        .filter((_, idx) => idx % step === 0)
        .slice(0, 26)
        .map((e, i) => ({ ...e, off: (i * 0.13 + e.stage * 0.25) % 1 }));
      svgPulses.innerHTML = chosen.map(() => `<circle r="3.1" opacity="0.92"></circle>`).join("");
      const dots = Array.from(svgPulses.querySelectorAll("circle"));
      let last = performance.now();
      const tick = (now) => {
        const dt = Math.min(0.05, (now - last) / 1000);
        last = now;
        chosen.forEach((p, i) => {
          p.off = (p.off + dt * 0.58) % 1;
          const t = st.nnMode === "fwd" ? p.off : 1 - p.off;
          const c = dots[i];
          if (c) {
            c.setAttribute("cx", (p.x1 + (p.x2 - p.x1) * t).toFixed(1));
            c.setAttribute("cy", (p.y1 + (p.y2 - p.y1) * t).toFixed(1));
            c.setAttribute("fill", st.nnMode === "bwd" ? "#E11D48" : p.color);
          }
        });
        if (st.nnMode !== "pause" && st.tab === "mlp") {
          st.rafId = requestAnimationFrame(tick);
        }
      };
      st.rafId = requestAnimationFrame(tick);
    }
  }

  function bindEvents() {
    root.querySelectorAll("[data-tab]").forEach((btn) => {
      btn.onclick = () => {
        st.tab = btn.getAttribute("data-tab");
        renderAll();
      };
    });

    const quickRand = root.querySelector("#btn-quick-random");
    if (quickRand) {
      quickRand.onclick = () => {
        st.tab = "prediksi";
        st.presetKey = "random";
        setTriggerValue("pick_random", Date.now());
      };
    }

    const ctaPred = root.querySelector("#cta-go-pred");
    if (ctaPred) {
      ctaPred.onclick = () => {
        st.tab = "prediksi";
        renderAll();
      };
    }

    root.querySelectorAll("[data-jump]").forEach((el) => {
      el.onclick = () => {
        st.tab = el.getAttribute("data-jump");
        renderAll();
      };
    });

    root.querySelectorAll("[data-eda]").forEach((btn) => {
      btn.onclick = () => {
        st.edaFeat = btn.getAttribute("data-eda");
        renderAll();
      };
    });

    root.querySelectorAll("[data-preset]").forEach((btn) => {
      btn.onclick = () => {
        const key = btn.getAttribute("data-preset");
        const p = S.presets[key];
        if (p) pushInputsToPython(p.values, key);
      };
    });

    const btnRand = root.querySelector("#btn-pred-random");
    if (btnRand) {
      btnRand.onclick = () => {
        st.presetKey = "random";
        setTriggerValue("pick_random", Date.now());
      };
    }

    root.querySelectorAll(".input-field").forEach((inp) => {
      inp.onchange = () => {
        const k = inp.getAttribute("data-feat");
        const v = parseFloat(inp.value);
        if (!Number.isNaN(v) && v >= 0) {
          st.draftInputs[k] = v;
        }
      };
      inp.onkeydown = (e) => {
        if (e.key === "Enter") {
          const next = { ...st.draftInputs };
          root.querySelectorAll(".input-field").forEach((f) => {
            const val = parseFloat(f.value);
            if (!Number.isNaN(val) && val >= 0) next[f.getAttribute("data-feat")] = val;
          });
          pushInputsToPython(next, "custom");
        }
      };
    });

    const btnPredict = root.querySelector("#btn-run-predict");
    if (btnPredict) {
      btnPredict.onclick = () => {
        const next = { ...st.draftInputs };
        root.querySelectorAll(".input-field").forEach((f) => {
          const val = parseFloat(f.value);
          if (!Number.isNaN(val) && val >= 0) next[f.getAttribute("data-feat")] = val;
        });
        pushInputsToPython(next, "custom");
      };
    }

    root.querySelectorAll("[data-zcmp]").forEach((btn) => {
      btn.onclick = () => {
        st.zCompareTarget = btn.getAttribute("data-zcmp");
        renderAll();
      };
    });

    root.querySelectorAll("[data-nnmode]").forEach((btn) => {
      btn.onclick = () => {
        st.nnMode = btn.getAttribute("data-nnmode");
        renderAll();
      };
    });

    root.querySelectorAll("[data-nnlayer]").forEach((btn) => {
      btn.onclick = () => {
        st.nnSel = { type: "layer", id: btn.getAttribute("data-nnlayer") };
        renderAll();
      };
    });

    const btnTpl = root.querySelector("#btn-dl-template");
    if (btnTpl) {
      btnTpl.onclick = () => downloadTextFile("template_raisin_10_sampel.csv", S.template_csv);
    }

    const fileInp = root.querySelector("#batch-file-input");
    if (fileInp) {
      fileInp.onchange = (e) => {
        const file = e.target.files && e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          const res = String(reader.result || "");
          const b64 = res.includes(",") ? res.split(",")[1] : res;
          setTriggerValue("batch_upload", { name: file.name, b64 });
        };
        reader.readAsDataURL(file);
      };
    }

    const btnDlBatch = root.querySelector("#btn-dl-batch");
    if (btnDlBatch && data.batch && data.batch.csv_out) {
      btnDlBatch.onclick = () => downloadTextFile("hasil_prediksi_kismis_mlp.csv", data.batch.csv_out);
    }
  }

  function renderAll() {
    stopNnRaf();
    let bodyHtml = "";
    if (st.tab === "overview") bodyHtml = renderOverview();
    else if (st.tab === "prediksi") bodyHtml = renderPrediksi();
    else if (st.tab === "mlp") bodyHtml = renderMlpTab();
    else if (st.tab === "batch") bodyHtml = renderBatchTab();
    else bodyHtml = renderEvaluasiTab();

    root.innerHTML = `
      <div class="shell">
        ${renderTopBar()}
        ${bodyHtml}
        <footer class="foot-note">
          <span>Kelompok Melati &bull; S1 Teknik Informatika &bull; Universitas Maritim Raja Ali Haji (UMRAH) &bull; 2026</span>
          <span>Menerima 7 fitur morfologi numerik (bukan citra mentah) &bull; scikit-learn + joblib + Streamlit</span>
        </footer>
      </div>
    `;
    bindEvents();
    if (st.tab === "mlp") mountNeuralNetworkCanvas();
  }

  renderAll();

  return () => stopNnRaf();
}
