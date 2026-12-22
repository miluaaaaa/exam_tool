#!/usr/bin/env python3
"""Bundle data.json into a clean single-file static HTML quiz app matching ref_system mechanics."""
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "coa_webapp"
DATA_JSON = OUT_DIR / "data.json"
OUT_HTML = OUT_DIR / "index.html"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <meta name="theme-color" content="#4f46e5" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-title" content="组原刷题" />
  <link rel="manifest" href="/manifest.webmanifest" />
  <title>计算机组成原理 · 期末刷题系统</title>
  <style>
    :root {
      --bg: #f4f7fb;
      --bg-accent: radial-gradient(circle at 12% 0%, rgba(37, 99, 235, 0.07), transparent 42%), radial-gradient(circle at 88% 10%, rgba(14, 165, 233, 0.06), transparent 38%);
      --surface: #ffffff;
      --surface-glass: rgba(255, 255, 255, 0.86);
      --surface-2: #f1f5fa;
      --text: #0f172a;
      --muted: #5c6b7f;
      --border: #e2e8f0;
      --primary: #2563eb;
      --primary-hover: #1d4ed8;
      --primary-soft: #eff6ff;
      --ok: #16a34a;
      --ok-soft: #ecfdf5;
      --bad: #dc2626;
      --bad-soft: #fef2f2;
      --warn: #d97706;
      --warn-soft: #fffbeb;
      --shadow: 0 6px 24px rgba(15, 23, 42, 0.05), 0 1px 3px rgba(15, 23, 42, 0.04);
      --radius: 16px;
    }
    [data-theme="dark"] {
      --bg: #0b1120;
      --bg-accent: radial-gradient(circle at 15% 0%, rgba(59, 130, 246, 0.14), transparent 45%), radial-gradient(circle at 85% 10%, rgba(14, 165, 233, 0.1), transparent 40%);
      --surface: #162033;
      --surface-glass: rgba(22, 32, 51, 0.85);
      --surface-2: #1f2d45;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --border: #2c3c56;
      --primary: #60a5fa;
      --primary-hover: #3b82f6;
      --primary-soft: rgba(59, 130, 246, 0.18);
      --ok: #4ade80;
      --ok-soft: rgba(34, 197, 94, 0.16);
      --bad: #f87171;
      --bad-soft: rgba(239, 68, 68, 0.18);
      --warn: #fbbf24;
      --warn-soft: rgba(245, 158, 11, 0.16);
      --shadow: 0 8px 28px rgba(0, 0, 0, 0.35);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "PingFang SC", "Microsoft YaHei", sans-serif;
      background-color: var(--bg);
      background-image: var(--bg-accent);
      background-attachment: fixed;
      color: var(--text);
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
    }
    header {
      position: sticky;
      top: 0;
      z-index: 40;
      background: var(--surface-glass);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
    }
    .header-inner {
      width: 100%;
      max-width: 1800px;
      margin: 0 auto;
      padding: 12px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }
    .brand { display: flex; align-items: center; gap: 10px; font-weight: 800; font-size: 1.08rem; letter-spacing: -0.01em; }
    .brand-badge { background: linear-gradient(135deg, #2563eb, #0ea5e9); color: #fff; font-size: 0.74rem; padding: 3px 10px; border-radius: 999px; font-weight: 700; box-shadow: 0 2px 8px rgba(37, 99, 235, 0.25); }
    .nav-tabs { display: flex; gap: 6px; flex-wrap: wrap; }
    .tab-btn {
      border: 1px solid transparent;
      background: transparent;
      color: var(--muted);
      padding: 7px 14px;
      border-radius: 10px;
      cursor: pointer;
      font-size: 0.92rem;
      font-weight: 600;
      transition: all 0.16s ease;
    }
    .tab-btn:hover { background: var(--surface-2); color: var(--text); }
    .tab-btn.active { background: var(--primary-soft); color: var(--primary); border-color: rgba(37, 99, 235, 0.28); }
    .header-actions { display: flex; align-items: center; gap: 8px; }
    .icon-btn {
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      padding: 6px 10px;
      border-radius: 9px;
      cursor: pointer;
      font-size: 0.85rem;
    }
    .icon-btn:hover { background: var(--surface-2); }

    main { width: 100%; max-width: 1800px; margin: 14px auto 32px; padding: 0 24px; }
    .panel { display: none; }
    .panel.active { display: block; }

    /* Full-width 2-column workspace layouts */
    .split-layout {
      display: grid;
      grid-template-columns: 320px 1fr;
      gap: 16px;
      align-items: start;
    }
    .side-panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 14px;
      box-shadow: var(--shadow);
      max-height: calc(100vh - 190px);
      overflow-y: auto;
      position: sticky;
      top: 72px;
    }
    .side-list { display: flex; flex-direction: column; gap: 6px; margin-top: 10px; }
    .side-item {
      text-align: left;
      padding: 9px 11px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      cursor: pointer;
      font-size: 0.86rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }
    .side-item:hover { background: var(--surface-2); }
    .side-item.active { border-color: var(--primary); background: var(--primary-soft); color: var(--primary); font-weight: 700; }
    .round-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(520px, 1fr));
      gap: 16px;
    }
    .num-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(38px, 1fr));
      gap: 6px;
      margin-top: 10px;
    }
    .num-cell {
      height: 34px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      font-size: 0.8rem;
      font-weight: 600;
      cursor: pointer;
    }
    .num-cell.cur { border: 2px solid var(--primary); color: var(--primary); }
    .num-cell.ok { background: var(--ok-soft); border-color: var(--ok); color: var(--ok); }
    .num-cell.bad { background: var(--bad-soft); border-color: var(--bad); color: var(--bad); }
    /* Latest micro-layout: Left sticky stem+passage, Right focused single-blank choice */
    .micro-layout {
      display: grid;
      grid-template-columns: 1.25fr 1fr;
      gap: 20px;
      align-items: start;
    }
    .micro-stem {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 22px;
      box-shadow: var(--shadow);
      position: sticky;
      top: 72px;
    }
    .micro-choice {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 22px;
      box-shadow: var(--shadow);
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .blank-progress { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 6px; }
    .blank-dot {
      width: 34px;
      height: 34px;
      border-radius: 999px;
      border: 1.5px solid var(--border);
      background: var(--surface);
      color: var(--text);
      font-weight: 700;
      cursor: pointer;
    }
    .blank-dot.active { border-color: var(--primary); background: var(--primary); color: #fff; }
    .blank-dot.done-ok { border-color: var(--ok); background: var(--ok-soft); color: var(--ok); }
    .blank-dot.done-bad { border-color: var(--bad); background: var(--bad-soft); color: var(--bad); }
    .micro-options { display: flex; flex-direction: column; gap: 10px; }
    .micro-opt {
      text-align: left;
      padding: 14px 16px;
      border-radius: 12px;
      border: 1.5px solid var(--border);
      background: var(--surface);
      color: var(--text);
      font-size: 0.98rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.16s ease;
    }
    .micro-opt:hover:not(:disabled) { border-color: var(--primary); background: var(--primary-soft); transform: translateY(-1px); box-shadow: 0 4px 12px rgba(37, 99, 235, 0.1); }
    .micro-opt.ok { border-color: var(--ok); background: var(--ok-soft); color: var(--ok); }
    .micro-opt.bad { border-color: var(--bad); background: var(--bad-soft); color: var(--bad); }
    .micro-feedback {
      padding: 12px 14px;
      border-radius: 10px;
      font-size: 0.92rem;
    }
    .micro-feedback.ok { background: var(--ok-soft); border-left: 4px solid var(--ok); }
    .micro-feedback.bad { background: var(--bad-soft); border-left: 4px solid var(--bad); }
    @media (max-width: 960px) {
      .split-layout, .micro-layout { grid-template-columns: 1fr; }
      .side-panel, .micro-stem { position: static; max-height: none; }
    }

    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 12px;
      margin-bottom: 18px;
    }
    .stat-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 14px 16px;
      box-shadow: var(--shadow);
    }
    .stat-label { font-size: 0.8rem; color: var(--muted); }
    .stat-val { font-size: 1.4rem; font-weight: 700; margin-top: 2px; }
    .stat-sub { font-size: 0.78rem; color: var(--muted); margin-top: 2px; }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px;
      box-shadow: var(--shadow);
      margin-bottom: 16px;
    }
    .toolbar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 16px; }
    select, input[type="search"] {
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 8px 12px;
      font-size: 0.9rem;
      outline: none;
    }
    select:focus, input:focus { border-color: var(--primary); }
    .btn {
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      padding: 8px 14px;
      border-radius: 10px;
      cursor: pointer;
      font-size: 0.9rem;
      font-weight: 600;
    }
    .btn:hover:not(:disabled) { background: var(--surface-2); }
    .btn:disabled { opacity: 0.45; cursor: not-allowed; }
    .btn-primary { background: var(--primary); color: #fff; border-color: var(--primary); }
    .btn-primary:hover:not(:disabled) { background: var(--primary-hover); }
    .btn-warn { background: var(--warn-soft); color: var(--warn); border-color: var(--warn); }

    .pill {
      display: inline-flex;
      align-items: center;
      font-size: 0.78rem;
      padding: 3px 9px;
      border-radius: 999px;
      background: var(--surface-2);
      color: var(--muted);
      font-weight: 600;
    }
    .pill-primary { background: var(--primary-soft); color: var(--primary); }
    .pill-ok { background: var(--ok-soft); color: var(--ok); }
    .pill-bad { background: var(--bad-soft); color: var(--bad); }
    .pill-warn { background: var(--warn-soft); color: var(--warn); }

    .q-meta { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
    .q-stem { font-size: 1.08rem; font-weight: 600; margin: 10px 0 18px; white-space: pre-wrap; }
    .options { display: flex; flex-direction: column; gap: 10px; }
    .opt-btn {
      text-align: left;
      display: flex;
      align-items: flex-start;
      gap: 12px;
      padding: 13px 15px;
      border-radius: 12px;
      border: 1.5px solid var(--border);
      background: var(--surface);
      color: var(--text);
      cursor: pointer;
      font-size: 0.96rem;
    }
    .opt-btn:hover:not(:disabled) { border-color: var(--primary); background: var(--primary-soft); }
    .opt-key {
      min-width: 26px;
      height: 26px;
      border-radius: 7px;
      background: var(--surface-2);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: 0.85rem;
      flex-shrink: 0;
    }
    .opt-btn.correct { border-color: var(--ok); background: var(--ok-soft); }
    .opt-btn.correct .opt-key { background: var(--ok); color: #fff; }
    .opt-btn.wrong { border-color: var(--bad); background: var(--bad-soft); }
    .opt-btn.wrong .opt-key { background: var(--bad); color: #fff; }

    .explain-box {
      margin-top: 16px;
      padding: 14px 16px;
      border-radius: 12px;
      background: var(--surface-2);
      border-left: 4px solid var(--primary);
      font-size: 0.92rem;
      white-space: normal;
      line-height: 1.75;
    }
    .explain-box > div:last-child { white-space: pre-wrap; }
    .q-footer { margin-top: 18px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
    .kbd-hint { font-size: 0.78rem; color: var(--muted); }

    /* Dense 4-option Cloze styles */
    .cloze-passage {
      white-space: pre-wrap;
      font-size: 1.06rem;
      line-height: 2.2;
      padding: 20px 22px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 14px;
      margin-bottom: 16px;
    }
    .blank-slot {
      display: inline-block;
      padding: 1px 10px;
      margin: 0 3px;
      border-radius: 8px;
      border: 1.5px solid var(--primary);
      background: var(--surface);
      color: var(--primary);
      font-weight: 700;
      cursor: pointer;
      transition: all 0.16s ease;
    }
    .blank-slot.active { box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.22); }
    .blank-slot.filled { background: var(--primary-soft); }
    .blank-slot.ok { border: 2px solid var(--ok); background: var(--ok-soft); color: var(--ok); }
    .blank-slot.bad { border: 2px solid var(--bad); background: var(--bad-soft); color: var(--bad); }

    .blank-cards {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
      gap: 12px;
    }
    .blank-card {
      border: 1.5px solid var(--border);
      border-radius: 12px;
      padding: 12px 14px;
      background: var(--surface);
    }
    .blank-card.active { border-color: var(--primary); }
    .blank-card-title { font-size: 0.85rem; font-weight: 700; color: var(--muted); margin-bottom: 8px; }
    .blank-opts { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .b-opt {
      padding: 8px 10px;
      border-radius: 9px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      cursor: pointer;
      font-size: 0.88rem;
      text-align: left;
    }
    .b-opt:hover:not(:disabled) { border-color: var(--primary); background: var(--primary-soft); }
    .b-opt.selected { border-color: var(--primary); background: var(--primary-soft); font-weight: 700; }
    .b-opt.ok { border-color: var(--ok); background: var(--ok-soft); color: var(--ok); font-weight: 700; }
    .b-opt.bad { border-color: var(--bad); background: var(--bad-soft); color: var(--bad); font-weight: 700; }

    .progress-bar { height: 8px; background: var(--surface-2); border-radius: 999px; overflow: hidden; margin-top: 8px; }
    .progress-fill { height: 100%; background: var(--primary); transition: width 0.25s; }

    @media (max-width: 640px) {
      .header-inner { padding: 10px 12px; }
      .tab-btn { padding: 6px 10px; font-size: 0.84rem; }
      .card { padding: 15px; }
      .kbd-hint { display: none; }
    }

    /* ==================== MOBILE VIEW ROUTER (data-view="mobile") ==================== */
    .mobile-only { display: none; }
    .mobile-tabbar { display: none; }
    .mobile-overlay {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.45);
      z-index: 80;
      backdrop-filter: blur(2px);
    }
    .mobile-overlay.open { display: block; }
    .mobile-modal {
      display: none;
      position: fixed;
      left: 12px;
      right: 12px;
      bottom: 76px;
      max-height: 78vh;
      overflow-y: auto;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 16px;
      box-shadow: 0 16px 40px rgba(0,0,0,0.28);
      z-index: 95;
    }
    .mobile-modal.open { display: block; }

    html[data-view="mobile"] .desktop-only { display: none !important; }
    html[data-view="mobile"] .mobile-only { display: flex; }
    html[data-view="mobile"] body {
      padding-bottom: calc(64px + env(safe-area-inset-bottom, 0px));
    }
    html[data-view="mobile"] header {
      position: sticky;
      top: 0;
      z-index: 40;
    }
    html[data-view="mobile"] .header-inner {
      padding: 8px 12px;
      flex-wrap: nowrap;
      gap: 8px;
    }
    html[data-view="mobile"] .brand {
      font-size: 0.96rem;
      gap: 6px;
      white-space: nowrap;
    }
    html[data-view="mobile"] .brand-badge {
      font-size: 0.68rem;
      padding: 2px 7px;
    }
    html[data-view="mobile"] .nav-tabs { display: none; }
    html[data-view="mobile"] .header-actions { gap: 6px; }
    html[data-view="mobile"] .icon-btn {
      padding: 5px 8px;
      font-size: 0.82rem;
    }
    html[data-view="mobile"] main {
      margin: 8px auto 16px;
      padding: 0 10px;
    }
    html[data-view="mobile"] #statsGrid { display: none; }
    html[data-view="mobile"] .split-layout {
      grid-template-columns: 1fr;
      gap: 10px;
    }
    html[data-view="mobile"] .side-panel {
      display: none;
      position: fixed;
      left: 0;
      right: 0;
      bottom: 0;
      top: auto;
      max-height: 76vh;
      border-radius: 18px 18px 0 0;
      z-index: 90;
      padding: 16px 14px calc(18px + env(safe-area-inset-bottom, 0px));
      box-shadow: 0 -10px 32px rgba(0,0,0,0.22);
    }
    html[data-view="mobile"] .side-panel.sheet-open { display: block; overscroll-behavior: contain; }
    html[data-view="mobile"] .side-panel::before, .mobile-modal::before {
      content: ""; display: block; width: 40px; height: 5px; border-radius: 3px;
      background: var(--border); margin: -6px auto 10px; opacity: .9;
    }
    html[data-view="desktop"] .side-panel::before { display: none; }
    .sheet-dragging { transition: none !important; }
    .sheet-releasing { transition: transform .2s ease !important; }
    html[data-view="mobile"] .mobile-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 10px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--border);
    }
    html[data-view="mobile"] .card {
      padding: 12px 13px;
      border-radius: 14px;
      margin-bottom: 10px;
    }
    html[data-view="mobile"] .q-meta { margin-bottom: 8px; gap: 6px; }
    html[data-view="mobile"] .q-stem {
      font-size: 0.98rem;
      line-height: 1.55;
      margin: 6px 0 12px;
    }
    html[data-view="mobile"] .options { gap: 8px; }
    html[data-view="mobile"] .opt-btn {
      padding: 11px 12px;
      font-size: 0.92rem;
      gap: 10px;
      border-radius: 11px;
    }
    html[data-view="mobile"] .explain-box {
      margin-top: 12px;
      padding: 10px 12px;
      font-size: 0.88rem;
    }
    html[data-view="mobile"] .q-footer {
      margin-top: 14px;
      padding-top: 10px;
    }
    html[data-view="mobile"] .kbd-hint { display: none; }

    /* Mobile Cloze: compact stem + options in one viewport */
    html[data-view="mobile"] #panel-cloze > .card {
      padding: 8px 10px;
      margin-bottom: 8px;
    }
    html[data-view="mobile"] #panel-cloze .toolbar {
      gap: 6px;
    }
    html[data-view="mobile"] #panel-cloze .toolbar select {
      padding: 5px 8px;
      font-size: 0.8rem;
      flex: 1;
      min-width: 110px;
    }
    html[data-view="mobile"] #panel-cloze .toolbar .btn {
      padding: 5px 10px;
      font-size: 0.8rem;
    }
    html[data-view="mobile"] #panel-cloze .toolbar .pill {
      font-size: 0.72rem;
      width: 100%;
      justify-content: center;
    }
    html[data-view="mobile"] .micro-layout {
      grid-template-columns: 1fr;
      gap: 10px;
    }
    html[data-view="mobile"] .micro-stem {
      position: static;
      padding: 12px;
      max-height: 34vh;
      max-height: 34dvh;
      overflow-y: auto;
      border-radius: 14px;
    }
    html[data-view="mobile"] .micro-stem .cloze-passage {
      font-size: 0.92rem;
      line-height: 1.75;
      padding: 10px;
    }
    html[data-view="mobile"] .micro-choice {
      padding: 12px;
      gap: 10px;
      border-radius: 14px;
    }
    html[data-view="mobile"] .blank-dot {
      width: 28px;
      height: 28px;
      font-size: 0.8rem;
    }
    html[data-view="mobile"] .micro-options { gap: 8px; }
    html[data-view="mobile"] .micro-opt {
      padding: 11px 12px;
      font-size: 0.92rem;
      border-radius: 10px;
    }

    /* Mobile Bottom TabBar */
    html[data-view="mobile"] .mobile-tabbar {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      position: fixed;
      left: 0;
      right: 0;
      bottom: 0;
      z-index: 60;
      background: var(--surface-glass);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-top: 1px solid var(--border);
      padding: 5px 4px calc(5px + env(safe-area-inset-bottom, 0px));
    }
    .mtab-btn {
      border: none;
      background: transparent;
      color: var(--muted);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 2px;
      padding: 4px 2px;
      font-size: 0.7rem;
      font-weight: 600;
      cursor: pointer;
      border-radius: 8px;
    }
    .mtab-btn .mtab-ico { font-size: 1.15rem; line-height: 1; }
    .mtab-btn.active { color: var(--primary); }

    /* ===== UX polish ===== */
    button, .opt-btn, .micro-opt, .mtab-btn, .num-grid * { touch-action: manipulation; -webkit-tap-highlight-color: transparent; }
    html[data-view="mobile"] .opt-btn, html[data-view="mobile"] .micro-opt { min-height: 44px; }
    html[data-view="mobile"] .mtab-btn { min-height: 44px; }
    @keyframes fbShake { 0%,100% { transform: translateX(0); } 25% { transform: translateX(-6px); } 75% { transform: translateX(6px); } }
    @keyframes fbPop { 0% { transform: scale(1); } 50% { transform: scale(1.03); } 100% { transform: scale(1); } }
    .fb-wrong { animation: fbShake .28s ease; }
    .fb-right { animation: fbPop .25s ease; }
    .swipe-hint { position: fixed; top: 50%; z-index: 80; font-size: 2rem; opacity: 0; pointer-events: none; transition: opacity .15s; }
    .kbd-help { position: fixed; inset: 0; z-index: 120; display: none; align-items: center; justify-content: center; background: rgba(0,0,0,.45); }
    .kbd-help.open { display: flex; }
    .kbd-help > div { background: var(--surface, #fff); color: inherit; border-radius: 14px; padding: 20px 24px; min-width: 300px; box-shadow: 0 10px 40px rgba(0,0,0,.3); }
    .kbd-help table { border-collapse: collapse; width: 100%; font-size: .9rem; }
    .kbd-help td { padding: 6px 8px; border-bottom: 1px solid var(--border); }
    .kbd-help kbd { border: 1px solid var(--border); border-radius: 5px; padding: 1px 6px; font-family: inherit; }
    .auto-next { display: flex; align-items: center; gap: 10px; margin-top: 10px; font-size: .85rem; color: var(--ok); font-weight: 600; }
    .auto-next.warn { color: var(--warn); }
    .auto-next .btn { padding: 4px 10px; font-size: .8rem; margin-left: auto; }
    .auto-next-track { width: 64px; height: 6px; border-radius: 3px; background: var(--ok-soft); overflow: hidden; flex-shrink: 0; }
    .auto-next.warn .auto-next-track { background: var(--warn-soft); }
    .auto-next-fill { height: 100%; width: 100%; background: var(--ok); transform-origin: left; animation: autoNext linear forwards; }
    .auto-next.warn .auto-next-fill { background: var(--warn); }
    @keyframes autoNext { from { transform: scaleX(0); } to { transform: scaleX(1); } }
    @media (prefers-reduced-motion: reduce) { .auto-next-fill { animation-duration: 1500ms !important; } }

    /* ===== Mobile cloze: fit one screen, no manual scrolling ===== */
    html[data-view="mobile"] .micro-stem { max-height: 46dvh; padding: 10px; scroll-behavior: smooth; }
    html[data-view="mobile"] .micro-stem .q-meta { margin-bottom: 4px; }
    html[data-view="mobile"] .micro-stem .q-meta .pill { font-size: .7rem; padding: 1px 7px; }
    html[data-view="mobile"] .micro-stem .q-stem { font-size: .95rem !important; margin: 4px 0 8px !important; line-height: 1.5; }
    html[data-view="mobile"] .micro-stem .cloze-passage { font-size: .86rem; line-height: 1.7; padding: 8px 10px; }
    html[data-view="mobile"] .micro-stem .cloze-passage [data-bidx] { padding: 0 6px; }
    html[data-view="mobile"] .micro-choice { padding: 10px; gap: 8px; }
    html[data-view="mobile"] .micro-options { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    html[data-view="mobile"] .micro-opt { min-height: 44px; padding: 8px 10px; font-size: .9rem; line-height: 1.35; }
    html[data-view="mobile"] .cloze-hint { display: none; }
    html[data-view="mobile"] body { overflow-x: hidden; }
    html[data-view="mobile"] main, html[data-view="mobile"] .panel, html[data-view="mobile"] .card,
    html[data-view="mobile"] .micro-layout > * { min-width: 0; max-width: 100%; }
    html[data-view="mobile"] #panel-cloze .toolbar { display: grid !important; grid-template-columns: 1fr 1fr auto; gap: 6px; }
    html[data-view="mobile"] #panel-cloze .toolbar select { min-width: 0; width: 100%; text-overflow: ellipsis; }
    html[data-view="mobile"] #panel-cloze .toolbar .pill { grid-column: 1 / -1; }
    html[data-view="mobile"] .header-inner { flex-wrap: nowrap; }
    html[data-view="mobile"] .brand { min-width: 0; white-space: nowrap; overflow: hidden; }
    html[data-view="mobile"] .micro-choice .q-footer { margin-top: 2px !important; }

    /* ===== Desktop polish ===== */
    html[data-view="desktop"] main { max-width: 1440px; margin-top: 18px; }
    html[data-view="desktop"] .header-inner { max-width: 1440px; padding: 10px 24px; }
    html[data-view="desktop"] .stats-grid { grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 16px; }
    html[data-view="desktop"] .stat-card { padding: 12px 18px; display: grid; grid-template-columns: auto 1fr; grid-template-rows: auto auto; column-gap: 16px; align-items: center; }
    html[data-view="desktop"] .stat-card .stat-label { grid-column: 2; grid-row: 1; margin: 0; }
    html[data-view="desktop"] .stat-card .stat-val { grid-column: 1; grid-row: 1 / span 2; font-size: 1.5rem; margin: 0; }
    html[data-view="desktop"] .stat-card .stat-sub,
    html[data-view="desktop"] .stat-card .progress-bar { grid-column: 2; grid-row: 2; margin: 4px 0 0; }
    html[data-view="desktop"] .split-layout { grid-template-columns: 300px minmax(0, 1fr); gap: 20px; }
    html[data-view="desktop"] .side-panel {
      top: 76px; max-height: calc(100vh - 196px);
      display: flex; flex-direction: column; overflow: hidden; padding: 16px;
    }
    html[data-view="desktop"] .side-panel > * { flex-shrink: 0; }
    html[data-view="desktop"] .side-panel .num-grid {
      flex: 1 1 auto; min-height: 120px; overflow-y: auto; align-content: start;
      grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 5px; padding: 2px 4px 2px 2px;
      scrollbar-width: thin;
    }
    html[data-view="desktop"] .num-cell { height: 30px; font-size: 0.76rem; border-radius: 7px; transition: transform .1s, box-shadow .1s; }
    html[data-view="desktop"] .num-cell:hover { transform: translateY(-1px); box-shadow: 0 2px 6px rgba(0,0,0,.08); }
    html[data-view="desktop"] .split-layout > .card { padding: 28px 36px 24px; }
    html[data-view="desktop"] #choiceStage, html[data-view="desktop"] #r25Stage,
    html[data-view="desktop"] #r25Summary { width: 100%; max-width: 920px; margin: 0 auto; }
    html[data-view="desktop"] .q-stem { font-size: 1.14rem; line-height: 1.8; margin: 14px 0 20px; font-weight: 600; }
    html[data-view="desktop"] .options { gap: 10px; }
    html[data-view="desktop"] .opt-btn { display: flex; align-items: center; gap: 14px; line-height: 1.5; padding: 13px 16px; border-radius: 12px; transition: border-color .15s, background .15s, transform .12s, box-shadow .15s; }
    html[data-view="desktop"] .opt-btn:hover:not(:disabled) { transform: translateX(3px); box-shadow: 0 3px 12px rgba(37, 99, 235, .10); }
    html[data-view="desktop"] .opt-key { width: 28px; height: 28px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; margin: 0 !important; line-height: 1; }
    html[data-view="desktop"] .explain-box { margin-top: 18px; padding: 14px 18px; border-radius: 12px; }
    html[data-view="desktop"] .explain-box > div:first-child { margin-bottom: 8px !important; }
    html[data-view="desktop"] .q-footer { margin-top: 22px; padding-top: 16px; border-top: 1px dashed var(--border); }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { animation-duration: .001ms !important; animation-iteration-count: 1 !important; transition-duration: .001ms !important; scroll-behavior: auto !important; }
    }
  </style>
</head>
<body>
  <header>
    <div class="header-inner">
      <div class="brand">
        <span>计算机组成原理</span>
        <span class="brand-badge">期末刷题</span>
      </div>
      <nav class="nav-tabs" id="navTabs">
        <button class="tab-btn active" data-tab="choice">选择题刷题</button>
        <button class="tab-btn" data-tab="random25">随机抽25题</button>
        <button class="tab-btn" data-tab="cloze">简答填空选择</button>
        <button class="tab-btn" data-tab="lessons">蜂考速通知识点</button>
        <button class="tab-btn" data-tab="browse">全库检索</button>
      </nav>
      <div class="header-actions">
        <button class="icon-btn mobile-only" id="btnMobileStats" title="进度与数据">📊</button>
        <button class="icon-btn desktop-only" id="btnExport">导出进度</button>
        <button class="icon-btn desktop-only" id="btnImport">导入</button>
        <input type="file" id="importFile" accept=".json" style="display:none" />
        <button class="icon-btn desktop-only" id="btnKbdHelp" title="快捷键 (?)">快捷键 ?</button>
        <button class="icon-btn" id="btnViewMode" title="切换手机版/电脑版">📱</button>
        <button class="icon-btn" id="btnTheme">🌙</button>
      </div>
    </div>
  </header>

  <main>
    <div class="stats-grid" id="statsGrid"></div>

    <!-- 1. Choice Practice (Full-width split: Left nav sheet + Right stage) -->
    <section class="panel active" id="panel-choice">
      <div class="split-layout">
        <aside class="side-panel" id="choiceSidePanel">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
            <span style="font-weight:700;font-size:0.95rem">选择题筛选与答题卡</span>
            <button class="icon-btn mobile-only" onclick="closeMobileSheets()">关闭</button>
          </div>
          <div style="display:flex;flex-direction:column;gap:8px">
            <select id="filterChapter" style="width:100%"></select>
            <select id="filterMode" style="width:100%">
              <option value="all">全部题目</option>
              <option value="unseen">仅未做</option>
              <option value="wrong">仅错题本</option>
              <option value="star">仅收藏</option>
            </select>
            <select id="filterOrder" style="width:100%">
              <option value="seq">顺序刷题</option>
              <option value="rand">随机打乱</option>
            </select>
            <button class="btn btn-primary" id="btnApplyFilter" style="width:100%">刷新题组</button>
          </div>
          <div style="margin-top:10px"><span class="pill" id="choicePoolInfo"></span></div>
          <div class="num-grid" id="choiceSheet"></div>
        </aside>
        <div class="card" style="margin-bottom:0">
          <div class="mobile-only mobile-bar">
            <span class="pill pill-primary" id="choiceMobileInfo">第 1 题</span>
            <button class="btn" style="padding:5px 10px;font-size:0.82rem" onclick="openMobileSheet('choiceSidePanel')">☰ 筛选 / 答题卡</button>
          </div>
          <div id="choiceStage"></div>
        </div>
      </div>
    </section>

    <!-- 1b. Random 25 Choice Quiz -->
    <section class="panel" id="panel-random25">
      <div class="split-layout">
        <aside class="side-panel" id="r25SidePanel">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
            <span style="font-weight:700;font-size:0.95rem">随机抽取 25 道选择题</span>
            <button class="icon-btn mobile-only" onclick="closeMobileSheets()">关闭</button>
          </div>
          <div style="display:flex;flex-direction:column;gap:8px">
            <select id="r25Chapter" style="width:100%"></select>
            <select id="r25Source" style="width:100%">
              <option value="all">全库随机抽取 25 题</option>
              <option value="unseen_first">优先未做（不足补全）</option>
              <option value="wrong_first">优先错题（不足补全）</option>
            </select>
            <button class="btn btn-primary" id="btnDraw25" style="width:100%">🎲 重新抽取 25 题</button>
          </div>
          <div style="margin-top:10px;display:flex;flex-wrap:wrap;gap:6px">
            <span class="pill pill-primary" id="r25PoolInfo"></span>
            <span class="pill" id="r25ScoreInfo"></span>
          </div>
          <div class="num-grid" id="r25Sheet"></div>
        </aside>
        <div class="card" style="margin-bottom:0">
          <div class="mobile-only mobile-bar">
            <span class="pill pill-primary" id="r25MobileInfo">1/25</span>
            <div style="display:flex;gap:6px">
              <button class="btn btn-primary" style="padding:5px 10px;font-size:0.82rem" onclick="drawRandom25()">🎲 重抽</button>
              <button class="btn" style="padding:5px 10px;font-size:0.82rem" onclick="openMobileSheet('r25SidePanel')">☰ 答题卡</button>
            </div>
          </div>
          <div id="r25Summary"></div>
          <div id="r25Stage"></div>
        </div>
      </div>
    </section>

    <!-- 2. Dense 4-option Cloze (Exact latest micro-layout: Left stem+passage, Right single-blank instant judge) -->
    <section class="panel" id="panel-cloze">
      <div class="card" style="padding:12px 18px;margin-bottom:14px">
        <div class="toolbar" style="margin-bottom:0">
          <select id="clozeType">
            <option value="all">全部（名词解释 + 简答题 + 蜂考核心）</option>
            <option value="名词解释">仅名词解释（24）</option>
            <option value="简答题">仅简答题（27）</option>
            <option value="蜂考核心考点">仅蜂考核心考点（14）</option>
          </select>
          <select id="clozeMode">
            <option value="smart" selected>智能随机（错空优先 + 新题打乱）</option>
            <option value="all">全部题目（顺序）</option>
            <option value="unseen">仅未做</option>
            <option value="wrong">仅错空巩固</option>
          </select>
          <button class="btn btn-primary" id="btnClozeShuffle">重新随机抽题</button>
          <span class="pill" id="clozePoolInfo"></span>
        </div>
      </div>
      <div id="clozeStage"></div>
    </section>

    <!-- 3. Fengkao 10-Lesson Notes -->
    <section class="panel" id="panel-lessons">
      <div class="card">
        <div class="toolbar">
          <input type="search" id="lessonSearch" placeholder="搜索蜂考 10 课时知识点（如 MAR、补码溢出、Cache、总线仲裁、DMA）..." style="flex:1;min-width:240px" />
          <span class="pill pill-primary">课时一 ~ 课时十 考前速通</span>
        </div>
        <div id="lessonsList"></div>
      </div>
    </section>

    <!-- 4. Browse & Search -->
    <section class="panel" id="panel-browse">
      <div class="card">
        <div class="toolbar">
          <input type="search" id="browseSearch" placeholder="全局检索选择题、名词解释、简答题..." style="flex:1;min-width:240px" />
          <select id="browseType">
            <option value="all">全部类型</option>
            <option value="choice">选择题</option>
            <option value="cloze">名词解释 / 简答题</option>
          </select>
          <span class="pill" id="browseCount"></span>
        </div>
        <div id="browseList"></div>
      </div>
    </section>
  </main>

  <!-- Mobile Bottom TabBar & Overlays -->
  <nav class="mobile-tabbar" id="mobileTabbar">
    <button class="mtab-btn active" data-tab="choice"><span class="mtab-ico">📝</span><span>刷题</span></button>
    <button class="mtab-btn" data-tab="random25"><span class="mtab-ico">🎲</span><span>抽25题</span></button>
    <button class="mtab-btn" data-tab="cloze"><span class="mtab-ico">✍️</span><span>填空</span></button>
    <button class="mtab-btn" data-tab="lessons"><span class="mtab-ico">⚡</span><span>蜂考</span></button>
    <button class="mtab-btn" data-tab="browse"><span class="mtab-ico">🔍</span><span>检索</span></button>
  </nav>
  <div class="mobile-overlay" id="mobileOverlay" onclick="closeMobileSheets()"></div>
  <div class="mobile-modal" id="mobileStatsModal">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
      <strong style="font-size:1rem">刷题进度与数据</strong>
      <button class="icon-btn" onclick="closeMobileSheets()">关闭</button>
    </div>
    <div id="mobileStatsBody" style="display:flex;flex-direction:column;gap:10px;margin-bottom:14px"></div>
    <div style="display:flex;gap:8px">
      <button class="btn" style="flex:1" onclick="document.getElementById('btnExport').click()">导出进度</button>
      <button class="btn" style="flex:1" onclick="document.getElementById('btnImport').click()">导入进度</button>
    </div>
  </div>

  <div class="kbd-help" id="kbdHelp" onclick="if(event.target===this)this.classList.remove('open')">
    <div>
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
        <strong>快捷键</strong><button class="icon-btn" onclick="document.getElementById('kbdHelp').classList.remove('open')">关闭</button>
      </div>
      <table>
        <tr><td><kbd>A</kbd>–<kbd>D</kbd> / <kbd>1</kbd>–<kbd>4</kbd></td><td>选择选项</td></tr>
        <tr><td><kbd>←</kbd> <kbd>→</kbd></td><td>上一题 / 下一题</td></tr>
        <tr><td><kbd>Enter</kbd></td><td>下一题</td></tr>
        <tr><td><kbd>S</kbd></td><td>收藏 / 取消收藏</td></tr>
        <tr><td><kbd>?</kbd></td><td>打开本帮助</td></tr>
        <tr><td><kbd>Esc</kbd></td><td>关闭弹窗</td></tr>
        <tr><td>手机</td><td>左右滑动切题</td></tr>
      </table>
    </div>
  </div>

  <script>
    const DATA = __COA_DATA_JSON__;

    const STORAGE_KEY = "coa_final_exam_state_v2";
    const STATE_VERSION = 3;
    const defaultState = () => ({
      version: STATE_VERSION,
      theme: (window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches) ? "dark" : "light",
      answers: {},       // choiceId -> { choice, correct, ts }
      wrongs: {},        // choiceId -> count
      stars: {},         // choiceId -> true
      clozeDone: {},     // clozeId -> { correctBlanks, totalBlanks, wrongBlanks: [blank_no] }
      clozeWrongs: {},   // clozeId -> count
    });

    let state = (() => {
      try {
        const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
        if (!saved || typeof saved !== "object" || Array.isArray(saved)) return defaultState();
        const merged = Object.assign(defaultState(), saved);
        for (const k of ["answers", "wrongs", "stars", "clozeDone", "clozeWrongs"]) {
          if (!merged[k] || typeof merged[k] !== "object" || Array.isArray(merged[k])) merged[k] = {};
        }
        merged.version = STATE_VERSION;
        return merged;
      } catch (e) {
        try { localStorage.setItem(STORAGE_KEY + "_corrupt_backup", localStorage.getItem(STORAGE_KEY) || ""); } catch {}
        return defaultState();
      }
    })();

    function saveState() {
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }
      catch (e) { console.warn("进度保存失败（存储已满或隐私模式）", e); }
      renderStats();
    }

    function applyTheme() {
      document.documentElement.setAttribute("data-theme", state.theme);
      document.getElementById("btnTheme").textContent = state.theme === "dark" ? "☀️" : "🌙";
    }
    document.getElementById("btnTheme").onclick = () => {
      state.theme = state.theme === "dark" ? "light" : "dark";
      applyTheme();
      saveState();
    };
    applyTheme();

    // ==================== DEVICE VIEW ROUTER (Mobile / Desktop) ====================
    const VIEW_PREF_KEY = "coa_view_mode_pref";
    function detectDefaultView() {
      const params = new URLSearchParams(location.search);
      const qv = params.get("view");
      if (qv === "mobile" || qv === "desktop") return qv;
      let saved = null;
      try { saved = localStorage.getItem(VIEW_PREF_KEY); } catch {}
      if (saved === "mobile" || saved === "desktop") return saved;
      return narrowMQ.matches ? "mobile" : "desktop";
    }
    var narrowMQ = window.matchMedia("(max-width: 768px)");
    function viewIsPinned() {
      const qv = new URLSearchParams(location.search).get("view");
      let saved = null; try { saved = localStorage.getItem(VIEW_PREF_KEY); } catch {}
      return qv === "mobile" || qv === "desktop" || saved === "mobile" || saved === "desktop";
    }
    const onNarrowChange = () => { if (!viewIsPinned()) applyViewMode(narrowMQ.matches ? "mobile" : "desktop", false); };
    if (narrowMQ.addEventListener) narrowMQ.addEventListener("change", onNarrowChange); else narrowMQ.addListener(onNarrowChange);
    function applyViewMode(mode, persist = false) {
      document.documentElement.setAttribute("data-view", mode);
      const btn = document.getElementById("btnViewMode");
      if (btn) {
        btn.textContent = mode === "mobile" ? "💻 电脑版" : "📱 手机版";
      }
      if (persist) { try { localStorage.setItem(VIEW_PREF_KEY, mode); } catch {} }
      closeMobileSheets();
    }
    applyViewMode(detectDefaultView(), false);
    document.getElementById("btnViewMode").onclick = () => {
      const cur = document.documentElement.getAttribute("data-view") || "desktop";
      applyViewMode(cur === "mobile" ? "desktop" : "mobile", true);
    };

    var sheetHistoryPushed = false;
    function pushSheetHistory() {
      if (!sheetHistoryPushed) { history.pushState({ coaSheet: 1 }, ""); sheetHistoryPushed = true; }
    }
    window.addEventListener("popstate", () => {
      if (sheetHistoryPushed) { sheetHistoryPushed = false; closeMobileSheets(true); }
    });
    function openMobileSheet(id) {
      closeMobileSheets(true);
      const el = document.getElementById(id);
      if (el) el.classList.add("sheet-open");
      document.getElementById("mobileOverlay").classList.add("open");
      pushSheetHistory();
    }
    function closeMobileSheets(fromHistory) {
      if (fromHistory !== true && sheetHistoryPushed) { sheetHistoryPushed = false; history.back(); }
      document.querySelectorAll(".side-panel.sheet-open").forEach(el => el.classList.remove("sheet-open"));
      const m = document.getElementById("mobileStatsModal");
      if (m) m.classList.remove("open");
      const ov = document.getElementById("mobileOverlay");
      if (ov) ov.classList.remove("open");
    }
    document.getElementById("btnMobileStats").onclick = () => {
      closeMobileSheets(true);
      pushSheetHistory();
      document.getElementById("mobileStatsBody").innerHTML = document.getElementById("statsGrid").innerHTML;
      document.getElementById("mobileStatsModal").classList.add("open");
      document.getElementById("mobileOverlay").classList.add("open");
    };

    document.getElementById("btnExport").onclick = () => {
      const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `coa_progress_${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
    };
    document.getElementById("btnImport").onclick = () => document.getElementById("importFile").click();
    document.getElementById("importFile").onchange = (e) => {
      const f = e.target.files[0];
      if (!f) return;
      const r = new FileReader();
      r.onload = () => {
        try {
          state = Object.assign(defaultState(), JSON.parse(r.result));
          applyTheme();
          saveState();
          refreshChoicePool();
          refreshClozePool();
          alert("进度导入成功！");
        } catch { alert("JSON 格式无效"); }
      };
      r.readAsText(f);
    };

    function switchTab(tabName) {
      if (typeof choiceAdvanceTimer !== "undefined" && choiceAdvanceTimer) { clearTimeout(choiceAdvanceTimer); choiceAdvanceTimer = null; }
      if (typeof r25AdvanceTimer !== "undefined" && r25AdvanceTimer) { clearTimeout(r25AdvanceTimer); r25AdvanceTimer = null; }
      if (typeof clearClozeTimer === "function") clearClozeTimer();
      closeMobileSheets();
      document.querySelectorAll("#navTabs .tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === tabName));
      document.querySelectorAll("#mobileTabbar .mtab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === tabName));
      document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
      const target = document.getElementById("panel-" + tabName);
      if (target) target.classList.add("active");
      window.scrollTo({ top: 0, behavior: "instant" });
    }
    document.querySelectorAll("#navTabs .tab-btn").forEach(btn => {
      btn.onclick = () => switchTab(btn.dataset.tab);
    });
    document.querySelectorAll("#mobileTabbar .mtab-btn").forEach(btn => {
      btn.onclick = () => switchTab(btn.dataset.tab);
    });

    function escapeHtml(s) {
      return String(s || "").replace(/[&<>"']/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
    }
    function formatMathHtml(s) {
      return escapeHtml(s).replace(/([0-9A-Za-z\)])\^(-?\d+|-[a-zA-Z]|[nk]\s*[-+]\s*\d+|[nk])/g, "$1<sup>$2</sup>");
    }
    function shuffle(arr) {
      const a = arr.slice();
      for (let i = a.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [a[i], a[j]] = [a[j], a[i]];
      }
      return a;
    }

    function renderStats() {
      const totalC = DATA.choices.length;
      const doneIds = Object.keys(state.answers);
      const correctCnt = doneIds.filter(id => state.answers[id].correct).length;
      const wrongCnt = Object.keys(state.wrongs).length;
      const acc = doneIds.length ? Math.round((correctCnt / doneIds.length) * 100) : 0;

      const totalCloze = DATA.cloze.length;
      const clozeIds = new Set(DATA.cloze.map(x => x.id));
      const clozeDoneCnt = Object.keys(state.clozeDone).filter(k => clozeIds.has(k)).length;
      const clozeWrongCnt = Object.keys(state.clozeWrongs).filter(k => clozeIds.has(k)).length;

      document.getElementById("statsGrid").innerHTML = `
        <div class="stat-card">
          <div class="stat-label">选择题进度</div>
          <div class="stat-val">${doneIds.length} / ${totalC}</div>
          <div class="progress-bar"><div class="progress-fill" style="width:${Math.round(doneIds.length/totalC*100)}%"></div></div>
        </div>
        <div class="stat-card">
          <div class="stat-label">选择题正确率 / 错题</div>
          <div class="stat-val">${acc}% <span style="font-size:0.95rem;color:var(--bad)">(${wrongCnt} 错)</span></div>
          <div class="stat-sub">已收藏 ${Object.keys(state.stars).length} 题</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">简答填空选择（多变体）</div>
          <div class="stat-val">${clozeDoneCnt} / ${totalCloze}</div>
          <div class="stat-sub">${DATA.meta.counts.variants} 套变体 / ${DATA.meta.counts.total_blanks} 空 · 错空待巩固 ${clozeWrongCnt} 题</div>
        </div>
      `;
    }

    // ==================== 1. CHOICE ====================
    const chapters = [...new Set(DATA.choices.map(q => q.chapter))];
    const schoolChoiceCnt = DATA.choices.filter(q => q.school_focus).length;
    const chapterSel = document.getElementById("filterChapter");
    chapterSel.innerHTML =
      (schoolChoiceCnt ? `<option value="school_focus">⭐ 本校期末重点（${schoolChoiceCnt}题）</option>` : "") +
      `<option value="all">全部章节（${DATA.choices.length}题）</option>` +
      chapters.map(c => `<option value="${escapeHtml(c)}">${escapeHtml(c)}（${DATA.choices.filter(q=>q.chapter===c).length}）</option>`).join("");

    let choicePool = [];
    let choiceIdx = 0;

    function refreshChoicePool() {
      const ch = chapterSel.value;
      const mode = document.getElementById("filterMode").value;
      const order = document.getElementById("filterOrder").value;
      let list = DATA.choices.filter(q => ch === "all" || (ch === "school_focus" ? !!q.school_focus : q.chapter === ch));
      if (mode === "unseen") list = list.filter(q => !state.answers[q.id]);
      if (mode === "wrong") list = list.filter(q => state.wrongs[q.id]);
      if (mode === "star") list = list.filter(q => state.stars[q.id]);
      if (order === "rand") list = shuffle(list);
      choicePool = list;
      choiceIdx = 0;
      renderChoice();
    }

    function renderChoiceSheet() {
      const sheet = document.getElementById("choiceSheet");
      if (!sheet) return;
      sheet.innerHTML = choicePool.map((q, i) => {
        const rec = state.answers[q.id];
        let cls = "num-cell";
        if (i === choiceIdx) cls += " cur";
        if (rec) cls += rec.correct ? " ok" : " bad";
        return `<button class="${cls}" data-cidx="${i}">${i + 1}</button>`;
      }).join("");
      sheet.querySelectorAll("[data-cidx]").forEach(b => {
        b.onclick = () => {
          if (choiceAdvanceTimer) { clearTimeout(choiceAdvanceTimer); choiceAdvanceTimer = null; }
          choiceIdx = parseInt(b.dataset.cidx, 10);
          closeMobileSheets();
          renderChoice();
        };
      });
    }

    function renderChoice() {
      renderChoiceSheet();
      const stage = document.getElementById("choiceStage");
      const info = document.getElementById("choicePoolInfo");
      if (!choicePool.length) {
        info.textContent = "0 题";
        stage.innerHTML = `<p style="color:var(--muted)">当前筛选条件下没有题目。</p>`;
        return;
      }
      const q = choicePool[choiceIdx];
      info.textContent = `第 ${choiceIdx + 1} / ${choicePool.length} 题`;
      const mInfo = document.getElementById("choiceMobileInfo");
      if (mInfo) mInfo.textContent = `第 ${choiceIdx + 1} / ${choicePool.length} 题`;
      const rec = state.answers[q.id];
      const isStar = !!state.stars[q.id];

      const optsHtml = Object.entries(q.options).map(([k, v]) => {
        let cls = "opt-btn";
        if (rec) {
          if (k === q.answer) cls += " correct";
          else if (k === rec.choice && k !== q.answer) cls += " wrong";
        }
        return `<button class="${cls}" data-opt="${k}" ${rec ? "disabled" : ""}>
          <span class="opt-key">${k}</span><span>${formatMathHtml(v)}</span>
        </button>`;
      }).join("");

      const explainHtml = rec ? `<div class="explain-box">
        <div style="margin-bottom:6px">${rec.correct ? `<span class="pill pill-ok">回答正确</span>` : `<span class="pill pill-bad">回答错误 · 正确答案 ${q.answer}</span>`}</div>
        <div>${q.explanation ? formatMathHtml(q.explanation) : "标准答案：" + q.answer}</div>
      </div>` : "";

      stage.innerHTML = `
        <div class="q-meta">
          <div style="display:flex;gap:6px;flex-wrap:wrap">
            <span class="pill pill-primary">${escapeHtml(q.chapter)}</span>
            <span class="pill">${escapeHtml(q.id)}</span>
            ${q.year ? `<span class="pill">${q.year}年</span>` : ""}
            ${state.wrongs[q.id] ? `<span class="pill pill-bad">错题 ×${state.wrongs[q.id]}</span>` : ""}
          </div>
          <div style="display:flex;gap:6px">
            ${rec ? `<button class="btn" id="btnRedoOne">重做</button>` : ""}
            <button class="btn ${isStar ? "btn-warn" : ""}" id="btnStar">${isStar ? "★ 已收藏" : "☆ 收藏"}</button>
          </div>
        </div>
        <div class="q-stem">${formatMathHtml(q.stem)}</div>
        <div class="options">${optsHtml}</div>
        ${explainHtml}
        <div class="q-footer">
          <div style="display:flex;gap:8px">
            <button class="btn" id="btnPrev" ${choiceIdx === 0 ? "disabled" : ""}>← 上一题</button>
            <button class="btn btn-primary" id="btnNext" ${choiceIdx >= choicePool.length - 1 ? "disabled" : ""}>下一题 →</button>
          </div>
          <span class="kbd-hint">快捷键：A/B/C/D 或 1-4 选答案 · ←/→ 切题 · S 收藏</span>
        </div>
      `;

      stage.querySelectorAll(".opt-btn").forEach(b => b.onclick = () => answerChoice(q, b.dataset.opt));
      document.getElementById("btnPrev").onclick = () => { if (choiceIdx > 0) { choiceIdx--; renderChoice(); } };
      document.getElementById("btnNext").onclick = () => { if (choiceIdx < choicePool.length - 1) { choiceIdx++; renderChoice(); } };
      document.getElementById("btnStar").onclick = () => {
        if (state.stars[q.id]) delete state.stars[q.id]; else state.stars[q.id] = true;
        saveState(); renderChoice();
      };
      const redo = document.getElementById("btnRedoOne");
      if (redo) redo.onclick = () => { delete state.answers[q.id]; saveState(); renderChoice(); };
    }

    let choiceAdvanceTimer = null;
    function answerChoice(q, opt) {
      if (choiceAdvanceTimer) { clearTimeout(choiceAdvanceTimer); choiceAdvanceTimer = null; }
      const ok = opt === q.answer;
      state.answers[q.id] = { choice: opt, correct: ok, ts: Date.now() };
      if (!ok) state.wrongs[q.id] = (state.wrongs[q.id] || 0) + 1;
      saveState();
      renderChoice();
      feedback(ok, "choiceStage");

      if (ok && choiceIdx < choicePool.length - 1) {
        const expectedIdx = choiceIdx;
        choiceAdvanceTimer = setTimeout(() => {
          choiceAdvanceTimer = null;
          if (choiceIdx === expectedIdx && choiceIdx < choicePool.length - 1) {
            choiceIdx++;
            renderChoice();
          }
        }, 550);
      }
    }

    document.getElementById("btnApplyFilter").onclick = () => { closeMobileSheets(); refreshChoicePool(); };
    document.addEventListener("keydown", (e) => {
      if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) return;
      const keyMap = { "1": 0, "2": 1, "3": 2, "4": 3, "a": 0, "b": 1, "c": 2, "d": 3 };
      const idx = keyMap[e.key.toLowerCase()];

      if (document.getElementById("panel-choice").classList.contains("active")) {
        if (!choicePool.length) return;
        const q = choicePool[choiceIdx];
        const letters = ["A", "B", "C", "D"];
        if (idx !== undefined && !state.answers[q.id] && q.options[letters[idx]]) answerChoice(q, letters[idx]);
        else if (e.key === "ArrowRight" || e.key === "Enter") { if (choiceIdx < choicePool.length - 1) { choiceIdx++; renderChoice(); } }
        else if (e.key === "ArrowLeft") { if (choiceIdx > 0) { choiceIdx--; renderChoice(); } }
        else if (e.key.toLowerCase() === "s") { if (state.stars[q.id]) delete state.stars[q.id]; else state.stars[q.id] = true; saveState(); renderChoice(); }
      } else if (document.getElementById("panel-random25").classList.contains("active")) {
        if (!r25Pool.length) return;
        const q = r25Pool[r25Idx];
        const letters = ["A", "B", "C", "D"];
        if (idx !== undefined && !r25Answers[r25Idx] && q.options[letters[idx]]) answerR25(q, letters[idx]);
        else if (e.key === "ArrowRight" || e.key === "Enter") { if (r25Idx < r25Pool.length - 1) { r25Idx++; renderR25(); } }
        else if (e.key === "ArrowLeft") { if (r25Idx > 0) { r25Idx--; renderR25(); } }
        else if (e.key.toLowerCase() === "s") { if (state.stars[q.id]) delete state.stars[q.id]; else state.stars[q.id] = true; saveState(); renderR25(); }
      } else if (document.getElementById("panel-cloze").classList.contains("active")) {
        if (!clozePool.length) return;
        if (idx !== undefined) {
          const optBtns = document.querySelectorAll("#clozeStage .micro-opt");
          if (optBtns[idx] && !optBtns[idx].disabled) optBtns[idx].click();
        } else if (e.key === "ArrowRight") {
          if (clozeIdx < clozePool.length - 1) { clozeIdx++; resetClozeTurn(true); }
        } else if (e.key === "ArrowLeft") {
          if (clozeIdx > 0) { clozeIdx--; resetClozeTurn(true); }
        }
      }
    });

    // ==================== 1b. RANDOM 25 CHOICE ====================
    const r25ChapterSel = document.getElementById("r25Chapter");
    r25ChapterSel.innerHTML =
      (schoolChoiceCnt ? `<option value="school_focus">⭐ 本校期末重点（${schoolChoiceCnt}题）</option>` : "") +
      `<option value="all">全部章节（${DATA.choices.length}题）</option>` +
      chapters.map(c => `<option value="${escapeHtml(c)}">${escapeHtml(c)}（${DATA.choices.filter(q=>q.chapter===c).length}）</option>`).join("");

    let r25Pool = [];
    let r25Idx = 0;
    let r25Answers = {}; // index -> { choice, correct }
    let r25AdvanceTimer = null;
    let r25OverlapIds = new Set();

    function drawRandom25() {
      if (r25AdvanceTimer) { clearTimeout(r25AdvanceTimer); r25AdvanceTimer = null; }
      const ch = r25ChapterSel.value;
      const src = document.getElementById("r25Source").value;
      const base = DATA.choices.filter(q => ch === "all" || (ch === "school_focus" ? !!q.school_focus : q.chapter === ch));
      const TARGET = Math.min(25, base.length);

      // Guaranteed intersection with previous 25-question set (5 questions, prioritizing previous-round wrongs)
      const prevIds = Array.isArray(state.r25PrevIds) ? state.r25PrevIds : [];
      const prevSet = new Set(prevIds);
      const prevWrongSet = new Set(
        r25Pool.map((q, i) => (r25Answers[i] && !r25Answers[i].correct ? q.id : null)).filter(Boolean)
      );
      const prevInBase = base.filter(q => prevSet.has(q.id));
      const overlapTarget = prevInBase.length
        ? Math.min(5, Math.max(1, Math.floor(TARGET / 5)), prevInBase.length)
        : 0;
      const prevWrongs = shuffle(prevInBase.filter(q => prevWrongSet.has(q.id)));
      const prevOthers = shuffle(prevInBase.filter(q => !prevWrongSet.has(q.id)));
      const carry = prevWrongs.concat(prevOthers).slice(0, overlapTarget);
      const carrySet = new Set(carry.map(q => q.id));

      const restBase = base.filter(q => !carrySet.has(q.id));
      const needFresh = Math.max(0, TARGET - carry.length);
      let fresh = [];
      if (src === "unseen_first") {
        const unseen = shuffle(restBase.filter(q => !state.answers[q.id]));
        const seen = shuffle(restBase.filter(q => state.answers[q.id]));
        fresh = unseen.concat(seen).slice(0, needFresh);
      } else if (src === "wrong_first") {
        const wrong = shuffle(restBase.filter(q => state.wrongs[q.id]));
        const rest = shuffle(restBase.filter(q => !state.wrongs[q.id]));
        fresh = wrong.concat(rest).slice(0, needFresh);
      } else {
        fresh = shuffle(restBase).slice(0, needFresh);
      }

      const picked = shuffle(carry.concat(fresh));
      r25OverlapIds = new Set(picked.filter(q => prevSet.has(q.id)).map(q => q.id));
      state.r25PrevIds = picked.map(q => q.id);
      saveState();

      r25Pool = picked;
      r25Idx = 0;
      r25Answers = {};
      renderR25();
    }

    function renderR25Sheet() {
      const sheet = document.getElementById("r25Sheet");
      if (!sheet) return;
      sheet.innerHTML = r25Pool.map((q, i) => {
        const rec = r25Answers[i];
        let cls = "num-cell";
        if (i === r25Idx) cls += " cur";
        if (rec) cls += rec.correct ? " ok" : " bad";
        return `<button class="${cls}" data-r25idx="${i}">${i + 1}</button>`;
      }).join("");
      sheet.querySelectorAll("[data-r25idx]").forEach(b => {
        b.onclick = () => {
          if (r25AdvanceTimer) { clearTimeout(r25AdvanceTimer); r25AdvanceTimer = null; }
          r25Idx = parseInt(b.dataset.r25idx, 10);
          closeMobileSheets();
          renderR25();
        };
      });
    }

    function renderR25() {
      renderR25Sheet();
      const stage = document.getElementById("r25Stage");
      const info = document.getElementById("r25PoolInfo");
      const scoreInfo = document.getElementById("r25ScoreInfo");
      const summaryEl = document.getElementById("r25Summary");
      if (!r25Pool.length) {
        info.textContent = "0 题";
        scoreInfo.textContent = "";
        summaryEl.innerHTML = "";
        stage.innerHTML = `<p style="color:var(--muted)">当前范围内没有可抽取的选择题。</p>`;
        return;
      }
      const total = r25Pool.length;
      const answeredKeys = Object.keys(r25Answers);
      const answeredCnt = answeredKeys.length;
      const okCnt = answeredKeys.filter(k => r25Answers[k].correct).length;
      const acc = answeredCnt ? Math.round((okCnt / answeredCnt) * 100) : 0;

      info.textContent = `第 ${r25Idx + 1} / ${total} 题${r25OverlapIds.size ? ` · 含上套 ${r25OverlapIds.size} 题` : ""}`;
      scoreInfo.textContent = `已答 ${answeredCnt}/${total} · 对 ${okCnt} (${acc}%)`;
      scoreInfo.className = "pill " + (answeredCnt === total ? (acc >= 80 ? "pill-ok" : "pill-warn") : "");
      const mR25 = document.getElementById("r25MobileInfo");
      if (mR25) mR25.textContent = `${r25Idx + 1}/${total} · 对 ${okCnt}`;

      if (answeredCnt === total) {
        const badCnt = total - okCnt;
        summaryEl.innerHTML = `
          <div style="padding:14px 16px;border-radius:12px;background:var(--primary-soft);border:1px solid rgba(37,99,235,0.25);margin-bottom:16px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
            <div>
              <strong>本轮 ${total} 题已完成！</strong>
              得分 <strong>${okCnt} / ${total}</strong>（正确率 ${acc}%，错题 ${badCnt} 题，已自动记入错题本）
            </div>
            <button class="btn btn-primary" id="btnR25Again">🎲 再抽 25 题</button>
          </div>`;
        document.getElementById("btnR25Again").onclick = drawRandom25;
      } else {
        summaryEl.innerHTML = "";
      }

      const q = r25Pool[r25Idx];
      const rec = r25Answers[r25Idx];
      const isStar = !!state.stars[q.id];

      const optsHtml = Object.entries(q.options).map(([k, v]) => {
        let cls = "opt-btn";
        if (rec) {
          if (k === q.answer) cls += " correct";
          else if (k === rec.choice && k !== q.answer) cls += " wrong";
        }
        return `<button class="${cls}" data-opt="${k}" ${rec ? "disabled" : ""}>
          <span class="opt-key">${k}</span><span>${formatMathHtml(v)}</span>
        </button>`;
      }).join("");

      const explainHtml = rec ? `<div class="explain-box">
        <div style="margin-bottom:6px">${rec.correct ? `<span class="pill pill-ok">回答正确</span>` : `<span class="pill pill-bad">回答错误 · 正确答案 ${q.answer}</span>`}</div>
        <div>${q.explanation ? formatMathHtml(q.explanation) : "标准答案：" + q.answer}</div>
      </div>` : "";

      stage.innerHTML = `
        <div class="q-meta">
          <div style="display:flex;gap:6px;flex-wrap:wrap">
            <span class="pill pill-primary">随机第 ${r25Idx + 1} 题</span>
            ${r25OverlapIds.has(q.id) ? `<span class="pill pill-warn">🔁 上套复现</span>` : ""}
            <span class="pill">${escapeHtml(q.chapter)}</span>
            <span class="pill">${escapeHtml(q.id)}</span>
            ${q.year ? `<span class="pill">${q.year}年</span>` : ""}
            ${state.wrongs[q.id] ? `<span class="pill pill-bad">错题 ×${state.wrongs[q.id]}</span>` : ""}
          </div>
          <div style="display:flex;gap:6px">
            ${rec ? `<button class="btn" id="btnR25RedoOne">重做本题</button>` : ""}
            <button class="btn ${isStar ? "btn-warn" : ""}" id="btnR25Star">${isStar ? "★ 已收藏" : "☆ 收藏"}</button>
          </div>
        </div>
        <div class="q-stem">${formatMathHtml(q.stem)}</div>
        <div class="options">${optsHtml}</div>
        ${explainHtml}
        <div class="q-footer">
          <div style="display:flex;gap:8px">
            <button class="btn" id="btnR25Prev" ${r25Idx === 0 ? "disabled" : ""}>← 上一题</button>
            <button class="btn btn-primary" id="btnR25Next" ${r25Idx >= total - 1 ? "disabled" : ""}>下一题 →</button>
          </div>
          <span class="kbd-hint">快捷键：A/B/C/D 或 1-4 选答案 · ←/→ 切题 · S 收藏</span>
        </div>
      `;

      stage.querySelectorAll(".opt-btn").forEach(b => b.onclick = () => answerR25(q, b.dataset.opt));
      document.getElementById("btnR25Prev").onclick = () => { if (r25Idx > 0) { r25Idx--; renderR25(); } };
      document.getElementById("btnR25Next").onclick = () => { if (r25Idx < total - 1) { r25Idx++; renderR25(); } };
      document.getElementById("btnR25Star").onclick = () => {
        if (state.stars[q.id]) delete state.stars[q.id]; else state.stars[q.id] = true;
        saveState(); renderR25();
      };
      const redo = document.getElementById("btnR25RedoOne");
      if (redo) redo.onclick = () => { delete r25Answers[r25Idx]; renderR25(); };
    }

    function answerR25(q, opt) {
      if (r25AdvanceTimer) { clearTimeout(r25AdvanceTimer); r25AdvanceTimer = null; }
      const ok = opt === q.answer;
      r25Answers[r25Idx] = { choice: opt, correct: ok };
      state.answers[q.id] = { choice: opt, correct: ok, ts: Date.now() };
      if (!ok) state.wrongs[q.id] = (state.wrongs[q.id] || 0) + 1;
      saveState();
      renderR25();
      feedback(ok, "r25Stage");

      if (ok && r25Idx < r25Pool.length - 1) {
        const expectedIdx = r25Idx;
        r25AdvanceTimer = setTimeout(() => {
          r25AdvanceTimer = null;
          if (r25Idx === expectedIdx && r25Idx < r25Pool.length - 1) {
            r25Idx++;
            renderR25();
          }
        }, 550);
      }
    }

    document.getElementById("btnDraw25").onclick = () => { closeMobileSheets(); drawRandom25(); };

    // ==================== 2. LATEST MICRO-LAYOUT CLOZE ====================
    const VARIANT_LABELS = {
      core_terms: "核心术语",
      logic_structure: "逻辑结构",
      function_effect: "功能作用",
      detail_back_half: "后半段细节",
      exam_mixed: "综合混考",
    };
    let clozePool = [];
    let clozeIdx = 0;
    let curVariantIdx = 0;
    let curBlankIdx = 0;
    let curSelections = {}; // blank_no -> chosen string

    const clozeTypeSel = document.getElementById("clozeType");
    const schoolClozeCnt = DATA.cloze.filter(x => x.school_focus).length;
    const clozeTypes = [...new Set(DATA.cloze.map(x => x.type))];
    clozeTypeSel.innerHTML =
      (schoolClozeCnt ? `<option value="school_focus">⭐ 本校期末重点（${schoolClozeCnt}）</option>` : "") +
      `<option value="all">全部（${DATA.cloze.length}题）</option>` +
      clozeTypes.map(t => `<option value="${escapeHtml(t)}">仅${escapeHtml(t)}（${DATA.cloze.filter(x => x.type === t).length}）</option>`).join("");

    function refreshClozePool(doShuffle = false) {
      const tp = document.getElementById("clozeType").value;
      const md = document.getElementById("clozeMode").value;
      let list = DATA.cloze.filter(x => tp === "all" || (tp === "school_focus" ? !!x.school_focus : x.type === tp));
      if (md === "smart") {
        const wrongBucket = list.filter(x => state.clozeWrongs[x.id]);
        const unseenBucket = list.filter(x => !state.clozeWrongs[x.id] && !state.clozeDone[x.id]);
        const doneBucket = list.filter(x => !state.clozeWrongs[x.id] && state.clozeDone[x.id]);
        list = [...shuffle(wrongBucket), ...shuffle(unseenBucket), ...shuffle(doneBucket)];
      } else {
        if (md === "unseen") list = list.filter(x => !state.clozeDone[x.id]);
        if (md === "wrong") list = list.filter(x => state.clozeWrongs[x.id]);
        if (doShuffle) list = shuffle(list);
      }
      clozePool = list;
      clozeIdx = 0;
      resetClozeTurn(true);
    }

    let clozeAdvanceTimer = null;
    function clearClozeTimer() {
      if (clozeAdvanceTimer) { clearTimeout(clozeAdvanceTimer); clozeAdvanceTimer = null; }
    }

    function resetClozeTurn(pickRandomVariant = false) {
      clearClozeTimer();
      curSelections = {};
      curBlankIdx = 0;
      if (clozePool.length && pickRandomVariant) {
        const item = clozePool[clozeIdx];
        const vs = item.variants || [];
        if (vs.length) {
          state.clozeSeenVariants = state.clozeSeenVariants || {};
          const seen = new Set(state.clozeSeenVariants[item.id] || []);
          const unseenIndices = vs.map((v, i) => ({ i, vid: v.variant_id || String(i) })).filter(x => !seen.has(x.vid)).map(x => x.i);
          const pool = unseenIndices.length ? unseenIndices : vs.map((_, i) => i);
          curVariantIdx = pool[Math.floor(Math.random() * pool.length)];
        } else {
          curVariantIdx = 0;
        }
      }
      renderCloze();
    }

    function renderCloze() {
      const stage = document.getElementById("clozeStage");
      const info = document.getElementById("clozePoolInfo");
      if (!clozePool.length) {
        info.textContent = "0 题";
        stage.innerHTML = `<div class="card"><p style="color:var(--muted)">当前筛选条件下没有题目。</p></div>`;
        return;
      }
      const item = clozePool[clozeIdx];
      const variants = item.variants || [];
      if (curVariantIdx >= variants.length) curVariantIdx = 0;
      const curV = variants[curVariantIdx];
      const blanks = curV.blanks || [];
      if (curBlankIdx >= blanks.length) curBlankIdx = 0;
      const curB = blanks[curBlankIdx];
      const vLabel = VARIANT_LABELS[curV.variant_type] || curV.variant_type || "默认";
      const answeredCnt = blanks.filter(b => !!curSelections[b.blank_no]).length;
      const allDone = answeredCnt === blanks.length;

      info.textContent = `第 ${clozeIdx + 1} / ${clozePool.length} 题 · 变体 ${curVariantIdx + 1}/${variants.length}（${vLabel}，已答 ${answeredCnt}/${blanks.length} 空）`;

      // Left passage with live instant-judge status (always show clean correct answer; red/green box indicates wrong/right)
      let passageHtml = escapeHtml(curV.cloze_text);
      blanks.forEach((b, idx) => {
        const chosen = curSelections[b.blank_no];
        let cls = "blank-slot";
        let label = `空${b.blank_no}`;
        let tip = `点击切换到空${b.blank_no}`;
        if (chosen) {
          const isOk = chosen === b.answer;
          cls += isOk ? " ok" : " bad";
          label = b.answer;
          tip = isOk ? "回答正确" : `答错 · 你的选择：${chosen}`;
        } else if (idx === curBlankIdx) {
          cls += " active";
        }
        passageHtml = passageHtml.replace(`【空${b.blank_no}】`, `<span class="${cls}" data-bidx="${idx}" title="${escapeHtml(tip)}">${escapeHtml(label)}</span>`);
      });

      // Right single-blank focused panel
      const selected = curSelections[curB.blank_no] || "";
      const isOk = selected && selected === curB.answer;
      const letters = ["A", "B", "C", "D"];
      const dotsHtml = blanks.map((b, idx) => {
        const ch = curSelections[b.blank_no];
        let cls = "blank-dot";
        if (idx === curBlankIdx) cls += " active";
        else if (ch) cls += ch === b.answer ? " done-ok" : " done-bad";
        return `<button class="${cls}" data-bidx="${idx}" title="跳到空 ${b.blank_no}">${b.blank_no}</button>`;
      }).join("");

      const optsHtml = curB.options.map((opt, oi) => {
        let cls = "micro-opt";
        if (selected) {
          if (opt === curB.answer) cls += " ok";
          else if (opt === selected) cls += " bad";
        }
        return `<button class="${cls}" data-optval="${escapeHtml(opt)}" ${selected ? "disabled" : ""}>${letters[oi]}. ${escapeHtml(opt)}</button>`;
      }).join("");

      const feedbackHtml = selected
        ? `<div class="micro-feedback ${isOk ? "ok" : "bad"}">
            <div style="font-weight:700">${isOk ? "回答正确 ✓" : "回答错误 ✗"}</div>
            <div>应填入：<b>${escapeHtml(curB.answer)}</b></div>
            ${!isOk ? `<div>你的选择：${escapeHtml(selected)}</div>` : ""}
          </div>`
        : `<div class="cloze-hint" style="font-size:0.86rem;color:var(--muted)">点击一个选项立即判定对错；全部空完成后自动保存记录。</div>`;

      const summaryHtml = allDone ? (() => {
        const okCnt = blanks.filter(b => curSelections[b.blank_no] === b.answer).length;
        return `<div class="explain-box" style="margin-top:14px">
          <div style="margin-bottom:6px">
            <span class="pill ${okCnt === blanks.length ? "pill-ok" : "pill-bad"}">本题完成：${okCnt} / ${blanks.length} 空正确</span>
            ${okCnt === blanks.length ? "" : `<span class="pill pill-warn">已自动记入错空巩固</span>`}
          </div>
          <div style="font-weight:600;margin-bottom:4px">完整标准答案：</div>
          <div>${escapeHtml(item.answer)}</div>
        </div>`;
      })() : "";

      const nextBlankIdx = blanks.findIndex((b, idx) => idx > curBlankIdx && !curSelections[b.blank_no]);
      const anyUnansweredIdx = blanks.findIndex(b => !curSelections[b.blank_no]);

      stage.innerHTML = `
        <div class="micro-layout">
          <section class="micro-stem">
            <div class="q-meta">
              <div style="display:flex;gap:6px;flex-wrap:wrap">
                <span class="pill pill-primary">${escapeHtml(item.type)}</span>
                <span class="pill">${escapeHtml(item.id)}</span>
                <span class="pill pill-warn">${escapeHtml(vLabel)} (${curVariantIdx + 1}/${variants.length})</span>
                ${state.clozeWrongs[item.id] ? `<span class="pill pill-bad">曾错空 ×${state.clozeWrongs[item.id]}</span>` : ""}
              </div>
              <button class="btn" style="padding:5px 10px;font-size:0.82rem" id="btnNextVariant">换一套挖空</button>
            </div>
            <div class="q-stem" style="margin:8px 0 14px">${escapeHtml(item.title)}</div>
            <div class="cloze-passage" style="margin-bottom:0">${passageHtml}</div>
            ${summaryHtml}
          </section>

          <section class="micro-choice">
            <div>
              <div class="blank-progress">${dotsHtml}</div>
              <div style="font-size:1.05rem;font-weight:700;margin-top:6px">空 ${curB.blank_no} <span style="font-size:0.85rem;color:var(--muted);font-weight:400">（共 ${blanks.length} 空）</span></div>
            </div>
            <div class="micro-options">${optsHtml}</div>
            ${feedbackHtml}
            <div class="q-footer" style="margin-top:6px">
              <div style="display:flex;gap:8px">
                <button class="btn" id="btnClozePrev" ${clozeIdx === 0 ? "disabled" : ""}>← 上一题</button>
                <button class="btn btn-primary" id="btnClozeNext" ${clozeIdx >= clozePool.length - 1 ? "disabled" : ""}>下一题 →</button>
              </div>
              <div style="display:flex;gap:8px">
                ${selected && !allDone ? `<button class="btn btn-primary" id="btnNextBlank">下一空 →</button>` : ""}
                ${allDone ? `<button class="btn" id="btnRetryCloze">换变体再练</button>` : ""}
              </div>
            </div>
          </section>
        </div>
      `;

      focusClozeBlank(stage);
      stage.querySelectorAll("[data-bidx]").forEach(el => {
        el.onclick = () => { curBlankIdx = parseInt(el.dataset.bidx, 10); renderCloze(); };
      });
      stage.querySelectorAll("[data-optval]").forEach(btn => {
        btn.onclick = () => {
          clearClozeTimer();
          const chosenVal = btn.dataset.optval;
          const blankOk = chosenVal === curB.answer;
          curSelections[curB.blank_no] = chosenVal;
          const doneNow = blanks.every(b => !!curSelections[b.blank_no]);
          let allOkNow = false;
          if (doneNow) {
            const wrongBlanks = blanks.filter(b => curSelections[b.blank_no] !== b.answer).map(b => b.blank_no);
            allOkNow = wrongBlanks.length === 0;
            state.clozeDone[item.id] = { correctBlanks: blanks.length - wrongBlanks.length, totalBlanks: blanks.length, wrongBlanks };
            state.clozeSeenVariants = state.clozeSeenVariants || {};
            const seenArr = state.clozeSeenVariants[item.id] || [];
            const curVid = curV.variant_id || String(curVariantIdx);
            if (!seenArr.includes(curVid)) seenArr.push(curVid);
            state.clozeSeenVariants[item.id] = seenArr;
            if (wrongBlanks.length > 0) state.clozeWrongs[item.id] = (state.clozeWrongs[item.id] || 0) + 1;
            else delete state.clozeWrongs[item.id];
            saveState();
          }
          renderCloze();

          // Auto-advance to next unanswered blank, or next question if all blanks are correct
          const expectedQIdx = clozeIdx;
          const expectedBIdx = curBlankIdx;
          if (!doneNow) {
            const nIdx = blanks.findIndex((b, idx) => idx > curBlankIdx && !curSelections[b.blank_no]);
            const fallbackIdx = blanks.findIndex(b => !curSelections[b.blank_no]);
            const targetBIdx = nIdx !== -1 ? nIdx : fallbackIdx;
            if (targetBIdx !== -1) {
              clozeAdvanceTimer = setTimeout(() => {
                clozeAdvanceTimer = null;
                if (clozeIdx === expectedQIdx && curBlankIdx === expectedBIdx) {
                  curBlankIdx = targetBIdx;
                  renderCloze();
                }
              }, blankOk ? 420 : 1100);
            }
          } else if (clozeIdx < clozePool.length - 1) {
            const ADV_MS = allOkNow ? 1500 : 2500;
            const footer = stage.querySelector(".q-footer");
            if (footer) {
              const bar = document.createElement("div");
              bar.className = allOkNow ? "auto-next" : "auto-next warn";
              const msg = allOkNow ? "全部正确，1.5s 后进入下一题" : "已完成（有错空），2.5s 后进入下一题";
              bar.innerHTML = `<div class="auto-next-track"><div class="auto-next-fill" style="animation-duration:${ADV_MS}ms"></div></div>
                <span>${msg}</span><button class="btn" type="button">停留本题</button>`;
              footer.parentNode.insertBefore(bar, footer);
              bar.querySelector("button").onclick = () => { clearClozeTimer(); bar.remove(); };
            }
            clozeAdvanceTimer = setTimeout(() => {
              clozeAdvanceTimer = null;
              if (clozeIdx === expectedQIdx && clozeIdx < clozePool.length - 1) {
                clozeIdx++;
                resetClozeTurn(true);
              }
            }, ADV_MS);
          }
        };
      });
      const nb = document.getElementById("btnNextBlank");
      if (nb) nb.onclick = () => {
        curBlankIdx = nextBlankIdx !== -1 ? nextBlankIdx : (anyUnansweredIdx !== -1 ? anyUnansweredIdx : curBlankIdx);
        renderCloze();
      };
      document.getElementById("btnNextVariant").onclick = () => {
        curVariantIdx = (curVariantIdx + 1) % Math.max(1, variants.length);
        resetClozeTurn(false);
      };
      const retryBtn = document.getElementById("btnRetryCloze");
      if (retryBtn) retryBtn.onclick = () => {
        curVariantIdx = (curVariantIdx + 1) % Math.max(1, variants.length);
        resetClozeTurn(false);
      };
      document.getElementById("btnClozePrev").onclick = () => { if (clozeIdx > 0) { clozeIdx--; resetClozeTurn(true); } };
      document.getElementById("btnClozeNext").onclick = () => { if (clozeIdx < clozePool.length - 1) { clozeIdx++; resetClozeTurn(true); } };
    }

    document.getElementById("clozeType").onchange = () => refreshClozePool(false);
    document.getElementById("clozeMode").onchange = () => refreshClozePool(false);
    document.getElementById("btnClozeShuffle").onclick = () => refreshClozePool(true);

    // ==================== 3. FENGKAO LESSONS ====================
    function renderLessons() {
      const kw = (document.getElementById("lessonSearch").value || "").trim().toLowerCase();
      const list = (DATA.lessons || []).filter(ls =>
        !kw || ls.lesson.toLowerCase().includes(kw) || ls.points.some(p => p.toLowerCase().includes(kw))
      );
      document.getElementById("lessonsList").innerHTML = list.map(ls => `
        <div style="padding:14px 0;border-bottom:1px solid var(--border)">
          <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
            <span style="font-weight:700;font-size:1.03rem">${escapeHtml(ls.lesson)}</span>
            <span class="pill pill-warn">${escapeHtml(ls.stars)}</span>
          </div>
          <ul style="margin:0;padding-left:20px;display:flex;flex-direction:column;gap:8px;font-size:0.93rem;white-space:pre-wrap">
            ${ls.points.map(p => `<li>${escapeHtml(p)}</li>`).join("")}
          </ul>
        </div>
      `).join("") || `<p style="color:var(--muted)">未找到匹配的知识点。</p>`;
    }
    document.getElementById("lessonSearch").oninput = renderLessons;

    // ==================== 4. BROWSE ====================
    function renderBrowse() {
      const kw = document.getElementById("browseSearch").value.trim().toLowerCase();
      const tp = document.getElementById("browseType").value;
      const items = [];
      if (tp === "all" || tp === "choice") {
        DATA.choices.forEach(q => {
          const blob = `${q.id} ${q.chapter} ${q.stem} ${Object.values(q.options).join(" ")} ${q.explanation}`.toLowerCase();
          if (!kw || blob.includes(kw)) items.push({ kind: "选择题", title: `[${q.id}] ${q.stem}`, body: Object.entries(q.options).map(([k,v])=>`${k}. ${v}`).join("  |  ") + `\n答案：${q.answer}` + (q.explanation ? `\n解析：${q.explanation}` : "") });
        });
      }
      if (tp === "all" || tp === "cloze") {
        DATA.cloze.forEach(x => {
          if (!kw || (x.title + x.answer).toLowerCase().includes(kw)) items.push({ kind: x.type, title: x.title, body: x.answer });
        });
      }
      document.getElementById("browseCount").textContent = `命中 ${items.length} 条`;
      document.getElementById("browseList").innerHTML = items.slice(0, 80).map(it => `
        <div style="padding:12px 0;border-bottom:1px solid var(--border)">
          <span class="pill pill-primary">${it.kind}</span>
          <div style="font-weight:600;margin-top:4px">${escapeHtml(it.title)}</div>
          <div style="font-size:0.88rem;color:var(--muted);white-space:pre-wrap;margin-top:4px">${escapeHtml(it.body)}</div>
        </div>
      `).join("") + (items.length > 80 ? `<p style="color:var(--muted);margin-top:12px">仅展示前 80 条，请输入更精确关键词缩小范围。</p>` : "");
    }
    document.getElementById("browseSearch").oninput = renderBrowse;
    document.getElementById("browseType").onchange = renderBrowse;

    // ===== Keep the current blank + options on screen (mobile) =====
    function focusClozeBlank(stage) {
      if (document.documentElement.getAttribute("data-view") !== "mobile") return;
      requestAnimationFrame(() => {
        const box = stage.querySelector(".micro-stem");
        const blank = box && box.querySelector(".cloze-passage [data-bidx].active");
        if (box && blank) {
          const br = blank.getBoundingClientRect(), cr = box.getBoundingClientRect();
          const target = box.scrollTop + (br.top - cr.top) - (box.clientHeight - br.height) / 2;
          box.scrollTop = Math.max(0, target);
        }
        // align the whole cloze area right under the sticky header
        const layout = stage.querySelector(".micro-layout");
        const header = document.querySelector("header");
        if (layout) {
          const top = layout.getBoundingClientRect().top + window.scrollY - (header ? header.offsetHeight : 0) - 6;
          if (Math.abs(window.scrollY - top) > 4) window.scrollTo({ top: Math.max(0, top), behavior: "smooth" });
        }
      });
    }

    // ===== Drag-down to close bottom sheets (mobile) =====
    function enableSheetDrag(el) {
      let y0 = 0, dy = 0, dragging = false, t0 = 0;
      el.addEventListener("touchstart", e => {
        if (document.documentElement.getAttribute("data-view") !== "mobile" || e.touches.length !== 1) return;
        if (e.target.closest("select, input, textarea")) return;
        // only start drag when content is scrolled to top
        dragging = el.scrollTop <= 0; y0 = e.touches[0].clientY; dy = 0; t0 = Date.now();
      }, { passive: true });
      el.addEventListener("touchmove", e => {
        if (!dragging) return;
        dy = e.touches[0].clientY - y0;
        if (dy <= 0) { el.style.transform = ""; return; }
        if (e.cancelable) e.preventDefault();
        el.classList.add("sheet-dragging");
        el.style.transform = `translateY(${dy}px)`;
      }, { passive: false });
      el.addEventListener("touchend", () => {
        if (!dragging) return; dragging = false;
        el.classList.remove("sheet-dragging");
        const fast = dy > 40 && (Date.now() - t0) < 250;
        if (dy > Math.min(120, el.offsetHeight * 0.25) || fast) {
          el.classList.add("sheet-releasing");
          el.style.transform = "translateY(100%)";
          setTimeout(() => { el.classList.remove("sheet-releasing"); el.style.transform = ""; closeMobileSheets(); }, 200);
        } else if (dy > 0) {
          el.classList.add("sheet-releasing"); el.style.transform = "";
          setTimeout(() => el.classList.remove("sheet-releasing"), 200);
        }
      });
    }
    document.querySelectorAll(".side-panel, #mobileStatsModal").forEach(enableSheetDrag);

    // ===== Feedback / swipe / help / PWA =====
    function feedback(ok, stageId) {
      if (!ok && navigator.vibrate) { try { navigator.vibrate(30); } catch {} }
      const el = document.getElementById(stageId);
      if (!el) return;
      const cls = ok ? "fb-right" : "fb-wrong";
      el.classList.remove("fb-right", "fb-wrong");
      void el.offsetWidth;
      el.classList.add(cls);
      setTimeout(() => el.classList.remove(cls), 320);
    }
    function sendKey(key) { document.dispatchEvent(new KeyboardEvent("keydown", { key })); }
    ["choiceStage", "r25Stage", "clozeStage"].forEach(id => {
      const el = document.getElementById(id);
      if (!el) return;
      let sx = 0, sy = 0, st = 0, tracking = false;
      el.addEventListener("touchstart", e => {
        if (e.touches.length !== 1) { tracking = false; return; }
        // don't hijack horizontal scroll inside code/passage blocks
        if (e.target.closest("pre, .cloze-passage, .micro-stem, table")) { tracking = false; return; }
        tracking = true; sx = e.touches[0].clientX; sy = e.touches[0].clientY; st = Date.now();
      }, { passive: true });
      el.addEventListener("touchend", e => {
        if (!tracking) return; tracking = false;
        const dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
        if (Date.now() - st > 600 || Math.abs(dx) < 50 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
        if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
        sendKey(dx < 0 ? "ArrowRight" : "ArrowLeft");
      }, { passive: true });
    });
    const kbdHelp = document.getElementById("kbdHelp");
    document.getElementById("btnKbdHelp").onclick = () => kbdHelp.classList.add("open");
    document.addEventListener("keydown", e => {
      if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) return;
      if (e.key === "?") { kbdHelp.classList.toggle("open"); }
      else if (e.key === "Escape") { kbdHelp.classList.remove("open"); closeMobileSheets(); }
    });
    if ("serviceWorker" in navigator && location.protocol === "https:") {
      window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {}));
    }

    renderStats();
    refreshChoicePool();
    drawRandom25();
    refreshClozePool();
    renderLessons();
    renderBrowse();
  </script>
</body>
</html>
"""

def main():
    data_text = DATA_JSON.read_text(encoding="utf-8").replace("</script>", "<\\/script>")
    html = HTML_TEMPLATE.replace("__COA_DATA_JSON__", data_text)
    OUT_HTML.write_text(html, encoding="utf-8")
    import hashlib, json as _json
    ver = hashlib.sha256(html.encode("utf-8")).hexdigest()[:12]
    (OUT_HTML.parent / "manifest.webmanifest").write_text(_json.dumps({
        "name": "计算机组成原理 · 期末刷题", "short_name": "组原刷题",
        "start_url": "/", "scope": "/", "display": "standalone",
        "background_color": "#ffffff", "theme_color": "#4f46e5", "lang": "zh-CN",
        "icons": [{"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any maskable"}],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_HTML.parent / "icon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="96" fill="#4f46e5"/>'
        '<text x="256" y="330" font-size="230" text-anchor="middle" fill="#fff" font-family="sans-serif" font-weight="700">组原</text></svg>',
        encoding="utf-8")
    (OUT_HTML.parent / "sw.js").write_text(f'''const CACHE = "coa-{ver}";
const ASSETS = ["/", "/index.html", "/manifest.webmanifest", "/icon.svg"];
self.addEventListener("install", e => {{ self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS))); }});
self.addEventListener("activate", e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); }});
self.addEventListener("fetch", e => {{
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  // network-first so updates arrive immediately; cache fallback when offline
  e.respondWith(fetch(e.request).then(r => {{ const cp = r.clone(); caches.open(CACHE).then(c => c.put(e.request, cp)); return r; }})
    .catch(() => caches.match(e.request).then(m => m || caches.match("/index.html"))));
}});
''', encoding="utf-8")
    print(f"Built {OUT_HTML} ({OUT_HTML.stat().st_size / 1024:.1f} KiB)")

if __name__ == "__main__":
    main()
