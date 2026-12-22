# Component Handbook & Interactive Micro-Templates (`widget-cookbook` · v2)

Every interactive widget should answer: **"When the learner drags this slider or steps through this diagram, what counterintuitive insight becomes immediately visible?"** Avoid decorative animations.

---

## 0 · Built-in Semantic Components (just use classes; theme adaptation is automatic)

| Component | Markup | Purpose |
| --- | --- | --- |
| Grid layout | `.grid-2` / `.grid-3` / `.grid-2-1` / `.span-2` | Auto-collapses to 1 column at ≤ 860px |
| Card | `.card` + `accent-navy/teal/coral/amber/green/violet` or `tint-*`; add `.stack` for vertical spacing | One card = one concept chunk |
| Card title | `.card-title` + `navy/teal/coral/green/amber/violet` | |
| Hero formula | `<div class="formula-hero">$$...$$<span class="fh-cap">Caption</span></div>` | Max 1 hero formula per slide |
| Math line | `.math-line` (add `.math-center` to center); numbered group `.fm-row` + `.fm-idx` | Hover shows `✦ Ask AI` |
| Callout | `<div class="callout key/pit/tip/ok/ctrl/def"><b>Label</b>Body</div>` | `key` anchor · `pit` pitfall · `tip` try · `ok` result · `ctrl` analogy · `def` definition |
| Think accordion | `<details class="think-box"><summary>Pause 5s: …?</summary><div class="think-body">…</div></details>` | Collapsed micro-question (not leaked on copy) |
| Inline emphasis | `<span class="hit">` pitfall · `<span class="mark">` highlight · `<span class="key">` term · `<kbd>` | ≤ 2 per card |
| Bullet list | `<ul class="pts">` / `<ol class="pts">` | ≤ 3 items |
| Numbered steps | `<ol class="steps"><li>…</li></ol>` | Auto circular index |
| Table | `<div class="tbl-wrap"><table class="tbl">…</table></div>` | Symbol & comparison tables; scrolls horizontally |
| Slide link | `data-target="slide-id"`; `.link-tile` with `.tile-pg` auto-fills page number | Or call `jumpTo('slide-id')` in JS |
| Code block | `<pre class="code-box" data-lang="py" data-hl="3,5-6">plain text</pre>` | Auto highlight, line numbers, highlighted lines, Copy / Ask AI. `data-ln="off"` disables line numbers. **Plain text only** (escape `<` `>` `&`). |
| Canvas wrapper | `<div class="canvas-box"><canvas id="…"></canvas></div>` + `.legend` | |
| Controls | `.slider-row` (`<b>`, `<span class="val">`, `<input type="range">`) · `.tab-bar` + `.tab-btn` · `.mini-btn` (`.solid`) | |
| Quizzes | `<div class="quiz-list" id="quiz-x">` + `<span class="quiz-stat" id="stat-quiz-x">`, data in `QUIZ_DATA` | Rendered by engine |

> Always use CSS variables (`var(--teal)`, etc.) — never hardcoded hex colors, so Light / Sepia / Dark themes all stay readable.

---

## 1 · Common Widget Patterns by Domain

### A. Mathematics (Calculus / Linear Algebra / Probability)
| Topic | Recommended Widget | Insight |
| --- | --- | --- |
| Integration / area | Parameter slider + Canvas area split | Drag bounds to see geometric area match the integral |
| Taylor series | Order `N` slider + overlaid curves | Local fit vs. divergence away from expansion point |
| Convergence / p-series | Exponent `p` slider + critical boundary | Clearly contrast convergent vs. divergent regimes |
| Linear maps | 2×2 matrix inputs + deformed grid Canvas | Unit circle → ellipse, eigenvectors, `det = 0` collapse |
| Distributions / CLT | `(μ, σ)` or sample size `n` slider | Variance flattening & convergence to normal |

### B. ML / DL / Papers / Robotics
| Topic | Recommended Widget | Insight |
| --- | --- | --- |
| Forward pass / architecture | **Tensor `shape` stepper** | Highlight op + `[B,T,D] → [B,H,T,d_k]` shape & complexity |
| Scaled dot-product attention | Temperature `τ` / `d_k` slider + bar chart | Large variance saturating Softmax (vanishing gradients) |
| Optimizers (SGD / Momentum / Adam) | Learning rate `η` / damping `β` slider | Oscillation vs. damped convergence (like 2nd-order systems) |
| RL (MDP / PPO / SAC) | Discount `γ` / clip `ε` slider | Short- vs. long-horizon weights; clipped policy updates |
| Trajectory / MPC / Action Chunking | Horizon step comparator | Single-step jitter vs. smooth chunked trajectories |

### C. Systems, Control & Signal Processing
| Topic | Recommended Widget | Insight |
| --- | --- | --- |
| PID closed-loop | `Kp, Ki, Kd` sliders + step response | Overshoot, steady-state error removal, derivative damping |
| Poles & stability | Draggable s-plane pole + time response | Crossing the imaginary axis flips decay to divergence |
| Protocol / bus timing | Clock-stepped waveform | Sampling edges, ACK bit, register updates in sync |

---

## 2 · Three Ready-to-Use Micro-Templates (JS goes in `custom.js`)

### Template 1 · HiDPI Slider + Theme-Adaptive Canvas
```html
<div class="slider-row"><b>Damping $p$ =</b><span class="val" id="pVal">1.0</span><input type="range" id="pSl" min="0.2" max="3" step="0.1" value="1"></div>
<div class="canvas-box"><canvas id="demoCanvas"></canvas></div>
<div class="legend"><span><i style="background:var(--teal)"></i>Response $y(t)$</span></div>
<div class="step-box" id="demoReadout"></div>
```
```js
function drawDemo() {
  const p = parseFloat(document.getElementById('pSl').value);
  document.getElementById('pVal').textContent = p.toFixed(1);
  const P = palette();
  const { ctx, w, h } = setupCanvas(document.getElementById('demoCanvas'), 200);
  const pad = 26, x0 = pad, y0 = h - pad, pw = w - pad * 2, ph = h - pad * 2;
  ctx.strokeStyle = P.grid; ctx.lineWidth = 1;
  ctx.beginPath(); ctx.moveTo(x0, pad); ctx.lineTo(x0, y0); ctx.lineTo(w - pad, y0); ctx.stroke();
  ctx.beginPath();
  for (let i = 0; i <= 160; i++) {
    const t = i / 160, y = Math.exp(-p * t * 3);
    const px = x0 + t * pw, py = y0 - y * ph;
    i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
  }
  ctx.strokeStyle = P.teal; ctx.lineWidth = 2.4; ctx.stroke();
  ctx.fillStyle = P.muted; ctx.fillText('t', w - pad + 6, y0 + 4);
  const el = document.getElementById('demoReadout');
  el.innerHTML = `Final value $e^{-3p}=${Math.exp(-3 * p).toFixed(3)}$`;
  renderMathIn(el);
}
document.getElementById('pSl').addEventListener('input', drawDemo);
onSlideEnter['slide-demo'] = drawDemo;
```

### Template 2 · Tensor `shape` / Algorithm Stepper
```html
<div class="tab-bar" style="justify-content:space-between;align-items:center;">
  <b id="stepTitle"></b>
  <div style="display:flex;gap:6px;">
    <button class="mini-btn" onclick="moveStep(-1)">← Prev</button>
    <button class="mini-btn solid" onclick="moveStep(1)">Next →</button>
  </div>
</div>
<div class="step-box" id="stepDetail"></div>
```
```js
const STEPS = [
  { t: 'Linear Projection Q, K, V', d: 'Input $X:[B,T,D]$ → projected & split $[B,H,T,d_k]$ where $D = H\\cdot d_k$.' },
  { t: 'Scaled Dot-Product', d: '$QK^\\top/\\sqrt{d_k} : [B,H,T,T]$; dividing by $\\sqrt{d_k}$ keeps Softmax out of saturation.' },
  { t: 'Weighted Aggregation', d: '$\\operatorname{softmax}(\\cdot)V : [B,H,T,d_k]$ → merged back to $[B,T,D]$.' }
];
let stepIdx = 0;
function renderStep() {
  const s = STEPS[stepIdx];
  document.getElementById('stepTitle').textContent = `${stepIdx + 1}/${STEPS.length} · ${s.t}`;
  const el = document.getElementById('stepDetail');
  el.innerHTML = s.d; renderMathIn(el);
}
function moveStep(d) { stepIdx = (stepIdx + d + STEPS.length) % STEPS.length; renderStep(); }
onSlideEnter['slide-tensor'] = renderStep;
```

### Template 3 · Tabbed Derivation / Method Comparison
```html
<div class="tab-bar">
  <button class="tab-btn active" onclick="pickTab('A', this)">Method A</button>
  <button class="tab-btn" onclick="pickTab('B', this)">Method B</button>
</div>
<div class="step-box" id="tabOut"></div>
```
```js
const TAB_MAP = {
  A: '<b>Method A</b>: factor $x$ out of the integral, then apply the product rule $(uv)\'=u\'v+uv\'$.',
  B: '<b>Method B</b>: substitute $u=x-t$ and flip limits to move $x$ out of the integrand.'
};
function pickTab(k, btn) {
  btn.parentElement.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  const el = document.getElementById('tabOut');
  el.innerHTML = TAB_MAP[k]; renderMathIn(el);
}
onSlideEnter['slide-tabs'] = () => {
  const el = document.getElementById('tabOut');
  if (!el.innerHTML.trim()) { el.innerHTML = TAB_MAP.A; renderMathIn(el); }
};
```

---

## 3 · Public Engine API (usable inside `custom.js`)

| API | Purpose |
| --- | --- |
| `bootDeck({ quiz: QUIZ_DATA, stats: STAT_MAP })` | Initialize deck (call once on `DOMContentLoaded`) |
| `onSlideEnter['slide-id'] = fn` | Invoked on slide enter, resize, theme switch, and font zoom |
| `setupCanvas(canvas, cssHeight)` → `{ctx, w, h}` | HiDPI canvas sized to parent container width |
| `palette()` | Current theme tokens `{text, muted, faint, grid, card, surface, bg, navy, teal, coral, amber, green, violet, font}` |
| `renderMathIn(el)` | Must be called after injecting `$...$` via `innerHTML` |
| `jumpTo('slide-id')` / `goSlide(i)` | Navigate to slide |
| `setLang('zh' \| 'en')` / `toggleLang()` | Programmatically switch UI language |
| `copyTextSafe(text, toast)` / `showToast(msg)` | Safe clipboard copy & toast feedback |

---

## 4 · Implementation Guardrails
1. **Zero extra libraries**: Native Canvas/SVG + Vanilla JS only (no Chart.js / D3 / Three.js).
2. **Re-render math after DOM updates**: Whenever `innerHTML` introduces `$...$`, call `renderMathIn(el)`.
3. **Theme-safe colors**: Use `palette()` in Canvas and `var(--*)` in HTML/CSS; never hardcode hex colors.
4. **Plain text inside `<pre.code-box>`**: Highlight lines via `data-hl`; never insert `<span>` manually inside `<pre>`.
