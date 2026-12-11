#!/usr/bin/env python3
"""
ai-omni-wrapped: adaptive self-contained offline 1080x1920 HTML/PNG/MP4 deck builder.
Includes:
- Live WebGL Orbital Dawn shader + Canvas 2D charts
- API List-Price Arbitrage ("The Bill You Didn't Pay")
- iMessage ("Humans vs. AI") + Shell History ("Human vs. Agent Leverage")
- Browser Confessional (localhost refreshes, Web AI vs Terminal AI, screenshots)
- Slashy Email/Calendar MCP + Sunsama + Vault + GitHub Heatmap
- Zero-dependency Web Audio API procedural synth beat (mixes into video export!)
"""
import argparse
import json
import pathlib

HTML_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>__TITLE__</title>
<style>
:root{
  --bg:#06080f;--panel:rgba(10,14,26,.88);--line:rgba(255,255,255,.14);
  --txt:#f2f6ff;--dim:#91a0c2;--amber:#ff9f1c;--lime:#c4ff3d;--cyan:#22e1ff;--rose:#ff3d81;
  --sans:ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
  --mono:ui-monospace,'SFMono-Regular','JetBrains Mono',Menlo,Consolas,monospace;
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:var(--bg);color:var(--txt);font-family:var(--sans);overflow:hidden;-webkit-font-smoothing:antialiased}
#wrap{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at 50% 20%,#111936 0%,#06080f 70%)}
#box{position:relative;height:min(100svh,177.78vw);aspect-ratio:9/16;container-type:size;overflow:hidden;box-shadow:0 24px 80px rgba(0,0,0,.75);border-radius:1.4cqw}
#stage{position:absolute;inset:0;width:100%;height:100%;display:block}
.layer{position:absolute;inset:0}
.hide{display:none!important}
button{font:inherit;cursor:pointer;transition:transform .16s cubic-bezier(.22,1,.36,1),background-color .16s ease,color .16s ease,border-color .16s ease}
button:active{transform:scale(.97)}
#prog{position:absolute;left:2.8cqw;right:2.8cqw;top:2.2cqw;display:flex;gap:.55cqw;z-index:4}
#prog i{flex:1;height:.58cqw;border-radius:99px;background:rgba(255,255,255,.22);position:relative;overflow:hidden;cursor:pointer}
#prog i b{position:absolute;inset:0;background:#fff;transform-origin:left;transform:scaleX(0)}
.tap{position:absolute;top:7cqw;bottom:20cqw;z-index:2}
#tapL{left:0;width:34%}#tapR{right:0;width:66%}
#rec{position:absolute;top:5.6cqw;right:4cqw;z-index:5;color:var(--rose);font-family:var(--mono);font-weight:700;font-size:2.9cqw;letter-spacing:.06em;background:rgba(6,8,15,.72);padding:.8cqw 1.8cqw;border-radius:.8cqw;border:1px solid rgba(255,61,129,.5)}
#tools{position:absolute;left:0;right:0;bottom:0;z-index:4;display:flex;flex-wrap:wrap;gap:1.2cqw;justify-content:center;padding:2.6cqw 2.2cqw 3.4cqw;background:linear-gradient(transparent,rgba(6,8,15,.94) 45%)}
#tools button{background:rgba(12,17,32,.86);color:var(--txt);border:1px solid rgba(255,255,255,.24);border-radius:1.2cqw;font-size:2.3cqw;font-weight:600;padding:1.4cqw 2.1cqw;backdrop-filter:blur(8px)}
#tools button:hover{border-color:var(--amber);color:var(--amber)}
#tools button.primary{background:var(--amber);color:#08090e;border-color:var(--amber);font-weight:700}
#tools button.on{background:var(--lime);color:#08090e;border-color:var(--lime)}
.sheet{overflow-y:auto;padding:8cqw 5cqw 12cqw;background:rgba(6,8,15,.94);backdrop-filter:blur(14px);z-index:6;font-size:3cqw;line-height:1.45}
.card{border:1px solid var(--line);border-radius:2cqw;background:var(--panel);padding:4.2cqw}
.sheet h2{font-size:6cqw;font-weight:800;letter-spacing:-.03em;margin-bottom:1.4cqw}
.sheet p{color:var(--dim);font-size:2.75cqw;margin-bottom:3cqw}
.field{margin-top:2.2cqw}
.field label{display:block;color:var(--dim);font-size:2.3cqw;margin-bottom:.7cqw}
.field input{width:100%;background:#05070d;color:var(--txt);border:1px solid rgba(255,255,255,.18);border-radius:1cqw;font:inherit;font-size:2.85cqw;padding:1.7cqw 2.1cqw}
.field input:focus{outline:none;border-color:var(--cyan)}
.actions{display:flex;gap:2cqw;margin-top:4cqw;flex-wrap:wrap}
.btn{background:var(--amber);color:#08090e;border:0;border-radius:1.2cqw;font-weight:700;font-size:2.85cqw;padding:2.1cqw 3.6cqw}
.btn.ghost{background:transparent;color:var(--txt);border:1px solid rgba(255,255,255,.26)}
.msg{margin-top:2.2cqw;font-family:var(--mono);font-size:2.45cqw;color:var(--lime);min-height:1.2em}
.msg.err{color:var(--rose)}
input[type=file]{width:100%;margin-top:1.6cqw;font-size:2.55cqw;color:var(--dim)}
@media (prefers-reduced-motion: reduce){button{transition:none}}
</style>
</head>
<body>
<div id="wrap"><div id="box">
  <canvas id="stage" width="1080" height="1920"></canvas>
  <div id="player" class="layer">
    <div id="prog"></div>
    <div class="tap" id="tapL" title="Previous slide"></div>
    <div class="tap" id="tapR" title="Next slide"></div>
    <div id="rec" class="hide">REC</div>
    <div id="tools">
      <button id="bImg" class="primary">Save PNG</button>
      <button id="bVid">Clip</button>
      <button id="bAll">Full video</button>
      <button id="bSound">Sound: Off</button>
      <button id="bPause">Pause</button>
      <button id="bEdit">Edit</button>
      <button id="bMerge">Merge web</button>
    </div>
  </div>
  <div id="check" class="layer sheet hide">
    <div class="card">
      <h2>Review before sharing</h2>
      <p>Edit or clear any line before exporting images or video. Blank lines hide automatically. Nothing leaves your browser.</p>
      <div id="fields"></div>
      <div class="actions">
        <button class="btn" id="playBtn">Apply &amp; play</button>
        <button class="btn ghost" id="cancelEditBtn">Cancel</button>
      </div>
    </div>
  </div>
  <div id="merge" class="layer sheet hide">
    <div class="card">
      <h2>Merge web exports locally</h2>
      <p>Drop Claude (.zip/.json), ChatGPT (.zip/.json), or Google Takeout Gemini (MyActivity.json) to merge them locally into your totals.</p>
      <input type="file" id="fileInput" accept=".zip,.json" multiple>
      <div class="msg" id="fmsg"></div>
      <div class="actions"><button class="btn" id="closeMergeBtn">Back to deck</button></div>
    </div>
  </div>
</div></div>

<script>
const DATA = __DATA_JSON__;

const $ = id => document.getElementById(id);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const ease = p => 1 - Math.pow(1 - clamp(p, 0, 1), 3);
const fmt = n => Math.round(n || 0).toLocaleString('en-US');
const usd = n => '$' + Math.round(n || 0).toLocaleString('en-US');
const shortNum = n => {
  n = Number(n) || 0;
  if (n >= 1e9) return (n / 1e9).toFixed(1).replace(/\.0$/, '') + 'B';
  if (n >= 1e6) return (n / 1e6).toFixed(1).replace(/\.0$/, '') + 'M';
  if (n >= 1e4) return Math.round(n / 1e3) + 'K';
  return fmt(n);
};
function clean(s, max = 90) {
  if (s == null) return '';
  s = String(s).replace(/[\u0000-\u001f]/g, ' ')
    .replace(/[\w.+-]+@[\w-]+\.[\w.]+/g, '[hidden]')
    .replace(/\bhttps?:\/\/\S+|\bwww\.\S+/gi, '[link]')
    .replace(/\+?\d[\d\s().-]{7,}\d/g, '[hidden]')
    .replace(/\s+/g, ' ').trim();
  if (s.length <= max) return s;
  const cut = s.slice(0, max - 1), sp = cut.lastIndexOf(' ');
  return (sp > max * 0.5 ? cut.slice(0, sp) : cut).replace(/[\s,.;:-]+$/, '') + '...';
}

/* ============ Offline Procedural Synth Engine (Web Audio API) ============ */
const AudioEngine = (() => {
  let ctx = null, master = null, recDest = null, timer = null, step = 0, enabled = false;
  // D minor 9 / F major 7 orbital arp frequencies (Hz)
  const scale = [146.83, 174.61, 220.00, 261.63, 293.66, 329.63, 349.23, 440.00];
  const pattern = [0, 2, 4, 3, 5, 4, 2, 1, 0, 3, 6, 4, 7, 5, 4, 2];
  function init() {
    if (ctx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ctx = new AC();
    master = ctx.createGain();
    master.gain.value = 0.22;
    const filt = ctx.createBiquadFilter();
    filt.type = 'lowpass'; filt.frequency.value = 1450; filt.Q.value = 2.4;
    master.connect(filt);
    filt.connect(ctx.destination);
    recDest = ctx.createMediaStreamDestination();
    filt.connect(recDest);
  }
  function note(freq, dur, type = 'triangle', vol = 0.25) {
    if (!ctx || !enabled) return;
    const t = ctx.currentTime;
    const osc = ctx.createOscillator(), g = ctx.createGain();
    osc.type = type; osc.frequency.setValueAtTime(freq, t);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol, t + 0.02);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    osc.connect(g); g.connect(master);
    osc.start(t); osc.stop(t + dur + 0.03);
  }
  function tick() {
    if (!enabled) return;
    const idx = pattern[step % pattern.length];
    note(scale[idx], 0.26, 'triangle', 0.22);
    if (step % 4 === 0) note(scale[0] / 2, 0.55, 'sine', 0.34);
    if (step % 8 === 4) note(scale[2] / 2, 0.48, 'sine', 0.26);
    step++;
  }
  return {
    toggle() {
      init();
      if (!ctx) return false;
      if (ctx.state === 'suspended') ctx.resume();
      enabled = !enabled;
      if (enabled && !timer) { tick(); timer = setInterval(tick, 220); }
      if (!enabled && timer) { clearInterval(timer); timer = null; }
      return enabled;
    },
    chime() { if (enabled) note(587.33, 0.35, 'sine', 0.16); },
    isOn() { return enabled; },
    getStream() { return enabled && recDest ? recDest.stream : null; },
  };
})();

/* ============ WebGL Orbital Dawn shader ============ */
const glc = document.createElement('canvas'); glc.width = 1080; glc.height = 1920;
const gl = glc.getContext('webgl', { preserveDrawingBuffer: true, antialias: false });
let drawBg = () => {};
if (gl) {
  const fs = `precision highp float;
  uniform vec2 res; uniform float t; uniform float mood;
  float hash(vec2 p){p=fract(p*vec2(127.1,311.7));p+=dot(p,p+34.5);return fract(p.x*p.y);}
  float noise(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x),u.y);}
  float fbm(vec2 p){float v=0.,a=.5;mat2 m=mat2(1.6,1.2,-1.2,1.6);for(int i=0;i<4;i++){v+=a*noise(p);p=m*p;a*=.5;}return v;}
  vec3 palette(float x, float m){
    vec3 c0=vec3(0.024,0.031,0.059);
    vec3 c1=mix(vec3(0.055,0.110,0.320), vec3(0.145,0.055,0.230), m);
    vec3 c2=mix(vec3(0.090,0.360,0.880), vec3(0.860,0.260,0.140), m);
    vec3 c3=mix(vec3(0.133,0.882,1.000), vec3(1.000,0.624,0.110), m);
    vec3 c4=vec3(0.769,1.000,0.239);
    x=clamp(x,0.,1.)*4.;
    if(x<1.)return mix(c0,c1,smoothstep(0.,1.,x));
    if(x<2.)return mix(c1,c2,smoothstep(0.,1.,x-1.));
    if(x<3.)return mix(c2,c3,smoothstep(0.,1.,x-2.));
    return mix(c3,c4,smoothstep(0.,1.,x-3.));
  }
  void main(){
    vec2 uv=gl_FragCoord.xy/res; float cell=6.;
    vec2 cc=floor(gl_FragCoord.xy/cell)*cell+cell*.5;
    vec2 p=cc/res.y*2.4+vec2(13.1,7.4);
    vec2 q=vec2(fbm(p+vec2(0.,t*.04)), fbm(p+vec2(5.2,1.3)-t*.03));
    vec2 r=vec2(fbm(p+3.2*q+vec2(1.7,9.2)+t*.06), fbm(p+3.2*q+vec2(8.3,2.8)-t*.05));
    float f=fbm(p+2.8*r);
    float vig=smoothstep(1.18,.15,length((uv-vec2(.5,.46))*vec2(1.,1.25)));
    vec3 col=palette(smoothstep(.24,.88,f+.12*(r.x-.5)), mood) * (.44 + .56*vig);
    col+=(hash(gl_FragCoord.xy+fract(t*5.)*300.)-.5)*.032;
    gl_FragColor=vec4(col,1.);
  }`;
  const sh = (ty, src) => { const s = gl.createShader(ty); gl.shaderSource(s, src); gl.compileShader(s); return s; };
  const pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0,1);}'));
  gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs));
  gl.linkProgram(pr); gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,1,-1,-1,1,1,1]), gl.STATIC_DRAW);
  const al = gl.getAttribLocation(pr, 'a'); gl.enableVertexAttribArray(al); gl.vertexAttribPointer(al, 2, gl.FLOAT, false, 0, 0);
  gl.uniform2f(gl.getUniformLocation(pr, 'res'), 1080, 1920);
  const ut = gl.getUniformLocation(pr, 't'), um = gl.getUniformLocation(pr, 'mood');
  drawBg = (t, mood = 0.25) => { gl.uniform1f(ut, t); gl.uniform1f(um, mood); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
}

/* ============ 2D Canvas Primitives ============ */
const cv = $('stage'), X = cv.getContext('2d');
const SANS = "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif";
const MONO = "ui-monospace, 'SFMono-Regular', 'JetBrains Mono', Menlo, monospace";
const C = {
  panel: 'rgba(7,10,20,0.82)', border: 'rgba(255,255,255,0.16)',
  txt: '#f4f7ff', dim: '#95a4c6', amber: '#ff9f1c', lime: '#c4ff3d',
  cyan: '#22e1ff', rose: '#ff3d81', violet: '#9d7bff', paper: '#f4f0e6', ink: '#141310'
};
const PAD = 72, W_IN = 1080 - PAD * 2;
const font = (s, w = 600, f = SANS) => { X.font = `${w} ${s}px ${f}`; };
const mw = s => X.measureText(String(s)).width;
const T = (s, x, y, col = C.txt, align = 'left') => { X.textAlign = align; X.fillStyle = col; X.fillText(String(s), x, y); };
function wrap(s, maxW) {
  const words = String(s).split(' '), out = []; let line = '';
  for (const w of words) {
    const tr = line ? line + ' ' + w : w;
    if (mw(tr) > maxW && line) { out.push(line); line = w; } else line = tr;
  }
  if (line) out.push(line);
  return out;
}
function fitText(s, size, maxW, w = 800, f = SANS) {
  font(size, w, f); const m = mw(s);
  if (m > maxW) { size = Math.floor(size * maxW / m); font(size, w, f); }
  return size;
}
function roundRect(x, y, w, h, r) {
  X.beginPath();
  X.moveTo(x + r, y); X.arcTo(x + w, y, x + w, y + h, r);
  X.arcTo(x + w, y + h, x, y + h, r); X.arcTo(x, y + h, x, y, r);
  X.arcTo(x, y, x + w, y, r); X.closePath();
}
function drawCard(x, y, w, h, accent = C.border) {
  X.fillStyle = C.panel; roundRect(x, y, w, h, 24); X.fill();
  X.strokeStyle = accent; X.lineWidth = 2; X.stroke();
}
function slideChrome(label, idx, total) {
  X.fillStyle = 'rgba(6,8,15,0.44)'; X.fillRect(0, 0, 1080, 1920);
  font(25, 600, MONO); T(label, PAD, 132, C.dim); T(`${idx + 1} / ${total}`, 1080 - PAD, 132, C.dim, 'right');
  X.strokeStyle = 'rgba(255,255,255,0.14)'; X.lineWidth = 2;
  X.beginPath(); X.moveTo(PAD, 156); X.lineTo(1080 - PAD, 156); X.stroke();
}
function statTile(x, y, w, h, label, value, color = C.txt, sub = '') {
  drawCard(x, y, w, h, 'rgba(255,255,255,0.14)');
  font(22, 600, MONO); T(label, x + 26, y + 46, C.dim);
  const s = fitText(value, 58, w - 52, 800, SANS);
  font(s, 800, SANS); T(value, x + 26, y + 116, color);
  if (sub) { font(21, 500, SANS); T(sub, x + 26, y + h - 24, C.dim); }
}
function modelColor(name) {
  const n = String(name || '').toLowerCase();
  if (/claude|opus|sonnet|haiku|fable/.test(n)) return C.amber;
  if (/gpt|codex|o[134]/.test(n)) return C.cyan;
  return C.lime;
}

/* ============ Adaptive Slide Builder ============ */
function buildSlides(D) {
  const T0 = D.totals || {}, B = D.breakdowns || {}, E = D.editorial || {}, SRC = D.sources || {};
  const S = [];

  const manifest = [];
  if (SRC.claude && SRC.claude.present) manifest.push(['CLAUDE CODE', `${shortNum(T0.tokens_claude_full)} tok · ${fmt(SRC.claude.sessions_total)} sess`]);
  if (SRC.codex && SRC.codex.present) manifest.push(['CODEX CLI / DESKTOP', `${shortNum(T0.tokens_codex)} tok · ${fmt(SRC.codex.threads)} threads`]);
  if ((SRC.gemini && SRC.gemini.present) || T0.antigravity_steps > 0) manifest.push(['GEMINI / ANTIGRAVITY', `${fmt(T0.antigravity_steps)} steps`]);
  if (SRC.t3 && SRC.t3.present) manifest.push(['T3 CODE ORCHESTRATOR', `${fmt(T0.t3_threads)} threads · ${fmt(T0.subagents_spawned)} subagents`]);
  if (SRC.github && SRC.github.present) manifest.push(['GITHUB GRAPHQL', `${fmt(T0.gh_contributions)} contribs · ${fmt(T0.gh_prs_merged)} merged PRs`]);
  if (SRC.git && SRC.git.present) manifest.push(['LOCAL GIT REPOS', `${fmt(T0.git_commits)} commits · ${fmt(T0.git_repos)} repos`]);
  if (SRC.imessage && SRC.imessage.present) manifest.push(['IMESSAGE (LOCAL DB)', `${fmt(SRC.imessage.sent)} sent · ${fmt(SRC.imessage.received)} recv`]);
  if (SRC.browser && SRC.browser.present) manifest.push(['BROWSER + SCREENSHOTS', `${fmt(SRC.browser.localhost_visits)} localhost · ${fmt(SRC.browser.total_visits)} visits`]);
  if (SRC.shell && SRC.shell.present) manifest.push(['SHELL HISTORY', `${fmt(SRC.shell.human_commands)} human cmds`]);
  if (SRC.mcp_inbox && SRC.mcp_inbox.present) manifest.push([(SRC.mcp_inbox.provider || 'INBOX MCP').toUpperCase(), `${fmt(SRC.mcp_inbox.emails_sent || 0)} sent · ${fmt(SRC.mcp_inbox.meetings_attended || 0)} mtgs`]);
  if (SRC.mcp_tasks && SRC.mcp_tasks.present) manifest.push([(SRC.mcp_tasks.provider || 'TASKS MCP').toUpperCase(), `${fmt(SRC.mcp_tasks.tasks_completed || 0)} tasks · ${SRC.mcp_tasks.actual_hours || 0}h`]);
  if (SRC.vault && SRC.vault.present) manifest.push([(SRC.vault.name || 'MEMORY VAULT').toUpperCase(), `${fmt(T0.vault_total_records)} records`]);

  // 1. BOOT
  S.push({
    label: `${D.year} AI OMNI-WRAPPED`, mood: 0.45, d: 6.5,
    f(st) {
      X.globalAlpha = ease(st / 0.65);
      font(28, 700, MONO); T(`${(D.name || 'YOU').toUpperCase()} · ${manifest.length} VERIFIED SOURCES`, PAD, 275, C.amber);
      font(152, 900, SANS); T(String(D.year), PAD - 6, 435, C.txt);
      font(92, 800, SANS); T('OMNI AI', PAD - 4, 542, C.lime);
      T('WRAPPED.', PAD - 4, 638, C.txt);
      font(34, 500, SANS);
      wrap(E.one_line || '', W_IN).forEach((ln, i) => T(ln, PAD, 718 + i * 48, C.dim));
      X.globalAlpha = 1;

      const shown = manifest.slice(0, 8);
      const yBase = 865, cardH = Math.max(220, 96 + shown.length * 78);
      drawCard(PAD, yBase, W_IN, cardH, 'rgba(196,255,61,0.34)');
      font(23, 700, MONO); T('MINED 100% LOCALLY (ZERO CLOUD UPLOADS)', PAD + 30, yBase + 48, C.lime);
      shown.forEach((row, i) => {
        X.globalAlpha = ease((st - 0.3 - i * 0.12) / 0.35);
        const ry = yBase + 114 + i * 78;
        font(24, 700, MONO); T(row[0], PAD + 30, ry, C.txt);
        font(23, 600, MONO); T(row[1], 1080 - PAD - 30, ry, C.cyan, 'right');
        if (i < shown.length - 1) {
          X.strokeStyle = 'rgba(255,255,255,0.08)'; X.lineWidth = 1;
          X.beginPath(); X.moveTo(PAD + 30, ry + 24); X.lineTo(1080 - PAD - 30, ry + 24); X.stroke();
        }
        X.globalAlpha = 1;
      });
    }
  });

  // 2. COMPUTE BURN
  if (T0.tokens_verified > 0 || T0.prompts_human > 0) {
    S.push({
      label: 'COMPUTE BURN', mood: 0.22, d: 6.5,
      f(st) {
        const k = ease((st - 0.15) / 1.3);
        const hasTok = T0.tokens_verified > 0;
        font(30, 700, MONO); T(hasTok ? 'VERIFIED TOKENS PROCESSED' : 'VERIFIED PROMPTS SENT', PAD, 265, C.cyan);
        const bigVal = hasTok ? shortNum(T0.tokens_verified * k) : fmt(T0.prompts_human * k);
        const s = fitText(bigVal, 224, W_IN, 900, SANS);
        font(s, 900, SANS); T(bigVal, PAD - 8, 485, C.txt);
        font(26, 600, MONO);
        T(hasTok ? `${fmt(T0.tokens_verified * k)} exact local tokens` : `${fmt(T0.words_you * k)} words typed`, PAD, 550, C.dim);

        if (hasTok && T0.tokens_claude_full > 0 && T0.tokens_codex > 0) {
          const barY = 620, barH = 46, clFrac = T0.tokens_claude_full / Math.max(1, T0.tokens_verified);
          const barK = ease((st - 0.65) / 0.9);
          X.fillStyle = 'rgba(255,255,255,0.1)'; roundRect(PAD, barY, W_IN, barH, 12); X.fill();
          X.fillStyle = C.amber; roundRect(PAD, barY, W_IN * clFrac * barK, barH, 12); X.fill();
          X.fillStyle = C.cyan;
          const cx = PAD + W_IN * clFrac * barK + 6, cw = Math.max(0, W_IN * (1 - clFrac) * barK - 6);
          if (cw > 8) { roundRect(cx, barY, cw, barH, 12); X.fill(); }
          font(25, 700, MONO);
          T(`CLAUDE ${shortNum(T0.tokens_claude_full)} (${Math.round(clFrac * 100)}%)`, PAD, barY + 86, C.amber);
          T(`CODEX ${shortNum(T0.tokens_codex)} (${100 - Math.round(clFrac * 100)}%)`, 1080 - PAD, barY + 86, C.cyan, 'right');
        }

        const g = 24, tw = (W_IN - g) / 2, th = 215, y1 = 790, y2 = y1 + th + g;
        const novels = Math.round((T0.words_back_est || 0) / 80000);
        statTile(PAD, y1, tw, th, 'DIRECT PROMPTS', fmt(T0.prompts_human * ease((st - 0.5) / 1)), C.lime, `${fmt(T0.words_you)} words typed`);
        statTile(PAD + tw + g, y1, tw, th, T0.prompts_agent_to_agent ? 'AGENT HANDOFFS' : 'ACTIVE DAYS', fmt((T0.prompts_agent_to_agent || T0.prompt_active_days) * ease((st - 0.7) / 1)), C.violet, T0.prompts_agent_to_agent ? 'Inter-agent turns' : `${T0.prompt_streak}d longest streak`);
        if (T0.words_back_est > 0) statTile(PAD, y2, tw, th, 'OUTPUT GENERATED', shortNum(T0.words_back_est * ease((st - 0.9) / 1)) + ' words', C.txt, `~${fmt(novels)} full novels`);
        if (T0.prompts_mobile > 0) statTile(PAD + tw + g, y2, tw, th, 'MOBILE PROMPTS', fmt(T0.prompts_mobile * ease((st - 1.1) / 1)), C.amber, 'Sent from your phone');
      }
    });
  }

  // 3. THE BILL YOU DIDN'T PAY (API LIST-PRICE ARBITRAGE!)
  if (T0.api_list_usd >= 100) {
    S.push({
      label: 'SUBSCRIPTION ARBITRAGE', mood: 0.78, d: 6.5,
      f(st) {
        const k = ease((st - 0.15) / 1.3);
        font(28, 700, MONO); T("THE BILL YOU DIDN'T PAY (EST. LIST API)", PAD, 260, C.amber);
        const val = usd(T0.api_list_usd * k);
        const s = fitText(val, 204, W_IN, 900, SANS);
        font(s, 900, SANS); T(val, PAD - 8, 468, C.lime);
        font(28, 600, SANS);
        wrap(`Honest cache-adjusted API value (${T0.cache_hit_pct || 0}% prompt-cache hits).`, W_IN)
          .forEach((ln, li) => T(ln, PAD, 534 + li * 38, C.txt));

        const g = 24, tw = (W_IN - g) / 2, th = 220;
        statTile(PAD, 610, tw, th, 'CLAUDE API VALUE', usd((T0.api_claude_usd || 0) * ease((st - 0.5) / 1)), C.amber, 'Opus/Sonnet/Haiku list rates');
        statTile(PAD + tw + g, 610, tw, th, 'CODEX API VALUE', usd((T0.api_codex_usd || 0) * ease((st - 0.7) / 1)), C.cyan, 'Conservative $0.65/1M blend');

        const by = 875;
        drawCard(PAD, by, W_IN, 330, 'rgba(196,255,61,0.42)');
        font(25, 700, MONO); T('FLAT-PLAN ARBITRAGE MULTIPLIER', PAD + 32, by + 56, C.lime);
        font(132, 900, SANS); T(`${((T0.arbitrage_multiplier || 0) * ease((st - 0.9) / 1)).toFixed(1)}x`, PAD + 28, by + 195, C.txt);
        font(28, 500, SANS);
        wrap(`Estimated vs. ${usd(T0.annual_sub_usd || 4800)}/yr in flat subscriptions. Cache pricing applied so this is real, not inflated.`, W_IN - 64)
          .forEach((ln, li) => T(ln, PAD + 32, by + 248 + li * 38, C.dim));
      }
    });
  }

  // 4. HUMANS vs. AI + SHELL LEVERAGE
  const hasImsg = SRC.imessage && SRC.imessage.present;
  const hasShell = SRC.shell && SRC.shell.present;
  if (hasImsg || hasShell) {
    S.push({
      label: hasImsg ? 'HUMANS VS. AI' : 'HUMAN VS. AGENT LEVERAGE', mood: 0.90, d: 7,
      f(st) {
        if (hasImsg) {
          const IM = SRC.imessage;
          font(28, 700, MONO); T('IMESSAGE CHAT.DB VS. AI LOGS (ZERO NAMES)', PAD, 255, C.rose);
          font(86, 900, SANS); T('HUMANS', PAD, 355, C.txt);
          T('VS. MACHINES.', PAD, 448, C.lime);

          const g = 24, tw = (W_IN - g) / 2, th = 225;
          statTile(PAD, 505, tw, th, 'WORDS TO AI', shortNum((T0.words_you || 0) * ease((st - 0.3) / 0.9)), C.lime, `${fmt(T0.prompts_human)} prompts`);
          statTile(PAD + tw + g, 505, tw, th, 'WORDS TO HUMANS', shortNum((IM.words_sent || 0) * ease((st - 0.45) / 0.9)), C.cyan, `${fmt(IM.sent)} texts sent`);
          statTile(PAD, 755, tw, th, '"PLEASE" TO AI', fmt((T0.please || 0) * ease((st - 0.6) / 0.9)), C.amber, 'Politeness to silicon');
          statTile(PAD + tw + g, 755, tw, th, '"PLEASE" TO HUMANS', fmt((IM.please || 0) * ease((st - 0.75) / 0.9)), C.rose, 'Politeness to carbon');

          const cy = 1015;
          drawCard(PAD, cy, W_IN, 330, 'rgba(34,225,255,0.32)');
          font(23, 700, MONO); T('TEXT HABITS (AGGREGATE ONLY)', PAD + 30, cy + 48, C.cyan);
          font(30, 700, SANS);
          T(`Top Tapback: ${IM.top_tapback || 'N/A'}`, PAD + 30, cy + 114, C.txt);
          T(`Triple-text bursts: ${fmt(IM.double_texts || 0)}x`, PAD + 30, cy + 174, C.amber);
          const topE = (IM.top_emojis || []).slice(0, 4).map(e => `${e[0]} ${e[1]}`).join('   ');
          if (topE) T(`Top emojis: ${topE}`, PAD + 30, cy + 234, C.lime);
          if (hasShell && T0.leverage_ratio > 0) {
            font(24, 700, MONO);
            T(`SHELL LEVERAGE: ${T0.leverage_ratio}x MORE AGENT CMDS THAN HUMAN`, PAD + 30, cy + 296, C.dim);
          }
        } else {
          const SH = SRC.shell;
          font(28, 700, MONO); T('LOCAL SHELL HISTORY VS. AGENT EXECUTION', PAD, 255, C.amber);
          const big = T0.leverage_ratio > 0 ? `${T0.leverage_ratio}x` : fmt(SH.human_commands);
          font(178, 900, SANS); T(big, PAD - 8, 435, C.lime);
          font(36, 700, SANS); T(T0.leverage_ratio > 0 ? 'agent-to-human terminal leverage ratio.' : 'commands typed manually in your shell.', PAD, 498, C.txt);

          const g = 24, tw = (W_IN - g) / 2, th = 220;
          statTile(PAD, 560, tw, th, 'AGENT SHELL CMDS', fmt((T0.shell_commands || T0.claude_tool_calls) * ease((st - 0.35) / 0.9)), C.cyan, 'Executed autonomously');
          statTile(PAD + tw + g, 560, tw, th, 'YOUR SHELL HISTORY', fmt(SH.human_commands * ease((st - 0.5) / 0.9)), C.amber, `${(SH.shells || []).join(' + ')} history`);

          const cy = 820;
          drawCard(PAD, cy, W_IN, 360, 'rgba(255,255,255,0.14)');
          font(23, 700, MONO); T('YOUR TOP TYPED BINARIES (ARGS STRIPPED)', PAD + 30, cy + 48, C.dim);
          const topC = (SH.top_commands || []).slice(0, 5), maxC = Math.max(...topC.map(x => x[1]), 1);
          topC.forEach((c, i) => {
            const ry = cy + 108 + i * 50, k = ease((st - 0.7 - i * 0.1) / 0.6);
            font(28, 700, MONO); T(c[0], PAD + 30, ry, C.txt);
            const bx = PAD + 310, bw = 460;
            X.fillStyle = 'rgba(255,255,255,0.1)'; roundRect(bx, ry - 20, bw, 22, 6); X.fill();
            X.fillStyle = i === 0 ? C.lime : C.cyan; roundRect(bx, ry - 20, bw * (c[1] / maxC) * k, 22, 6); X.fill();
            font(24, 700, MONO); T(fmt(c[1]), 1080 - PAD - 30, ry, C.txt, 'right');
          });

          const my = 1215, tw3 = (W_IN - 32) / 3;
          statTile(PAD, my, tw3, 190, 'SUDO', fmt(SH.sudo_count || 0), C.amber);
          statTile(PAD + tw3 + 16, my, tw3, 190, 'KILL / PKILL', fmt(SH.kill_count || 0), C.rose);
          statTile(PAD + (tw3 + 16) * 2, my, tw3, 190, 'RM -RF', fmt(SH.rm_rf_count || 0), C.violet);
        }
      }
    });
  }

  // 5. TOP MODELS LEADERBOARD
  if ((B.top_models || []).length >= 2) {
    S.push({
      label: 'MODEL LEADERBOARD', mood: 0.52, d: 6.5,
      f(st) {
        font(82, 900, SANS); T('YOUR MOST-BURNED', PAD, 285, C.txt);
        T('FRONTIER MODELS.', PAD, 378, C.amber);
        font(28, 500, SANS); T('Ranked by verified local token volume.', PAD, 434, C.dim);
        const models = B.top_models.slice(0, 6), maxM = Math.max(...models.map(m => m[1]), 1);
        models.forEach((m, i) => {
          const y = 490 + i * 180, k = ease((st - 0.3 - i * 0.16) / 0.85), col = modelColor(m[0]);
          drawCard(PAD, y, W_IN, 154, i === 0 ? 'rgba(255,159,28,0.45)' : 'rgba(255,255,255,0.14)');
          font(28, 800, MONO); T(`0${i + 1}`, PAD + 28, y + 60, col);
          font(32, 800, MONO); T(m[0], PAD + 92, y + 60, C.txt);
          font(32, 800, MONO); T(shortNum(m[1] * k), 1080 - PAD - 28, y + 60, col, 'right');
          const bx = PAD + 28, by = y + 92, bw = W_IN - 56, bh = 28;
          X.fillStyle = 'rgba(255,255,255,0.1)'; roundRect(bx, by, bw, bh, 8); X.fill();
          X.fillStyle = col; roundRect(bx, by, Math.max(14, bw * (m[1] / maxM) * k), bh, 8); X.fill();
        });
      }
    });
  }

  // 6. MULTI-PROVIDER SPLIT
  const synthEntries = Object.entries(B.prompts_by_synth || {}).filter(x => x[1] > 0);
  if (synthEntries.length >= 2) {
    S.push({
      label: 'PROVIDER SPLIT', mood: 0.15, d: 6.5,
      f(st) {
        font(84, 900, SANS); T('YOUR AI', PAD, 285, C.txt);
        T('LINEUP.', PAD, 378, C.cyan);
        const cols = [C.amber, C.cyan, C.lime, C.violet];
        const maxP = Math.max(...synthEntries.map(s => s[1]), 1);
        const totP = synthEntries.reduce((a, s) => a + s[1], 0) || 1;
        const pcts = synthEntries.map(s => Math.floor(100 * s[1] / totP));
        let rem = 100 - pcts.reduce((a, b) => a + b, 0);
        synthEntries.map((s, i) => [i, (100 * s[1] / totP) - pcts[i]]).sort((a, b) => b[1] - a[1]).slice(0, rem).forEach(([i]) => { pcts[i]++; });

        synthEntries.slice(0, 4).forEach(([name, count], i) => {
          const y = 460 + i * 240, k = ease((st - 0.3 - i * 0.2) / 0.85), col = cols[i % cols.length];
          drawCard(PAD, y, W_IN, 212, 'rgba(255,255,255,0.14)');
          font(40, 800, SANS); T(name, PAD + 32, y + 64, col);
          font(38, 800, MONO); T(`${pcts[i]}%`, 1080 - PAD - 32, y + 64, C.txt, 'right');
          const bx = PAD + 32, by = y + 96, bw = W_IN - 64, bh = 28;
          X.fillStyle = 'rgba(255,255,255,0.1)'; roundRect(bx, by, bw, bh, 8); X.fill();
          X.fillStyle = col; roundRect(bx, by, Math.max(12, bw * (count / maxP) * k), bh, 8); X.fill();
          font(25, 600, MONO); T(`${fmt(count * k)} direct prompts`, bx, y + 174, C.txt);
        });
        if (T0.subagents_spawned > 0) {
          const by = 1245;
          drawCard(PAD, by, W_IN, 230, 'rgba(196,255,61,0.34)');
          font(25, 700, MONO); T('AUTONOMOUS SUBAGENTS SPAWNED', PAD + 32, by + 54, C.lime);
          font(104, 900, SANS); T(fmt(T0.subagents_spawned * ease((st - 0.9) / 0.9)), PAD + 30, by + 170, C.txt);
        }
      }
    });
  }

  // 7. THE BROWSER CONFESSIONAL (skip sparse headless server profiles)
  if (SRC.browser && SRC.browser.present && ((SRC.browser.total_visits || 0) >= 25 || (SRC.browser.localhost_visits || 0) > 0 || (SRC.browser.screenshots_2026 || 0) > 0)) {
    const BR = SRC.browser;
    S.push({
      label: 'BROWSER CONFESSIONAL', mood: 0.64, d: 6.5,
      f(st) {
        font(28, 700, MONO); T('DOMAINS ONLY (ZERO URLS OR TITLES READ)', PAD, 255, C.cyan);
        const hero = BR.localhost_visits > 0 ? fmt(BR.localhost_visits * ease((st - 0.15) / 1.1)) : fmt(BR.total_visits * ease((st - 0.15) / 1.1));
        font(168, 900, SANS); T(hero, PAD - 8, 425, C.amber);
        font(36, 700, SANS);
        T(BR.localhost_visits > 0 ? 'times you refreshed localhost.' : 'pages visited in 2026.', PAD, 488, C.txt);

        const g = 24, tw = (W_IN - g) / 2, th = 215;
        statTile(PAD, 550, tw, th, 'WEB AI VISITS', fmt((BR.web_ai_visits || 0) * ease((st - 0.4) / 0.9)), C.lime, 'claude.ai / chatgpt / gemini');
        statTile(PAD + tw + g, 550, tw, th, BR.screenshots_2026 > 0 ? 'SCREENSHOTS SAVED' : 'TOTAL VISITS', fmt((BR.screenshots_2026 || BR.total_visits) * ease((st - 0.55) / 0.9)), C.cyan, BR.screenshots_2026 > 0 ? 'Desktop & Screenshots folder' : `Across ${BR.browsers_read} local DBs`);

        if ((BR.top_domains || []).length) {
          const cy = 805;
          drawCard(PAD, cy, W_IN, 450, 'rgba(255,255,255,0.14)');
          font(23, 700, MONO); T('TOP 5 DOMAINS (HOSTNAMES ONLY)', PAD + 30, cy + 48, C.dim);
          const ds = BR.top_domains.slice(0, 5), maxD = Math.max(...ds.map(x => x[1]), 1);
          ds.forEach((d, i) => {
            const ry = cy + 114 + i * 68, k = ease((st - 0.7 - i * 0.12) / 0.7);
            font(28, 700, MONO); T(d[0], PAD + 30, ry, C.txt);
            font(26, 700, MONO); T(fmt(d[1] * k), 1080 - PAD - 30, ry, C.lime, 'right');
            X.fillStyle = 'rgba(255,255,255,0.09)'; roundRect(PAD + 30, ry + 14, W_IN - 60, 12, 5); X.fill();
            X.fillStyle = i === 0 ? C.amber : C.cyan; roundRect(PAD + 30, ry + 14, (W_IN - 60) * (d[1] / maxD) * k, 12, 5); X.fill();
          });
        }
      }
    });
  }

  // 8. MACHINE ROOM
  if (T0.shell_commands > 0 || T0.claude_tool_calls > 0) {
    S.push({
      label: 'THE MACHINE ROOM', mood: 0.72, d: 6.5,
      f(st) {
        const heroVal = T0.shell_commands || T0.claude_tool_calls;
        font(28, 700, MONO); T('LOCAL AGENT EXECUTION TELEMETRY', PAD, 255, C.amber);
        const s = fitText(fmt(heroVal), 186, W_IN, 900, SANS);
        font(s, 900, SANS); T(fmt(heroVal * ease((st - 0.15) / 1.2)), PAD - 6, 442, C.lime);
        font(36, 700, SANS); T(T0.shell_commands ? 'shell commands executed for you.' : 'agent tool calls executed for you.', PAD, 504, C.txt);

        const g = 24, tw = (W_IN - g) / 2, th = 215;
        const tiles = [
          T0.claude_tool_calls ? ['CLAUDE TOOL CALLS', T0.claude_tool_calls, C.amber, 'Full-year verified tools'] : null,
          T0.reasoning_blocks ? ['REASONING CHAINS', T0.reasoning_blocks, C.cyan, 'Thinking blocks logged'] : null,
          T0.dynamic_tools ? ['MCP / TOOL CALLS', T0.dynamic_tools, C.txt, 'External tools invoked'] : null,
          T0.file_edits ? ['FILE EDITS', T0.file_edits, C.lime, 'Direct patches written'] : null,
          T0.compactions ? ['COMPACTIONS', T0.compactions, C.violet, 'Context windows squeezed'] : null,
          T0.subagents_spawned ? ['SUBAGENTS', T0.subagents_spawned, C.txt, 'Child runs dispatched'] : null,
        ].filter(Boolean).slice(0, 6);
        tiles.forEach((it, idx) => {
          const col = idx % 2, row = Math.floor(idx / 2);
          statTile(PAD + col * (tw + g), 575 + row * (th + g), tw, th, it[0], fmt(it[1] * ease((st - 0.45 - idx * 0.14) / 0.8)), it[2], it[3]);
        });
        if (T0.stops_hit > 0) {
          const sy = 575 + Math.ceil(tiles.length / 2) * (th + g) + 14;
          drawCard(PAD, sy, W_IN, 195, 'rgba(255,61,129,0.55)');
          font(25, 700, MONO); T('EMERGENCY BRAKE', PAD + 32, sy + 52, C.rose);
          font(72, 900, SANS); T(`${fmt(T0.stops_hit * ease((st - 1.3) / 0.8))} STOPS`, PAD + 30, sy + 132, C.txt);
          font(24, 500, SANS); T('Times you interrupted or cancelled a running agent mid-turn.', PAD + 32, sy + 170, C.dim);
        }
      }
    });
  }

  // 9. GITHUB HEATMAP
  if (SRC.github && SRC.github.present && T0.gh_contributions > 0) {
    S.push({
      label: `GITHUB ${D.year}`, mood: 0.32, d: 7,
      f(st) {
        font(28, 700, MONO); T('LIVE GITHUB CONTRIBUTION MATRIX', PAD, 255, C.lime);
        font(168, 900, SANS); T(fmt(T0.gh_contributions * ease((st - 0.15) / 1.2)), PAD - 8, 425, C.txt);
        font(36, 700, SANS); T(`contributions across ${T0.gh_active_days} active days.`, PAD, 488, C.lime);

        const cy = 545, ch = 370;
        drawCard(PAD, cy, W_IN, ch, 'rgba(196,255,61,0.34)');
        font(23, 700, MONO); T('DAILY CONTRIBUTION HEATMAP', PAD + 30, cy + 48, C.txt);
        T(`PEAK: ${T0.gh_peak_day_date} (${fmt(T0.gh_peak_day_count)})`, 1080 - PAD - 30, cy + 48, C.amber, 'right');

        const cal = SRC.github_calendar || [], cols = Math.ceil(cal.length / 7) || 52;
        const gx = PAD + 30, gy = cy + 84, gw = W_IN - 60, step = gw / cols, cell = Math.max(8, step - 3.5);
        const revealN = Math.floor(cal.length * ease((st - 0.35) / 1.4));
        const maxDay = Math.max(...cal.map(d => d.contributionCount || 0), 1);
        for (let idx = 0; idx < cal.length; idx++) {
          const c = cal[idx].contributionCount || 0, wk = Math.floor(idx / 7), dow = idx % 7;
          let fill = 'rgba(255,255,255,0.07)';
          if (idx < revealN && c > 0) {
            const ratio = c / Math.max(20, maxDay * 0.25);
            fill = ratio >= 1 ? C.amber : ratio >= 0.45 ? C.lime : ratio >= 0.18 ? '#4fd96c' : '#1c6b42';
          }
          X.fillStyle = fill; roundRect(gx + wk * step, gy + dow * (cell + 6), cell, cell, 3); X.fill();
        }
        font(21, 600, MONO);
        ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'].forEach((m, i) => T(m, gx + (i / 12) * gw, cy + ch - 28, C.dim));

        const g = 24, tw = (W_IN - g) / 2, th = 225, y1 = cy + ch + 28, y2 = y1 + th + g;
        const mergePct = Math.round(100 * T0.gh_prs_merged / Math.max(1, T0.gh_prs_authored));
        statTile(PAD, y1, tw, th, 'PRS MERGED', fmt(T0.gh_prs_merged * ease((st - 0.8) / 0.9)), C.cyan, `${mergePct}% of ${fmt(T0.gh_prs_authored)} authored`);
        statTile(PAD + tw + g, y1, tw, th, 'GITHUB STREAK', `${T0.gh_streak} DAYS`, C.lime, 'Straight daily shipping');
        statTile(PAD, y2, tw, th, 'PEAK SINGLE DAY', fmt(T0.gh_peak_day_count), C.amber, T0.gh_peak_day_date);
        statTile(PAD + tw + g, y2, tw, th, 'OWNED REPOS', fmt(T0.gh_owned_repos), C.txt, 'Across GitHub account');
      }
    });
  }

  // 10. 24-HOUR CLOCK
  if ((B.by_hour_prompts || []).some(v => v > 0)) {
    S.push({
      label: 'CIRCADIAN HEATMAP', mood: 0.86, d: 7,
      f(st) {
        font(28, 700, MONO); T('LOCAL 24-HOUR PROMPT CLOCK', PAD, 255, C.amber);
        font(88, 900, SANS); T('PEAK HOUR:', PAD - 4, 362, C.txt);
        const ph = B.peak_hour || 0;
        const peakLabel = ph === 0 ? '12:00 AM' : ph < 12 ? `${ph}:00 AM` : ph === 12 ? '12:00 PM' : `${ph - 12}:00 PM`;
        font(132, 900, SANS); T(peakLabel, PAD - 6, 505, C.amber);
        font(32, 600, SANS); T(`${B.dawn_share_pct}% before 8 AM · ${B.weekend_share_pct}% on weekends.`, PAD, 568, C.dim);

        const cy = 625, ch = 540;
        drawCard(PAD, cy, W_IN, ch, 'rgba(255,159,28,0.34)');
        font(23, 700, MONO); T('PROMPTS BY HOUR OF DAY', PAD + 30, cy + 48, C.txt);
        const hrs = B.by_hour_prompts, maxH = Math.max(...hrs, 1);
        const chartX = PAD + 34, chartW = W_IN - 68, chartBot = cy + ch - 80, chartH = 340, bw = chartW / 24;
        for (let h = 0; h < 24; h++) {
          const k = ease((st - 0.35 - h * 0.03) / 0.6), bh = Math.max(6, (hrs[h] / maxH) * chartH * k);
          X.fillStyle = h === ph ? C.lime : (h >= 4 && h <= 7 ? C.amber : 'rgba(34,225,255,0.55)');
          roundRect(chartX + h * bw + 4, chartBot - bh, bw - 8, bh, 6); X.fill();
          if (h % 3 === 0) {
            font(20, 600, MONO);
            const lbl = h === 0 ? '12a' : h < 12 ? `${h}a` : h === 12 ? '12p' : `${h - 12}p`;
            T(lbl, chartX + h * bw + bw / 2, chartBot + 36, h === ph ? C.lime : C.dim, 'center');
          }
        }
        const g = 24, tw = (W_IN - g) / 2, ty = cy + ch + 32;
        statTile(PAD, ty, tw, 235, 'BUSIEST DAY', (B.busiest_day || 'N/A').toUpperCase(), C.lime, `${fmt((B.by_dow || {})[B.busiest_day] || 0)} prompts`);
        statTile(PAD + tw + g, ty, tw, 235, T0.prompts_mobile ? 'MOBILE PROMPTS' : 'PROMPT STREAK', T0.prompts_mobile ? fmt(T0.prompts_mobile) : `${T0.prompt_streak} DAYS`, C.cyan, T0.prompts_mobile ? 'Sent from phone' : `${T0.prompt_active_days} active days`);
      }
    });
  }

  // 11. OPTIONAL SLASHY EMAIL & CALENDAR SLIDE
  if (SRC.mcp_inbox && SRC.mcp_inbox.present) {
    const IB = SRC.mcp_inbox;
    S.push({
      label: (IB.provider || 'INBOX & CALENDAR').toUpperCase(), mood: 0.68, d: 6.5,
      f(st) {
        font(28, 700, MONO); T(`CONNECTED VIA ${(IB.provider || 'SLASHY MCP').toUpperCase()}`, PAD, 255, C.cyan);
        font(84, 900, SANS); T('INBOX &', PAD, 360, C.txt);
        T('CALENDAR.', PAD, 452, C.amber);
        const g = 24, tw = (W_IN - g) / 2, th = 235;
        statTile(PAD, 520, tw, th, 'EMAILS SENT', fmt((IB.emails_sent || 0) * ease((st - 0.25) / 0.9)), C.lime, IB.busiest_month ? `Peak: ${IB.busiest_month}` : '');
        statTile(PAD + tw + g, 520, tw, th, 'EMAILS RECEIVED', fmt((IB.emails_received || 0) * ease((st - 0.4) / 0.9)), C.cyan, 'Inbox volume survived');
        statTile(PAD, 780, tw, th, 'MEETINGS ATTENDED', fmt((IB.meetings_attended || 0) * ease((st - 0.55) / 0.9)), C.amber, 'Calendar events');
        statTile(PAD + tw + g, 780, tw, th, 'HOURS IN MEETINGS', `${IB.meeting_hours || 0}h`, C.rose, 'Time on calls');
        if (IB.note) {
          drawCard(PAD, 1060, W_IN, 220, 'rgba(34,225,255,0.3)');
          font(23, 700, MONO); T('INBOX TAKEAWAY', PAD + 30, 1112, C.cyan);
          font(34, 600, SANS);
          wrap(IB.note, W_IN - 60).slice(0, 3).forEach((ln, i) => T(ln, PAD + 30, 1172 + i * 48, C.txt));
        }
      }
    });
  }

  // 12. ARCHETYPE
  if (E.persona) {
    S.push({
      label: 'ARCHETYPE', mood: 0.62, d: 7,
      f(st) {
        font(26, 700, MONO); T('OMNI SYNTHESIS COMPLETE', PAD, 300, C.lime);
        const k = ease((st - 0.15) / 1.1);
        for (let i = 0; i < 24; i++) {
          X.fillStyle = i / 24 < k ? (i > 16 ? C.lime : C.amber) : 'rgba(255,255,255,0.12)';
          roundRect(PAD + i * 39, 336, 30, 36, 6); X.fill();
        }
        if (st > 0.85) {
          X.globalAlpha = ease((st - 0.85) / 0.5);
          font(118, 900, SANS);
          const lines = wrap(E.persona.toUpperCase(), W_IN);
          lines.forEach((ln, i) => T(ln, PAD - 4, 548 + i * 124, i === lines.length - 1 ? C.lime : C.txt));
          const ly = 548 + lines.length * 124 + 40;
          font(42, 600, SANS);
          wrap(E.persona_line || '', W_IN).forEach((ln, i) => T(ln, PAD, ly + i * 60, C.cyan));
          X.globalAlpha = 1;
        }
        if (st > 1.7 && E.one_line) {
          const by = 1230;
          X.globalAlpha = ease((st - 1.7) / 0.5);
          drawCard(PAD, by, W_IN, 280, 'rgba(255,159,28,0.4)');
          font(23, 700, MONO); T(`${D.year} IN ONE LINE`, PAD + 32, by + 54, C.amber);
          font(38, 700, SANS);
          wrap(E.one_line, W_IN - 64).forEach((ln, i) => T(ln, PAD + 32, by + 122 + i * 52, C.txt));
          X.globalAlpha = 1;
        }
      }
    });
  }

  // FINAL: THERMAL RECEIPT
  S.push({ label: 'RECEIPT', mood: 0.3, d: 9, receipt: true, f(st) { drawReceipt(D, st); } });
  return S;
}

function drawReceipt(D, st) {
  const T0 = D.totals || {}, E = D.editorial || {}, SRC = D.sources || {};
  const x = 122, w = 836, pad = 52;
  const rows = [
    T0.tokens_verified ? ['VERIFIED TOKENS', shortNum(T0.tokens_verified)] : null,
    T0.api_list_usd >= 100 ? ['EST. API VALUE', `${usd(T0.api_list_usd)} (${T0.arbitrage_multiplier}X)`] : null,
    T0.prompts_human ? ['DIRECT PROMPTS', fmt(T0.prompts_human)] : null,
    T0.gh_contributions ? ['GITHUB CONTRIBS', `${fmt(T0.gh_contributions)} (${T0.gh_streak}D STREAK)`] : null,
    T0.gh_prs_merged ? ['MERGED PRS', `${fmt(T0.gh_prs_merged)} / ${fmt(T0.gh_prs_authored)}`] : null,
    T0.git_lines_added ? ['LOCAL GIT LOC', `+${shortNum(T0.git_lines_added)} / -${shortNum(T0.git_lines_deleted)}`] : null,
    T0.leverage_ratio ? ['SHELL LEVERAGE', `${T0.leverage_ratio}X AGENT / HUMAN`] : null,
    (SRC.imessage && SRC.imessage.present) ? ['AI VS HUMANS', `${shortNum(T0.words_you)}W VS ${shortNum(SRC.imessage.words_sent)}W`] : null,
    (SRC.browser && SRC.browser.localhost_visits) ? ['LOCALHOST HITS', fmt(SRC.browser.localhost_visits)] : null,
    (SRC.mcp_inbox && SRC.mcp_inbox.present) ? ['EMAILS / MTGS', `${fmt(SRC.mcp_inbox.emails_sent || 0)} SENT · ${fmt(SRC.mcp_inbox.meetings_attended || 0)} MTGS`] : null,
  ].filter(Boolean).slice(0, 10);

  const H = 640 + rows.length * 48;
  const y0 = Math.max(160, Math.round((1920 - H) / 2) - 40);
  const vis = H * ease(st / 2.0);

  X.save();
  X.beginPath(); X.rect(0, 0, 1080, y0 + vis + 32); X.clip();
  X.fillStyle = 'rgba(0,0,0,0.5)'; X.fillRect(x + 16, y0 + 24, w, H);
  X.fillStyle = C.paper; X.fillRect(x, y0, w, H);
  const tw = w / Math.round(w / 28);
  for (let i = 0; i < w - 1; i += tw) {
    X.beginPath(); X.moveTo(x + i, y0); X.lineTo(x + i + tw / 2, y0 - 15); X.lineTo(x + i + tw, y0); X.fill();
    X.beginPath(); X.moveTo(x + i, y0 + H); X.lineTo(x + i + tw / 2, y0 + H + 15); X.lineTo(x + i + tw, y0 + H); X.fill();
  }
  let y = y0 + 84;
  const dash = () => {
    X.strokeStyle = C.ink; X.lineWidth = 2.5; X.setLineDash([8, 6]);
    X.beginPath(); X.moveTo(x + pad, y); X.lineTo(x + w - pad, y); X.stroke();
    X.setLineDash([]); y += 46;
  };
  font(52, 900, SANS); T(`${(D.name || 'AI').toUpperCase()} OMNI WRAPPED ${D.year}`, x + w / 2, y, C.ink, 'center'); y += 40;
  font(21, 600, MONO); T('LOCAL-FIRST TELEMETRY RECEIPT', x + w / 2, y, '#4a453c', 'center'); y += 32;
  dash();

  font(25, 600, MONO);
  rows.forEach(r => {
    T(r[0], x + pad, y, C.ink);
    font(25, 800, MONO); T(r[1], x + w - pad, y, C.ink, 'right');
    font(25, 600, MONO); y += 48;
  });
  y -= 4; dash();

  font(21, 700, MONO); T('ARCHETYPE', x + pad, y, '#595349'); y += 44;
  font(40, 900, SANS); T((E.persona || 'THE BUILDER').toUpperCase(), x + pad, y, C.ink); y += 46;
  dash();

  let seed = ((T0.git_commits || 7) + (T0.prompts_human || 13)) * 9301;
  const rnd = () => (seed = (seed * 9301 + 49297) % 233280) / 233280;
  for (let bx = x + pad; bx < x + w - pad - 4;) {
    const bw = 2 + Math.floor(rnd() * 6);
    X.fillStyle = C.ink; X.fillRect(bx, y - 14, bw, 74);
    bx += bw + 2 + Math.floor(rnd() * 5);
  }
  y += 96;
  font(21, 700, MONO); T('AI-OMNI-WRAPPED · 100% LOCAL · ZERO UPLOADS', x + w / 2, y, C.ink, 'center');
  X.restore();
}

/* ============ Local Web Export Merger (Claude, ChatGPT, Gemini Takeout) ============ */
async function unzipTargetTexts(file) {
  const buf = await file.arrayBuffer(), dv = new DataView(buf);
  let e = -1;
  for (let i = buf.byteLength - 22; i >= Math.max(0, buf.byteLength - 70000); i--) {
    if (dv.getUint32(i, true) === 0x06054b50) { e = i; break; }
  }
  if (e < 0) throw new Error('Could not read zip directory.');
  let p = dv.getUint32(e + 16, true);
  const count = dv.getUint16(e + 10, true), hits = [];
  for (let k = 0; k < count; k++) {
    const method = dv.getUint16(p + 10, true), csize = dv.getUint32(p + 20, true),
      nlen = dv.getUint16(p + 28, true), xlen = dv.getUint16(p + 30, true),
      clen = dv.getUint16(p + 32, true), off = dv.getUint32(p + 42, true);
    const name = new TextDecoder().decode(new Uint8Array(buf, p + 46, nlen));
    if (/(^|\/)(conversations(-\d+)?|MyActivity)\.json$/i.test(name)) hits.push({ method, csize, off });
    p += 46 + nlen + xlen + clen;
  }
  if (!hits.length) throw new Error('No conversations.json or Gemini MyActivity.json found in zip.');
  const out = [];
  for (const h of hits) {
    const ln = dv.getUint16(h.off + 26, true), lx = dv.getUint16(h.off + 28, true);
    const data = new Blob([new Uint8Array(buf, h.off + 30 + ln + lx, h.csize)]);
    if (h.method === 0) out.push(await data.text());
    else if (h.method === 8) out.push(await new Response(data.stream().pipeThrough(new DecompressionStream('deflate-raw'))).text());
    else throw new Error('Unsupported zip compression.');
  }
  return out;
}

async function mergeWebExports(files) {
  let added = 0, addedWords = 0, addedPlease = 0, addedThanks = 0, addedLol = 0;
  const year = DATA.year;
  for (const f of files) {
    const texts = /\.zip$/i.test(f.name) ? await unzipTargetTexts(f) : [await f.text()];
    for (const raw of texts) {
      const j = JSON.parse(raw);
      if (!Array.isArray(j)) continue;
      for (const item of j) {
        if (!item || typeof item !== 'object') continue;
        const collect = (synth, dt, txt) => {
          if (!dt || isNaN(dt) || dt.getFullYear() !== year || !txt) return;
          added++;
          addedWords += (txt.match(/\S+/g) || []).length;
          addedPlease += (txt.match(/\bplease\b|\bpls\b/gi) || []).length;
          addedThanks += (txt.match(/\bthank(?:s| you)\b|\bthx\b|\bty\b/gi) || []).length;
          addedLol += (txt.match(/\blol+\b|\blmao\b|\bhaha+\b/gi) || []).length;
          DATA.breakdowns.by_hour_prompts[dt.getHours()] = (DATA.breakdowns.by_hour_prompts[dt.getHours()] || 0) + 1;
          DATA.breakdowns.prompts_by_synth[synth] = (DATA.breakdowns.prompts_by_synth[synth] || 0) + 1;
        };
        if (Array.isArray(item.chat_messages)) {
          for (const m of item.chat_messages) {
            if (m.sender !== 'human') continue;
            const txt = m.text || (Array.isArray(m.content) ? m.content.map(x => x && x.text || '').join(' ') : '');
            collect('Claude', new Date(m.created_at), txt);
          }
        } else if (item.mapping) {
          for (const k in item.mapping) {
            const m = item.mapping[k] && item.mapping[k].message;
            if (!m || !m.author || m.author.role !== 'user') continue;
            const txt = m.content && Array.isArray(m.content.parts) ? m.content.parts.filter(x => typeof x === 'string').join(' ') : '';
            collect('ChatGPT', new Date((m.create_time || item.create_time || 0) * 1000), txt);
          }
        } else if (/Gemini/i.test(item.header || '') || /^Prompted\s+/i.test(item.title || '')) {
          collect('Gemini', new Date(item.time), String(item.title || '').replace(/^Prompted\s+/i, ''));
        }
      }
    }
  }
  DATA.totals.prompts_human = (DATA.totals.prompts_human || 0) + added;
  DATA.totals.words_you = (DATA.totals.words_you || 0) + addedWords;
  DATA.totals.please = (DATA.totals.please || 0) + addedPlease;
  DATA.totals.thanks = (DATA.totals.thanks || 0) + addedThanks;
  DATA.totals.lols = (DATA.totals.lols || 0) + addedLol;
  SL = buildSlides(DATA); buildProg();
  return added;
}

/* ============ Player, Editor & Export ============ */
let SL = buildSlides(DATA), cur = 0, slideStart = performance.now() / 1000, paused = false, pauseAt = 0, rec = null;
const now = () => performance.now() / 1000;
const stTime = () => (paused ? pauseAt : now()) - slideStart;

function buildProg() {
  const el = $('prog'); el.textContent = '';
  SL.forEach((_, i) => {
    const seg = document.createElement('i'), bar = document.createElement('b');
    seg.appendChild(bar); seg.onclick = () => { if (!rec) go(i); }; el.appendChild(seg);
  });
}
function go(i) {
  const next = clamp(i, 0, SL.length - 1);
  if (next !== cur) AudioEngine.chime();
  cur = next; slideStart = now(); if (paused) pauseAt = slideStart;
}
function drawSlideAt(idx, st, gt) {
  const s = SL[idx]; drawBg(7.3 + gt * 0.35, s.mood || 0.35); X.drawImage(glc, 0, 0);
  if (!s.receipt) slideChrome(s.label, idx, SL.length); s.f(st);
}
window.__frame = (i, st, gt) => drawSlideAt(i, st, gt);

function render() {
  if (!window.__manual) {
    const t = now(), st = stTime(), s = SL[cur];
    drawSlideAt(cur, st, t);
    if (st > s.d && !paused && !(rec && rec.single)) {
      if (cur < SL.length - 1) go(cur + 1);
      else if (!rec) { paused = true; pauseAt = now(); $('bPause').textContent = 'Play'; $('bPause').classList.add('on'); }
    }
    [...$('prog').children].forEach((el, i) => {
      el.firstChild.style.transform = `scaleX(${i < cur ? 1 : i > cur ? 0 : clamp(st / s.d, 0, 1)})`;
    });
  }
  requestAnimationFrame(render);
}

function dl(blob, name) {
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
  document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 4000);
}
function saveImage() {
  const s = SL[cur]; drawSlideAt(cur, s.d + 1, now());
  cv.toBlob(b => dl(b, `omni-wrapped-${DATA.year}-${String(cur + 1).padStart(2, '0')}.png`), 'image/png');
}
function pickMime(withAudio) {
  const list = withAudio
    ? ['video/webm;codecs=vp9,opus', 'video/webm', 'video/mp4']
    : ['video/mp4;codecs=avc1.42E01E', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm'];
  for (const m of list) if (window.MediaRecorder && MediaRecorder.isTypeSupported(m)) return m;
  return '';
}
function record(all) {
  if (rec) return;
  const audioStream = AudioEngine.getStream();
  const mime = pickMime(!!audioStream);
  if (!mime || !cv.captureStream) { alert('This browser cannot record video. Save PNGs or try Chrome/Safari.'); return; }
  const vStream = cv.captureStream(30);
  const tracks = [...vStream.getVideoTracks(), ...(audioStream ? audioStream.getAudioTracks() : [])];
  const mr = new MediaRecorder(new MediaStream(tracks), { mimeType: mime, videoBitsPerSecond: 12e6 }), chunks = [];
  mr.ondataavailable = e => e.data.size && chunks.push(e.data);
  mr.onstop = () => {
    dl(new Blob(chunks, { type: mime }), `omni-wrapped-${DATA.year}-${all ? 'full' : String(cur + 1).padStart(2, '0')}.${mime.includes('mp4') ? 'mp4' : 'webm'}`);
    rec = null; $('rec').classList.add('hide'); $('tools').classList.remove('hide'); $('prog').classList.remove('hide');
  };
  paused = false; rec = { single: !all };
  $('rec').classList.remove('hide'); $('tools').classList.add('hide'); $('prog').classList.add('hide');
  go(all ? 0 : cur);
  const dur = all ? SL.reduce((a, s) => a + s.d, 0) : SL[cur].d + 0.5;
  mr.start(250); setTimeout(() => mr.stop(), dur * 1000 + 300);
}

function openEdit() {
  const box = $('fields'); box.textContent = '';
  const specs = [
    ['name', 'Display name', () => DATA.name, v => { DATA.name = clean(v, 24); }],
    ['persona', 'Archetype title', () => DATA.editorial.persona, v => { DATA.editorial.persona = clean(v, 36); }],
    ['persona_line', 'Archetype description', () => DATA.editorial.persona_line, v => { DATA.editorial.persona_line = clean(v, 115); }],
    ['one_line', 'Year in one line', () => DATA.editorial.one_line, v => { DATA.editorial.one_line = clean(v, 105); }],
    ['quote_text', 'Featured quote', () => DATA.editorial.quote_text, v => { DATA.editorial.quote_text = clean(v, 90); }],
  ];
  (DATA.editorial.big_ideas || []).forEach((_, idx) => {
    specs.push([`idea_${idx}`, `Breakthrough ${idx + 1}`, () => DATA.editorial.big_ideas[idx] || '', v => { DATA.editorial.big_ideas[idx] = clean(v, 80); }]);
  });
  box._setters = [];
  specs.forEach(([id, label, get, set]) => {
    const wrapDiv = document.createElement('div'); wrapDiv.className = 'field';
    const lbl = document.createElement('label'); lbl.textContent = label; lbl.htmlFor = 'ed_' + id;
    const inp = document.createElement('input'); inp.id = 'ed_' + id; inp.value = get() || '';
    wrapDiv.append(lbl, inp); box.appendChild(wrapDiv); box._setters.push(() => set(inp.value));
  });
  paused = true; pauseAt = now(); $('check').classList.remove('hide');
}

$('playBtn').onclick = () => {
  ($('fields')._setters || []).forEach(fn => fn());
  SL = buildSlides(DATA); buildProg(); $('check').classList.add('hide');
  paused = false; $('bPause').textContent = 'Pause'; $('bPause').classList.remove('on'); go(cur);
};
$('cancelEditBtn').onclick = () => { $('check').classList.add('hide'); };
$('bEdit').onclick = openEdit;
$('bMerge').onclick = () => { paused = true; pauseAt = now(); $('merge').classList.remove('hide'); };
$('closeMergeBtn').onclick = () => { $('merge').classList.add('hide'); paused = false; slideStart = now(); };
$('fileInput').onchange = async e => {
  const files = [...e.target.files]; if (!files.length) return;
  const m = $('fmsg'); m.className = 'msg'; m.textContent = 'Reading locally...';
  try { const n = await mergeWebExports(files); m.textContent = `Merged +${fmt(n)} web prompts locally.`; }
  catch (err) { m.className = 'msg err'; m.textContent = err.message || 'Could not parse export.'; }
};
$('tapR').onclick = () => { if (!rec && cur < SL.length - 1) go(cur + 1); };
$('tapL').onclick = () => { if (!rec) go(cur - 1); };
$('bImg').onclick = saveImage;
$('bVid').onclick = () => record(false);
$('bAll').onclick = () => record(true);
$('bSound').onclick = () => {
  const on = AudioEngine.toggle();
  $('bSound').textContent = on ? 'Sound: On' : 'Sound: Off';
  $('bSound').classList.toggle('on', on);
};
$('bPause').onclick = () => {
  if (paused) { slideStart += now() - pauseAt; paused = false; $('bPause').textContent = 'Pause'; $('bPause').classList.remove('on'); if (stTime() > SL[cur].d) go(cur === SL.length - 1 ? 0 : cur + 1); }
  else { paused = true; pauseAt = now(); $('bPause').textContent = 'Play'; $('bPause').classList.add('on'); }
};
addEventListener('keydown', e => {
  if (!$('check').classList.contains('hide') || !$('merge').classList.contains('hide') || rec) return;
  if (e.key === 'ArrowRight') go(cur + 1);
  if (e.key === 'ArrowLeft') go(cur - 1);
  if (e.key === ' ') { e.preventDefault(); $('bPause').click(); }
});

buildProg();
const q = new URLSearchParams(location.search);
if (q.has('clean')) { $('tools').classList.add('hide'); $('prog').classList.add('hide'); }
if (q.has('s')) { go(+q.get('s')); if (q.has('at')) { paused = true; pauseAt = now(); slideStart = pauseAt - (+q.get('at')); } }
requestAnimationFrame(render);
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description="Build offline 1080x1920 AI Omni-Wrapped HTML deck")
    ap.add_argument("--data", type=pathlib.Path, required=True)
    ap.add_argument("--out", type=pathlib.Path, required=True)
    ap.add_argument("--inline", action="store_true")
    args = ap.parse_args()

    data = json.loads(args.data.read_text())
    title = f"{data.get('name', 'AI')} Omni-Wrapped {data.get('year', 2026)}"
    safe_json = json.dumps(data).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__TITLE__", title).replace("__DATA_JSON__", safe_json)
    if args.inline:
        html = html.replace(
            "html,body{height:100%;background:var(--bg);color:var(--txt);font-family:var(--sans);overflow:hidden;-webkit-font-smoothing:antialiased}",
            "html,body{background:transparent;color:var(--txt);font-family:var(--sans);-webkit-font-smoothing:antialiased}"
        ).replace(
            "#wrap{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at 50% 20%,#111936 0%,#06080f 70%)}",
            "#wrap{display:flex;align-items:center;justify-content:center;padding:4px 0}"
        ).replace(
            "#box{position:relative;height:min(100svh,177.78vw);aspect-ratio:9/16;container-type:size;overflow:hidden;box-shadow:0 24px 80px rgba(0,0,0,.75);border-radius:1.4cqw}",
            "#box{position:relative;width:min(100%,388px);aspect-ratio:9/16;container-type:size;overflow:hidden;box-shadow:0 16px 48px rgba(0,0,0,.55);border-radius:14px}"
        )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(html)
    print(f"Built {args.out} ({args.out.stat().st_size:,} B)")


if __name__ == "__main__":
    main()
