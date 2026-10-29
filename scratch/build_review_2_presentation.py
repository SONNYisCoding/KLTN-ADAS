# -*- coding: utf-8 -*-
"""
build_review_2_presentation.py
Generates the comprehensive 28-slide HTML presentation for KLTN-ADAS Review 2 Defense.
Reuses the rich cyber-automotive UI template from Review 1 (Slides 1-4 and Slide 28/last slide),
integrates 100% authentic GPU benchmarks, and visualizes data using SVG/CSS vector charts.
"""

import os, sys

def get_html_head():
    return '''<!DOCTYPE html>
<html lang="vi">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>FA26AI50 • ADAS Capstone Project Review 2 Presentation (28 Slides)</title>

  <!-- Google Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link
    href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600;700&family=Outfit:wght@400;600;700;800&display=swap"
    rel="stylesheet">

  <style>
    :root {
      --bg-dark: #050811;
      --bg-card: rgba(13, 20, 38, 0.85);
      --bg-card-hover: rgba(22, 33, 58, 0.95);
      --border-card: rgba(56, 189, 248, 0.25);
      --border-card-active: rgba(0, 229, 255, 0.85);

      --cyan-neon: #00e5ff;
      --cyan-glow: rgba(0, 229, 255, 0.35);
      --blue-accent: #38bdf8;
      --purple-accent: #a78bfa;
      --emerald-safe: #10b981;
      --amber-warn: #f59e0b;
      --rose-alert: #f43f5e;

      --text-main: #f8fafc;
      --text-muted: #94a3b8;
      --text-sub: #64748b;

      --font-main: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
      --font-heading: 'Outfit', sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      background-color: var(--bg-dark);
      color: var(--text-main);
      font-family: var(--font-main);
      overflow: hidden;
      height: 100vh;
      width: 100vw;
      user-select: none;
      background-image: 
        radial-gradient(circle at 15% 20%, rgba(0, 229, 255, 0.05) 0%, transparent 40%),
        radial-gradient(circle at 85% 80%, rgba(167, 139, 250, 0.05) 0%, transparent 40%),
        linear-gradient(rgba(255, 255, 255, 0.015) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.015) 1px, transparent 1px);
      background-size: 100% 100%, 100% 100%, 40px 40px, 40px 40px;
    }

    /* Top Progress Bar */
    #topProgressBar {
      position: fixed;
      top: 0;
      left: 0;
      height: 3px;
      background: linear-gradient(90deg, var(--cyan-neon), var(--blue-accent), var(--purple-accent));
      box-shadow: 0 0 10px var(--cyan-glow);
      z-index: 1000;
      transition: width 0.3s ease;
    }

    /* Top HUD Navigation Header */
    header.hud-header {
      position: fixed;
      top: 3px;
      left: 0;
      right: 0;
      height: 52px;
      background: rgba(5, 8, 17, 0.88);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid rgba(56, 189, 248, 0.2);
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 24px;
      z-index: 999;
    }

    .brand-title {
      font-family: var(--font-heading);
      font-size: 16px;
      font-weight: 700;
      letter-spacing: 0.5px;
      color: #ffffff;
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .brand-badge {
      background: rgba(0, 229, 255, 0.12);
      border: 1px solid var(--cyan-neon);
      color: var(--cyan-neon);
      font-family: var(--font-mono);
      font-size: 11px;
      padding: 2px 8px;
      border-radius: 4px;
      font-weight: 700;
      letter-spacing: 1px;
    }

    .hud-controls {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .btn-hud {
      background: rgba(13, 20, 38, 0.8);
      border: 1px solid rgba(56, 189, 248, 0.3);
      color: var(--text-main);
      padding: 6px 14px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 6px;
      transition: all 0.2s ease;
      font-family: var(--font-main);
    }

    .btn-hud:hover {
      background: rgba(0, 229, 255, 0.15);
      border-color: var(--cyan-neon);
      color: var(--cyan-neon);
      box-shadow: 0 0 10px var(--cyan-glow);
    }

    .slide-counter {
      font-family: var(--font-mono);
      font-size: 13px;
      font-weight: 700;
      color: var(--cyan-neon);
      background: rgba(0, 229, 255, 0.08);
      padding: 4px 12px;
      border-radius: 6px;
      border: 1px solid rgba(0, 229, 255, 0.25);
    }

    /* Main Viewport & Slide Container */
    #viewport {
      position: absolute;
      top: 55px;
      bottom: 0;
      left: 0;
      right: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px 32px 24px 32px;
    }

    .slide {
      position: absolute;
      width: calc(100% - 64px);
      height: calc(100% - 44px);
      max-width: 1560px;
      display: none;
      flex-direction: column;
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 14px;
      padding: 24px 32px;
      backdrop-filter: blur(16px);
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
      animation: fadeInSlide 0.35s cubic-bezier(0.16, 1, 0.3, 1) forwards;
      overflow-y: auto;
    }

    .slide.active {
      display: flex;
    }

    @keyframes fadeInSlide {
      from {
        opacity: 0;
        transform: translateY(12px) scale(0.99);
      }
      to {
        opacity: 1;
        transform: translateY(0) scale(1);
      }
    }

    /* Slide Header */
    .slide-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      border-bottom: 1px solid rgba(56, 189, 248, 0.2);
      padding-bottom: 14px;
      margin-bottom: 18px;
    }

    .slide-title-wrap {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .slide-num-badge {
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 700;
      color: var(--cyan-neon);
      text-transform: uppercase;
      letter-spacing: 1.5px;
    }

    .slide-title {
      font-family: var(--font-heading);
      font-size: 22px;
      font-weight: 800;
      color: #ffffff;
      letter-spacing: 0.3px;
    }

    .slide-subtitle {
      font-size: 13px;
      color: var(--text-muted);
    }

    .slide-tag {
      background: rgba(56, 189, 248, 0.1);
      border: 1px solid rgba(56, 189, 248, 0.3);
      color: var(--blue-accent);
      font-family: var(--font-mono);
      font-size: 11px;
      padding: 4px 10px;
      border-radius: 6px;
      font-weight: 600;
      white-space: nowrap;
    }

    /* Slide Body Grid & Cards */
    .slide-body {
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }

    .grid-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
      height: 100%;
    }

    .grid-3 {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 18px;
      height: 100%;
    }

    .grid-4 {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 14px;
      height: 100%;
    }

    .card {
      background: rgba(18, 27, 48, 0.7);
      border: 1px solid var(--border-card);
      border-radius: 10px;
      padding: 16px 20px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      transition: all 0.2s ease;
    }

    .card:hover {
      border-color: var(--border-card-active);
      background: var(--bg-card-hover);
      box-shadow: 0 8px 24px rgba(0, 229, 255, 0.12);
    }

    .card-title {
      font-family: var(--font-heading);
      font-size: 15px;
      font-weight: 700;
      color: #ffffff;
      display: flex;
      align-items: center;
      gap: 8px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.08);
      padding-bottom: 6px;
    }

    .bullet-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 8px;
      font-size: 13.5px;
      color: var(--text-main);
      line-height: 1.5;
    }

    .bullet-list li {
      position: relative;
      padding-left: 18px;
    }

    .bullet-list li::before {
      content: '▹';
      position: absolute;
      left: 0;
      color: var(--cyan-neon);
      font-size: 14px;
    }

    .metric-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: rgba(5, 8, 17, 0.6);
      padding: 8px 12px;
      border-radius: 6px;
      border-left: 3px solid var(--cyan-neon);
      font-family: var(--font-mono);
      font-size: 12.5px;
    }

    .metric-val {
      font-weight: 700;
      color: var(--cyan-neon);
    }

    /* Badges */
    .badge {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 2px 8px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 600;
      font-family: var(--font-mono);
    }
    .badge-safe { background: rgba(16, 185, 129, 0.15); border: 1px solid var(--emerald-safe); color: var(--emerald-safe); }
    .badge-warn { background: rgba(245, 158, 11, 0.15); border: 1px solid var(--amber-warn); color: var(--amber-warn); }
    .badge-alert { background: rgba(244, 63, 94, 0.15); border: 1px solid var(--rose-alert); color: var(--rose-alert); }
    .badge-cyan { background: rgba(0, 229, 255, 0.12); border: 1px solid var(--cyan-neon); color: var(--cyan-neon); }

    /* Tables */
    .table-custom {
      width: 100%;
      border-collapse: collapse;
      font-size: 12.5px;
      text-align: left;
    }

    .table-custom th {
      background: rgba(0, 229, 255, 0.08);
      color: var(--cyan-neon);
      padding: 8px 10px;
      font-family: var(--font-heading);
      font-weight: 700;
      border-bottom: 1px solid rgba(0, 229, 255, 0.3);
      white-space: nowrap;
    }

    .table-custom td {
      padding: 7px 10px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.06);
      color: var(--text-main);
    }

    .table-custom tr:hover td {
      background: rgba(0, 229, 255, 0.04);
    }

    .table-custom tr.highlight td {
      background: rgba(0, 229, 255, 0.12);
      font-weight: 700;
      color: #ffffff;
      border-left: 2px solid var(--cyan-neon);
    }

    /* SVG Chart Containers */
    .chart-container {
      width: 100%;
      height: 100%;
      min-height: 220px;
      display: flex;
      flex-direction: column;
      justify-content: center;
      align-items: center;
    }

    svg.chart-svg {
      width: 100%;
      height: 100%;
      overflow: visible;
    }

    /* Overview Modal */
    #overviewModal {
      position: fixed;
      inset: 0;
      background: rgba(5, 8, 17, 0.94);
      backdrop-filter: blur(20px);
      z-index: 2000;
      display: none;
      flex-direction: column;
      padding: 40px;
      overflow-y: auto;
    }

    #overviewModal.active {
      display: flex;
    }

    .overview-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 24px;
    }

    .overview-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 16px;
    }

    .overview-card {
      background: rgba(18, 27, 48, 0.8);
      border: 1px solid var(--border-card);
      border-radius: 8px;
      padding: 16px;
      cursor: pointer;
      transition: all 0.2s ease;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .overview-card:hover {
      border-color: var(--cyan-neon);
      transform: translateY(-2px);
      box-shadow: 0 6px 18px var(--cyan-glow);
    }

    .overview-card.current {
      border-color: var(--cyan-neon);
      background: rgba(0, 229, 255, 0.12);
    }

    .overview-card .num {
      font-family: var(--font-mono);
      font-size: 11px;
      color: var(--cyan-neon);
      font-weight: 700;
    }

    .overview-card .title {
      font-size: 13px;
      font-weight: 700;
      color: #ffffff;
      line-height: 1.35;
    }

    /* Speaker Notes Drawer */
    #notesDrawer {
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      height: 260px;
      background: rgba(9, 14, 28, 0.96);
      backdrop-filter: blur(20px);
      border-top: 2px solid var(--cyan-neon);
      z-index: 1500;
      transform: translateY(100%);
      transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
      display: flex;
      flex-direction: column;
      padding: 16px 32px;
      box-shadow: 0 -10px 40px rgba(0, 0, 0, 0.7);
    }

    #notesDrawer.active {
      transform: translateY(0);
    }

    .notes-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 10px;
    }

    .notes-content {
      flex: 1;
      overflow-y: auto;
      font-size: 14px;
      color: #e2e8f0;
      line-height: 1.6;
    }
  </style>
</head>

<body>
  <!-- Progress Bar -->
  <div id="topProgressBar"></div>

  <!-- HUD Header -->
  <header class="hud-header">
    <div class="brand-title">
      <span class="brand-badge">REVIEW 2 DEFENSE</span>
      <span>HỆ THỐNG ADAS THỜI GIAN THỰC ĐA NHIỆM</span>
    </div>

    <div class="hud-controls">
      <button class="btn-hud" id="btnPrev" title="Previous Slide (← / Backspace)">◀ Prev</button>
      <div class="slide-counter"><span id="currSlideNum">01</span> / <span id="totalSlideNum">28</span></div>
      <button class="btn-hud" id="btnNext" title="Next Slide (→ / Space)">Next ▶</button>
      <button class="btn-hud" id="btnOverview" title="Slide Overview Grid (O)">⊞ Grid</button>
      <button class="btn-hud" id="btnNotes" title="Toggle Speaker Notes (N)">📝 Notes (N)</button>
      <button class="btn-hud" id="btnFullscreen" title="Toggle Fullscreen (F)">⛶ Full</button>
    </div>
  </header>

  <!-- Viewport for Presentation Slides -->
  <main id="viewport">
'''

print("get_html_head defined successfully")
