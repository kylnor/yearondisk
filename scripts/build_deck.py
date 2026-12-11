#!/usr/bin/env python3
"""
ai-omni-wrapped: adaptive self-contained offline 1080x1920 HTML/PNG/MP4 deck builder.
Dynamically builds only the slides backed by real local or MCP-merged telemetry.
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
#prog{position:absolute;left:3cqw;right:3cqw;top:2.2cqw;display:flex;gap:.7cqw;z-index:4}
#prog i{flex:1;height:.6cqw;border-radius:99px;background:rgba(255,255,255,.22);position:relative;overflow:hidden;cursor:pointer}
#prog i b{position:absolute;inset:0;background:#fff;transform-origin:left;transform:scaleX(0)}
.tap{position:absolute;top:7cqw;bottom:20cqw;z-index:2}
#tapL{left:0;width:34%}#tapR{right:0;width:66%}
#rec{position:absolute;top:5.6cqw;right:4cqw;z-index:5;color:var(--rose);font-family:var(--mono);font-weight:700;font-size:2.9cqw;letter-spacing:.06em;background:rgba(6,8,15,.72);padding:.8cqw 1.8cqw;border-radius:.8cqw;border:1px solid rgba(255,61,129,.5)}
#tools{position:absolute;left:0;right:0;bottom:0;z-index:4;display:flex;flex-wrap:wrap;gap:1.3cqw;justify-content:center;padding:2.8cqw 2.4cqw 3.6cqw;background:linear-gradient(transparent,rgba(6,8,15,.94) 45%)}
#tools button{background:rgba(12,17,32,.86);color:var(--txt);border:1px solid rgba(255,255,255,.24);border-radius:1.2cqw;font-size:2.4cqw;font-weight:600;padding:1.45cqw 2.3cqw;backdrop-filter:blur(8px)}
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
      <button id="bVid">Save clip</button>
      <button id="bAll">Full video</button>
      <button id="bPause">Pause</button>
      <button id="bEdit">Edit</button>
      <button id="bMerge">Merge web export</button>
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
  panel: 'rgba(7,10,20,0.80)', border: 'rgba(255,255,255,0.16)',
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
  font(23, 600, MONO); T(label, x + 26, y + 46, C.dim);
  const s = fitText(value, 60, w - 52, 800, SANS);
  font(s, 800, SANS); T(value, x + 26, y + 118, color);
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

  // Build active source manifest dynamically
  const manifest = [];
  if (SRC.claude && SRC.claude.present) manifest.push(['CLAUDE CODE', `${shortNum(T0.tokens_claude_full)} tok · ${fmt(SRC.claude.sessions_total)} sess`]);
  if (SRC.codex && SRC.codex.present) manifest.push(['CODEX CLI / DESKTOP', `${shortNum(T0.tokens_codex)} tok · ${fmt(SRC.codex.threads)} threads`]);
  if ((SRC.gemini && SRC.gemini.present) || T0.antigravity_steps > 0) manifest.push(['GEMINI / ANTIGRAVITY', `${fmt(T0.antigravity_steps)} steps`]);
  if (SRC.cursor && SRC.cursor.present) manifest.push(['CURSOR', `${fmt(SRC.cursor.conversations)} composers`]);
  if (SRC.t3 && SRC.t3.present) manifest.push(['T3 CODE ORCHESTRATOR', `${fmt(T0.t3_threads)} threads · ${fmt(T0.subagents_spawned)} subagents`]);
  if (SRC.github && SRC.github.present) manifest.push(['GITHUB GRAPHQL', `${fmt(T0.gh_contributions)} contribs · ${fmt(T0.gh_prs_merged)} merged PRs`]);
  if (SRC.git && SRC.git.present) manifest.push(['LOCAL GIT REPOS', `${fmt(T0.git_commits)} commits · ${fmt(T0.git_repos)} repos`]);
  if (SRC.mcp_inbox && SRC.mcp_inbox.present) manifest.push([(SRC.mcp_inbox.provider || 'INBOX MCP').toUpperCase(), `${fmt(SRC.mcp_inbox.emails_sent || 0)} sent · ${fmt(SRC.mcp_inbox.meetings_attended || 0)} mtgs`]);
  if (SRC.mcp_tasks && SRC.mcp_tasks.present) manifest.push([(SRC.mcp_tasks.provider || 'TASKS MCP').toUpperCase(), `${fmt(SRC.mcp_tasks.tasks_completed || 0)} tasks · ${SRC.mcp_tasks.actual_hours || 0}h`]);
  if (SRC.vault && SRC.vault.present) manifest.push([(SRC.vault.name || 'MEMORY VAULT').toUpperCase(), `${fmt(T0.vault_total_records)} records`]);

  // 1. BOOT
  S.push({
    label: `${D.year} AI OMNI-WRAPPED`, mood: 0.45, d: 6.5,
    f(st) {
      X.globalAlpha = ease(st / 0.65);
      font(28, 700, MONO); T(`${(D.name || 'YOU').toUpperCase()} · ${manifest.length} LOCAL SOURCES`, PAD, 275, C.amber);
      font(152, 900, SANS); T(String(D.year), PAD - 6, 435, C.txt);
      font(92, 800, SANS); T('OMNI AI', PAD - 4, 542, C.lime);
      T('WRAPPED.', PAD - 4, 638, C.txt);
      font(34, 500, SANS);
      wrap(E.one_line || '', W_IN).forEach((ln, i) => T(ln, PAD, 718 + i * 48, C.dim));
      X.globalAlpha = 1;

      const shown = manifest.slice(0, 8);
      const yBase = 865, cardH = Math.max(220, 96 + shown.length * 78);
      drawCard(PAD, yBase, W_IN, cardH, 'rgba(196,255,61,0.34)');
      font(23, 700, MONO); T('VERIFIED LOCALLY (ZERO CLOUD UPLOADS)', PAD + 30, yBase + 48, C.lime);
      shown.forEach((row, i) => {
        X.globalAlpha = ease((st - 0.35 - i * 0.14) / 0.35);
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

        if (hasTok && (T0.tokens_claude_full > 0 && T0.tokens_codex > 0)) {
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
        else if (T0.antigravity_steps > 0) statTile(PAD + tw + g, y2, tw, th, 'GEMINI STEPS', fmt(T0.antigravity_steps * ease((st - 1.1) / 1)), C.amber, 'Local agent steps');
      }
    });
  }

  // 3. TOP MODELS LEADERBOARD
  if ((B.top_models || []).length >= 2) {
    S.push({
      label: 'MODEL LEADERBOARD', mood: 0.52, d: 6.5,
      f(st) {
        font(82, 900, SANS); T('YOUR MOST-BURNED', PAD, 285, C.txt);
        T('FRONTIER MODELS.', PAD, 378, C.amber);
        font(28, 500, SANS); T('Ranked by verified local token volume.', PAD, 434, C.dim);
        const models = B.top_models.slice(0, 6);
        const maxM = Math.max(...models.map(m => m[1]), 1);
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

  // 4. MULTI-PROVIDER SPLIT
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

  // 5. MACHINE ROOM (AGENT OPS)
  if (T0.shell_commands > 0 || T0.claude_tool_calls > 0) {
    S.push({
      label: 'THE MACHINE ROOM', mood: 0.72, d: 6.5,
      f(st) {
        const heroVal = T0.shell_commands || T0.claude_tool_calls;
        const heroLbl = T0.shell_commands ? 'shell commands executed for you.' : 'agent tool calls executed for you.';
        font(28, 700, MONO); T('LOCAL AGENT EXECUTION TELEMETRY', PAD, 255, C.amber);
        const s = fitText(fmt(heroVal), 186, W_IN, 900, SANS);
        font(s, 900, SANS); T(fmt(heroVal * ease((st - 0.15) / 1.2)), PAD - 6, 442, C.lime);
        font(36, 700, SANS); T(heroLbl, PAD, 504, C.txt);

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

  // 6. GITHUB HEATMAP (if gh present)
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

        const cal = SRC.github_calendar || [];
        const cols = Math.ceil(cal.length / 7) || 52;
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

  // 7. LOCAL GIT CODE VOLUME
  if (SRC.git && SRC.git.present && T0.git_commits > 0) {
    S.push({
      label: 'LOCAL GIT SHIPYARD', mood: 0.42, d: 7,
      f(st) {
        const hasLoc = T0.git_lines_added > 0;
        font(28, 700, MONO); T('DEDUPLICATED LOCAL GIT HISTORY', PAD, 255, C.cyan);
        const big = hasLoc ? '+' + shortNum(T0.git_lines_added * ease((st - 0.15) / 1.2)) : fmt(T0.git_commits * ease((st - 0.15) / 1.2));
        font(168, 900, SANS); T(big, PAD - 8, 425, C.lime);
        font(36, 700, SANS);
        T(hasLoc ? `lines written · -${shortNum(T0.git_lines_deleted)} deleted (${fmt(T0.git_commits)} commits).` : `unique commits across ${T0.git_repos} active repos.`, PAD, 488, C.txt);

        const cy = 550, ch = 460;
        drawCard(PAD, cy, W_IN, ch, 'rgba(34,225,255,0.28)');
        font(23, 700, MONO); T('MONTHLY COMMIT VELOCITY', PAD + 30, cy + 48, C.txt);
        const months = ['01','02','03','04','05','06','07','08','09','10','11','12'];
        const mLbl = ['J','F','M','A','M','J','J','A','S','O','N','D'];
        const vals = months.map(m => (B.by_month_git && B.by_month_git[`${D.year}-${m}`]) || 0);
        const maxM = Math.max(...vals, 1);
        const cx = PAD + 34, cw = W_IN - 68, cBot = cy + ch - 72, cH = 260, bw = cw / 12;
        vals.forEach((v, i) => {
          const k = ease((st - 0.4 - i * 0.05) / 0.7), bh = Math.max(8, (v / maxM) * cH * k), isMax = v === maxM;
          X.fillStyle = isMax ? C.lime : C.cyan;
          roundRect(cx + i * bw + 8, cBot - bh, bw - 16, bh, 8); X.fill();
          font(21, 700, MONO); T(mLbl[i], cx + i * bw + bw / 2, cBot + 34, isMax ? C.lime : C.dim, 'center');
          if (isMax && k > 0.7) { font(21, 800, MONO); T(fmt(v), cx + i * bw + bw / 2, cBot - bh - 12, C.lime, 'center'); }
        });

        const g = 24, tw = (W_IN - g) / 2, sy = cy + ch + 30;
        statTile(PAD, sy, tw, 220, 'GIT STREAK', `${T0.git_streak} DAYS`, C.amber, `${T0.git_days} active days`);
        statTile(PAD + tw + g, sy, tw, 220, 'ACTIVE REPOS', fmt(T0.git_repos), C.lime, 'Deduplicated by commit SHA');
      }
    });
  }

  // 8. 24-HOUR CLOCK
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

  // 9. OPTIONAL SLASHY EMAIL & CALENDAR SLIDE (unlocked when MCP inbox data is merged!)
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

  // 10. OPTIONAL TASKS / VAULT / FLEET SLIDE
  if ((SRC.mcp_tasks && SRC.mcp_tasks.present) || (SRC.vault && SRC.vault.present) || (SRC.fleet && SRC.fleet.length)) {
    S.push({
      label: 'TASKS, MEMORY & FLEET', mood: 0.58, d: 7,
      f(st) {
        font(78, 900, SANS); T('BEYOND THE', PAD, 280, C.txt);
        T('TERMINAL.', PAD, 368, C.lime);
        const g = 24, tw = (W_IN - g) / 2, th = 215;
        if (SRC.mcp_tasks && SRC.mcp_tasks.present) {
          statTile(PAD, 420, tw, th, `${(SRC.mcp_tasks.provider || 'TASKS').toUpperCase()} DONE`, fmt(SRC.mcp_tasks.tasks_completed || 0), C.amber, `${SRC.mcp_tasks.actual_hours || 0}h tracked`);
        }
        if (SRC.vault && SRC.vault.present) {
          statTile((SRC.mcp_tasks && SRC.mcp_tasks.present) ? PAD + tw + g : PAD, 420, tw, th, 'MEMORY VAULT', fmt(T0.vault_total_records), C.cyan, `${T0.vault_atlas} curated docs`);
        }
        let nextY = 670;
        if (SRC.fleet && SRC.fleet.length) {
          const fh = 96 + Math.min(5, SRC.fleet.length) * 72;
          drawCard(PAD, nextY, W_IN, fh, 'rgba(196,255,61,0.34)');
          font(23, 700, MONO); T(`LINKED FLEET · ${SRC.fleet.length} MACHINES`, PAD + 30, nextY + 48, C.lime);
          SRC.fleet.slice(0, 5).forEach((node, i) => {
            const ry = nextY + 110 + i * 72;
            X.fillStyle = C.lime; X.beginPath(); X.arc(PAD + 40, ry - 9, 7, 0, Math.PI * 2); X.fill();
            font(28, 800, SANS); T(node.name, PAD + 66, ry, C.txt);
            font(23, 500, MONO); T(node.role || '', 1080 - PAD - 30, ry, C.dim, 'right');
          });
          nextY += fh + 32;
        }
        if ((E.big_ideas || []).length) {
          drawCard(PAD, nextY, W_IN, 415, 'rgba(34,225,255,0.28)');
          font(23, 700, MONO); T('BIGGEST BREAKTHROUGHS', PAD + 30, nextY + 48, C.cyan);
          E.big_ideas.filter(Boolean).slice(0, 3).forEach((idea, i) => {
            const iy = nextY + 112 + i * 102;
            font(34, 900, MONO); T(`0${i + 1}`, PAD + 30, iy, i === 0 ? C.lime : (i === 1 ? C.cyan : C.amber));
            font(28, 600, SANS);
            wrap(idea, W_IN - 140).slice(0, 2).forEach((ln, li) => T(ln, PAD + 106, iy - 6 + li * 38, C.txt));
          });
        }
      }
    });
  }

  // 11. VOICE & MANNERS
  if (T0.please > 0 || T0.lols > 0 || (B.catchphrases || []).length) {
    S.push({
      label: 'SIGNATURE VOICE', mood: 0.92, d: 6.5,
      f(st) {
        font(78, 900, SANS); T('HOW YOU ACTUALLY', PAD, 280, C.txt);
        T('TALK TO AI.', PAD, 368, C.amber);
        if ((B.catchphrases || []).length) {
          drawCard(PAD, 430, W_IN, 360, 'rgba(255,159,28,0.32)');
          font(23, 700, MONO); T('TOP CATCHPHRASES', PAD + 30, 482, C.amber);
          const cps = B.catchphrases.slice(0, 3), maxC = Math.max(...cps.map(c => c[1]), 1);
          cps.forEach((c, i) => {
            const ry = 556 + i * 90, k = ease((st - 0.3 - i * 0.2) / 0.8);
            font(34, 800, SANS); T(`"${c[0]}"`, PAD + 30, ry, C.txt);
            font(32, 700, MONO); T(`${fmt(c[1] * k)}x`, 1080 - PAD - 30, ry, C.lime, 'right');
            X.fillStyle = 'rgba(255,255,255,0.1)'; roundRect(PAD + 30, ry + 18, W_IN - 60, 16, 6); X.fill();
            X.fillStyle = i === 0 ? C.amber : (i === 1 ? C.lime : C.cyan);
            roundRect(PAD + 30, ry + 18, (W_IN - 60) * (c[1] / maxC) * k, 16, 6); X.fill();
          });
        }
        const my = 825, tw = (W_IN - 32) / 3;
        statTile(PAD, my, tw, 190, 'PLEASE', fmt(T0.please * ease((st - 0.7) / 0.8)), C.lime);
        statTile(PAD + tw + 16, my, tw, 190, 'THANKS', fmt(T0.thanks * ease((st - 0.85) / 0.8)), C.cyan);
        statTile(PAD + (tw + 16) * 2, my, tw, 190, 'LOL / HAHA', fmt(T0.lols * ease((st - 1.0) / 0.8)), C.amber);

        if (E.quote_text) {
          const qy = 1060;
          drawCard(PAD, qy, W_IN, 440, 'rgba(34,225,255,0.35)');
          font(25, 700, MONO); T(`VERIFIED LOG${E.quote_time ? ' · ' + E.quote_time : ''}`, PAD + 32, qy + 54, C.cyan);
          X.fillStyle = C.cyan; X.fillRect(PAD + 32, qy + 90, 8, 128);
          font(44, 800, SANS);
          wrap(`"${E.quote_text}"`, W_IN - 100).slice(0, 3).forEach((ln, i) => T(ln, PAD + 64, qy + 142 + i * 56, C.txt));
          if (E.quote_2_text) {
            font(23, 700, MONO); T(`ALSO${E.quote_2_time ? ' AT ' + E.quote_2_time : ''}`, PAD + 32, qy + 298, C.amber);
            font(30, 600, SANS);
            wrap(`"${E.quote_2_text}"`, W_IN - 64).slice(0, 2).forEach((ln, i) => T(ln, PAD + 32, qy + 350 + i * 44, C.dim));
          }
        }
      }
    });
  }

  // 12. ARCHETYPE
  if (E.persona) {
    S.push({
      label: 'ARCHETYPE', mood: 0.62, d: 7,
      f(st) {
        font(26, 700, MONO); T('SYNTHESIS COMPLETE', PAD, 300, C.lime);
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
  const T0 = D.totals || {}, B = D.breakdowns || {}, E = D.editorial || {}, SRC = D.sources || {};
  const x = 122, w = 836, pad = 52;
  const rows = [
    T0.tokens_verified ? ['VERIFIED TOKENS', shortNum(T0.tokens_verified)] : null,
    T0.prompts_human ? ['DIRECT PROMPTS', fmt(T0.prompts_human)] : null,
    T0.gh_contributions ? ['GITHUB CONTRIBS', `${fmt(T0.gh_contributions)} (${T0.gh_streak}D STREAK)`] : null,
    T0.gh_prs_merged ? ['MERGED PRS', `${fmt(T0.gh_prs_merged)} / ${fmt(T0.gh_prs_authored)}`] : null,
    T0.git_lines_added ? ['LOCAL GIT LOC', `+${shortNum(T0.git_lines_added)} / -${shortNum(T0.git_lines_deleted)}`] : (T0.git_commits ? ['LOCAL COMMITS', `${fmt(T0.git_commits)} (${T0.git_repos} REPOS)`] : null),
    T0.shell_commands ? ['SHELL COMMANDS', fmt(T0.shell_commands)] : null,
    T0.subagents_spawned ? ['SUBAGENTS', fmt(T0.subagents_spawned)] : null,
    (SRC.mcp_inbox && SRC.mcp_inbox.present) ? ['EMAILS / MTGS', `${fmt(SRC.mcp_inbox.emails_sent || 0)} SENT · ${fmt(SRC.mcp_inbox.meetings_attended || 0)} MTGS`] : null,
    (SRC.mcp_tasks && SRC.mcp_tasks.present) ? ['TASKS DONE', `${fmt(SRC.mcp_tasks.tasks_completed || 0)} (${SRC.mcp_tasks.actual_hours || 0}H)`] : null,
    T0.vault_total_records ? ['VAULT RECORDS', fmt(T0.vault_total_records)] : null,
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
function go(i) { cur = clamp(i, 0, SL.length - 1); slideStart = now(); if (paused) pauseAt = slideStart; }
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
function pickMime() {
  for (const m of ['video/mp4;codecs=avc1.42E01E', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm']) {
    if (window.MediaRecorder && MediaRecorder.isTypeSupported(m)) return m;
  }
  return '';
}
function record(all) {
  if (rec) return;
  const mime = pickMime();
  if (!mime || !cv.captureStream) { alert('This browser cannot record video. Save PNGs or try Chrome/Safari.'); return; }
  const mr = new MediaRecorder(cv.captureStream(30), { mimeType: mime, videoBitsPerSecond: 12e6 }), chunks = [];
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
