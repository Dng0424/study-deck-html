window.STORAGE_KEY = 'study_deck_demo_dl_attention_v2';
window.DECK_TITLE = 'Transformers & Scaled Dot-Product Attention';

// Default UI chrome to English for this English demo (users can still press L / EN↔中 anytime)
if (!new URLSearchParams(location.search).get('lang')) {
  const saved = safeStore.get(PREF_KEY, {}) || {};
  if (!saved.lang) PREFS.lang = 'en';
}

const QUIZ_DATA = {
  'quiz-dl': [
    {
      id: 'Q1',
      tag: 'Variance Proof',
      q: 'If $q, k \\in \\mathbb{R}^{d_k}$ have independent entries with $\\mathbb{E}[q_i]=\\mathbb{E}[k_i]=0$ and $\\operatorname{Var}(q_i)=\\operatorname{Var}(k_i)=1$, what is $\\operatorname{Var}(q^\\top k)$?',
      hint: 'Compute $\\operatorname{Var}(q_i k_i) = \\mathbb{E}[q_i^2 k_i^2] - (\\mathbb{E}[q_i k_i])^2$ first, then use independence.',
      a: '$d_k$. Each product has mean $0$ and variance $1$, so summing $d_k$ independent terms yields variance $d_k$. Dividing by $\\sqrt{d_k}$ scales variance back to $1$.'
    },
    {
      id: 'Q2',
      tag: 'Gradients',
      q: 'Suppose unscaled logits push a single Softmax output to $p_{\\max} = 0.999$. What is the diagonal Jacobian entry $\\partial p_{\\max}/\\partial z_{\\max}$?',
      hint: 'Plug $p = 0.999$ into $p(1 - p)$.',
      a: '$0.999 \\times 0.001 \\approx 9.99 \\times 10^{-4}$ — nearly zero. Backpropagation through the attention weights effectively stalls.'
    },
    {
      id: 'Q3',
      tag: 'Causal Masking',
      q: 'Why is multiplying the upper triangle by `0` <i>after</i> Softmax mathematically wrong for autoregressive decoding?',
      hint: 'Check both the Softmax denominator and the row sum.',
      a: 'Two bugs: (1) future tokens still contribute to the normalization denominator, leaking scale information; (2) the remaining weights sum to $< 1$. Fill masked logits with $-\\infty$ <i>before</i> Softmax.'
    },
    {
      id: 'Q4',
      tag: 'Parameters',
      q: 'Ignoring biases, how many learnable weights are in a standard Multi-Head Self-Attention block with model width $D$ and $H$ heads ($d_k = D/H$)?',
      hint: 'Count the four projection matrices: $W_Q, W_K, W_V, W_O$.',
      a: '$4D^2$ — independent of $H$. Splitting into heads redistributes compute across subspaces without increasing projection parameter count.'
    },
    {
      id: 'Q5',
      tag: 'Memory Scaling',
      q: 'For naive SDPA, if sequence length $T$ doubles from $2048$ to $4096$, how does the memory footprint of the attention score matrix change?',
      hint: 'Write down the shape of `scores`.',
      a: 'It grows by $4\\times$ because `scores` has shape $[B, H, T, T]$, i.e., $O(T^2)$ memory. FlashAttention avoids materializing this full matrix in HBM via tiled SRAM computation.'
    }
  ]
};
const STAT_MAP = [['quiz-dl', 'stat-quiz-dl']];

/* ---------- Lab 1: Softmax Saturation, Entropy & Jacobian Canvas ---------- */
const BASE_Z = [1.2, 0.3, -0.4, 0.8, -0.9, 0.1];
const TOKENS = ['k1', 'k2', 'k3', 'k4', 'k5', 'k6'];

function softmax(arr) {
  const mx = Math.max(...arr);
  const ex = arr.map(v => Math.exp(v - mx));
  const sum = ex.reduce((a, b) => a + b, 0);
  return ex.map(v => v / sum);
}
function entropy(probs) {
  return -probs.reduce((s, p) => s + (p > 1e-12 ? p * Math.log(p) : 0), 0);
}
function drawAttn() {
  const dk = parseInt(document.getElementById('dkSlider').value, 10);
  const scaled = document.getElementById('scaleToggle').checked;
  document.getElementById('dkVal').textContent = dk;

  const rawLogits = BASE_Z.map(z => z * Math.sqrt(dk));
  const pUnscaled = softmax(rawLogits);
  const pCur = scaled ? softmax(BASE_Z) : pUnscaled;

  const P = palette();
  const { ctx, w, h } = setupCanvas(document.getElementById('attnCanvas'), 228);
  const padL = 36, padR = 14, padT = 18, padB = 30;
  const pw = w - padL - padR, ph = h - padT - padB;
  const n = TOKENS.length, slot = pw / n, bw = Math.min(26, slot * 0.34);

  ctx.strokeStyle = P.grid; ctx.lineWidth = 1;
  ctx.fillStyle = P.muted; ctx.textAlign = 'right';
  [0, 0.25, 0.5, 0.75, 1.0].forEach(gv => {
    const y = padT + ph * (1 - gv);
    ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(w - padR, y); ctx.stroke();
    ctx.fillText(gv.toFixed(2), padL - 6, y + 4);
  });

  for (let i = 0; i < n; i++) {
    const cx = padL + slot * (i + 0.5);
    const hCur = pCur[i] * ph;
    const hUn = pUnscaled[i] * ph;

    ctx.fillStyle = P.teal;
    ctx.fillRect(cx - bw - 1, padT + ph - hCur, bw, hCur);

    ctx.fillStyle = P.coral;
    ctx.globalAlpha = scaled ? 0.5 : 0.92;
    ctx.fillRect(cx + 1, padT + ph - hUn, bw, hUn);
    ctx.globalAlpha = 1;

    ctx.fillStyle = P.text; ctx.textAlign = 'center';
    ctx.fillText(TOKENS[i], cx, h - 10);
  }

  const maxCur = Math.max(...pCur), maxUn = Math.max(...pUnscaled);
  const jacCur = maxCur * (1 - maxCur), jacUn = maxUn * (1 - maxUn);
  const hCurVal = entropy(pCur), hMax = Math.log(n);
  const el = document.getElementById('attnReadout');
  el.innerHTML =
    `Mode: <b>${scaled ? 'Scaled $1/\\sqrt{d_k}$' : 'Unscaled (high variance)'}</b><br>` +
    `Max weight $p_{\\max}$: <b>${(maxCur * 100).toFixed(1)}%</b> (unscaled: ${(maxUn * 100).toFixed(1)}%)<br>` +
    `Peak Jacobian $p_{\\max}(1-p_{\\max})$: <b>${jacCur.toFixed(4)}</b> (unscaled: ${jacUn.toFixed(4)})<br>` +
    `Entropy $H(p)$: <b>${hCurVal.toFixed(2)}</b> / ${hMax.toFixed(2)} nats<br>` +
    `Unscaled std: $\\sigma = \\sqrt{${dk}} \\approx ${Math.sqrt(dk).toFixed(2)}$`;
  renderMathIn(el);
}
document.getElementById('dkSlider').addEventListener('input', drawAttn);
document.getElementById('scaleToggle').addEventListener('change', drawAttn);
onSlideEnter['slide-sim'] = drawAttn;

/* ---------- Lab 2: Tensor Shape Stepper ---------- */
const SHAPE_STEPS = [
  {
    t: 'Input Embeddings',
    d: 'Input sequence tensor $X : [B, T, D]$ (e.g., $[32, 512, 512]$). Every token is a $D$-dimensional vector with positional encoding added.'
  },
  {
    t: 'Project & Split Heads',
    d: 'Linear projections $W_Q, W_K, W_V$ followed by reshape + transpose:<br>$$Q, K, V : [B, T, D] \\longrightarrow [B, H, T, d_k]$$where $D = H \\cdot d_k$ (e.g., $512 = 8 \\times 64$).'
  },
  {
    t: 'Scaled Dot-Product Scores',
    d: 'Pairwise similarity across all token pairs:<br>$$\\text{scores} = \\frac{QK^\\top}{\\sqrt{d_k}} : [B, H, T, T]$$<span class="hit">Memory bottleneck</span>: materializing this tensor scales as $O(B H T^2)$.'
  },
  {
    t: 'Softmax & Value Aggregation',
    d: 'Normalize along the key axis (`dim=-1`), apply optional dropout, and weight $V$:<br>$$\\operatorname{softmax}(\\text{scores}) \\cdot V : [B, H, T, d_k]$$'
  },
  {
    t: 'Concatenate & Output Projection',
    d: 'Merge all $H$ heads back into $D$ and project through $W_O$:<br>$$[B, H, T, d_k] \\longrightarrow [B, T, H \\cdot d_k] = [B, T, D]$$Exact shape match enables clean residual connections $X + \\operatorname{MHA}(X)$.'
  }
];
let shapeIdx = 0;
function renderShapeStep() {
  const s = SHAPE_STEPS[shapeIdx];
  document.getElementById('shapeStepTitle').textContent = `${shapeIdx + 1}/${SHAPE_STEPS.length} · ${s.t}`;
  const el = document.getElementById('shapeStepBody');
  el.innerHTML = s.d;
  renderMathIn(el);
}
function moveShapeStep(d) {
  shapeIdx = (shapeIdx + d + SHAPE_STEPS.length) % SHAPE_STEPS.length;
  renderShapeStep();
}
onSlideEnter['slide-shapes'] = renderShapeStep;

/* ---------- Lab 3: Code Tab Switcher ---------- */
function pickCodeTab(which, btn) {
  btn.parentElement.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.getElementById('codePaneManual').style.display = which === 'manual' ? 'block' : 'none';
  document.getElementById('codePaneFused').style.display = which === 'fused' ? 'block' : 'none';
}

document.addEventListener('DOMContentLoaded', () => bootDeck({ quiz: QUIZ_DATA, stats: STAT_MAP }));
