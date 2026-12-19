#!/usr/bin/env python3
"""
Year on Disk: self-contained personal microsite generator.
Produces a single-file offline HTML website featuring:
- Embedded interactive 9:16 Story Player (with live WebGL/Canvas animation + Web Audio beat)
- Interactive 4:5 Instagram Carousel viewer + 1-click PNG downloads
- Thermal Receipt card with verifiable provenance stamp
- Full editorial bento breakdown (Amplitude paired hero/table, live 52-week hoverable GitHub heatmap,
  24-hour prompt clock, shell leverage, browser confessional, fleet & vault, voice & catchphrases)
- Review / Redact drawer that updates the site, 9:16 story, and 4:5 carousel live
- Deterministic window.__renderVideoFrame(t) and window.__renderInstaSlide(i) hooks for headless MP4/PNG export
"""
import argparse
import json
import pathlib

SITE_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>__TITLE__</title>
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<meta name="description" content="Personal Year on Disk telemetry recap built 100% locally. Zero uploads, zero trackers.">
__OG_META__
<style>
:root{
  --bg:#f6f4ee;
  --surface:#ffffff;
  --surface-tint:#eeebe2;
  --ink:#0e1118;
  --muted:#52596b;
  --rule:rgba(14,17,24,.12);
  --accent:#d95d00;
  --accent-hover:#b84d00;
  --stage:#07090f;
  --stage-panel:#101524;
  --lime:#c4ff3d;
  --amber:#ff9f1c;
  --cyan:#22e1ff;
  --rose:#ff3d81;
  --ease-out:cubic-bezier(0.23,1,0.32,1);
  --ease-drawer:cubic-bezier(0.32,0.72,0,1);
  --sans:ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
  --mono:ui-monospace,'SFMono-Regular','JetBrains Mono',Menlo,Consolas,monospace;
}
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
html{scroll-behavior:smooth;overflow-x:clip;-webkit-text-size-adjust:100%}
body{
  background:var(--bg);
  color:var(--ink);
  font-family:var(--sans);
  font-size:16px;
  line-height:1.55;
  overflow-x:clip;
  font-variant-numeric:tabular-nums;
  -webkit-font-smoothing:antialiased;
}
a{color:inherit;text-decoration:none;touch-action:manipulation}
button{
  font:inherit;cursor:pointer;touch-action:manipulation;
  transition:transform 160ms var(--ease-out),background-color 160ms ease,border-color 160ms ease,color 160ms ease,opacity 160ms ease;
}
button:active{transform:scale(0.97);transition:transform 100ms var(--ease-out)}
.container{max-width:1120px;margin:0 auto;padding:0 24px}

/* Render-only headless mode (for MP4 video & 4:5 Instagram PNG export) */
body.render-mode{background:#06080f;overflow:hidden}
body.render-mode .site-shell{display:none!important}
#renderHost{display:none;position:fixed;inset:0;background:#06080f;align-items:center;justify-content:center}
body.render-mode #renderHost{display:flex}
#renderCanvas{display:block}

/* Sticky top bar (iOS safe-area aware) */
header{
  position:sticky;top:0;z-index:30;
  padding-top:env(safe-area-inset-top,0px);
  background:rgba(246,244,238,.88);
  -webkit-backdrop-filter:saturate(180%) blur(16px);
  backdrop-filter:saturate(180%) blur(16px);
  border-bottom:1px solid var(--rule);
}
.nav{height:56px;display:flex;align-items:center;justify-content:space-between;gap:12px}
.brand{display:flex;align-items:center;gap:9px;font-weight:800;font-size:1.02rem;letter-spacing:-.025em;min-width:0}
.brand span:nth-child(2){overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.brand-dot{width:18px;height:18px;border-radius:5px;background:var(--ink);position:relative;flex-shrink:0}
.brand-dot::after{content:'';position:absolute;inset:5px;border-radius:50%;background:var(--lime)}
.brand-sub{font-family:var(--mono);font-size:0.78rem;color:var(--muted);font-weight:600;flex-shrink:0}
.nav-right{display:flex;align-items:center;gap:18px;flex-shrink:0}
.nav-links{display:flex;align-items:center;gap:18px;font-size:0.875rem;color:var(--muted)}
.nav-edit{
  background:var(--surface);border:1px solid var(--rule);color:var(--ink);
  font-size:0.82rem;font-weight:650;padding:8px 13px;min-height:38px;border-radius:99px;white-space:nowrap;
}

/* Hero split */
.hero{padding:40px 0 38px;border-bottom:1px solid var(--rule)}
.hero-grid{display:grid;grid-template-columns:1.08fr 0.92fr;gap:36px;align-items:center}
.kicker{
  display:inline-flex;align-items:center;gap:8px;flex-wrap:wrap;
  font-family:var(--mono);font-size:0.74rem;font-weight:700;letter-spacing:.07em;text-transform:uppercase;
  color:var(--accent);margin-bottom:12px;
}
.kicker-pill{
  background:rgba(217,93,0,.1);border:1px solid rgba(217,93,0,.22);
  padding:4px 10px;border-radius:99px;white-space:nowrap;
}
.hero h1{
  font-size:clamp(2.25rem,4.9vw,3.85rem);
  font-weight:860;line-height:0.98;letter-spacing:-0.04em;
  margin-bottom:14px;
}
.hero-lead{color:var(--muted);font-size:1.02rem;max-width:48ch;margin-bottom:22px}

/* Full-width single-row iOS pill Segmented Control with GPU sliding indicator */
.switcher{
  position:relative;display:grid;grid-template-columns:repeat(3,1fr);
  background:var(--surface-tint);padding:4px;border-radius:99px;
  border:1px solid var(--rule);margin-bottom:16px;max-width:390px;
}
.switcher-pill{
  position:absolute;top:4px;bottom:4px;left:4px;
  width:calc((100% - 8px) / 3);border-radius:99px;
  background:var(--surface);box-shadow:0 1px 4px rgba(14,17,24,.12);
  transform:translateX(0%);
  transition:transform 220ms var(--ease-out);
  pointer-events:none;
}
.switcher button{
  position:relative;z-index:1;border:0;background:transparent;color:var(--muted);
  font-size:0.84rem;font-weight:650;padding:9px 8px;min-height:40px;border-radius:99px;
  white-space:nowrap;text-align:center;
}
.switcher button[aria-selected="true"]{color:var(--ink)}

.hero-actions{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:18px}
.btn-primary{
  background:var(--ink);color:#fff;border:1px solid var(--ink);
  font-size:0.88rem;font-weight:700;padding:11px 18px;min-height:44px;border-radius:12px;
  display:inline-flex;align-items:center;justify-content:center;
}
.btn-accent{
  background:var(--accent);color:#fff;border:1px solid var(--accent);
  font-size:0.88rem;font-weight:700;padding:11px 18px;min-height:44px;border-radius:12px;
  display:inline-flex;align-items:center;justify-content:center;
}
.btn-ghost{
  background:var(--surface);color:var(--ink);border:1px solid var(--rule);
  font-size:0.88rem;font-weight:650;padding:11px 16px;min-height:44px;border-radius:12px;
  display:inline-flex;align-items:center;justify-content:center;
}

.provenance{
  font-family:var(--mono);font-size:0.75rem;color:var(--muted);
  display:flex;flex-wrap:wrap;gap:8px;align-items:center;
}
.provenance strong{color:var(--ink)}

/* Interactive Stage Card (Right column of hero, touch swipeable) */
.stage-card{
  background:var(--stage);border-radius:22px;padding:16px;
  box-shadow:0 24px 64px rgba(14,17,24,.18);
  border:1px solid rgba(14,17,24,.22);
  color:#f2f6ff;
}
.stage-frame{
  position:relative;margin:0 auto;overflow:hidden;border-radius:14px;
  background:#06080f;box-shadow:inset 0 0 0 1px rgba(255,255,255,.1);
  touch-action:pan-y;user-select:none;-webkit-user-select:none;
}
.stage-frame.mode-story{width:min(100%,310px);aspect-ratio:9/16}
.stage-frame.mode-insta{width:min(100%,360px);aspect-ratio:4/5}
.stage-frame.mode-receipt{width:min(100%,340px);aspect-ratio:4/5}
.stage-frame canvas{width:100%;height:100%;display:block;cursor:pointer;transition:transform 180ms var(--ease-out)}
.stage-prog{
  position:absolute;left:10px;right:10px;top:10px;display:flex;gap:4px;z-index:3;
}
.stage-prog i{flex:1;height:3.5px;border-radius:99px;background:rgba(255,255,255,.22);overflow:hidden;cursor:pointer}
.stage-prog i b{display:block;height:100%;background:#fff;transform-origin:left;transform:scaleX(0)}
.stage-rec{
  position:absolute;top:22px;right:12px;z-index:4;
  background:rgba(6,8,15,.82);color:var(--rose);border:1px solid rgba(255,61,129,.55);
  font-family:var(--mono);font-size:11px;font-weight:700;padding:3px 8px;border-radius:6px;
}
.hide{display:none!important}
.stage-bar{
  margin-top:12px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;
}
.stage-bar-group{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.stage-btn{
  background:rgba(255,255,255,.09);color:#f2f6ff;border:1px solid rgba(255,255,255,.16);
  font-size:0.78rem;font-weight:650;padding:8px 12px;min-height:38px;border-radius:10px;
}
.stage-btn.on{background:var(--lime);color:#08090e;border-color:var(--lime)}
.stage-btn.warm{background:var(--amber);color:#08090e;border-color:var(--amber)}
.stage-counter{font-family:var(--mono);font-size:0.74rem;color:#91a0c2}
.swipe-hint{
  display:none;text-align:center;margin-top:8px;
  font-family:var(--mono);font-size:0.7rem;color:#7e8eb2;letter-spacing:.04em;
}

/* Amplitude 4-card top-line KPI Strip */
.section{padding:52px 0;border-bottom:1px solid var(--rule)}
.section:last-of-type{border-bottom:0}
.sec-head{margin-bottom:24px;display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:12px}
.sec-eyebrow{font-family:var(--mono);font-size:0.75rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin-bottom:6px}
.sec-title{font-size:clamp(1.55rem,2.6vw,2.1rem);font-weight:820;letter-spacing:-.03em;line-height:1.1}
.sec-sub{color:var(--muted);font-size:0.94rem;max-width:56ch}

.kpi-strip{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.kpi-card{
  background:var(--surface);border:1px solid var(--rule);border-radius:14px;padding:20px 20px 18px;
}
.kpi-val{font-size:clamp(1.75rem,2.7vw,2.35rem);font-weight:860;letter-spacing:-.035em;line-height:1.05}
.kpi-val.c-ink{color:var(--ink)}
.kpi-val.c-amber{color:#c95700}
.kpi-val.c-teal{color:#0b7a6b}
.kpi-val.c-blue{color:#1d4ed8}
.kpi-label{font-size:0.86rem;font-weight:700;margin-top:6px}
.kpi-note{font-family:var(--mono);font-size:0.75rem;color:var(--muted);margin-top:4px}

/* Amplitude Paired Split: Giant Hero Stat + Ranked Table */
.pair-grid{display:grid;grid-template-columns:0.9fr 1.1fr;gap:18px}
.rhythm-grid{display:grid;grid-template-columns:1.45fr 0.95fr;gap:18px}
.panel{background:var(--surface);border:1px solid var(--rule);border-radius:16px;padding:24px;min-width:0}
.panel.dark{background:var(--stage);color:#f2f6ff;border-color:rgba(255,255,255,.1)}
.panel h3{font-size:1.02rem;font-weight:780;letter-spacing:-.015em;margin-bottom:14px;display:flex;align-items:center;justify-content:space-between;gap:8px}
.panel h3 span{font-family:var(--mono);font-size:0.76rem;font-weight:600;color:var(--muted)}
.panel.dark h3 span{color:#91a0c2}
.big-hero-num{font-size:clamp(2.6rem,4.5vw,3.9rem);font-weight:880;letter-spacing:-.04em;line-height:1}
.big-hero-sub{color:var(--muted);font-size:0.92rem;margin-top:10px}
.panel.dark .big-hero-sub{color:#9db0d8}

.meter-wrap{margin-top:20px}
.meter-head{display:flex;justify-content:space-between;font-family:var(--mono);font-size:0.78rem;margin-bottom:6px}
.meter-track{height:10px;border-radius:99px;background:rgba(14,17,24,.09);overflow:hidden}
.panel.dark .meter-track{background:rgba(255,255,255,.12)}
.meter-fill{height:100%;border-radius:99px;background:var(--accent)}
.panel.dark .meter-fill{background:var(--lime)}

.rank-list{display:flex;flex-direction:column;gap:12px}
.rank-row{display:flex;flex-direction:column;gap:5px}
.rank-meta{display:flex;justify-content:space-between;align-items:baseline;font-size:0.88rem;gap:12px}
.rank-name{font-family:var(--mono);font-weight:650;font-size:0.84rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rank-val{font-family:var(--mono);font-size:0.82rem;color:var(--muted);flex-shrink:0}
.rank-bar{height:8px;border-radius:99px;background:var(--surface-tint);overflow:hidden}
.rank-fill{height:100%;border-radius:99px}

/* Synth split pills */
.synth-row{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:18px;padding-top:16px;border-top:1px solid var(--rule)}
.synth-box{background:var(--bg);border:1px solid var(--rule);border-radius:10px;padding:10px 12px}
.synth-box b{display:block;font-size:1.15rem;font-weight:820;letter-spacing:-.02em}
.synth-box small{font-family:var(--mono);font-size:0.72rem;color:var(--muted)}

/* Interactive 52-week GitHub Heatmap */
.heatmap-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;padding-bottom:6px}
.heatmap-grid{
  display:grid;grid-template-rows:repeat(7,12px);grid-auto-flow:column;grid-auto-columns:12px;
  gap:3px;width:max-content;
}
.hm-cell{width:12px;height:12px;border-radius:2.5px;background:rgba(14,17,24,.07);transition:transform 120ms var(--ease-out)}
.hm-l1{background:#9be9a8}.hm-l2{background:#40c463}.hm-l3{background:#216e39}.hm-l4{background:#d95d00}
.hm-status{
  margin-top:12px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;
  font-family:var(--mono);font-size:0.78rem;color:var(--muted);
}
.hm-legend{display:flex;align-items:center;gap:4px}
.hm-legend i{display:inline-block;width:10px;height:10px;border-radius:2px}

/* 24-hour prompt clock */
.clock-bars{
  display:grid;grid-template-columns:repeat(24,1fr);gap:4px;align-items:end;height:150px;
  padding:12px 6px 4px;border-bottom:1px solid var(--rule);
}
.clock-col{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%}
.clock-bar{width:100%;border-radius:4px 4px 1px 1px;background:#3b82f6;min-height:4px;transition:opacity 120ms ease}
.clock-bar.dawn{background:var(--accent)}
.clock-bar.peak{background:var(--ink)}
.clock-labels{display:flex;justify-content:space-between;font-family:var(--mono);font-size:0.72rem;color:var(--muted);margin-top:6px}

/* 3-col bento for Machine, Browser, Fleet/Vault */
.bento-3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.stat-mini-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px}
.stat-mini{background:var(--bg);border:1px solid var(--rule);border-radius:10px;padding:12px}
.stat-mini b{display:block;font-size:1.2rem;font-weight:820;letter-spacing:-.02em}
.stat-mini small{font-family:var(--mono);font-size:0.72rem;color:var(--muted)}
.fleet-list{display:flex;flex-direction:column;gap:8px;margin-top:12px}
.fleet-item{
  display:flex;justify-content:space-between;align-items:center;gap:10px;
  background:var(--bg);border:1px solid var(--rule);border-radius:9px;padding:9px 12px;font-size:0.84rem;
}
.fleet-name{font-weight:700;display:flex;align-items:center;gap:8px}
.fleet-dot{width:8px;height:8px;border-radius:50%;background:#16a34a;flex-shrink:0}
.fleet-role{font-family:var(--mono);font-size:0.74rem;color:var(--muted)}

/* Instagram 4:5 Carousel Gallery Strip */
.insta-strip{
  display:grid;grid-template-columns:repeat(3,1fr);gap:16px;
}
.insta-thumb{
  background:var(--stage);border-radius:14px;padding:10px;border:1px solid var(--rule);
  display:flex;flex-direction:column;gap:8px;
}
.insta-thumb canvas{width:100%;aspect-ratio:4/5;border-radius:8px;display:block;cursor:pointer}
.insta-thumb-bar{display:flex;justify-content:space-between;align-items:center;padding:0 2px}
.insta-thumb-label{font-family:var(--mono);font-size:0.74rem;color:#c8d3ee}
.insta-thumb-dl{
  background:rgba(255,255,255,.1);color:#fff;border:1px solid rgba(255,255,255,.18);
  font-family:var(--mono);font-size:0.72rem;padding:6px 10px;min-height:32px;border-radius:8px;
}

/* Quotes & Big Ideas */
.voice-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.quote-box{
  background:var(--stage);color:#f2f6ff;border-radius:16px;padding:24px;
  display:flex;flex-direction:column;justify-content:space-between;gap:14px;
}
.quote-time{font-family:var(--mono);font-size:0.76rem;color:var(--amber);letter-spacing:.06em}
.quote-text{font-size:1.35rem;font-weight:780;line-height:1.25;letter-spacing:-.02em}
.idea-list{display:flex;flex-direction:column;gap:10px;margin-top:8px}
.idea-row{
  display:flex;gap:12px;align-items:flex-start;padding:12px 14px;
  background:var(--bg);border:1px solid var(--rule);border-radius:10px;font-size:0.9rem;font-weight:600;
}
.idea-num{font-family:var(--mono);font-size:0.78rem;font-weight:800;color:var(--accent);padding-top:2px}

/* Caption Box */
.caption-box{
  margin-top:18px;background:var(--surface);border:1px solid var(--rule);border-radius:14px;padding:18px;
}
.caption-box pre{
  white-space:pre-wrap;font-family:var(--mono);font-size:0.82rem;color:var(--ink);
  line-height:1.55;margin-top:10px;background:var(--bg);padding:14px;border-radius:10px;border:1px solid var(--rule);
}

/* Edit/Redact Modal (desktop centered, iOS bottom sheet with grab handle) */
.modal-backdrop{
  position:fixed;inset:0;z-index:50;background:rgba(14,17,24,.64);
  -webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);
  display:flex;align-items:center;justify-content:center;padding:20px;
  opacity:1;transition:opacity 200ms var(--ease-out);
}
.modal-backdrop.is-closed{opacity:0;pointer-events:none}
.modal-card{
  background:var(--surface);border:1px solid var(--rule);border-radius:20px;
  width:min(100%,560px);max-height:760px;overflow-y:auto;-webkit-overflow-scrolling:touch;
  padding:24px;box-shadow:0 28px 80px rgba(0,0,0,.35);
  transform:scale(1) translateY(0);
  transition:transform 260ms var(--ease-drawer),opacity 200ms var(--ease-out);
}
.modal-backdrop.is-closed .modal-card{transform:scale(0.96);opacity:0}
.sheet-handle{display:none;width:36px;height:4.5px;border-radius:99px;background:rgba(14,17,24,.18);margin:0 auto 14px}
.modal-card h2{font-size:1.3rem;font-weight:820;letter-spacing:-.025em;margin-bottom:6px}
.modal-card p{font-size:0.88rem;color:var(--muted);margin-bottom:18px}
.field{margin-bottom:14px}
.field label{display:block;font-family:var(--mono);font-size:0.75rem;color:var(--muted);margin-bottom:5px}
.field input{
  width:100%;padding:11px 13px;min-height:44px;border-radius:11px;border:1px solid var(--rule);
  background:var(--bg);color:var(--ink);font:inherit;font-size:16px;
}
.field input:focus{outline:none;border-color:var(--accent)}
.modal-actions{display:flex;gap:10px;margin-top:20px}

footer{padding:32px 0 calc(40px + env(safe-area-inset-bottom,0px));color:var(--muted);font-size:0.84rem;border-top:1px solid var(--rule)}
.foot{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:14px}
.foot a{color:var(--ink);font-weight:650;text-decoration:underline;text-underline-offset:3px}
.foot-elorati{display:inline-flex;align-items:center;gap:10px;text-decoration:none!important;color:var(--muted);font-weight:500}
.foot-elorati svg{height:22px;width:auto;display:block}

/* Emil Kowalski: gate all hover transitions behind fine pointer so iOS taps never stick */
@media (hover:hover) and (pointer:fine){
  .nav-links a:hover{color:var(--ink)}
  .nav-edit:hover{border-color:var(--ink)}
  .btn-primary:hover{background:#232838}
  .btn-accent:hover{background:var(--accent-hover)}
  .btn-ghost:hover{border-color:var(--ink)}
  .stage-btn:hover{border-color:var(--amber);color:var(--amber)}
  .hm-cell:hover{transform:scale(1.35);outline:1.5px solid var(--ink)}
  .insta-thumb-dl:hover{border-color:var(--lime);color:var(--lime)}
}

@media (max-width:920px){
  .hero-grid,.pair-grid,.rhythm-grid,.bento-3,.voice-grid{grid-template-columns:1fr}
  .kpi-strip{grid-template-columns:repeat(2,1fr)}
}

/* iOS & Mobile craft (375px - 640px) */
@media (max-width:640px){
  .container{padding-left:max(20px,env(safe-area-inset-left,0px));padding-right:max(20px,env(safe-area-inset-right,0px))}
  .nav-links{display:none}
  .hero{padding:22px 0 28px}
  .hero-grid{gap:20px}
  .hero h1{font-size:2.2rem;margin-bottom:10px}
  .hero-lead{font-size:0.94rem;margin-bottom:18px;line-height:1.5}
  .switcher{max-width:none;width:100%;margin-bottom:14px}
  .switcher button{font-size:0.8rem;padding:8px 4px}
  .hero-actions{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:14px}
  .hero-actions .btn-ghost{grid-column:1 / -1}
  .stage-card{padding:12px;border-radius:18px}
  .stage-frame.mode-story{width:min(100%,274px)}
  .stage-frame.mode-insta,.stage-frame.mode-receipt{width:min(100%,320px)}
  .stage-bar{justify-content:center;gap:6px}
  .stage-counter{width:100%;text-align:center;margin-top:2px}
  .swipe-hint{display:block}
  .section{padding:36px 0}
  .sec-head{margin-bottom:16px}
  /* MacroFactor / Journal 2x2 mobile KPI grid (cuts scroll height in half) */
  .kpi-strip{grid-template-columns:repeat(2,1fr);gap:10px}
  .kpi-card{padding:14px 14px 13px;border-radius:16px}
  .kpi-val{font-size:1.5rem}
  .kpi-label{font-size:0.82rem;margin-top:4px}
  .kpi-note{font-size:0.7rem;line-height:1.35}
  .panel{padding:18px;border-radius:18px}
  .big-hero-num{font-size:2.55rem}
  /* Clean stacked rows for Synth split on narrow phones */
  .synth-row{grid-template-columns:1fr;gap:8px}
  .synth-box{display:flex;align-items:center;justify-content:space-between;padding:10px 12px}
  .synth-box b{font-size:1.05rem}
  .stat-mini-grid{gap:8px}
  .stat-mini{padding:11px;border-radius:12px}
  .stat-mini b{font-size:1.08rem}
  .fleet-item{flex-direction:column;align-items:flex-start;gap:2px}
  .quote-box{padding:20px;border-radius:18px}
  .quote-text{font-size:1.18rem}
  /* Lightyear-style horizontal scroll-snap carousel with next-card peek */
  .insta-strip{
    display:flex;overflow-x:auto;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch;
    gap:12px;margin:0 -20px;padding:4px 20px 12px;scrollbar-width:none;
  }
  .insta-strip::-webkit-scrollbar{display:none}
  .insta-thumb{flex:0 0 78%;scroll-snap-align:center;border-radius:16px}
  .caption-box pre{font-size:0.76rem;padding:12px}
  /* True iOS bottom sheet for Edit / Redact */
  .modal-backdrop{align-items:flex-end;padding:0}
  .modal-card{
    width:100%;max-width:none;border-radius:22px 22px 0 0;border-bottom:0;
    padding:12px 18px calc(22px + env(safe-area-inset-bottom,0px));
    max-height:86%;
  }
  .modal-backdrop.is-closed .modal-card{transform:translateY(100%);opacity:1}
  .sheet-handle{display:block}
  .modal-actions{display:grid;grid-template-columns:1fr 1fr}
}

@media (prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  button,.switcher-pill,.modal-backdrop,.modal-card,.stage-frame canvas,.hm-cell{transition-duration:0.01ms!important}
}
</style>
</head>
<body>
<div id="renderHost"><canvas id="renderCanvas" width="1080" height="1920"></canvas></div>

<div class="site-shell">
<header>
  <div class="container nav">
    <a class="brand" href="#top">
      <span class="brand-dot" aria-hidden="true"></span>
      <span id="navBrand">Year on Disk</span>
      <span class="brand-sub" id="navYear">2026</span>
    </a>
    <div class="nav-right">
      <nav class="nav-links" aria-label="Sections">
        <a href="#numbers">Numbers</a>
        <a href="#rhythm">Rhythm</a>
        <a href="#machine">Machine</a>
        <a href="#instagram">Instagram 4:5</a>
      </nav>
      <button class="nav-edit" id="openEditBtn">Edit</button>
    </div>
  </div>
</header>

<main id="top">
  <section class="hero">
    <div class="container hero-grid">
      <div>
        <div class="kicker">
          <span class="kicker-pill" id="heroBadge">YEAR ON DISK · 2026</span>
          <span id="heroOwner" style="white-space:nowrap">LOCAL TELEMETRY</span>
        </div>
        <h1 id="heroTitle">The Fleet Builder</h1>
        <p class="hero-lead" id="heroLead"></p>

        <div class="switcher" role="tablist" aria-label="Preview format">
          <span class="switcher-pill" id="switcherPill" aria-hidden="true"></span>
          <button role="tab" aria-selected="true" data-mode="story" data-idx="0">9:16 Story</button>
          <button role="tab" aria-selected="false" data-mode="insta" data-idx="1">4:5 Cards</button>
          <button role="tab" aria-selected="false" data-mode="receipt" data-idx="2">Receipt</button>
        </div>

        <div class="hero-actions">
          <button class="btn-accent" id="dlCurrentPng">Download PNG</button>
          <button class="btn-primary" id="recordFullBtn">Record Video</button>
          <a class="btn-ghost" href="#instagram">All 4:5 Slides</a>
        </div>

        <div class="provenance" id="provenanceLine"></div>
      </div>

      <div class="stage-card">
        <div class="stage-frame mode-story" id="stageFrame">
          <div class="stage-prog" id="stageProg"></div>
          <div class="stage-rec hide" id="stageRec">REC</div>
          <canvas id="stageCanvas" width="1080" height="1920"></canvas>
        </div>
        <div class="stage-bar">
          <div class="stage-bar-group">
            <button class="stage-btn" id="prevBtn">Prev</button>
            <button class="stage-btn" id="nextBtn">Next</button>
            <button class="stage-btn" id="pauseBtn">Pause</button>
            <button class="stage-btn" id="soundBtn">Sound: Off</button>
          </div>
          <span class="stage-counter" id="stageCounter">01 / 09</span>
        </div>
        <div class="swipe-hint">SWIPE OR TAP SLIDE</div>
      </div>
    </div>
  </section>

  <section class="section" id="numbers">
    <div class="container">
      <div class="sec-head">
        <div>
          <div class="sec-eyebrow">Year at a glance</div>
          <h2 class="sec-title">Verified on disk</h2>
        </div>
        <p class="sec-sub">Every figure below was mined locally from session logs, Git commits, and connected read-only CLI tools. Zero cloud uploads.</p>
      </div>
      <div class="kpi-strip" id="kpiStrip"></div>

      <div class="pair-grid" style="margin-top:20px">
        <div class="panel dark" id="computeHeroPanel"></div>
        <div class="panel" id="modelsTablePanel"></div>
      </div>
    </div>
  </section>

  <section class="section" id="rhythm">
    <div class="container">
      <div class="sec-head">
        <div>
          <div class="sec-eyebrow">Cadence &amp; Shipping</div>
          <h2 class="sec-title">When the work happened</h2>
        </div>
        <p class="sec-sub" id="rhythmSub"></p>
      </div>
      <div class="rhythm-grid">
        <div class="panel" id="heatmapPanel"></div>
        <div class="panel" id="clockPanel"></div>
      </div>
    </div>
  </section>

  <section class="section" id="machine">
    <div class="container">
      <div class="sec-head">
        <div>
          <div class="sec-eyebrow">Machine &amp; Craft</div>
          <h2 class="sec-title">Shell leverage, browser, and fleet</h2>
        </div>
      </div>
      <div class="bento-3" id="machineGrid"></div>
      <div class="voice-grid" style="margin-top:18px" id="voiceGrid"></div>
    </div>
  </section>

  <section class="section" id="instagram">
    <div class="container">
      <div class="sec-head">
        <div>
          <div class="sec-eyebrow">Instagram Carousel · 1080x1350 (4:5)</div>
          <h2 class="sec-title">Ready-to-post slide pack</h2>
        </div>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          <button class="btn-primary" id="dlAllInstaBtn">Download all 4:5 PNGs</button>
          <button class="btn-ghost" id="copyCaptionBtn">Copy caption</button>
        </div>
      </div>
      <div class="insta-strip" id="instaStrip"></div>
      <div class="caption-box">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px">
          <strong style="font-size:0.9rem">Ready-to-paste Instagram / X / LinkedIn caption</strong>
          <span id="copyCaptionMsg" style="font-family:var(--mono);font-size:0.76rem;color:var(--accent)"></span>
        </div>
        <pre id="captionPre"></pre>
      </div>
    </div>
  </section>
</main>

<footer>
  <div class="container foot">
    <a class="foot-elorati" href="https://elorati.com" target="_blank" rel="noopener noreferrer" aria-label="Built by Elorati">
      <span>Built by</span>
      <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 495.1 112" aria-hidden="true"><g transform="translate(9 6)"><g fill="none" stroke="#0C0D0F" stroke-width="6.4" stroke-linecap="round"><path d="M 84.8,75.3 A 43,43 0 1,1 84.8,24.7"/><line x1="28" y1="50" x2="72" y2="50"/></g><circle cx="93" cy="50" r="5.6" fill="#D9381E"/></g><g transform="translate(127.05 97.25)"><path fill="#0C0D0F" d="M4.95 -6.6H12.76V-70.18H4.95V-76.78H64.9V-56.87H53.57V-69.63H28.16V-43.45H44.88V-50.71H52.47V-29.04H44.88V-36.3H28.16V-7.15H54.45V-21.67H65.78V0H4.95ZM75.02 -6.6H82.06V-72.27L75.02 -73.7V-79.2L96.47 -83.6V-6.6H103.51V0H75.02ZM138.38 -5.94Q144.32 -5.94 147.24 -9.57Q150.15 -13.2 150.15 -19.8V-37.62Q150.15 -44.22 147.24 -47.85Q144.32 -51.48 138.38 -51.48Q132.44 -51.48 129.53 -47.85Q126.61 -44.22 126.61 -37.62V-19.8Q126.61 -13.2 129.53 -9.57Q132.44 -5.94 138.38 -5.94ZM138.38 1.32Q132.22 1.32 127.22 -0.71Q122.21 -2.75 118.64 -6.66Q115.06 -10.56 113.08 -16.12Q111.1 -21.67 111.1 -28.71Q111.1 -35.75 113.08 -41.3Q115.06 -46.86 118.64 -50.77Q122.21 -54.67 127.22 -56.7Q132.22 -58.74 138.38 -58.74Q144.54 -58.74 149.55 -56.7Q154.55 -54.67 158.12 -50.77Q161.7 -46.86 163.68 -41.3Q165.66 -35.75 165.66 -28.71Q165.66 -21.67 163.68 -16.12Q161.7 -10.56 158.12 -6.66Q154.55 -2.75 149.55 -0.71Q144.54 1.32 138.38 1.32ZM174.57 -6.6H181.61V-47.41L174.57 -48.84V-54.34L195.8 -58.74V-48.07H196.35Q197.12 -50.16 198.33 -52.09Q199.54 -54.01 201.25 -55.49Q202.95 -56.98 205.15 -57.86Q207.35 -58.74 210.1 -58.74Q215.38 -58.74 218.41 -55.99Q221.43 -53.24 221.43 -48.4Q221.43 -44.22 219.34 -41.91Q217.25 -39.6 213.51 -39.6Q209.77 -39.6 207.79 -41.58Q205.81 -43.56 205.81 -46.42Q205.81 -47.96 206.47 -49.17Q207.13 -50.38 208.01 -50.71V-51.15Q207.57 -51.26 206.47 -51.26Q204.6 -51.26 202.73 -50.22Q200.86 -49.17 199.38 -47.58Q197.89 -45.98 196.96 -44Q196.02 -42.02 196.02 -40.04V-6.6H205.26V0H174.57ZM244.09 1.32Q235.18 1.32 230.89 -2.97Q226.6 -7.26 226.6 -14.85Q226.6 -23.21 232.71 -27.5Q238.81 -31.79 251.79 -31.79H259.6V-38.72Q259.6 -45.43 256.85 -48.89Q254.1 -52.36 247.83 -52.36Q242.99 -52.36 240.35 -50.93V-50.49Q241.45 -49.83 242.5 -48.45Q243.54 -47.08 243.54 -44.66Q243.54 -41.47 241.62 -39.44Q239.69 -37.4 235.95 -37.4Q232.76 -37.4 230.73 -39.49Q228.69 -41.58 228.69 -44.99Q228.69 -47.63 230.18 -50.11Q231.66 -52.58 234.63 -54.5Q237.6 -56.43 241.95 -57.59Q246.29 -58.74 252.01 -58.74Q263.01 -58.74 268.51 -53.73Q274.01 -48.73 274.01 -39.71V-6.49H281.05V-0.99Q279.4 0.11 276.65 0.72Q273.9 1.32 271.04 1.32Q265.54 1.32 263.12 -1.38Q260.7 -4.07 260.7 -8.25V-8.58H260.15Q259.38 -6.71 258.17 -4.95Q256.96 -3.19 255.09 -1.81Q253.22 -0.44 250.53 0.44Q247.83 1.32 244.09 1.32ZM249.7 -7.48Q254.1 -7.48 256.85 -9.57Q259.6 -11.66 259.6 -16.61V-25.85H253.33Q246.73 -25.85 243.93 -23.48Q241.12 -21.12 241.12 -16.72V-14.74Q241.12 -11 243.49 -9.24Q245.85 -7.48 249.7 -7.48ZM306.57 0.99Q300.08 0.99 297.28 -1.76Q294.47 -4.51 294.47 -10.23V-50.38H286.88V-57.42H289.3Q293.15 -57.42 294.8 -58.91Q296.45 -60.39 297.66 -63.36L301.62 -72.93H308.88V-57.42H322.08V-50.38H308.88V-6.82H322.08V-1.21Q320.32 -0.33 316.03 0.33Q311.74 0.99 306.57 0.99ZM343.75 -66.55Q339.68 -66.55 337.43 -68.86Q335.17 -71.17 335.17 -74.91V-75.46Q335.17 -79.2 337.43 -81.51Q339.68 -83.82 343.75 -83.82Q347.82 -83.82 350.08 -81.51Q352.33 -79.2 352.33 -75.46V-74.91Q352.33 -71.17 350.08 -68.86Q347.82 -66.55 343.75 -66.55ZM329.56 -6.6H336.6V-47.41L329.56 -48.84V-54.34L351.01 -58.74V-6.6H358.05V0H329.56Z"/></g></svg>
    </a>
    <span>Built 100% locally with <a href="https://yearondisk.com" target="_blank" rel="noopener noreferrer">yearondisk.com</a> · <span id="footStamp"></span></span>
  </div>
</footer>
</div>

<div class="modal-backdrop is-closed" id="editModal" aria-hidden="true">
  <div class="modal-card">
    <div class="sheet-handle" aria-hidden="true"></div>
    <h2>Review &amp; redact before sharing</h2>
    <p>Edit or blank any line below. Changes immediately update this website, the 9:16 Story player, and every 4:5 Instagram slide. Nothing leaves your browser.</p>
    <div id="editFields"></div>
    <div class="modal-actions">
      <button class="btn-accent" id="applyEditBtn">Apply changes</button>
      <button class="btn-ghost" id="closeEditBtn">Cancel</button>
    </div>
  </div>
</div>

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
const hourLabel = h => {
  h = ((h % 24) + 24) % 24;
  if (h === 0) return '12 AM';
  if (h < 12) return h + ' AM';
  if (h === 12) return '12 PM';
  return (h - 12) + ' PM';
};
const genDate = () => {
  const raw = String(DATA.generated_at || '').slice(0, 10);
  return raw || (DATA.year + '-12-31');
};
const pctSplit = vals => {
  const tot = vals.reduce((a, b) => a + b, 0) || 1;
  const raw = vals.map(v => (v / tot) * 100);
  const fl = raw.map(x => Math.floor(x));
  let rem = 100 - fl.reduce((a, b) => a + b, 0);
  const order = raw.map((x, i) => [x - fl[i], i]).sort((a, b) => b[0] - a[0]);
  for (let i = 0; i < rem; i++) fl[order[i % order.length][1]] += 1;
  return fl;
};

const T = DATA.totals || {};
const B = DATA.breakdowns || {};
const S = DATA.sources || {};
const E = DATA.editorial || (DATA.editorial = {});

function normalizeEditorial() {
  if (!E.quote_time && E.dawn_quote_time) E.quote_time = E.dawn_quote_time;
  if (!E.quote_text && E.dawn_quote_text) E.quote_text = E.dawn_quote_text;
  if (!E.quote_2_time && E.dawn_quote_2_time) E.quote_2_time = E.dawn_quote_2_time;
  if (!E.quote_2_text && E.dawn_quote_2_text) E.quote_2_text = E.dawn_quote_2_text;
  if (!E.persona) E.persona = 'The Fleet Builder';
  if (!E.persona_line) E.persona_line = 'Built locally across terminals, repos, and frontier models.';
  if (!E.one_line) E.one_line = `${shortNum(T.tokens_verified || 0)} tokens, ${usd(T.api_list_usd || 0)} est. API compute, and ${fmt(T.git_commits || 0)} commits.`;
}
normalizeEditorial();

// Palette & Drawing Helpers shared by BOTH 9:16 Story/Video AND 4:5 Instagram Slides
const PAL = {
  bg: '#06080f', txt: '#f2f6ff', dim: '#94a6cc',
  amber: '#ff9f1c', lime: '#c4ff3d', cyan: '#22e1ff', rose: '#ff3d81',
  paper: '#f5f1e6', ink: '#141311'
};
const SANS = "ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif";
const MONO = "ui-monospace,'SFMono-Regular','JetBrains Mono',Menlo,Consolas,monospace";

function makeCtxTools(ctx, W, H) {
  const PAD = 72;
  const CW = W - PAD * 2;
  const setFont = (size, weight = 700, fam = SANS) => { ctx.font = `${weight} ${size}px ${fam}`; };
  const txt = (str, x, y, col = PAL.txt, align = 'left') => {
    ctx.fillStyle = col; ctx.textAlign = align; ctx.textBaseline = 'alphabetic';
    ctx.fillText(String(str), x, y);
  };
  const wrap = (str, x, y, maxW, lh, col = PAL.txt, align = 'left') => {
    const words = String(str || '').split(/\s+/);
    let line = '', cy = y;
    for (const w of words) {
      const test = line ? line + ' ' + w : w;
      if (ctx.measureText(test).width > maxW && line) {
        txt(line, x, cy, col, align); line = w; cy += lh;
      } else line = test;
    }
    if (line) { txt(line, x, cy, col, align); cy += lh; }
    return cy;
  };
  const rr = (x, y, w, h, r) => {
    ctx.beginPath();
    ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  };
  const card = (x, y, w, h, stroke = 'rgba(255,255,255,0.14)', fill = 'rgba(13,18,34,0.82)') => {
    ctx.fillStyle = fill; rr(x, y, w, h, 24); ctx.fill();
    ctx.strokeStyle = stroke; ctx.lineWidth = 2; rr(x, y, w, h, 24); ctx.stroke();
  };
  const bgGrad = (c1, c2, t = 0) => {
    const g = ctx.createLinearGradient(0, 0, W * 0.25, H);
    g.addColorStop(0, c1); g.addColorStop(1, c2);
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // Subtle orbital dawn glow
    const ox = W * (0.5 + 0.12 * Math.sin(t * 0.6));
    const oy = H * (0.24 + 0.04 * Math.cos(t * 0.5));
    const rg = ctx.createRadialGradient(ox, oy, 20, ox, oy, W * 0.72);
    rg.addColorStop(0, 'rgba(255,159,28,0.18)');
    rg.addColorStop(0.45, 'rgba(34,225,255,0.08)');
    rg.addColorStop(1, 'rgba(6,8,15,0)');
    ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);
    // Subtle architectural grid lines
    ctx.strokeStyle = 'rgba(255,255,255,0.035)'; ctx.lineWidth = 1;
    for (let x = PAD; x <= W - PAD; x += 156) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
  };
  const chrome = (kicker, idx, total, isInsta) => {
    const topY = isInsta ? 82 : 124;
    setFont(22, 700, MONO);
    txt(`${String(idx + 1).padStart(2, '0')} / ${String(total).padStart(2, '0')}`, PAD, topY, PAL.dim);
    txt(kicker, W - PAD, topY, PAL.amber, 'right');
    ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(PAD, topY + 24); ctx.lineTo(W - PAD, topY + 24); ctx.stroke();
    // Footer stamp
    const footY = isInsta ? H - 54 : H - 150;
    setFont(20, 600, MONO);
    txt(`${(DATA.name || 'MY').toUpperCase()} · YEAR ON DISK ${DATA.year}`, PAD, footY, 'rgba(242,246,255,0.45)');
    txt(isInsta && idx < total - 1 ? 'SWIPE ->' : 'YEARONDISK.COM', W - PAD, footY, idx < total - 1 && isInsta ? PAL.lime : 'rgba(242,246,255,0.45)', 'right');
  };
  return { PAD, CW, W, H, setFont, txt, wrap, rr, card, bgGrad, chrome };
}

function buildSlideDefs() {
  const defs = [];
  const ghContribs = T.gh_contributions || 0;
  const browser = S.browser || {};
  const imsg = S.imessage || {};
  const email = S.email || {};
  const shell = S.shell || {};
  const fleet = Array.isArray(S.fleet) ? S.fleet : [];

  // 1. Cover (Apple Music Replay-inspired giant year lockup + borderless 2x2 editorial stat grid)
  defs.push({
    id: '01-cover', label: '01 Cover', dur: 4.0,
    draw(ctx, W, H, p, t, isInsta) {
      const u = makeCtxTools(ctx, W, H);
      u.bgGrad('#131b35', '#06080f', t);
      u.chrome('YEAR ON DISK', 0, defs.length, isInsta);
      const a = ease(p * 1.6);
      const y0 = isInsta ? 260 : 340;
      ctx.save(); ctx.globalAlpha = a;
      u.setFont(isInsta ? 210 : 230, 900, SANS);
      u.txt(String(DATA.year), u.PAD - 10, y0, PAL.txt);
      u.setFont(28, 700, MONO);
      u.txt((DATA.name ? `${DATA.name.toUpperCase()}'S ARCHETYPE` : 'ARCHETYPE'), u.PAD, y0 + 70, PAL.lime);
      u.setFont(isInsta ? 62 : 68, 900, SANS);
      const nextY = u.wrap(E.persona.toUpperCase(), u.PAD, y0 + 145, u.CW, isInsta ? 68 : 76, PAL.txt);
      u.setFont(30, 500, SANS);
      u.wrap(E.persona_line, u.PAD, nextY + 14, u.CW, 42, PAL.dim);

      // Borderless 2x2 editorial stat grid (Apple Music Replay pattern)
      const gy = isInsta ? 790 : 1020;
      ctx.strokeStyle = 'rgba(255,255,255,0.14)'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(u.PAD, gy - 48); ctx.lineTo(W - u.PAD, gy - 48); ctx.stroke();
      const cells = [
        ['VERIFIED TOKENS', shortNum((T.tokens_verified || 0) * ease(p * 1.4)), PAL.lime, 'Local CLI + Agent logs'],
        ['EST. LIST API VALUE', usd((T.api_list_usd || 0) * ease(p * 1.4)), PAL.amber, `${T.arbitrage_multiplier || 0}x sub arbitrage`],
        [ghContribs > 0 ? 'GITHUB CONTRIBUTIONS' : 'LOCAL GIT COMMITS', fmt((ghContribs || T.git_commits || 0) * ease(p * 1.4)), PAL.cyan, ghContribs > 0 ? `${T.gh_streak || 0}d unbroken streak` : `${T.git_repos || 0} repos touched`],
        ['HUMAN PROMPTS', fmt((T.prompts_human || 0) * ease(p * 1.4)), PAL.txt, `Peak at ${hourLabel(B.peak_hour ?? 6)}`],
      ];
      cells.forEach((c, idx) => {
        const cx = u.PAD + (idx % 2) * (u.CW / 2 + 12);
        const cy = gy + Math.floor(idx / 2) * (isInsta ? 195 : 230);
        u.setFont(22, 700, MONO); u.txt(c[0], cx, cy, PAL.dim);
        u.setFont(isInsta ? 72 : 82, 900, SANS); u.txt(c[1], cx, cy + 78, c[2]);
        u.setFont(24, 500, SANS); u.txt(c[3], cx, cy + 118, PAL.dim);
      });
      ctx.restore();
    }
  });

  // 2. Compute Bill & Arbitrage
  if ((T.tokens_verified || 0) > 0 || (T.api_list_usd || 0) > 0) {
    defs.push({
      id: '02-compute-bill', label: '02 Compute Bill', dur: 4.0,
      draw(ctx, W, H, p, t, isInsta) {
        const u = makeCtxTools(ctx, W, H);
        u.bgGrad('#1a1226', '#07090f', t);
        u.chrome('API ARBITRAGE', 1, defs.length, isInsta);
        const e = ease(p * 1.5);
        const y0 = isInsta ? 205 : 270;
        u.setFont(26, 700, MONO); u.txt("THE BILL YOU DIDN'T PAY", u.PAD, y0, PAL.amber);
        u.setFont(isInsta ? 148 : 162, 900, SANS); u.txt(usd((T.api_list_usd || 0) * e), u.PAD - 6, y0 + 150, PAL.txt);
        u.setFont(34, 700, SANS);
        u.wrap(`${T.arbitrage_multiplier || 0}x return on ~${usd(T.annual_sub_usd || 4800)}/yr in flat-rate subscriptions.`, u.PAD, y0 + 218, u.CW, 46, PAL.lime);

        const cy = isInsta ? 545 : 670;
        u.card(u.PAD, cy, u.CW, isInsta ? 320 : 370, 'rgba(255,159,28,0.38)');
        u.setFont(24, 700, MONO); u.txt('VERIFIED TOKENS PROCESSED', u.PAD + 34, cy + 54, PAL.dim);
        u.setFont(isInsta ? 92 : 108, 900, SANS); u.txt(shortNum((T.tokens_verified || 0) * e), u.PAD + 34, cy + 152, PAL.txt);
        u.setFont(26, 600, MONO); u.txt(`CACHE HIT RATE: ${T.cache_hit_pct || 0}%`, u.PAD + 34, cy + 216, PAL.cyan);
        const barW = u.CW - 68;
        ctx.fillStyle = 'rgba(255,255,255,0.12)'; u.rr(u.PAD + 34, cy + 238, barW, 24, 12); ctx.fill();
        ctx.fillStyle = PAL.cyan; u.rr(u.PAD + 34, cy + 238, Math.max(24, barW * ((T.cache_hit_pct || 0) / 100) * e), 24, 12); ctx.fill();
        u.setFont(22, 500, SANS); u.txt('Honest per-model list rates (cache reads priced at 10% of base input).', u.PAD + 34, cy + (isInsta ? 298 : 326), PAL.dim);

        const ty = cy + (isInsta ? 355 : 420);
        const hasGem = (T.tokens_gemini || 0) > 0;
        const th = isInsta ? 235 : 280;
        if (hasGem) {
          const gap = 18;
          const tw = (u.CW - gap * 2) / 3;
          const stacks = [
            ['CLAUDE', shortNum((T.tokens_claude_full || 0) * e), usd((T.api_claude_usd || 0) * e) + ' API', PAL.amber, 'rgba(255,159,28,0.32)'],
            ['CODEX', shortNum((T.tokens_codex || 0) * e), usd((T.api_codex_usd || 0) * e) + ' API', PAL.cyan, 'rgba(34,225,255,0.32)'],
            ['GEMINI / NOVA', shortNum((T.tokens_gemini || 0) * e), usd((T.api_gemini_usd || 0) * e) + ' API', PAL.lime, 'rgba(196,255,61,0.32)'],
          ];
          stacks.forEach((st, idx) => {
            const sx = u.PAD + idx * (tw + gap);
            u.card(sx, ty, tw, th, st[4]);
            u.setFont(20, 700, MONO); u.txt(st[0], sx + 22, ty + 48, st[3]);
            u.setFont(isInsta ? 54 : 60, 900, SANS); u.txt(st[1], sx + 22, ty + 128, PAL.txt);
            u.setFont(21, 600, MONO); u.txt(st[2], sx + 22, ty + 182, PAL.dim);
          });
        } else {
          const tw = (u.CW - 24) / 2;
          u.card(u.PAD, ty, tw, th, 'rgba(255,159,28,0.28)');
          u.setFont(22, 700, MONO); u.txt('CLAUDE COMPUTE', u.PAD + 28, ty + 52, PAL.amber);
          u.setFont(isInsta ? 62 : 70, 900, SANS); u.txt(shortNum((T.tokens_claude_full || 0) * e), u.PAD + 28, ty + 132, PAL.txt);
          u.setFont(25, 600, MONO); u.txt(usd((T.api_claude_usd || 0) * e) + ' list API', u.PAD + 28, ty + 186, PAL.dim);

          u.card(u.PAD + tw + 24, ty, tw, th, 'rgba(34,225,255,0.28)');
          u.setFont(22, 700, MONO); u.txt('CODEX COMPUTE', u.PAD + tw + 52, ty + 52, PAL.cyan);
          u.setFont(isInsta ? 62 : 70, 900, SANS); u.txt(shortNum((T.tokens_codex || 0) * e), u.PAD + tw + 52, ty + 132, PAL.txt);
          u.setFont(25, 600, MONO); u.txt(usd((T.api_codex_usd || 0) * e) + ' list API', u.PAD + tw + 52, ty + 186, PAL.dim);
        }
      }
    });
  }

  // 3. Frontier Stack (Top Models + Synth Split)
  const topModels = (B.top_models || []).slice(0, 5);
  if (topModels.length > 0) {
    defs.push({
      id: '03-frontier-stack', label: '03 Frontier Stack', dur: 3.8,
      draw(ctx, W, H, p, t, isInsta) {
        const u = makeCtxTools(ctx, W, H);
        u.bgGrad('#0b1c2c', '#06080f', t);
        u.chrome('MODEL LEADERBOARD', 2, defs.length, isInsta);
        const e = ease(p * 1.45);
        const y0 = isInsta ? 200 : 270;
        u.setFont(26, 700, MONO); u.txt('MOST BURNED FRONTIER MODELS', u.PAD, y0, PAL.cyan);
        u.setFont(isInsta ? 68 : 78, 900, SANS); u.txt(topModels[0][0], u.PAD, y0 + 84, PAL.txt);
        u.setFont(30, 600, SANS); u.txt(`${shortNum(topModels[0][1])} tokens led your stack this year.`, u.PAD, y0 + 136, PAL.lime);

        const maxM = Math.max(1, topModels[0][1]);
        const colors = [PAL.lime, PAL.amber, PAL.cyan, '#8b7cff', PAL.rose];
        const listY = isInsta ? 425 : 530;
        const rowH = isInsta ? 116 : 142;
        topModels.forEach((m, i) => {
          const ry = listY + i * rowH;
          const frac = clamp((m[1] / maxM) * e, 0.03, 1);
          u.setFont(26, 700, MONO); u.txt(`${i + 1}. ${m[0]}`, u.PAD, ry, PAL.txt);
          u.setFont(26, 700, MONO); u.txt(shortNum(m[1]), W - u.PAD, ry, colors[i % colors.length], 'right');
          ctx.fillStyle = 'rgba(255,255,255,0.1)'; u.rr(u.PAD, ry + 18, u.CW, 26, 13); ctx.fill();
          ctx.fillStyle = colors[i % colors.length]; u.rr(u.PAD, ry + 18, Math.max(24, u.CW * frac), 26, 13); ctx.fill();
        });

        // Synth split strip at bottom
        const synths = Object.entries(B.prompts_by_synth || {});
        if (synths.length) {
          const pcts = pctSplit(synths.map(s => s[1]));
          const sy = isInsta ? 1010 : 1290;
          u.card(u.PAD, sy, u.CW, 212, 'rgba(255,255,255,0.16)');
          u.setFont(21, 700, MONO); u.txt('HUMAN PROMPTS BY SYNTH', u.PAD + 30, sy + 44, PAL.dim);
          const colW = (u.CW - 60) / synths.length;
          synths.forEach((s, idx) => {
            const sx = u.PAD + 30 + idx * colW;
            u.setFont(48, 900, SANS); u.txt(`${pcts[idx]}%`, sx, sy + 112, colors[idx % colors.length]);
            u.setFont(21, 700, SANS); u.txt(s[0], sx, sy + 150, PAL.txt);
            u.setFont(19, 600, MONO); u.txt(`${fmt(s[1])} prompts`, sx, sy + 182, PAL.dim);
          });
        }
      }
    });
  }

  // 4. 24-Hour Clock & Dawn Peak
  const hrs = B.by_hour_prompts || [];
  if (hrs.some(v => v > 0)) {
    defs.push({
      id: '04-clock', label: '04 Dawn Clock', dur: 3.8,
      draw(ctx, W, H, p, t, isInsta) {
        const u = makeCtxTools(ctx, W, H);
        u.bgGrad('#221308', '#06080f', t);
        u.chrome('DAILY RHYTHM', 3, defs.length, isInsta);
        const e = ease(p * 1.45);
        const y0 = isInsta ? 205 : 275;
        u.setFont(26, 700, MONO); u.txt('YOUR PEAK SHIPPING HOUR', u.PAD, y0, PAL.amber);
        u.setFont(isInsta ? 148 : 168, 900, SANS); u.txt(hourLabel(B.peak_hour ?? 6), u.PAD - 6, y0 + 150, PAL.txt);
        u.setFont(34, 700, SANS); u.txt(`${B.dawn_share_pct || 0}% of all prompts fired between 4 AM and 8 AM.`, u.PAD, y0 + 216, PAL.amber);

        const cy = isInsta ? 480 : 600;
        const ch = isInsta ? 460 : 540;
        u.card(u.PAD, cy, u.CW, ch, 'rgba(255,159,28,0.34)');
        u.setFont(22, 700, MONO); u.txt('24-HOUR PROMPT DISTRIBUTION', u.PAD + 32, cy + 50, PAL.txt);
        const maxH = Math.max(1, ...hrs);
        const bw = (u.CW - 64) / 24;
        const baseLine = cy + ch - 70;
        const maxBarH = ch - 165;
        hrs.forEach((v, h) => {
          const bh = Math.max(8, (v / maxH) * maxBarH * e);
          ctx.fillStyle = h === (B.peak_hour ?? 6) ? PAL.lime : (h >= 4 && h <= 7 ? PAL.amber : 'rgba(34,225,255,0.62)');
          u.rr(u.PAD + 32 + h * bw + 3, baseLine - bh, bw - 6, bh, 5); ctx.fill();
          if (h % 3 === 0) {
            u.setFont(20, 600, MONO);
            const lbl = h === 0 ? '12a' : h < 12 ? `${h}a` : h === 12 ? '12p' : `${h - 12}p`;
            u.txt(lbl, u.PAD + 32 + h * bw + bw / 2, baseLine + 36, PAL.dim, 'center');
          }
        });

        const ty = cy + ch + 32;
        const tw = (u.CW - 24) / 2;
        u.card(u.PAD, ty, tw, 210, 'rgba(196,255,61,0.28)');
        u.setFont(21, 700, MONO); u.txt('BUSIEST DAY', u.PAD + 28, ty + 48, PAL.dim);
        u.setFont(54, 900, SANS); u.txt(String(B.busiest_day || 'Sunday').toUpperCase(), u.PAD + 28, ty + 122, PAL.lime);
        u.setFont(23, 600, MONO); u.txt(`${B.weekend_share_pct || 0}% weekend share`, u.PAD + 28, ty + 168, PAL.dim);

        u.card(u.PAD + tw + 24, ty, tw, 210, 'rgba(34,225,255,0.28)');
        u.setFont(21, 700, MONO); u.txt('FROM PHONE', u.PAD + tw + 52, ty + 48, PAL.dim);
        u.setFont(54, 900, SANS); u.txt(fmt(T.prompts_mobile || 0), u.PAD + tw + 52, ty + 122, PAL.cyan);
        u.setFont(23, 600, MONO); u.txt(`${T.prompt_streak || 0}d active streak`, u.PAD + tw + 52, ty + 168, PAL.dim);
      }
    });
  }

  // 5. GitHub 52-Week Contribution Matrix
  if (ghContribs > 0) {
    defs.push({
      id: '05-github', label: '05 GitHub Matrix', dur: 4.0,
      draw(ctx, W, H, p, t, isInsta) {
        const u = makeCtxTools(ctx, W, H);
        u.bgGrad('#08201b', '#06080f', t);
        u.chrome('GITHUB 2026', 4, defs.length, isInsta);
        const e = ease(p * 1.45);
        const y0 = isInsta ? 200 : 270;
        u.setFont(26, 700, MONO); u.txt('LIVE GITHUB CONTRIBUTION MATRIX', u.PAD, y0, PAL.lime);
        u.setFont(isInsta ? 148 : 168, 900, SANS); u.txt(fmt(ghContribs * e), u.PAD - 6, y0 + 150, PAL.txt);
        u.setFont(34, 700, SANS); u.txt(`contributions across ${fmt(T.gh_active_days || 0)} active days.`, u.PAD, y0 + 214, PAL.lime);

        const cy = isInsta ? 470 : 590;
        const ch = isInsta ? 320 : 370;
        u.card(u.PAD, cy, u.CW, ch, 'rgba(196,255,61,0.34)');
        u.setFont(22, 700, MONO); u.txt('52-WEEK DAILY MATRIX', u.PAD + 30, cy + 48, PAL.txt);
        u.txt(`PEAK: ${fmt(T.gh_peak_day_count || 0)} / DAY`, W - u.PAD - 30, cy + 48, PAL.amber, 'right');

        const cal = Array.isArray(S.github_calendar) ? S.github_calendar : [];
        const cols = 52;
        const step = (u.CW - 60) / cols;
        const cell = step - 3;
        const startY = cy + 84;
        const maxDay = Math.max(1, ...cal.map(d => d.contributionCount || d.count || 0));
        for (let i = 0; i < Math.min(364, cal.length || 364); i++) {
          const w = Math.floor(i / 7), d = i % 7;
          const cnt = cal[i] ? (cal[i].contributionCount || cal[i].count || 0) : 0;
          const reveal = (w / cols) <= e;
          const ratio = cnt / Math.max(1, maxDay * 0.25);
          ctx.fillStyle = !reveal ? 'rgba(255,255,255,0.04)' :
            cnt === 0 ? 'rgba(255,255,255,0.08)' :
            ratio > 2.2 ? PAL.amber : ratio > 1.0 ? PAL.lime : ratio > 0.35 ? '#4fd96c' : '#1c6b42';
          u.rr(u.PAD + 30 + w * step, startY + d * (cell + 6), cell, cell, 3); ctx.fill();
        }
        u.setFont(20, 600, MONO);
        u.txt(`PEAK DAY: ${T.gh_peak_day_date || 'N/A'}`, u.PAD + 30, cy + ch - 28, PAL.dim);
        u.txt(`${fmt(T.gh_owned_repos || 0)} OWNED REPOS`, W - u.PAD - 30, cy + ch - 28, PAL.dim, 'right');

        const ty = cy + ch + 30;
        const tw = (u.CW - 24) / 2;
        const mergeRate = T.gh_prs_authored ? Math.round(((T.gh_prs_merged || 0) / T.gh_prs_authored) * 100) : 0;
        u.card(u.PAD, ty, tw, isInsta ? 205 : 230, 'rgba(34,225,255,0.28)');
        u.setFont(21, 700, MONO); u.txt('PRS MERGED', u.PAD + 28, ty + 48, PAL.dim);
        u.setFont(62, 900, SANS); u.txt(fmt((T.gh_prs_merged || 0) * e), u.PAD + 28, ty + 124, PAL.cyan);
        u.setFont(22, 600, MONO); u.txt(`${mergeRate}% of ${fmt(T.gh_prs_authored || 0)} authored`, u.PAD + 28, ty + 168, PAL.dim);

        u.card(u.PAD + tw + 24, ty, tw, isInsta ? 205 : 230, 'rgba(196,255,61,0.28)');
        u.setFont(21, 700, MONO); u.txt('LONGEST STREAK', u.PAD + tw + 52, ty + 48, PAL.dim);
        u.setFont(62, 900, SANS); u.txt(`${fmt((T.gh_streak || 0) * e)}d`, u.PAD + tw + 52, ty + 124, PAL.lime);
        u.setFont(22, 600, MONO); u.txt('Unbroken shipping run', u.PAD + tw + 52, ty + 168, PAL.dim);

        if (!isInsta) {
          const ty2 = ty + 254;
          u.card(u.PAD, ty2, u.CW, 210, 'rgba(255,159,28,0.28)');
          u.setFont(21, 700, MONO); u.txt('LOCAL GIT LINES OF CODE', u.PAD + 30, ty2 + 48, PAL.dim);
          u.setFont(68, 900, SANS); u.txt(`+${shortNum(T.git_lines_added || 0)} / -${shortNum(T.git_lines_deleted || 0)}`, u.PAD + 30, ty2 + 128, PAL.amber);
          u.setFont(23, 600, MONO); u.txt(`${fmt(T.git_commits || 0)} SHA-deduped commits across ${fmt(T.git_repos || 0)} repos`, u.PAD + 30, ty2 + 174, PAL.dim);
        }
      }
    });
  }

  // 6. Shell Leverage + Local Git LOC
  defs.push({
    id: '06-leverage', label: '06 Leverage', dur: 3.8,
    draw(ctx, W, H, p, t, isInsta) {
      const u = makeCtxTools(ctx, W, H);
      u.bgGrad('#141029', '#06080f', t);
      u.chrome('MACHINE LEVERAGE', 5, defs.length, isInsta);
      const e = ease(p * 1.45);
      const y0 = isInsta ? 205 : 275;
      u.setFont(26, 700, MONO); u.txt('AGENT-TO-HUMAN SHELL RATIO', u.PAD, y0, PAL.cyan);
      u.setFont(isInsta ? 156 : 176, 900, SANS); u.txt(`${((T.leverage_ratio || 0) * e).toFixed(1)}x`, u.PAD - 6, y0 + 156, PAL.txt);
      u.setFont(33, 700, SANS);
      u.wrap(`Your agents ran ${fmt(T.shell_commands || 0)} shell commands while you typed ${fmt(T.human_shell_commands || 0)} by hand.`, u.PAD, y0 + 220, u.CW, 45, PAL.cyan);

      const cy = isInsta ? 545 : 675;
      u.card(u.PAD, cy, u.CW, isInsta ? 275 : 320, 'rgba(255,159,28,0.34)');
      u.setFont(22, 700, MONO); u.txt('LOCAL GIT DIFF VOLUME', u.PAD + 32, cy + 50, PAL.amber);
      u.setFont(isInsta ? 72 : 84, 900, SANS);
      u.txt(`+${shortNum((T.git_lines_added || 0) * e)} / -${shortNum((T.git_lines_deleted || 0) * e)}`, u.PAD + 32, cy + 140, PAL.txt);
      u.setFont(26, 600, MONO);
      u.txt(`NET +${shortNum(T.git_lines_net || 0)} LOC · ${fmt(T.git_commits || 0)} COMMITS · ${fmt(T.git_repos || 0)} REPOS`, u.PAD + 32, cy + 206, PAL.dim);

      const ty = cy + (isInsta ? 305 : 365);
      const tw = (u.CW - 24) / 2;
      u.card(u.PAD, ty, tw, 220, 'rgba(255,255,255,0.16)');
      u.setFont(21, 700, MONO); u.txt('TOOL CALLS & EDITS', u.PAD + 28, ty + 48, PAL.dim);
      u.setFont(58, 900, SANS); u.txt(shortNum((T.claude_tool_calls || T.dynamic_tools || 0) * e), u.PAD + 28, ty + 124, PAL.lime);
      u.setFont(22, 600, MONO); u.txt(`${fmt(T.file_edits || 0)} file edits in T3`, u.PAD + 28, ty + 170, PAL.dim);

      u.card(u.PAD + tw + 24, ty, tw, 220, 'rgba(255,61,129,0.28)');
      u.setFont(21, 700, MONO); u.txt('DANGER COMMANDS', u.PAD + tw + 52, ty + 48, PAL.dim);
      u.setFont(58, 900, SANS); u.txt(`${shell.sudo_count || 0} sudo`, u.PAD + tw + 52, ty + 124, PAL.rose);
      u.setFont(22, 600, MONO); u.txt(`${shell.rm_rf_count || 0} rm -rf · ${shell.typo_count || 0} typos`, u.PAD + tw + 52, ty + 170, PAL.dim);
    }
  });

  // 7. Humans vs. AI Communication (Texts + Emails + AI Fleet)
  defs.push({
    id: '07-humans-vs-ai', label: '07 Humans vs AI', dur: 4.2,
    draw(ctx, W, H, p, t, isInsta) {
      const u = makeCtxTools(ctx, W, H);
      u.bgGrad('#141029', '#07090f', t);
      u.chrome('HUMANS VS. AI', 6, defs.length, isInsta);
      const e = ease(p * 1.45);
      const y0 = isInsta ? 196 : 268;
      const humanPrompts = T.prompts_human || 0;
      const a2a = T.prompts_agent_to_agent || 0;
      const wordsYou = T.words_you || 0;
      const wordsBack = T.words_back_est || 0;
      const amp = wordsYou > 0 ? Math.round(wordsBack / wordsYou) : 0;

      if (imsg.present || email.present) {
        const txtSent = imsg.sent_count || 0;
        const txtRecv = imsg.received_count || 0;
        const emSent = email.sent_count || 0;
        const emRecv = email.received_count || 0;
        const humanTotal = txtSent + txtRecv + emSent + emRecv;
        const aiVsEmail = emSent > 0 ? (humanPrompts / emSent).toFixed(1) : '0';

        u.setFont(25, 700, MONO); u.txt('TEXTS, EMAILS & AI · FULL COMMS', u.PAD, y0, PAL.rose);
        u.setFont(isInsta ? 136 : 154, 900, SANS); u.txt(fmt(humanTotal * e), u.PAD - 6, y0 + 144, PAL.txt);
        u.setFont(32, 700, SANS);
        const subLine = emSent > 0
          ? `texts & emails crossed your life. You sent ${aiVsEmail}x more AI prompts than emails.`
          : `texts & messages exchanged with humans across ${DATA.year}.`;
        u.wrap(subLine, u.PAD, y0 + 206, u.CW, 43, PAL.rose);

        // 3 stacked channel ledger cards: TEXTS | EMAILS | AI FLEET
        const startY = isInsta ? 500 : 620;
        const rowH = isInsta ? 215 : 265;
        const gap = isInsta ? 22 : 28;
        const rows = [
          {
            tag: `TEXTS (IMESSAGE / SMS)${imsg.unique_threads ? ' · ' + fmt(imsg.unique_threads) + ' THREADS' : ''}`,
            leftLbl: 'SENT', leftVal: fmt(txtSent * e),
            rightLbl: 'RECEIVED', rightVal: fmt(txtRecv * e),
            col: PAL.cyan, stroke: 'rgba(34,225,255,0.34)'
          },
          {
            tag: `EMAILS${email.accounts_count ? ' · ' + email.accounts_count + ' ACCOUNTS' : ''}`,
            leftLbl: 'SENT', leftVal: fmt(emSent * e),
            rightLbl: 'RECEIVED', rightVal: fmt(emRecv * e),
            col: PAL.amber, stroke: 'rgba(255,159,28,0.34)'
          },
          {
            tag: `AI FLEET · ${fmt(amp)}X WORD AMPLIFICATION`,
            leftLbl: 'PROMPTS SENT', leftVal: fmt(humanPrompts * e),
            rightLbl: 'AGENT-TO-AGENT', rightVal: fmt(a2a * e),
            col: PAL.lime, stroke: 'rgba(196,255,61,0.34)'
          },
        ];
        rows.forEach((r, idx) => {
          const ry = startY + idx * (rowH + gap);
          u.card(u.PAD, ry, u.CW, rowH, r.stroke);
          u.setFont(20, 700, MONO); u.txt(r.tag, u.PAD + 30, ry + 44, r.col);
          const midX = u.PAD + u.CW / 2 + 12;
          // Left col (Sent)
          u.setFont(19, 600, MONO); u.txt(r.leftLbl, u.PAD + 30, ry + 84, PAL.dim);
          u.setFont(isInsta ? 62 : 72, 900, SANS); u.txt(r.leftVal, u.PAD + 30, ry + (isInsta ? 156 : 172), PAL.txt);
          // Divider
          ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.moveTo(midX - 24, ry + 66); ctx.lineTo(midX - 24, ry + rowH - 28); ctx.stroke();
          // Right col (Received)
          u.setFont(19, 600, MONO); u.txt(r.rightLbl, midX, ry + 84, PAL.dim);
          u.setFont(isInsta ? 62 : 72, 900, SANS); u.txt(r.rightVal, midX, ry + (isInsta ? 156 : 172), r.col);
        });
      } else {
        const a2aRatio = humanPrompts > 0 ? (a2a / humanPrompts).toFixed(2) : '0';
        u.setFont(26, 700, MONO); u.txt('HUMAN-TO-AI VS. AGENT-TO-AGENT', u.PAD, y0, PAL.rose);
        u.setFont(isInsta ? 140 : 158, 900, SANS); u.txt(fmt(a2a * e), u.PAD - 6, y0 + 150, PAL.txt);
        u.setFont(33, 700, SANS);
        u.wrap(`agent-to-agent messages vs ${fmt(humanPrompts)} human prompts (${a2aRatio}x). Your fleet talked to itself more than you did.`, u.PAD, y0 + 214, u.CW, 44, PAL.rose);

        const cy = isInsta ? 535 : 665;
        u.card(u.PAD, cy, u.CW, isInsta ? 290 : 340, 'rgba(196,255,61,0.34)');
        u.setFont(22, 700, MONO); u.txt('WORD AMPLIFICATION RATIO', u.PAD + 32, cy + 50, PAL.dim);
        u.setFont(isInsta ? 92 : 108, 900, SANS); u.txt(`${fmt(amp * e)}x BACK`, u.PAD + 32, cy + 148, PAL.lime);
        u.setFont(27, 600, SANS);
        u.wrap(`You typed ${shortNum(wordsYou)} words into AI. Your frontier fleet returned ${shortNum(wordsBack)} words of code, reasoning, and prose.`, u.PAD + 32, cy + 206, u.CW - 64, 38, PAL.txt);

        const ty = cy + (isInsta ? 320 : 380);
        const tw = (u.CW - 24) / 2;
        const webAi = browser.web_ai_visits || 0;
        const localRatio = webAi > 0 ? (humanPrompts / webAi).toFixed(1) : '0';
        u.card(u.PAD, ty, tw, 215, 'rgba(34,225,255,0.30)');
        u.setFont(21, 700, MONO); u.txt('LOCAL CLI VS. WEB AI', u.PAD + 28, ty + 48, PAL.dim);
        u.setFont(58, 900, SANS); u.txt(`${localRatio}x`, u.PAD + 28, ty + 124, PAL.cyan);
        u.setFont(22, 600, MONO); u.txt(`${fmt(webAi)} web visits / ${shortNum(browser.total_visits || 0)} total`, u.PAD + 28, ty + 168, PAL.dim);

        u.card(u.PAD + tw + 24, ty, tw, 215, 'rgba(255,159,28,0.30)');
        u.setFont(21, 700, MONO); u.txt('DIRECT HUMAN PROMPTS', u.PAD + tw + 52, ty + 48, PAL.dim);
        u.setFont(58, 900, SANS); u.txt(fmt(humanPrompts * e), u.PAD + tw + 52, ty + 124, PAL.amber);
        u.setFont(22, 600, MONO); u.txt(`${fmt(T.prompts_mobile || 0)} fired from mobile`, u.PAD + tw + 52, ty + 168, PAL.dim);
      }
    }
  });

  // 8. Fleet, Vault & Voice
  defs.push({
    id: '08-fleet-voice', label: '08 Fleet & Voice', dur: 3.8,
    draw(ctx, W, H, p, t, isInsta) {
      const u = makeCtxTools(ctx, W, H);
      u.bgGrad('#1a1026', '#06080f', t);
      u.chrome('FLEET & VOICE', 7, defs.length, isInsta);
      const e = ease(p * 1.45);
      const y0 = isInsta ? 200 : 270;
      u.setFont(26, 700, MONO); u.txt('MULTI-MACHINE ORCHESTRATION', u.PAD, y0, PAL.lime);
      u.setFont(isInsta ? 132 : 148, 900, SANS); u.txt(fmt((T.subagents_spawned || T.t3_threads || 0) * e), u.PAD - 6, y0 + 144, PAL.txt);
      u.setFont(34, 700, SANS);
      u.txt(`subagents spawned across ${fleet.length || 1} linked machines.`, u.PAD, y0 + 206, PAL.lime);

      const cy = isInsta ? 460 : 570;
      const tw = (u.CW - 24) / 2;
      u.card(u.PAD, cy, tw, 200, 'rgba(196,255,61,0.28)');
      u.setFont(21, 700, MONO); u.txt('MEMORY VAULT', u.PAD + 28, cy + 46, PAL.dim);
      u.setFont(58, 900, SANS); u.txt(fmt((T.vault_total_records || 0) * e), u.PAD + 28, cy + 118, PAL.txt);
      u.setFont(22, 600, MONO); u.txt('Markdown records on disk', u.PAD + 28, cy + 162, PAL.dim);

      u.card(u.PAD + tw + 24, cy, tw, 200, 'rgba(255,159,28,0.28)');
      u.setFont(21, 700, MONO); u.txt('TASKS & HOURS', u.PAD + tw + 52, cy + 46, PAL.dim);
      u.setFont(58, 900, SANS); u.txt(T.sunsama_tasks ? `${T.sunsama_tasks}+` : fmt(T.t3_threads || 0), u.PAD + tw + 52, cy + 118, PAL.amber);
      u.setFont(22, 600, MONO); u.txt(T.sunsama_hours ? `${T.sunsama_hours}h tracked` : 'Agent threads', u.PAD + tw + 52, cy + 162, PAL.dim);

      const qy = cy + 230;
      u.card(u.PAD, qy, u.CW, isInsta ? 260 : 310, 'rgba(255,61,129,0.34)');
      u.setFont(22, 700, MONO); u.txt(`CAUGHT AT ${E.quote_time || 'DAWN'}`, u.PAD + 32, qy + 52, PAL.rose);
      u.setFont(isInsta ? 42 : 48, 800, SANS);
      u.wrap(`"${E.quote_text || E.one_line}"`, u.PAD + 32, qy + 120, u.CW - 64, isInsta ? 54 : 60, PAL.txt);

      const py = qy + (isInsta ? 290 : 345);
      const cp = (B.catchphrases || [])[0];
      u.setFont(22, 700, MONO); u.txt('HOW YOU TALK TO MACHINES', u.PAD, py, PAL.dim);
      u.setFont(30, 700, MONO);
      u.txt(`${fmt(T.please || 0)} PLEASE   ·   ${fmt(T.thanks || 0)} THANKS   ·   ${fmt(T.lols || 0)} LOLS`, u.PAD, py + 48, PAL.cyan);
      if (cp) {
        u.setFont(26, 600, SANS);
        u.txt(`Top catchphrase: "${cp[0]}" (${fmt(cp[1])}x)`, u.PAD, py + 96, PAL.txt);
      }
    }
  });

  // 9. Thermal Receipt (Finale + Duolingo provenance stamp)
  defs.push({
    id: '09-receipt', label: '09 Receipt', dur: 5.0,
    draw(ctx, W, H, p, t, isInsta) {
      const u = makeCtxTools(ctx, W, H);
      u.bgGrad('#0f1428', '#150d20', t);
      const x = isInsta ? 112 : 122;
      const rw = W - x * 2;
      const y0 = isInsta ? 128 : 270;
      const rh = isInsta ? 1015 : 1145;
      const pad = 48;

      ctx.fillStyle = 'rgba(0,0,0,0.48)'; ctx.fillRect(x + 14, y0 + 22, rw, rh);
      ctx.fillStyle = PAL.paper; ctx.fillRect(x, y0, rw, rh);

      // Serrated teeth top & bottom
      const teeth = Math.round(rw / 28);
      const tw = rw / teeth;
      for (let i = 0; i < teeth; i++) {
        ctx.beginPath();
        ctx.moveTo(x + i * tw, y0); ctx.lineTo(x + (i + 0.5) * tw, y0 - 14); ctx.lineTo(x + (i + 1) * tw, y0);
        ctx.fill();
        ctx.beginPath();
        ctx.moveTo(x + i * tw, y0 + rh); ctx.lineTo(x + (i + 0.5) * tw, y0 + rh + 14); ctx.lineTo(x + (i + 1) * tw, y0 + rh);
        ctx.fill();
      }

      let y = y0 + 82;
      const dash = () => {
        ctx.strokeStyle = PAL.ink; ctx.lineWidth = 2.5; ctx.setLineDash([8, 6]);
        ctx.beginPath(); ctx.moveTo(x + pad, y); ctx.lineTo(x + rw - pad, y); ctx.stroke();
        ctx.setLineDash([]); y += 44;
      };
      u.setFont(46, 900, SANS); u.txt(`${(DATA.name || 'MY').toUpperCase()} ON DISK ${DATA.year}`, x + rw / 2, y, PAL.ink, 'center'); y += 36;
      u.setFont(21, 600, MONO); u.txt('LOCAL-FIRST TELEMETRY RECEIPT', x + rw / 2, y, '#4a453c', 'center'); y += 32; dash();

      const rows = [
        ['VERIFIED TOKENS', shortNum(T.tokens_verified || 0)],
        ['EST. API VALUE', `${usd(T.api_list_usd || 0)} (${T.arbitrage_multiplier || 0}X)`],
        ['DIRECT PROMPTS', fmt(T.prompts_human || 0)],
        [ghContribs > 0 ? 'GITHUB CONTRIBS' : 'LOCAL COMMITS', ghContribs > 0 ? `${fmt(ghContribs)} (${T.gh_streak || 0}D)` : fmt(T.git_commits || 0)],
        ['LOCAL GIT LOC', `+${shortNum(T.git_lines_added || 0)} / -${shortNum(T.git_lines_deleted || 0)}`],
        ['SHELL LEVERAGE', `${T.leverage_ratio || 0}X AGENT`],
        [imsg.present ? 'TEXTS OUT / IN' : 'MERGED PRS', imsg.present ? `${shortNum(imsg.sent_count || 0)} / ${shortNum(imsg.received_count || 0)}` : fmt(T.gh_prs_merged || 0)],
        [email.present ? `EMAILS (${email.accounts_count || 1} ACCTS)` : 'BROWSER VISITS', email.present ? `${shortNum(email.sent_count || 0)} / ${shortNum(email.received_count || 0)}` : `${fmt(browser.total_visits || 0)} (${fmt(browser.web_ai_visits || 0)} AI)`],
      ];
      rows.forEach(r => {
        u.setFont(24, 600, MONO); u.txt(r[0], x + pad, y, PAL.ink);
        u.setFont(24, 800, MONO); u.txt(r[1], x + rw - pad, y, PAL.ink, 'right');
        y += isInsta ? 48 : 54;
      });
      y -= 4; dash();

      u.setFont(20, 700, MONO); u.txt('ARCHETYPE', x + pad, y, '#595349'); y += 44;
      u.setFont(38, 900, SANS); u.txt(E.persona.toUpperCase(), x + pad, y, PAL.ink); y += 48; dash();

      // Deterministic barcode
      let s = 1337;
      const rn = () => (s = (s * 9301 + 49297) % 233280) / 233280;
      for (let bx = x + pad; bx < x + rw - pad - 4;) {
        const bw = 2 + Math.floor(rn() * 6);
        ctx.fillStyle = PAL.ink; ctx.fillRect(bx, y - 10, bw, 68);
        bx += bw + 2 + Math.floor(rn() * 5);
      }
      y += 90;
      u.setFont(21, 700, MONO); u.txt('YEARONDISK.COM · 100% LOCAL · ZERO UPLOADS', x + rw / 2, y, PAL.ink, 'center');

      // Provenance stamp directly beneath floating card (Duolingo ref)
      u.setFont(21, 600, MONO);
      u.txt(`VERIFIED ON DISK THROUGH ${genDate()}`, W / 2, y0 + rh + 66, PAL.dim, 'center');
    }
  });

  return defs;
}

let SLIDES = buildSlideDefs();

// Offline procedural Web Audio synth beat (zero audio files)
class SynthBeat {
  constructor() { this.ctx = null; this.dest = null; this.timer = null; this.step = 0; this.on = false; }
  init() {
    if (this.ctx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    this.ctx = new AC();
    this.master = this.ctx.createGain();
    this.master.gain.value = 0.24;
    this.master.connect(this.ctx.destination);
    this.dest = this.ctx.createMediaStreamDestination();
    this.master.connect(this.dest);
  }
  start() {
    this.init(); if (!this.ctx || this.on) return;
    this.ctx.resume(); this.on = true;
    const notes = [110, 110, 146.83, 130.81, 110, 110, 164.81, 146.83];
    const tick = () => {
      if (!this.on) return;
      const now = this.ctx.currentTime;
      const s = this.step++;
      if (s % 4 === 0) {
        const o = this.ctx.createOscillator(), g = this.ctx.createGain();
        o.frequency.setValueAtTime(130, now); o.frequency.exponentialRampToValueAtTime(38, now + 0.14);
        g.gain.setValueAtTime(0.42, now); g.gain.exponentialRampToValueAtTime(0.001, now + 0.16);
        o.connect(g); g.connect(this.master); o.start(now); o.stop(now + 0.17);
      }
      if (s % 2 === 0) {
        const o = this.ctx.createOscillator(), g = this.ctx.createGain();
        o.type = 'triangle';
        o.frequency.setValueAtTime(notes[Math.floor(s / 2) % notes.length], now);
        g.gain.setValueAtTime(0.14, now); g.gain.exponentialRampToValueAtTime(0.001, now + 0.22);
        o.connect(g); g.connect(this.master); o.start(now); o.stop(now + 0.24);
      }
    };
    tick();
    this.timer = setInterval(tick, 140);
  }
  stop() { this.on = false; if (this.timer) { clearInterval(this.timer); this.timer = null; } }
}
const synth = new SynthBeat();

// Stage Player State
let stageMode = 'story'; // 'story' | 'insta' | 'receipt'
let slideIdx = 0;
let slideStart = performance.now() - 2600;
let paused = false;
let recording = false;

const stageCanvas = $('stageCanvas');
const stageCtx = stageCanvas.getContext('2d');

function setStageMode(mode) {
  stageMode = mode;
  const idxMap = { story: 0, insta: 1, receipt: 2 };
  const pill = $('switcherPill');
  if (pill) pill.style.transform = `translateX(${(idxMap[mode] || 0) * 100}%)`;
  document.querySelectorAll('.switcher button').forEach(b => {
    b.setAttribute('aria-selected', String(b.dataset.mode === mode));
  });
  const frame = $('stageFrame');
  frame.className = 'stage-frame mode-' + mode;
  if (mode === 'story') {
    stageCanvas.width = 1080; stageCanvas.height = 1920;
    $('stageProg').classList.remove('hide');
  } else {
    stageCanvas.width = 1080; stageCanvas.height = 1350;
    if (mode === 'receipt') {
      slideIdx = SLIDES.length - 1;
      $('stageProg').classList.add('hide');
    } else {
      $('stageProg').classList.remove('hide');
    }
  }
  slideStart = performance.now();
  drawStage(performance.now());
}

function rebuildProg() {
  const prog = $('stageProg');
  prog.textContent = '';
  SLIDES.forEach((_, i) => {
    const el = document.createElement('i');
    const b = document.createElement('b');
    el.appendChild(b);
    el.onclick = () => { slideIdx = i; slideStart = performance.now(); drawStage(performance.now()); };
    prog.appendChild(el);
  });
}

function drawStage(now) {
  const slide = SLIDES[slideIdx] || SLIDES[0];
  const isInsta = stageMode !== 'story';
  const durMs = (slide.dur || 4) * 1000;
  let elapsed = paused || isInsta ? durMs : (now - slideStart);
  if (!paused && !isInsta && elapsed >= durMs) {
    slideIdx = (slideIdx + 1) % SLIDES.length;
    slideStart = now;
    elapsed = 0;
  }
  const p = isInsta ? 1 : clamp(elapsed / durMs, 0, 1);
  SLIDES[slideIdx].draw(stageCtx, stageCanvas.width, stageCanvas.height, p, now / 1000, isInsta);

  const bars = $('stageProg').querySelectorAll('b');
  bars.forEach((b, i) => {
    b.style.transform = `scaleX(${i < slideIdx ? 1 : i > slideIdx ? 0 : p})`;
  });
  $('stageCounter').textContent = `${String(slideIdx + 1).padStart(2, '0')} / ${String(SLIDES.length).padStart(2, '0')} · ${SLIDES[slideIdx].label}`;
}

function tick(now) {
  if (!document.body.classList.contains('render-mode')) {
    drawStage(now);
    requestAnimationFrame(tick);
  }
}

function buildCaptionText() {
  const imsg = S.imessage || {};
  const email = S.email || {};
  const lines = [
    `${DATA.name ? DATA.name + "'s " : "My "}Year on Disk ${DATA.year}: ${E.persona}`,
    '',
    `-> ${shortNum(T.tokens_verified || 0)} verified tokens processed locally`,
    `-> ${usd(T.api_list_usd || 0)} est. list API value (${T.arbitrage_multiplier || 0}x subscription arbitrage)`,
    T.gh_contributions ? `-> ${fmt(T.gh_contributions)} GitHub contributions (${T.gh_streak || 0}-day streak, ${fmt(T.gh_prs_merged || 0)} merged PRs)` : `-> ${fmt(T.git_commits || 0)} local Git commits across ${fmt(T.git_repos || 0)} repos`,
    T.git_lines_added ? `-> +${shortNum(T.git_lines_added)} / -${shortNum(T.git_lines_deleted || 0)} local Git LOC` : null,
    imsg.present ? `-> Texts: ${fmt(imsg.sent_count || 0)} sent / ${fmt(imsg.received_count || 0)} received` : null,
    email.present ? `-> Emails (${email.accounts_count || 1} accounts): ${fmt(email.sent_count || 0)} sent / ${fmt(email.received_count || 0)} received` : null,
    T.leverage_ratio ? `-> ${T.leverage_ratio}x agent-to-human shell leverage (${fmt(T.shell_commands || 0)} agent cmds)` : null,
    `-> Peak hour: ${hourLabel(B.peak_hour ?? 6)} (${B.dawn_share_pct || 0}% before 8 AM)`,
    '',
    'Mined 100% offline from local disk logs. Zero uploads, zero OAuth.',
    'Run yours at yearondisk.com',
  ].filter(v => v !== null);
  return lines.join('\n');
}

function renderSiteContent() {
  SLIDES = buildSlideDefs();
  if (slideIdx >= SLIDES.length) slideIdx = 0;
  rebuildProg();

  $('navBrand').textContent = DATA.name ? `${DATA.name} · Year on Disk` : 'Year on Disk';
  $('navYear').textContent = String(DATA.year);
  $('heroBadge').textContent = `YEAR ON DISK · ${DATA.year}`;
  $('heroOwner').textContent = DATA.name ? `${DATA.name.toUpperCase()} · LOCAL TELEMETRY` : 'LOCAL TELEMETRY';
  $('heroTitle').textContent = E.persona;
  $('heroLead').textContent = `${E.persona_line} ${E.one_line}`;

  const prov = $('provenanceLine');
  prov.textContent = '';
  const s1 = document.createElement('span'); s1.textContent = `Verified on disk through ${genDate()}`;
  const s2 = document.createElement('strong'); s2.textContent = '100% local · Zero uploads';
  prov.append(s1, document.createTextNode(' · '), s2);
  $('footStamp').textContent = `Generated locally ${genDate()}`;

  // 1. Amplitude 4-card KPI Strip
  const kpiData = [
    { val: shortNum(T.tokens_verified || 0), cls: 'c-ink', label: 'Verified tokens', note: `${T.cache_hit_pct || 0}% prompt cache hit rate` },
    { val: usd(T.api_list_usd || 0), cls: 'c-amber', label: 'Est. list API value', note: `${T.arbitrage_multiplier || 0}x vs ~${usd(T.annual_sub_usd || 4800)}/yr subs` },
    { val: fmt(T.gh_contributions || T.git_commits || 0), cls: 'c-teal', label: T.gh_contributions ? 'GitHub contributions' : 'Local Git commits', note: T.gh_contributions ? `${T.gh_streak || 0}d streak · ${fmt(T.gh_prs_merged || 0)} merged PRs` : `${fmt(T.git_repos || 0)} active repos` },
    { val: `+${shortNum(T.git_lines_added || 0)}`, cls: 'c-blue', label: 'Local Git lines added', note: `-${shortNum(T.git_lines_deleted || 0)} deleted · ${fmt(T.git_commits || 0)} commits` },
  ];
  const kpiStrip = $('kpiStrip');
  kpiStrip.textContent = '';
  kpiData.forEach(k => {
    const card = document.createElement('div'); card.className = 'kpi-card';
    const v = document.createElement('div'); v.className = 'kpi-val ' + k.cls; v.textContent = k.val;
    const l = document.createElement('div'); l.className = 'kpi-label'; l.textContent = k.label;
    const n = document.createElement('div'); n.className = 'kpi-note'; n.textContent = k.note;
    card.append(v, l, n); kpiStrip.appendChild(card);
  });

  // 2. Paired Compute Hero + Ranked Models Table (Amplitude pattern)
  const ch = $('computeHeroPanel');
  ch.textContent = '';
  const chH = document.createElement('h3'); chH.textContent = "The bill you didn't pay";
  const chSpan = document.createElement('span'); chSpan.textContent = `${T.arbitrage_multiplier || 0}X ARBITRAGE`;
  chH.appendChild(chSpan);
  const chBig = document.createElement('div'); chBig.className = 'big-hero-num'; chBig.style.color = PAL.lime; chBig.textContent = usd(T.api_list_usd || 0);
  const chSub = document.createElement('div'); chSub.className = 'big-hero-sub';
  const gemPart = (T.tokens_gemini || 0) > 0 ? ` · Gemini / Nova ${shortNum(T.tokens_gemini)} (${usd(T.api_gemini_usd || 0)})` : '';
  chSub.textContent = `Claude ${shortNum(T.tokens_claude_full || 0)} (${usd(T.api_claude_usd || 0)}) · Codex ${shortNum(T.tokens_codex || 0)} (${usd(T.api_codex_usd || 0)})${gemPart}. Priced honestly with cache reads at 10% of input.`;
  const mw = document.createElement('div'); mw.className = 'meter-wrap';
  const mh = document.createElement('div'); mh.className = 'meter-head';
  const ml = document.createElement('span'); ml.textContent = 'Prompt cache efficiency';
  const mr = document.createElement('span'); mr.textContent = `${T.cache_hit_pct || 0}%`;
  mh.append(ml, mr);
  const mt = document.createElement('div'); mt.className = 'meter-track';
  const mf = document.createElement('div'); mf.className = 'meter-fill'; mf.style.width = `${clamp(T.cache_hit_pct || 0, 4, 100)}%`;
  mt.appendChild(mf); mw.append(mh, mt);
  ch.append(chH, chBig, chSub, mw);

  const mp = $('modelsTablePanel');
  mp.textContent = '';
  const mpH = document.createElement('h3'); mpH.textContent = 'Top frontier models';
  const mpSpan = document.createElement('span'); mpSpan.textContent = 'TOKENS VERIFIED';
  mpH.appendChild(mpSpan);
  const rl = document.createElement('div'); rl.className = 'rank-list';
  const models = (B.top_models || []).slice(0, 6);
  const maxM = Math.max(1, ...(models.map(m => m[1])));
  const barColors = ['#0e1118', '#d95d00', '#0b7a6b', '#1d4ed8', '#7c3aed', '#db2777'];
  models.forEach((m, i) => {
    const row = document.createElement('div'); row.className = 'rank-row';
    const meta = document.createElement('div'); meta.className = 'rank-meta';
    const rn = document.createElement('span'); rn.className = 'rank-name'; rn.textContent = m[0];
    const rv = document.createElement('span'); rv.className = 'rank-val'; rv.textContent = shortNum(m[1]);
    meta.append(rn, rv);
    const bar = document.createElement('div'); bar.className = 'rank-bar';
    const fill = document.createElement('div'); fill.className = 'rank-fill';
    fill.style.width = `${Math.max(3, (m[1] / maxM) * 100)}%`;
    fill.style.background = barColors[i % barColors.length];
    bar.appendChild(fill); row.append(meta, bar); rl.appendChild(row);
  });
  mp.append(mpH, rl);

  const synths = Object.entries(B.prompts_by_synth || {});
  if (synths.length) {
    const sr = document.createElement('div'); sr.className = 'synth-row';
    const pcts = pctSplit(synths.map(s => s[1]));
    synths.forEach((s, idx) => {
      const box = document.createElement('div'); box.className = 'synth-box';
      const b = document.createElement('b'); b.textContent = `${pcts[idx]}%`;
      const sm = document.createElement('small'); sm.textContent = `${s[0]} · ${fmt(s[1])}`;
      box.append(b, sm); sr.appendChild(box);
    });
    mp.appendChild(sr);
  }

  // 3. Rhythm: Interactive 52-week GitHub Heatmap + 24-hour Clock
  $('rhythmSub').textContent = `Peak hour at ${hourLabel(B.peak_hour ?? 6)} (${B.dawn_share_pct || 0}% dawn share), busiest on ${B.busiest_day || 'Sunday'}, with ${fmt(T.prompts_mobile || 0)} prompts dispatched from mobile.`;
  const hmp = $('heatmapPanel');
  hmp.textContent = '';
  const hmH = document.createElement('h3'); hmH.textContent = '52-week GitHub matrix';
  const hmSpan = document.createElement('span'); hmSpan.textContent = `${fmt(T.gh_contributions || 0)} TOTAL`;
  hmH.appendChild(hmSpan);
  const hmw = document.createElement('div'); hmw.className = 'heatmap-wrap';
  const hmg = document.createElement('div'); hmg.className = 'heatmap-grid';
  const cal = Array.isArray(S.github_calendar) ? S.github_calendar : [];
  const statusEl = document.createElement('div'); statusEl.className = 'hm-status';
  const hoverTxt = document.createElement('span'); hoverTxt.textContent = `Peak day: ${T.gh_peak_day_date || 'N/A'} (${fmt(T.gh_peak_day_count || 0)} contribs). Hover any square.`;
  cal.forEach(d => {
    const cnt = d.contributionCount || d.count || 0;
    const cell = document.createElement('div');
    cell.className = 'hm-cell' + (cnt >= 150 ? ' hm-l4' : cnt >= 60 ? ' hm-l3' : cnt >= 20 ? ' hm-l2' : cnt > 0 ? ' hm-l1' : '');
    cell.onmouseenter = () => { hoverTxt.textContent = `${d.date}: ${fmt(cnt)} contributions`; };
    hmg.appendChild(cell);
  });
  hmw.appendChild(hmg);
  const leg = document.createElement('div'); leg.className = 'hm-legend';
  leg.append(document.createTextNode('Less '));
  ['rgba(14,17,24,.07)', '#9be9a8', '#40c463', '#216e39', '#d95d00'].forEach(col => {
    const i = document.createElement('i'); i.style.background = col; leg.appendChild(i);
  });
  leg.append(document.createTextNode(' More'));
  statusEl.append(hoverTxt, leg);
  hmp.append(hmH, hmw, statusEl);

  const clp = $('clockPanel');
  clp.textContent = '';
  const clH = document.createElement('h3'); clH.textContent = '24-hour prompt clock';
  const clSpan = document.createElement('span'); clSpan.textContent = `PEAK ${hourLabel(B.peak_hour ?? 6)}`;
  clH.appendChild(clSpan);
  const cb = document.createElement('div'); cb.className = 'clock-bars';
  const hrs = B.by_hour_prompts || Array(24).fill(0);
  const maxH = Math.max(1, ...hrs);
  hrs.forEach((v, h) => {
    const col = document.createElement('div'); col.className = 'clock-col';
    const bar = document.createElement('div');
    bar.className = 'clock-bar' + (h === (B.peak_hour ?? 6) ? ' peak' : (h >= 4 && h <= 7 ? ' dawn' : ''));
    bar.style.height = `${Math.max(4, (v / maxH) * 100)}%`;
    bar.title = `${hourLabel(h)}: ${fmt(v)} prompts`;
    col.appendChild(bar); cb.appendChild(col);
  });
  const clLbls = document.createElement('div'); clLbls.className = 'clock-labels';
  ['12a', '4a', '8a', '12p', '4p', '8p', '11p'].forEach(l => {
    const s = document.createElement('span'); s.textContent = l; clLbls.appendChild(s);
  });
  clp.append(clH, cb, clLbls);

  // 4. Machine & Craft 3-column bento
  const mg = $('machineGrid'); mg.textContent = '';
  const shell = S.shell || {};
  const browser = S.browser || {};
  const fleet = Array.isArray(S.fleet) ? S.fleet : [];

  const c1 = document.createElement('div'); c1.className = 'panel';
  c1.innerHTML = '';
  const c1h = document.createElement('h3'); c1h.textContent = 'Shell leverage';
  const c1s = document.createElement('span'); c1s.textContent = `${T.leverage_ratio || 0}X AGENT`;
  c1h.appendChild(c1s);
  const c1g = document.createElement('div'); c1g.className = 'stat-mini-grid';
  [
    [fmt(T.shell_commands || 0), 'Agent commands'],
    [fmt(T.human_shell_commands || 0), 'Human commands'],
    [fmt(shell.sudo_count || 0), 'sudo invocations'],
    [fmt(shell.rm_rf_count || 0), 'rm -rf runs'],
  ].forEach(it => {
    const box = document.createElement('div'); box.className = 'stat-mini';
    const b = document.createElement('b'); b.textContent = it[0];
    const sm = document.createElement('small'); sm.textContent = it[1];
    box.append(b, sm); c1g.appendChild(box);
  });
  c1.append(c1h, c1g);

  const c2 = document.createElement('div'); c2.className = 'panel';
  const imsg = S.imessage || {};
  const email = S.email || {};
  const amp = (T.words_you || 0) > 0 ? Math.round((T.words_back_est || 0) / T.words_you) : 0;
  const c2h = document.createElement('h3'); c2h.textContent = 'Humans vs. AI comms';
  const c2s = document.createElement('span'); c2s.textContent = (imsg.present || email.present) ? `${email.accounts_count || 1} ACCTS + SMS` : `${amp}X AMPLIFICATION`;
  c2h.appendChild(c2s);
  const c2g = document.createElement('div'); c2g.className = 'stat-mini-grid';
  const localVsWeb = (browser.web_ai_visits || 0) > 0 ? ((T.prompts_human || 0) / browser.web_ai_visits).toFixed(1) + 'x' : 'N/A';
  const c2Stats = (imsg.present || email.present) ? [
    [fmt(imsg.sent_count || 0), `Texts sent · ${fmt(imsg.received_count || 0)} recv`],
    [fmt(email.sent_count || 0), `Emails sent · ${fmt(email.received_count || 0)} recv`],
    [fmt(T.prompts_human || 0), `AI prompts · ${fmt(T.prompts_agent_to_agent || 0)} A2A`],
    [`${amp}x`, `Words back · ${localVsWeb} CLI vs Web`],
  ] : [
    [fmt(T.prompts_human || 0), 'Human -> AI prompts'],
    [fmt(T.prompts_agent_to_agent || 0), 'Agent -> Agent msgs'],
    [`${amp}x`, `${shortNum(T.words_you || 0)} in -> ${shortNum(T.words_back_est || 0)} out`],
    [localVsWeb, `CLI vs ${fmt(browser.web_ai_visits || 0)} Web AI`],
  ];
  c2Stats.forEach(it => {
    const box = document.createElement('div'); box.className = 'stat-mini';
    const b = document.createElement('b'); b.textContent = it[0];
    const sm = document.createElement('small'); sm.textContent = it[1];
    box.append(b, sm); c2g.appendChild(box);
  });
  c2.append(c2h, c2g);

  const c3 = document.createElement('div'); c3.className = 'panel';
  const c3h = document.createElement('h3'); c3h.textContent = 'Linked fleet & vault';
  const c3s = document.createElement('span'); c3s.textContent = `${fleet.length || 1} NODES`;
  c3h.appendChild(c3s);
  const fl = document.createElement('div'); fl.className = 'fleet-list';
  (fleet.length ? fleet.slice(0, 4) : [{ name: 'Local machine', role: 'Primary workstation' }]).forEach(node => {
    const row = document.createElement('div'); row.className = 'fleet-item';
    const n = document.createElement('span'); n.className = 'fleet-name';
    const dot = document.createElement('span'); dot.className = 'fleet-dot';
    n.append(dot, document.createTextNode(node.name));
    const r = document.createElement('span'); r.className = 'fleet-role'; r.textContent = node.role || '';
    row.append(n, r); fl.appendChild(row);
  });
  const vNote = document.createElement('div');
  vNote.style.cssText = 'margin-top:12px;font-family:var(--mono);font-size:0.76rem;color:var(--muted)';
  vNote.textContent = `${fmt(T.vault_total_records || 0)} vault notes · ${fmt(T.subagents_spawned || 0)} subagents` + (T.sunsama_tasks ? ` · ${T.sunsama_tasks}+ tasks (${T.sunsama_hours}h)` : '');
  c3.append(c3h, fl, vNote);
  mg.append(c1, c2, c3);

  // 5. Voice & Big Ideas
  const vg = $('voiceGrid'); vg.textContent = '';
  const qb = document.createElement('div'); qb.className = 'quote-box';
  const qt = document.createElement('div'); qt.className = 'quote-time'; qt.textContent = `CAUGHT ON DISK · ${E.quote_time || 'DAWN'}`;
  const qx = document.createElement('div'); qx.className = 'quote-text'; qx.textContent = `"${E.quote_text || E.one_line}"`;
  const qm = document.createElement('div'); qm.style.cssText = 'font-family:var(--mono);font-size:0.78rem;color:#9db0d8';
  const cp = (B.catchphrases || [])[0];
  qm.textContent = `${fmt(T.please || 0)} please · ${fmt(T.thanks || 0)} thanks · ${fmt(T.lols || 0)} lols` + (cp ? ` · Top phrase: "${cp[0]}" (${fmt(cp[1])}x)` : '');
  qb.append(qt, qx, qm);

  const ib = document.createElement('div'); ib.className = 'panel';
  const ibh = document.createElement('h3'); ibh.textContent = 'Defining threads of ' + DATA.year;
  const il = document.createElement('div'); il.className = 'idea-list';
  (E.big_ideas && E.big_ideas.length ? E.big_ideas : [E.one_line]).forEach((idea, idx) => {
    const row = document.createElement('div'); row.className = 'idea-row';
    const num = document.createElement('span'); num.className = 'idea-num'; num.textContent = '0' + (idx + 1);
    const txt = document.createElement('span'); txt.textContent = idea;
    row.append(num, txt); il.appendChild(row);
  });
  ib.append(ibh, il);
  vg.append(qb, ib);

  // 6. Instagram 4:5 Carousel Gallery
  const strip = $('instaStrip'); strip.textContent = '';
  SLIDES.forEach((s, i) => {
    const wrap = document.createElement('div'); wrap.className = 'insta-thumb';
    const cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1350;
    s.draw(cv.getContext('2d'), 1080, 1350, 1, i * 1.1, true);
    cv.onclick = () => { setStageMode('insta'); slideIdx = i; drawStage(performance.now()); window.scrollTo({ top: 0, behavior: 'smooth' }); };
    const bar = document.createElement('div'); bar.className = 'insta-thumb-bar';
    const lbl = document.createElement('span'); lbl.className = 'insta-thumb-label'; lbl.textContent = s.label;
    const dl = document.createElement('button'); dl.className = 'insta-thumb-dl'; dl.textContent = 'PNG';
    dl.onclick = () => downloadCanvas(cv, `yearondisk-${DATA.year}-${s.id}.png`);
    bar.append(lbl, dl); wrap.append(cv, bar); strip.appendChild(wrap);
  });

  $('captionPre').textContent = buildCaptionText();
  drawStage(performance.now());
}

function downloadCanvas(cv, filename) {
  const a = document.createElement('a');
  a.download = filename;
  a.href = cv.toDataURL('image/png');
  a.click();
}

// Wire interactive controls + iOS pointer swipe gesture with velocity projection
document.querySelectorAll('.switcher button').forEach(btn => {
  btn.onclick = () => setStageMode(btn.dataset.mode);
});
(() => {
  let startX = 0, startY = 0, startT = 0, swiping = false, swiped = false;
  stageCanvas.addEventListener('pointerdown', e => {
    startX = e.clientX; startY = e.clientY; startT = performance.now();
    swiping = true; swiped = false;
  }, { passive: true });
  stageCanvas.addEventListener('pointermove', e => {
    if (!swiping) return;
    const dx = e.clientX - startX, dy = e.clientY - startY;
    if (Math.abs(dx) > 12 && Math.abs(dx) > Math.abs(dy)) {
      swiped = true;
      stageCanvas.style.transition = 'none';
      stageCanvas.style.transform = `translateX(${dx * 0.28}px)`;
    }
  }, { passive: true });
  const endSwipe = e => {
    if (!swiping) return;
    swiping = false;
    const dx = e.clientX - startX;
    const dt = Math.max(1, performance.now() - startT);
    const vel = Math.abs(dx) / dt;
    stageCanvas.style.transition = '';
    stageCanvas.style.transform = '';
    if (swiped && (Math.abs(dx) > 42 || vel > 0.22)) {
      slideIdx = (slideIdx + (dx < 0 ? 1 : -1) + SLIDES.length) % SLIDES.length;
      slideStart = performance.now();
      drawStage(performance.now());
    }
  };
  stageCanvas.addEventListener('pointerup', endSwipe, { passive: true });
  stageCanvas.addEventListener('pointercancel', endSwipe, { passive: true });
  stageCanvas.onclick = () => {
    if (swiped) { swiped = false; return; }
    slideIdx = (slideIdx + 1) % SLIDES.length;
    slideStart = performance.now();
    drawStage(performance.now());
  };
})();
$('prevBtn').onclick = () => { slideIdx = (slideIdx - 1 + SLIDES.length) % SLIDES.length; slideStart = performance.now(); drawStage(performance.now()); };
$('nextBtn').onclick = () => { slideIdx = (slideIdx + 1) % SLIDES.length; slideStart = performance.now(); drawStage(performance.now()); };
$('pauseBtn').onclick = () => {
  paused = !paused;
  $('pauseBtn').textContent = paused ? 'Play' : 'Pause';
  if (!paused) slideStart = performance.now();
};
$('soundBtn').onclick = () => {
  if (synth.on) { synth.stop(); $('soundBtn').textContent = 'Sound: Off'; $('soundBtn').classList.remove('on'); }
  else { synth.start(); $('soundBtn').textContent = 'Sound: On'; $('soundBtn').classList.add('on'); }
};
$('dlCurrentPng').onclick = () => {
  const suffix = stageMode === 'story' ? 'story-9x16' : (stageMode === 'receipt' ? 'receipt' : 'insta-4x5');
  downloadCanvas(stageCanvas, `yearondisk-${DATA.year}-${SLIDES[slideIdx].id}-${suffix}.png`);
};
$('dlAllInstaBtn').onclick = () => {
  const tmp = document.createElement('canvas'); tmp.width = 1080; tmp.height = 1350;
  const tc = tmp.getContext('2d');
  SLIDES.forEach((s, idx) => {
    setTimeout(() => {
      s.draw(tc, 1080, 1350, 1, idx * 1.1, true);
      downloadCanvas(tmp, `yearondisk-${DATA.year}-${s.id}.png`);
    }, idx * 220);
  });
};
$('copyCaptionBtn').onclick = async () => {
  try {
    await navigator.clipboard.writeText(buildCaptionText());
    $('copyCaptionMsg').textContent = 'Copied to clipboard';
    setTimeout(() => { $('copyCaptionMsg').textContent = ''; }, 2400);
  } catch {
    $('copyCaptionMsg').textContent = 'Select and copy the text below';
  }
};

// In-browser 9:16 Video Recorder
$('recordFullBtn').onclick = () => {
  if (recording) return;
  setStageMode('story');
  paused = false; $('pauseBtn').textContent = 'Pause';
  slideIdx = 0; slideStart = performance.now();
  const wasSound = synth.on;
  if (!wasSound) synth.start();
  const tracks = [...stageCanvas.captureStream(30).getVideoTracks()];
  if (synth.dest) tracks.push(...synth.dest.stream.getAudioTracks());
  const mime = ['video/mp4;codecs=avc1', 'video/webm;codecs=vp9', 'video/webm'].find(m => window.MediaRecorder && MediaRecorder.isTypeSupported(m)) || '';
  if (!window.MediaRecorder) { alert('MediaRecorder not supported in this browser. Use the CLI MP4 output instead.'); return; }
  const rec = new MediaRecorder(new MediaStream(tracks), mime ? { mimeType: mime, videoBitsPerSecond: 6000000 } : {});
  const chunks = [];
  rec.ondataavailable = e => { if (e.data.size) chunks.push(e.data); };
  rec.onstop = () => {
    recording = false; $('stageRec').classList.add('hide');
    if (!wasSound) synth.stop();
    const ext = mime.includes('mp4') ? 'mp4' : 'webm';
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob(chunks, { type: mime || 'video/webm' }));
    a.download = `yearondisk-${DATA.year}-9x16.${ext}`;
    a.click();
  };
  recording = true; $('stageRec').classList.remove('hide');
  rec.start();
  const totalMs = SLIDES.reduce((a, s) => a + (s.dur || 4) * 1000, 0);
  setTimeout(() => rec.stop(), totalMs);
};

// Review & Redact Modal
const EDIT_SCHEMA = [
  ['name', 'Display Name', () => DATA.name || '', v => { DATA.name = v; }],
  ['persona', 'Archetype Title', () => E.persona || '', v => { E.persona = v; }],
  ['persona_line', 'Archetype Subtitle', () => E.persona_line || '', v => { E.persona_line = v; }],
  ['quote_time', 'Quote Timestamp', () => E.quote_time || '', v => { E.quote_time = v; }],
  ['quote_text', 'Featured Quote (leave blank to hide)', () => E.quote_text || '', v => { E.quote_text = v; }],
];
$('openEditBtn').onclick = () => {
  const wrap = $('editFields'); wrap.textContent = '';
  EDIT_SCHEMA.forEach(([key, label, get]) => {
    const f = document.createElement('div'); f.className = 'field';
    const l = document.createElement('label'); l.textContent = label; l.htmlFor = 'ef_' + key;
    const inp = document.createElement('input'); inp.id = 'ef_' + key; inp.value = get();
    f.append(l, inp); wrap.appendChild(f);
  });
  $('editModal').classList.remove('is-closed');
  $('editModal').setAttribute('aria-hidden', 'false');
};
const closeEdit = () => {
  $('editModal').classList.add('is-closed');
  $('editModal').setAttribute('aria-hidden', 'true');
};
$('closeEditBtn').onclick = closeEdit;
$('editModal').onclick = e => { if (e.target === $('editModal')) closeEdit(); };
$('applyEditBtn').onclick = () => {
  EDIT_SCHEMA.forEach(([key, , , set]) => set($('ef_' + key).value.trim()));
  closeEdit();
renderSiteContent();
};

// Headless Deterministic Render API (used by scripts/render_pack.py for MP4 + 4:5 PNGs)
const renderCanvas = $('renderCanvas');
const renderCtx = renderCanvas.getContext('2d');
const offA = document.createElement('canvas'); offA.width = 1080; offA.height = 1920;
const offB = document.createElement('canvas'); offB.width = 1080; offB.height = 1920;

window.__YOD_META = () => ({
  count: SLIDES.length,
  slides: SLIDES.map(s => ({ id: s.id, label: s.label, dur: s.dur })),
  totalDuration: SLIDES.reduce((a, s) => a + s.dur, 0),
  caption: buildCaptionText(),
});

window.__YOD_RENDER_INSTA = (idx) => {
  document.body.classList.add('render-mode');
  renderCanvas.width = 1080; renderCanvas.height = 1350;
  const s = SLIDES[idx];
  s.draw(renderCtx, 1080, 1350, 1, idx * 1.1, true);
  return renderCanvas.toDataURL('image/png');
};

window.__YOD_RENDER_VIDEO_FRAME = (tSec) => {
  document.body.classList.add('render-mode');
  if (renderCanvas.width !== 1080 || renderCanvas.height !== 1920) {
    renderCanvas.width = 1080; renderCanvas.height = 1920;
  }
  let acc = 0, idx = SLIDES.length - 1, localT = 0;
  for (let i = 0; i < SLIDES.length; i++) {
    if (tSec < acc + SLIDES[i].dur || i === SLIDES.length - 1) {
      idx = i; localT = Math.max(0, tSec - acc); break;
    }
    acc += SLIDES[i].dur;
  }
  const slide = SLIDES[idx];
  const p = clamp(localT / slide.dur, 0, 1);
  const xfade = 0.35;
  if (idx > 0 && localT < xfade) {
    const prev = SLIDES[idx - 1];
    prev.draw(offA.getContext('2d'), 1080, 1920, 1, tSec, false);
    slide.draw(offB.getContext('2d'), 1080, 1920, p, tSec, false);
    renderCtx.clearRect(0, 0, 1080, 1920);
    renderCtx.globalAlpha = 1;
    renderCtx.drawImage(offA, 0, 0);
    renderCtx.globalAlpha = ease(localT / xfade);
    renderCtx.drawImage(offB, 0, 0);
    renderCtx.globalAlpha = 1;
  } else {
    slide.draw(renderCtx, 1080, 1920, p, tSec, false);
  }
  // Draw sleek top story progress bars into video frame
  const gap = 8, left = 40, right = 40, barY = 44, barH = 7;
  const bw = (1080 - left - right - gap * (SLIDES.length - 1)) / SLIDES.length;
  for (let i = 0; i < SLIDES.length; i++) {
    const bx = left + i * (bw + gap);
    renderCtx.fillStyle = 'rgba(255,255,255,0.22)';
    renderCtx.fillRect(bx, barY, bw, barH);
    const fill = i < idx ? 1 : (i === idx ? p : 0);
    if (fill > 0) {
      renderCtx.fillStyle = '#ffffff';
      renderCtx.fillRect(bx, barY, bw * fill, barH);
    }
  }
  return renderCanvas.toDataURL('image/jpeg', 0.92);
};

// ============================================================
// 16:9 (1920x1080) Raycast-Style Widescreen Cinema & Share Card
// ============================================================
const offW1 = document.createElement('canvas'); offW1.width = 1920; offW1.height = 1080;
const offW2 = document.createElement('canvas'); offW2.width = 1920; offW2.height = 1080;

function drawRaycastBg(ctx, W, H, t, accentA = 'rgba(255,90,95,0.24)', accentB = 'rgba(124,92,255,0.22)') {
  ctx.fillStyle = '#06070c';
  ctx.fillRect(0, 0, W, H);
  // Sweeping diagonal Raycast chromatic mesh bloom
  const g1x = W * (0.78 + 0.05 * Math.sin(t * 0.5));
  const g1y = H * (0.16 + 0.04 * Math.cos(t * 0.4));
  const rg1 = ctx.createRadialGradient(g1x, g1y, 40, g1x, g1y, 920);
  rg1.addColorStop(0, accentA);
  rg1.addColorStop(0.5, 'rgba(255,159,28,0.08)');
  rg1.addColorStop(1, 'rgba(6,7,12,0)');
  ctx.fillStyle = rg1; ctx.fillRect(0, 0, W, H);

  const g2x = W * (0.20 + 0.04 * Math.cos(t * 0.45));
  const g2y = H * (0.85 + 0.03 * Math.sin(t * 0.35));
  const rg2 = ctx.createRadialGradient(g2x, g2y, 40, g2x, g2y, 880);
  rg2.addColorStop(0, accentB);
  rg2.addColorStop(0.55, 'rgba(34,225,255,0.07)');
  rg2.addColorStop(1, 'rgba(6,7,12,0)');
  ctx.fillStyle = rg2; ctx.fillRect(0, 0, W, H);

  // Subtle micro-dot texture
  ctx.fillStyle = 'rgba(255,255,255,0.045)';
  for (let x = 28; x < W; x += 36) {
    for (let y = 28; y < H; y += 36) {
      ctx.fillRect(x, y, 1.5, 1.5);
    }
  }
}

function drawKeycap(ctx, u, label, x, y, w, h = 34, dark = false) {
  ctx.fillStyle = dark ? 'rgba(255,255,255,0.08)' : 'rgba(255,255,255,0.14)';
  u.rr(x, y, w, h, 8); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 1.2;
  u.rr(x, y, w, h, 8); ctx.stroke();
  u.setFont(17, 700, MONO);
  u.txt(label, x + w / 2, y + h / 2 + 6, '#eef2ff', 'center');
}

function drawEloratiMicro(ctx, x, y, size) {
  ctx.save();
  ctx.translate(x, y);
  const sc = size / 110;
  ctx.scale(sc, sc);
  ctx.strokeStyle = '#F4F4F2';
  ctx.lineWidth = 7.6;
  ctx.lineCap = 'round';
  ctx.beginPath();
  // Orbital E arc (radius 43 centered at 50,50 from ~32deg to ~328deg)
  ctx.arc(50, 50, 43, 0.56, Math.PI * 2 - 0.56, false);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(28, 50); ctx.lineTo(70, 50);
  ctx.stroke();
  ctx.fillStyle = '#E5482E';
  ctx.beginPath();
  ctx.arc(93, 50, 6.3, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

function drawRaycastWindow(ctx, u, sceneIdx, totalScenes, cmdText, badgeText, p) {
  const wx = 72, wy = 56, ww = 1776, wh = 968;
  // Deep shadow
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.72)';
  ctx.shadowBlur = 70;
  ctx.shadowOffsetY = 28;
  ctx.fillStyle = 'rgba(14,16,24,0.92)';
  u.rr(wx, wy, ww, wh, 28); ctx.fill();
  ctx.restore();

  // Specular 1px top-bright border (Raycast / Fey signature)
  const rim = ctx.createLinearGradient(wx, wy, wx, wy + wh);
  rim.addColorStop(0, 'rgba(255,255,255,0.28)');
  rim.addColorStop(0.25, 'rgba(255,255,255,0.12)');
  rim.addColorStop(1, 'rgba(255,255,255,0.06)');
  ctx.strokeStyle = rim; ctx.lineWidth = 1.6;
  u.rr(wx, wy, ww, wh, 28); ctx.stroke();

  // Top command header bar
  const topH = 74;
  ctx.strokeStyle = 'rgba(255,255,255,0.09)'; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.moveTo(wx, wy + topH); ctx.lineTo(wx + ww, wy + topH); ctx.stroke();

  // Window traffic dots + command prompt
  ['#ff5f57', '#febc2e', '#28c840'].forEach((c, i) => {
    ctx.fillStyle = c;
    ctx.beginPath(); ctx.arc(wx + 34 + i * 22, wy + 37, 6.5, 0, Math.PI * 2); ctx.fill();
  });
  drawKeycap(ctx, u, '⌘', wx + 114, wy + 20, 34, 34);
  u.setFont(22, 600, MONO);
  u.txt(cmdText, wx + 162, wy + 44, '#e6ecff');

  // Right header badge + scene counter
  u.setFont(19, 700, MONO);
  u.txt(badgeText, wx + ww - 130, wy + 44, PAL.amber, 'right');
  drawKeycap(ctx, u, `${String(sceneIdx + 1).padStart(2, '0')}/${String(totalScenes).padStart(2, '0')}`, wx + ww - 110, wy + 20, 80, 34, true);

  // Subtle active progress hairline along header divider
  const progFrac = (sceneIdx + clamp(p, 0, 1)) / totalScenes;
  const pg = ctx.createLinearGradient(wx, 0, wx + ww, 0);
  pg.addColorStop(0, '#ff6363'); pg.addColorStop(0.5, PAL.amber); pg.addColorStop(1, PAL.lime);
  ctx.fillStyle = pg;
  ctx.fillRect(wx + 1, wy + topH - 1.5, (ww - 2) * progFrac, 3);

  // Bottom Raycast/Midday status footer
  const botY = wy + wh - 60;
  ctx.strokeStyle = 'rgba(255,255,255,0.09)'; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.moveTo(wx, botY); ctx.lineTo(wx + ww, botY); ctx.stroke();

  drawEloratiMicro(ctx, wx + 28, botY + 17, 26);
  u.setFont(18, 600, MONO);
  u.txt(`YEARONDISK.COM  ·  BUILT BY ELORATI  ·  100% LOCAL`, wx + 66, botY + 37, '#9aa8c7');

  // Midday-style right keycap hints
  u.setFont(17, 600, MONO);
  u.txt(`VERIFIED THROUGH ${genDate()}`, wx + ww - 270, botY + 37, '#7c8aa8', 'right');
  drawKeycap(ctx, u, '←', wx + ww - 246, botY + 13, 36, 34, true);
  drawKeycap(ctx, u, '→', wx + ww - 202, botY + 13, 36, 34, true);
  drawKeycap(ctx, u, '↵  SHARE', wx + ww - 156, botY + 13, 126, 34);

  return { ix: wx + 54, iy: wy + topH + 46, iw: ww - 108, ih: botY - (wy + topH) - 92 };
}

function metallicGrad(ctx, x, y, w) {
  const g = ctx.createLinearGradient(x, y, x + w, y);
  g.addColorStop(0, '#ddd6ff');
  g.addColorStop(0.45, '#ffffff');
  g.addColorStop(1, '#ffc89a');
  return g;
}

function glassTile(ctx, u, x, y, w, h, accentBorder = 'rgba(255,255,255,0.13)') {
  ctx.fillStyle = 'rgba(22,25,36,0.86)';
  u.rr(x, y, w, h, 20); ctx.fill();
  const b = ctx.createLinearGradient(x, y, x, y + h);
  b.addColorStop(0, accentBorder);
  b.addColorStop(1, 'rgba(255,255,255,0.05)');
  ctx.strokeStyle = b; ctx.lineWidth = 1.5;
  u.rr(x, y, w, h, 20); ctx.stroke();
}

function buildWideScenes() {
  const ghContribs = T.gh_contributions || 0;
  const imsg = S.imessage || {};
  const email = S.email || {};
  const browser = S.browser || {};
  const shell = S.shell || {};
  const fleet = Array.isArray(S.fleet) ? S.fleet : [];
  const topModels = (B.top_models || []).slice(0, 6);
  const humanTotal = (imsg.sent_count || 0) + (imsg.received_count || 0) + (email.sent_count || 0) + (email.received_count || 0);
  const ownerCmd = `yearondisk --year ${DATA.year}` + (DATA.name ? ` --user ${DATA.name.toLowerCase()}` : '');

  const scenes = [
    // 1. Cover & Overview
    {
      dur: 4.2,
      draw(ctx, W, H, p, t) {
        const u = makeCtxTools(ctx, W, H);
        drawRaycastBg(ctx, W, H, t, 'rgba(255,90,95,0.28)', 'rgba(124,92,255,0.24)');
        const box = drawRaycastWindow(ctx, u, 0, 7, ownerCmd, 'OVERVIEW', p);
        const e = ease(p * 1.5);
        const lx = box.ix, ly = box.iy + 20, lw = 700;

        u.setFont(22, 700, MONO); u.txt((DATA.name ? `${DATA.name.toUpperCase()}'S ARCHETYPE` : 'YOUR ARCHETYPE'), lx, ly + 28, PAL.lime);
        u.setFont(160, 900, SANS);
        ctx.fillStyle = metallicGrad(ctx, lx, ly + 170, 480);
        ctx.textAlign = 'left'; ctx.fillText(String(DATA.year), lx - 6, ly + 186);

        u.setFont(58, 900, SANS);
        const afterH = u.wrap(E.persona.toUpperCase(), lx, ly + 266, lw, 66, '#ffffff');
        u.setFont(27, 500, SANS);
        u.wrap(E.persona_line, lx, afterH + 14, lw, 38, '#9aa8c7');

        // Keycap summary chips
        const cy = box.iy + box.ih - 52;
        drawKeycap(ctx, u, `⌘ ${shortNum(T.tokens_verified || 0)} TOKENS`, lx, cy, 224, 40);
        drawKeycap(ctx, u, `⌥ ${T.arbitrage_multiplier || 0}X API`, lx + 238, cy, 166, 40);
        drawKeycap(ctx, u, `⇧ ${T.gh_streak || T.prompt_streak || 0}D STREAK`, lx + 418, cy, 196, 40);

        // Right 2x2 matte glass telemetry bento
        const rx = box.ix + 756, rw = box.iw - 756, gap = 22;
        const cw = (rw - gap) / 2, ch = (box.ih - gap) / 2;
        const tiles = [
          ['VERIFIED TOKENS', shortNum((T.tokens_verified || 0) * e), `${T.cache_hit_pct || 0}% prompt cache hit rate`, PAL.lime, 'rgba(196,255,61,0.38)'],
          ['EST. LIST API VALUE', usd((T.api_list_usd || 0) * e), `${T.arbitrage_multiplier || 0}x vs ~${usd(T.annual_sub_usd || 4800)}/yr subs`, PAL.amber, 'rgba(255,159,28,0.38)'],
          [ghContribs > 0 ? 'GITHUB CONTRIBS' : 'LOCAL COMMITS', fmt((ghContribs || T.git_commits || 0) * e), ghContribs > 0 ? `${fmt(T.gh_prs_merged || 0)} merged PRs · ${T.gh_streak || 0}d streak` : `${T.git_repos || 0} repos`, PAL.cyan, 'rgba(34,225,255,0.38)'],
          [humanTotal > 0 ? 'TEXTS & EMAILS' : 'DIRECT PROMPTS', fmt((humanTotal || T.prompts_human || 0) * e), humanTotal > 0 ? `${shortNum(imsg.sent_count || 0)} texts · ${fmt(email.sent_count || 0)} emails sent` : `Peak at ${hourLabel(B.peak_hour ?? 6)}`, '#ff7ab6', 'rgba(255,61,129,0.38)'],
        ];
        tiles.forEach((it, idx) => {
          const tx = rx + (idx % 2) * (cw + gap);
          const ty = box.iy + Math.floor(idx / 2) * (ch + gap);
          glassTile(ctx, u, tx, ty, cw, ch, it[4]);
          u.setFont(20, 700, MONO); u.txt(it[0], tx + 32, ty + 54, '#9aa8c7');
          u.setFont(78, 900, SANS); u.txt(it[1], tx + 32, ty + 158, it[3]);
          u.setFont(22, 500, SANS); u.wrap(it[2], tx + 32, ty + 216, cw - 64, 32, '#c5d0ea');
        });
      }
    },
    // 2. API Arbitrage + Model Leaderboard
    {
      dur: 4.2,
      draw(ctx, W, H, p, t) {
        const u = makeCtxTools(ctx, W, H);
        drawRaycastBg(ctx, W, H, t, 'rgba(255,159,28,0.24)', 'rgba(196,255,61,0.16)');
        const box = drawRaycastWindow(ctx, u, 1, 7, `${ownerCmd} --compute`, 'API ARBITRAGE', p);
        const e = ease(p * 1.45);
        const lx = box.ix, ly = box.iy;

        u.setFont(22, 700, MONO); u.txt("THE BILL YOU DIDN'T PAY", lx, ly + 30, PAL.amber);
        u.setFont(132, 900, SANS);
        ctx.fillStyle = metallicGrad(ctx, lx, ly + 150, 620);
        ctx.textAlign = 'left'; ctx.fillText(usd((T.api_list_usd || 0) * e), lx - 6, ly + 162);
        u.setFont(28, 700, SANS);
        u.wrap(`${T.arbitrage_multiplier || 0}x return on ~${usd(T.annual_sub_usd || 4800)}/yr in flat-rate subscriptions.`, lx, ly + 216, 650, 38, PAL.lime);

        // 3 stack rows on left
        const stacks = [
          ['CLAUDE', shortNum((T.tokens_claude_full || 0) * e), usd((T.api_claude_usd || 0) * e), PAL.amber, 'C'],
          ['CODEX', shortNum((T.tokens_codex || 0) * e), usd((T.api_codex_usd || 0) * e), PAL.cyan, 'X'],
          ['GEMINI / NOVA', shortNum((T.tokens_gemini || 0) * e), usd((T.api_gemini_usd || 0) * e), PAL.lime, 'G'],
        ].filter(s => s[1] !== '0');
        stacks.forEach((st, i) => {
          const sy = ly + 318 + i * 124;
          glassTile(ctx, u, lx, sy, 660, 106, 'rgba(255,255,255,0.14)');
          drawKeycap(ctx, u, st[4], lx + 24, sy + 36, 36, 34, true);
          u.setFont(21, 700, MONO); u.txt(st[0], lx + 78, sy + 48, st[3]);
          u.setFont(20, 600, MONO); u.txt(`${st[2]} list API`, lx + 78, sy + 80, '#9aa8c7');
          u.setFont(46, 900, SANS); u.txt(st[1], lx + 634, sy + 68, '#ffffff', 'right');
        });

        // Right panel: Ranked Frontier Models with keycaps
        const rx = lx + 710, rw = box.iw - 710;
        glassTile(ctx, u, rx, ly, rw, box.ih, 'rgba(255,255,255,0.18)');
        u.setFont(21, 700, MONO); u.txt('FRONTIER MODEL LEADERBOARD', rx + 36, ly + 50, '#ffffff');
        u.txt(`${shortNum(T.tokens_verified || 0)} VERIFIED`, rx + rw - 36, ly + 50, PAL.lime, 'right');

        const maxM = Math.max(1, ...(topModels.map(m => m[1])));
        const cols = [PAL.lime, PAL.amber, PAL.cyan, '#9b8aff', '#ff6384', '#5eead4'];
        topModels.forEach((m, i) => {
          const my = ly + 106 + i * 86;
          drawKeycap(ctx, u, String(i + 1), rx + 36, my - 24, 32, 30, true);
          u.setFont(23, 700, MONO); u.txt(m[0], rx + 82, my, '#eef2ff');
          u.setFont(23, 700, MONO); u.txt(shortNum(m[1]), rx + rw - 36, my, cols[i % cols.length], 'right');
          const barW = rw - 72;
          ctx.fillStyle = 'rgba(255,255,255,0.08)'; u.rr(rx + 36, my + 16, barW, 18, 9); ctx.fill();
          ctx.fillStyle = cols[i % cols.length]; u.rr(rx + 36, my + 16, Math.max(18, barW * (m[1] / maxM) * e), 18, 9); ctx.fill();
        });

        // Synth prompt share strip at bottom of right card
        const synths = Object.entries(B.prompts_by_synth || {});
        if (synths.length) {
          const pcts = pctSplit(synths.map(s => s[1]));
          const sy = ly + box.ih - 96;
          ctx.strokeStyle = 'rgba(255,255,255,0.1)'; ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.moveTo(rx + 36, sy - 18); ctx.lineTo(rx + rw - 36, sy - 18); ctx.stroke();
          const sw = (rw - 72) / synths.length;
          synths.forEach((s, i) => {
            const sx = rx + 36 + i * sw;
            u.setFont(34, 900, SANS); u.txt(`${pcts[i]}%`, sx, sy + 24, cols[i % cols.length]);
            u.setFont(18, 600, MONO); u.txt(`${s[0]} (${fmt(s[1])})`, sx, sy + 56, '#9aa8c7');
          });
        }
      }
    },
    // 3. 24-Hour Circadian Clock
    {
      dur: 3.8,
      draw(ctx, W, H, p, t) {
        const u = makeCtxTools(ctx, W, H);
        drawRaycastBg(ctx, W, H, t, 'rgba(255,159,28,0.28)', 'rgba(34,225,255,0.18)');
        const box = drawRaycastWindow(ctx, u, 2, 7, `${ownerCmd} --rhythm`, 'DAILY RHYTHM', p);
        const e = ease(p * 1.45);
        const lx = box.ix, ly = box.iy;

        u.setFont(22, 700, MONO); u.txt('PEAK SHIPPING HOUR', lx, ly + 30, PAL.amber);
        u.setFont(156, 900, SANS);
        ctx.fillStyle = metallicGrad(ctx, lx, ly + 170, 520);
        ctx.textAlign = 'left'; ctx.fillText(hourLabel(B.peak_hour ?? 6), lx - 6, ly + 184);
        u.setFont(29, 700, SANS);
        u.wrap(`${B.dawn_share_pct || 0}% of all prompts fired between 4 AM and 8 AM.`, lx, ly + 244, 520, 40, PAL.amber);

        // Two stacked left tiles
        glassTile(ctx, u, lx, ly + 356, 520, 152, 'rgba(196,255,61,0.34)');
        u.setFont(19, 700, MONO); u.txt('BUSIEST DAY', lx + 28, ly + 402, '#9aa8c7');
        u.setFont(56, 900, SANS); u.txt(String(B.busiest_day || 'Sunday').toUpperCase(), lx + 28, ly + 468, PAL.lime);
        u.setFont(20, 600, MONO); u.txt(`${B.weekend_share_pct || 0}% weekend share`, lx + 492, ly + 464, '#9aa8c7', 'right');

        glassTile(ctx, u, lx, ly + 530, 520, 152, 'rgba(34,225,255,0.34)');
        u.setFont(19, 700, MONO); u.txt('DISPATCHED FROM MOBILE', lx + 28, ly + 576, '#9aa8c7');
        u.setFont(56, 900, SANS); u.txt(fmt((T.prompts_mobile || 0) * e), lx + 28, ly + 642, PAL.cyan);
        u.setFont(20, 600, MONO); u.txt(`${T.prompt_streak || 0}d streak`, lx + 492, ly + 638, '#9aa8c7', 'right');

        // Wide 24-hour bar chart on right
        const rx = lx + 564, rw = box.iw - 564;
        glassTile(ctx, u, rx, ly, rw, box.ih, 'rgba(255,159,28,0.32)');
        u.setFont(21, 700, MONO); u.txt('24-HOUR PROMPT SPECTRUM', rx + 36, ly + 50, '#ffffff');
        u.txt(`${fmt(T.prompts_human || 0)} DIRECT PROMPTS`, rx + rw - 36, ly + 50, PAL.amber, 'right');

        const hrs = B.by_hour_prompts || Array(24).fill(0);
        const maxH = Math.max(1, ...hrs);
        const chartW = rw - 72, bw = chartW / 24;
        const baseLine = ly + box.ih - 86, maxBarH = box.ih - 196;
        hrs.forEach((v, h) => {
          const bh = Math.max(10, (v / maxH) * maxBarH * e);
          ctx.fillStyle = h === (B.peak_hour ?? 6) ? PAL.lime : (h >= 4 && h <= 7 ? PAL.amber : 'rgba(34,225,255,0.65)');
          u.rr(rx + 36 + h * bw + 4, baseLine - bh, bw - 8, bh, 7); ctx.fill();
          if (h % 2 === 0) {
            u.setFont(18, 600, MONO);
            const lbl = h === 0 ? '12a' : h < 12 ? `${h}a` : h === 12 ? '12p' : `${h - 12}p`;
            u.txt(lbl, rx + 36 + h * bw + bw / 2, baseLine + 38, '#8d9bbd', 'center');
          }
        });
      }
    },
    // 4. Full-Width 52-Week GitHub Matrix
    {
      dur: 4.2,
      draw(ctx, W, H, p, t) {
        const u = makeCtxTools(ctx, W, H);
        drawRaycastBg(ctx, W, H, t, 'rgba(79,217,108,0.22)', 'rgba(34,225,255,0.18)');
        const box = drawRaycastWindow(ctx, u, 3, 7, `${ownerCmd} --github`, 'SHIPPING MATRIX', p);
        const e = ease(p * 1.45);
        const lx = box.ix, ly = box.iy;

        // Top KPI bar across full width
        u.setFont(21, 700, MONO); u.txt('LIVE GITHUB CONTRIBUTION MATRIX', lx, ly + 26, PAL.lime);
        u.setFont(122, 900, SANS);
        ctx.fillStyle = metallicGrad(ctx, lx, ly + 130, 560);
        ctx.textAlign = 'left'; ctx.fillText(fmt((ghContribs || T.git_commits || 0) * e), lx - 4, ly + 146);

        const statCards = [
          ['STREAK', `${T.gh_streak || T.git_streak || 0} DAYS`, PAL.lime],
          ['MERGED PRS', fmt(T.gh_prs_merged || T.linked_prs || 0), PAL.cyan],
          ['LOCAL GIT LOC', `+${shortNum(T.git_lines_added || 0)}`, PAL.amber],
          ['PEAK DAY', `${fmt(T.gh_peak_day_count || 0)}`, '#ff7ab6'],
        ];
        statCards.forEach((sc, i) => {
          const sx = lx + 610 + i * 268;
          glassTile(ctx, u, sx, ly + 10, 248, 146, 'rgba(255,255,255,0.15)');
          u.setFont(18, 700, MONO); u.txt(sc[0], sx + 22, ly + 52, '#9aa8c7');
          u.setFont(48, 900, SANS); u.txt(sc[1], sx + 22, ly + 116, sc[2]);
        });

        // Full-width 52-week contribution heatmap
        const my = ly + 190, mh = box.ih - 190;
        glassTile(ctx, u, lx, my, box.iw, mh, 'rgba(196,255,61,0.34)');
        u.setFont(20, 700, MONO); u.txt(`52 WEEKS · ${fmt(T.gh_active_days || 0)} ACTIVE DAYS · ${fmt(T.gh_owned_repos || 0)} OWNED REPOS`, lx + 36, my + 48, '#ffffff');
        u.txt(`PEAK: ${T.gh_peak_day_date || 'N/A'} (${fmt(T.gh_peak_day_count || 0)} CONTRIBS)`, lx + box.iw - 36, my + 48, PAL.amber, 'right');

        const cal = Array.isArray(S.github_calendar) ? S.github_calendar : [];
        const cols = 52, gridW = box.iw - 72;
        const step = gridW / cols, cell = step - 5;
        const startY = my + 86;
        const maxDay = Math.max(1, ...cal.map(d => d.contributionCount || d.count || 0));
        for (let i = 0; i < Math.min(364, cal.length || 364); i++) {
          const w = Math.floor(i / 7), d = i % 7;
          const cnt = cal[i] ? (cal[i].contributionCount || cal[i].count || 0) : 0;
          const reveal = (w / cols) <= e;
          const ratio = cnt / Math.max(1, maxDay * 0.25);
          ctx.fillStyle = !reveal ? 'rgba(255,255,255,0.03)' :
            cnt === 0 ? 'rgba(255,255,255,0.07)' :
            ratio > 2.2 ? PAL.amber : ratio > 1.0 ? PAL.lime : ratio > 0.35 ? '#4fd96c' : '#1c6b42';
          u.rr(lx + 36 + w * step, startY + d * (cell + 10), cell, cell, 5); ctx.fill();
        }
        u.setFont(19, 600, MONO);
        u.txt(`LOCAL GIT: ${fmt(T.git_commits || 0)} SHA-DEDUPED COMMITS · +${shortNum(T.git_lines_added || 0)} / -${shortNum(T.git_lines_deleted || 0)} LOC ACROSS ${fmt(T.git_repos || 0)} REPOS`, lx + 36, my + mh - 30, '#9aa8c7');
      }
    },
    // 5. Humans vs. AI · Full Comms Ledger
    {
      dur: 4.2,
      draw(ctx, W, H, p, t) {
        const u = makeCtxTools(ctx, W, H);
        drawRaycastBg(ctx, W, H, t, 'rgba(255,61,129,0.24)', 'rgba(34,225,255,0.20)');
        const box = drawRaycastWindow(ctx, u, 4, 7, `${ownerCmd} --comms`, 'HUMANS VS. AI', p);
        const e = ease(p * 1.45);
        const lx = box.ix, ly = box.iy;
        const hp = T.prompts_human || 0, a2a = T.prompts_agent_to_agent || 0;
        const amp = (T.words_you || 0) > 0 ? Math.round((T.words_back_est || 0) / T.words_you) : 0;
        const aiVsEmail = (email.sent_count || 0) > 0 ? (hp / email.sent_count).toFixed(1) : '0';

        u.setFont(22, 700, MONO); u.txt('TEXTS, EMAILS & AI LEDGER', lx, ly + 30, '#ff6b9e');
        u.setFont(128, 900, SANS);
        ctx.fillStyle = metallicGrad(ctx, lx, ly + 150, 620);
        ctx.textAlign = 'left'; ctx.fillText(fmt((humanTotal || a2a) * e), lx - 4, ly + 162);
        u.setFont(28, 700, SANS);
        u.wrap(
          humanTotal > 0
            ? `texts & emails crossed your life. You sent ${aiVsEmail}x more AI prompts than emails.`
            : `agent-to-agent messages vs ${fmt(hp)} human prompts.`,
          lx, ly + 220, 620, 40, '#ff85b3'
        );

        glassTile(ctx, u, lx, ly + 356, 620, 326, 'rgba(196,255,61,0.34)');
        u.setFont(20, 700, MONO); u.txt('WORD AMPLIFICATION RATIO', lx + 32, ly + 408, '#9aa8c7');
        u.setFont(96, 900, SANS); u.txt(`${fmt(amp * e)}x BACK`, lx + 32, ly + 516, PAL.lime);
        u.setFont(24, 500, SANS);
        u.wrap(`${shortNum(T.words_you || 0)} words typed into AI returned ${shortNum(T.words_back_est || 0)} words of code, reasoning, and prose.`, lx + 32, ly + 576, 556, 34, '#d1dbf2');

        // Right: 3 Raycast command-style channel cards
        const rx = lx + 670, rw = box.iw - 670, gap = 22, rh = (box.ih - gap * 2) / 3;
        const channels = [
          ['T', `TEXTS (IMESSAGE / SMS) · ${fmt(imsg.unique_threads || 0)} THREADS`, 'SENT', fmt((imsg.sent_count || 0) * e), 'RECEIVED', fmt((imsg.received_count || 0) * e), PAL.cyan, 'rgba(34,225,255,0.34)'],
          ['E', `EMAILS · ${email.accounts_count || 1} ACCOUNTS`, 'SENT', fmt((email.sent_count || 0) * e), 'RECEIVED', fmt((email.received_count || 0) * e), PAL.amber, 'rgba(255,159,28,0.34)'],
          ['A', `AI FLEET · ${browser.web_ai_visits ? ((hp / browser.web_ai_visits).toFixed(1) + 'X LOCAL VS WEB') : 'LOCAL FIRST'}`, 'PROMPTS SENT', fmt(hp * e), 'AGENT-TO-AGENT', fmt(a2a * e), PAL.lime, 'rgba(196,255,61,0.34)'],
        ];
        channels.forEach((c, idx) => {
          const cy = ly + idx * (rh + gap);
          glassTile(ctx, u, rx, cy, rw, rh, c[7]);
          drawKeycap(ctx, u, c[0], rx + 28, cy + 26, 36, 34, true);
          u.setFont(19, 700, MONO); u.txt(c[1], rx + 80, cy + 49, c[6]);
          const mid = rx + rw / 2 + 12;
          u.setFont(17, 600, MONO); u.txt(c[2], rx + 28, cy + 98, '#8d9bbd');
          u.setFont(62, 900, SANS); u.txt(c[3], rx + 28, cy + 168, '#ffffff');
          ctx.strokeStyle = 'rgba(255,255,255,0.1)'; ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.moveTo(mid - 26, cy + 78); ctx.lineTo(mid - 26, cy + rh - 24); ctx.stroke();
          u.setFont(17, 600, MONO); u.txt(c[4], mid, cy + 98, '#8d9bbd');
          u.setFont(62, 900, SANS); u.txt(c[5], mid, cy + 168, c[6]);
        });
      }
    },
    // 6. Shell Leverage, Fleet & Voice
    {
      dur: 4.0,
      draw(ctx, W, H, p, t) {
        const u = makeCtxTools(ctx, W, H);
        drawRaycastBg(ctx, W, H, t, 'rgba(124,92,255,0.26)', 'rgba(34,225,255,0.20)');
        const box = drawRaycastWindow(ctx, u, 5, 7, `${ownerCmd} --fleet`, 'FLEET & LEVERAGE', p);
        const e = ease(p * 1.45);
        const lx = box.ix, ly = box.iy;

        u.setFont(22, 700, MONO); u.txt('AGENT-TO-HUMAN SHELL RATIO', lx, ly + 30, PAL.cyan);
        u.setFont(148, 900, SANS);
        ctx.fillStyle = metallicGrad(ctx, lx, ly + 160, 560);
        ctx.textAlign = 'left'; ctx.fillText(`${((T.leverage_ratio || 0) * e).toFixed(1)}x`, lx - 6, ly + 174);
        u.setFont(27, 700, SANS);
        u.wrap(`${fmt(T.shell_commands || 0)} agent shell commands vs ${fmt(T.human_shell_commands || 0)} typed by hand.`, lx, ly + 230, 680, 38, PAL.cyan);

        // 2x2 craft mini-cards on left
        const mini = [
          ['SUBAGENTS SPAWNED', fmt((T.subagents_spawned || 0) * e), PAL.lime],
          ['MEMORY VAULT', fmt((T.vault_total_records || 0) * e), '#ffffff'],
          ['TASKS TRACKED', T.sunsama_tasks ? `${T.sunsama_tasks}+ (${T.sunsama_hours}h)` : fmt(T.t3_threads || 0), PAL.amber],
          ['DANGER COMMANDS', `${shell.sudo_count || 0} sudo · ${shell.rm_rf_count || 0} rm -rf`, '#ff6b9e'],
        ];
        mini.forEach((m, i) => {
          const mx = lx + (i % 2) * 350, my = ly + 332 + Math.floor(i / 2) * 182;
          glassTile(ctx, u, mx, my, 328, 160, 'rgba(255,255,255,0.14)');
          u.setFont(18, 700, MONO); u.txt(m[0], mx + 24, my + 48, '#9aa8c7');
          u.setFont(i === 3 ? 34 : 46, 900, SANS); u.txt(m[1], mx + 24, my + 118, m[2]);
        });

        // Right: Linked Fleet list + Caught at Dawn Quote
        const rx = lx + 740, rw = box.iw - 740;
        glassTile(ctx, u, rx, ly, rw, 390, 'rgba(196,255,61,0.28)');
        u.setFont(20, 700, MONO); u.txt(`LINKED MACHINE FLEET · ${fleet.length || 1} NODES`, rx + 32, ly + 48, PAL.lime);
        (fleet.length ? fleet.slice(0, 5) : [{ name: 'Primary Machine', role: 'Local workstation' }]).forEach((node, idx) => {
          const fy = ly + 96 + idx * 56;
          ctx.fillStyle = '#28c840';
          ctx.beginPath(); ctx.arc(rx + 42, fy - 6, 6, 0, Math.PI * 2); ctx.fill();
          u.setFont(24, 700, SANS); u.txt(node.name, rx + 64, fy, '#ffffff');
          u.setFont(19, 600, MONO); u.txt(node.role || '', rx + rw - 32, fy, '#8d9bbd', 'right');
        });

        glassTile(ctx, u, rx, ly + 414, rw, box.ih - 414, 'rgba(255,61,129,0.34)');
        u.setFont(19, 700, MONO); u.txt(`CAUGHT ON DISK · ${E.quote_time || 'DAWN'}`, rx + 32, ly + 462, '#ff6b9e');
        u.setFont(38, 800, SANS); u.wrap(`"${E.quote_text || E.one_line}"`, rx + 32, ly + 526, rw - 64, 48, '#ffffff');
        u.setFont(19, 600, MONO);
        u.txt(`${fmt(T.please || 0)} PLEASE  ·  ${fmt(T.thanks || 0)} THANKS  ·  ${fmt(T.lols || 0)} LOLS`, rx + 32, ly + box.ih - 30, PAL.cyan);
      }
    },
    // 7. Finale: Raycast Poster Share Card + Floating Angled Thermal Receipt (doubles as share-16x9.png & OG card!)
    {
      dur: 5.0,
      draw(ctx, W, H, p, t) {
        const u = makeCtxTools(ctx, W, H);
        drawRaycastBg(ctx, W, H, t, 'rgba(255,90,95,0.28)', 'rgba(124,92,255,0.26)');
        const box = drawRaycastWindow(ctx, u, 6, 7, ownerCmd, `${DATA.year} RECEIPT`, p);
        const lx = box.ix, ly = box.iy;

        // Left side: Poster-grade summary card
        u.setFont(22, 700, MONO); u.txt(`${(DATA.name || 'MY').toUpperCase()}'S YEAR ON DISK · ${DATA.year}`, lx, ly + 28, PAL.lime);
        u.setFont(76, 900, SANS);
        ctx.fillStyle = metallicGrad(ctx, lx, ly + 110, 820);
        ctx.textAlign = 'left';
        const lines = E.persona.toUpperCase().split(' ');
        const midSplit = Math.ceil(lines.length / 2);
        ctx.fillText(lines.slice(0, midSplit).join(' '), lx, ly + 114);
        ctx.fillText(lines.slice(midSplit).join(' '), lx, ly + 196);

        // 2x2 dense high-impact stats
        const kpis = [
          ['VERIFIED TOKENS', shortNum(T.tokens_verified || 0), 'Claude · Codex · Gemini', PAL.lime],
          ['EST. LIST API', usd(T.api_list_usd || 0), `${T.arbitrage_multiplier || 0}x subscription value`, PAL.amber],
          ['GITHUB CONTRIBS', fmt(ghContribs || T.git_commits || 0), `${T.gh_streak || 0}d streak · ${fmt(T.gh_prs_merged || 0)} PRs`, PAL.cyan],
          [humanTotal > 0 ? 'TEXTS & EMAILS' : 'SHELL LEVERAGE', humanTotal > 0 ? fmt(humanTotal) : `${T.leverage_ratio || 0}x`, humanTotal > 0 ? `${shortNum(imsg.sent_count || 0)} texts · ${fmt(email.sent_count || 0)} emails sent` : `${fmt(T.shell_commands || 0)} agent cmds`, '#ff7ab6'],
        ];
        kpis.forEach((k, idx) => {
          const kx = lx + (idx % 2) * 440, ky = ly + 240 + Math.floor(idx / 2) * 168;
          glassTile(ctx, u, kx, ky, 418, 148, 'rgba(255,255,255,0.16)');
          u.setFont(17, 700, MONO); u.txt(k[0], kx + 24, ky + 40, '#9aa8c7');
          u.setFont(54, 900, SANS); u.txt(k[1], kx + 24, ky + 102, k[3]);
          u.setFont(18, 600, MONO); u.txt(k[2], kx + 24, ky + 132, '#c5d0ea');
        });

        // Mini 52-week heatmap strip under KPIs
        const hy = ly + 586;
        const cal = Array.isArray(S.github_calendar) ? S.github_calendar : [];
        const step = 858 / 52, cell = step - 3.5;
        const maxDay = Math.max(1, ...cal.map(d => d.contributionCount || d.count || 0));
        for (let i = 0; i < Math.min(364, cal.length || 364); i++) {
          const w = Math.floor(i / 7), d = i % 7;
          const cnt = cal[i] ? (cal[i].contributionCount || cal[i].count || 0) : 0;
          const ratio = cnt / Math.max(1, maxDay * 0.25);
          ctx.fillStyle = cnt === 0 ? 'rgba(255,255,255,0.08)' :
            ratio > 2.2 ? PAL.amber : ratio > 1.0 ? PAL.lime : ratio > 0.35 ? '#4fd96c' : '#1c6b42';
          u.rr(lx + w * step, hy + d * (cell + 2.5), cell, cell, 2.5); ctx.fill();
        }

        // Right side: Floating slightly tilted serrated warm-paper Thermal Receipt!
        ctx.save();
        const rx = lx + 960, ry = ly - 10, rw = 650, rh = 696;
        ctx.translate(rx + rw / 2, ry + rh / 2);
        ctx.rotate(-0.022);
        ctx.translate(-(rx + rw / 2), -(ry + rh / 2));

        ctx.shadowColor = 'rgba(0,0,0,0.65)'; ctx.shadowBlur = 46; ctx.shadowOffsetY = 22;
        ctx.fillStyle = PAL.paper; ctx.fillRect(rx, ry, rw, rh);
        ctx.shadowColor = 'transparent';

        const teeth = Math.round(rw / 24), tw = rw / teeth;
        for (let i = 0; i < teeth; i++) {
          ctx.beginPath(); ctx.moveTo(rx + i * tw, ry); ctx.lineTo(rx + (i + 0.5) * tw, ry - 11); ctx.lineTo(rx + (i + 1) * tw, ry); ctx.fill();
          ctx.beginPath(); ctx.moveTo(rx + i * tw, ry + rh); ctx.lineTo(rx + (i + 0.5) * tw, ry + rh + 11); ctx.lineTo(rx + (i + 1) * tw, ry + rh); ctx.fill();
        }
        let y = ry + 62;
        const pad = 40;
        const dash = () => {
          ctx.strokeStyle = PAL.ink; ctx.lineWidth = 2; ctx.setLineDash([7, 5]);
          ctx.beginPath(); ctx.moveTo(rx + pad, y); ctx.lineTo(rx + rw - pad, y); ctx.stroke();
          ctx.setLineDash([]); y += 34;
        };
        u.setFont(34, 900, SANS); u.txt(`${(DATA.name || 'MY').toUpperCase()} ON DISK ${DATA.year}`, rx + rw / 2, y, PAL.ink, 'center'); y += 28;
        u.setFont(16, 600, MONO); u.txt('LOCAL-FIRST TELEMETRY RECEIPT', rx + rw / 2, y, '#4a453c', 'center'); y += 24; dash();

        const rRows = [
          ['VERIFIED TOKENS', shortNum(T.tokens_verified || 0)],
          ['EST. API VALUE', `${usd(T.api_list_usd || 0)} (${T.arbitrage_multiplier || 0}X)`],
          ['DIRECT PROMPTS', fmt(T.prompts_human || 0)],
          ['GITHUB CONTRIBS', `${fmt(ghContribs || T.git_commits || 0)} (${T.gh_streak || 0}D)`],
          ['LOCAL GIT LOC', `+${shortNum(T.git_lines_added || 0)} / -${shortNum(T.git_lines_deleted || 0)}`],
          ['SHELL LEVERAGE', `${T.leverage_ratio || 0}X AGENT`],
          ['TEXTS OUT / IN', imsg.present ? `${shortNum(imsg.sent_count || 0)} / ${shortNum(imsg.received_count || 0)}` : fmt(T.prompts_agent_to_agent || 0)],
          ['EMAILS (6 ACCTS)', email.present ? `${shortNum(email.sent_count || 0)} / ${shortNum(email.received_count || 0)}` : `${fmt(browser.total_visits || 0)} VISITS`],
        ];
        rRows.forEach(r => {
          u.setFont(19, 600, MONO); u.txt(r[0], rx + pad, y, PAL.ink);
          u.setFont(19, 800, MONO); u.txt(r[1], rx + rw - pad, y, PAL.ink, 'right');
          y += 38;
        });
        y -= 4; dash();
        u.setFont(15, 700, MONO); u.txt('ARCHETYPE', rx + pad, y, '#595349'); y += 32;
        u.setFont(28, 900, SANS); u.txt(E.persona.toUpperCase(), rx + pad, y, PAL.ink); y += 36; dash();

        let seed = 1337;
        const rn = () => (seed = (seed * 9301 + 49297) % 233280) / 233280;
        for (let bx = rx + pad; bx < rx + rw - pad - 4;) {
          const bw = 2 + Math.floor(rn() * 5);
          ctx.fillStyle = PAL.ink; ctx.fillRect(bx, y - 8, bw, 52);
          bx += bw + 2 + Math.floor(rn() * 4);
        }
        y += 66;
        u.setFont(16, 700, MONO); u.txt('YEARONDISK.COM · ZERO UPLOADS', rx + rw / 2, y, PAL.ink, 'center');
        ctx.restore();
      }
    }
  ];
  return scenes;
}

const WIDE_SCENES = buildWideScenes();

window.__YOD_WIDE_META = () => ({
  count: WIDE_SCENES.length,
  totalDuration: WIDE_SCENES.reduce((a, s) => a + s.dur, 0),
});

window.__YOD_RENDER_16X9_CARD = () => {
  document.body.classList.add('render-mode');
  renderCanvas.width = 1920; renderCanvas.height = 1080;
  WIDE_SCENES[WIDE_SCENES.length - 1].draw(renderCtx, 1920, 1080, 1, 0);
  return renderCanvas.toDataURL('image/png');
};

window.__YOD_RENDER_16X9_FRAME = (tSec) => {
  document.body.classList.add('render-mode');
  if (renderCanvas.width !== 1920 || renderCanvas.height !== 1080) {
    renderCanvas.width = 1920; renderCanvas.height = 1080;
  }
  let acc = 0, idx = WIDE_SCENES.length - 1, localT = 0;
  for (let i = 0; i < WIDE_SCENES.length; i++) {
    if (tSec < acc + WIDE_SCENES[i].dur || i === WIDE_SCENES.length - 1) {
      idx = i; localT = Math.max(0, tSec - acc); break;
    }
    acc += WIDE_SCENES[i].dur;
  }
  const scene = WIDE_SCENES[idx];
  const p = clamp(localT / scene.dur, 0, 1);
  const xfade = 0.35;
  if (idx > 0 && localT < xfade) {
    WIDE_SCENES[idx - 1].draw(offW1.getContext('2d'), 1920, 1080, 1, tSec);
    scene.draw(offW2.getContext('2d'), 1920, 1080, p, tSec);
    renderCtx.clearRect(0, 0, 1920, 1080);
    renderCtx.globalAlpha = 1;
    renderCtx.drawImage(offW1, 0, 0);
    renderCtx.globalAlpha = ease(localT / xfade);
    renderCtx.drawImage(offW2, 0, 0);
    renderCtx.globalAlpha = 1;
  } else {
    scene.draw(renderCtx, 1920, 1080, p, tSec);
  }
  return renderCanvas.toDataURL('image/jpeg', 0.92);
};

renderSiteContent();
if (!new URLSearchParams(location.search).has('render')) {
  requestAnimationFrame(tick);
} else {
  document.body.classList.add('render-mode');
}
</script>
</body>
</html>
"""


def sanitize_for_site(data: dict) -> dict:
    """Keep only aggregate public-safe fields rendered by the personal microsite.
    Drops top_domains, top_repos, top_pr_repos, task categories, shell args, and unused raw blobs."""
    s = data.get("sources") or {}
    t = data.get("totals") or {}
    b = data.get("breakdowns") or {}
    e = data.get("editorial") or {}

    allowed_totals = (
        "tokens_verified", "tokens_claude_full", "tokens_codex", "tokens_gemini",
        "api_list_usd", "api_claude_usd", "api_codex_usd", "api_gemini_usd",
        "annual_sub_usd", "arbitrage_multiplier", "cache_hit_pct",
        "prompts_human", "prompts_agent_to_agent", "prompts_mobile",
        "words_you", "words_back_est", "t3_threads", "subagents_spawned",
        "shell_commands", "human_shell_commands", "leverage_ratio",
        "file_edits", "claude_tool_calls", "dynamic_tools",
        "git_commits", "git_repos", "git_lines_added", "git_lines_deleted", "git_lines_net",
        "gh_contributions", "gh_owned_repos", "gh_active_days", "gh_streak",
        "gh_peak_day_date", "gh_peak_day_count", "gh_prs_authored", "gh_prs_merged",
        "vault_total_records", "sunsama_tasks", "sunsama_hours",
        "prompt_streak", "please", "thanks", "lols", "linked_prs",
        "texts_sent", "texts_received", "emails_sent", "emails_received", "email_accounts",
    )
    cal = [
        {"date": d.get("date", ""), "contributionCount": d.get("contributionCount", d.get("count", 0))}
        for d in (s.get("github_calendar") or [])
        if isinstance(d, dict)
    ]
    sh = s.get("shell") or {}
    br = s.get("browser") or {}
    im = s.get("imessage") or {}
    em = s.get("email") or {}
    fl = [
        {"name": str(n.get("name", "")), "role": str(n.get("role", "")), "status": str(n.get("status", "online"))}
        for n in (s.get("fleet") or [])
        if isinstance(n, dict)
    ]
    return {
        "v": data.get("v", 3),
        "year": data.get("year", 2026),
        "generated_at": str(data.get("generated_at", ""))[:10],
        "name": str(data.get("name", "")),
        "totals": {k: t[k] for k in allowed_totals if k in t},
        "sources": {
            "github_calendar": cal,
            "shell": {
                "present": bool(sh.get("present")),
                "sudo_count": sh.get("sudo_count", 0),
                "rm_rf_count": sh.get("rm_rf_count", 0),
                "typo_count": sh.get("typo_count", 0),
            },
            "browser": {
                "present": bool(br.get("present")),
                "browsers_read": br.get("browsers_read", 0),
                "total_visits": br.get("total_visits", 0),
                "localhost_visits": br.get("localhost_visits", 0),
                "web_ai_visits": br.get("web_ai_visits", 0),
            },
            "imessage": {
                "present": bool(im.get("present")),
                "sent_count": im.get("sent_count", 0),
                "received_count": im.get("received_count", 0),
                "total_count": im.get("total_count", 0),
                "unique_threads": im.get("unique_threads", 0),
            },
            "email": {
                "present": bool(em.get("present")),
                "sent_count": em.get("sent_count", 0),
                "received_count": em.get("received_count", 0),
                "total_count": em.get("total_count", 0),
                "accounts_count": em.get("accounts_count", 0),
            },
            "fleet": fl,
        },
        "breakdowns": {
            "prompts_by_synth": b.get("prompts_by_synth", {}),
            "by_hour_prompts": b.get("by_hour_prompts", []),
            "peak_hour": b.get("peak_hour", 9),
            "dawn_share_pct": b.get("dawn_share_pct", 0),
            "weekend_share_pct": b.get("weekend_share_pct", 0),
            "busiest_day": b.get("busiest_day", ""),
            "catchphrases": (b.get("catchphrases") or [])[:5],
            "top_models": (b.get("top_models") or [])[:8],
        },
        "editorial": {
            "persona": e.get("persona", ""),
            "persona_line": e.get("persona_line", ""),
            "one_line": e.get("one_line", ""),
            "quote_time": e.get("quote_time") or e.get("dawn_quote_time") or "",
            "quote_text": e.get("quote_text") or e.get("dawn_quote_text") or "",
            "big_ideas": (e.get("big_ideas") or [])[:5],
        },
    }


def build_site(data_path: pathlib.Path, out_path: pathlib.Path, og_image: str = "", canonical_url: str = "") -> pathlib.Path:
    raw = json.loads(data_path.read_text(encoding="utf-8"))
    data = sanitize_for_site(raw)
    name = (data.get("name") or "").strip()
    year = data.get("year") or 2026
    title = f"{name}'s Year on Disk {year}" if name else f"Year on Disk {year}"
    desc = (data.get("editorial") or {}).get("one_line") or f"Local-first AI year in review for {year}. Zero uploads."
    og_lines = []
    if canonical_url:
        og_lines.append(f'<link rel="canonical" href="{canonical_url}">')
        og_lines.append(f'<meta property="og:url" content="{canonical_url}">')
    og_lines.append('<meta property="og:type" content="website">')
    og_lines.append(f'<meta property="og:title" content="{title}">')
    og_lines.append(f'<meta property="og:description" content="{desc}">')
    if og_image:
        og_lines.append(f'<meta property="og:image" content="{og_image}">')
        og_lines.append('<meta property="og:image:width" content="1200">')
        og_lines.append('<meta property="og:image:height" content="630">')
        og_lines.append('<meta name="twitter:card" content="summary_large_image">')
        og_lines.append(f'<meta name="twitter:image" content="{og_image}">')
    else:
        og_lines.append('<meta name="twitter:card" content="summary">')
    og_lines.append(f'<meta name="twitter:title" content="{title}">')
    og_lines.append(f'<meta name="twitter:description" content="{desc}">')
    og_meta = "\n".join(og_lines)
    safe_json = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")
    html = SITE_TEMPLATE.replace("__TITLE__", title).replace("__OG_META__", og_meta).replace("__DATA_JSON__", safe_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Build standalone personal Year on Disk website.")
    ap.add_argument("--data", required=True, help="Path to yearondisk JSON")
    ap.add_argument("--out", required=True, help="Output HTML file path (e.g. index.html)")
    ap.add_argument("--og-image", default="", help="Optional absolute URL for og:image / twitter:image")
    ap.add_argument("--canonical-url", default="", help="Optional canonical URL")
    args = ap.parse_args()
    out = build_site(pathlib.Path(args.data), pathlib.Path(args.out), og_image=args.og_image, canonical_url=args.canonical_url)
    print(f"Wrote personal microsite: {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
