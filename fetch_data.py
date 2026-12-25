<!DOCTYPE html>
<html lang="zh-HK">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>MATCHDAY STOMP // 波友大台</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,800;0,900;1,900&family=JetBrains+Mono:wght@700;800&family=Noto+Sans+TC:wght@500;700;900&family=Syne:wght@800&display=swap" rel="stylesheet">
  <style>
    /* ==========================================================================
       STOMPBOX GIG DESIGN SYSTEM — TOKENS & RESET
       ========================================================================== */
    :root {
      --canvas: #F4F0E4;
      --surface: #FFFFFF;
      --ink: #111111;
      --secondary: #5A574F;
      --cobalt: #2743E8;
      --tomato: #FF5A36;
      --yellow: #FFD21F;
      --pink: #FF8FC7;
      --green: #16C27A;
      --steel: #D9D9D9;

      --border-thick: 3px solid #111111;
      --border-thin: 2px solid #111111;
      --shadow-box: 5px 5px 0px #111111;
      --shadow-poster: 6px 6px 0px #111111;
      --shadow-sticker: 4px 4px 0px #111111;

      --fs-scale: 1;
      --font-condensed: 'Barlow Condensed', 'Impact', 'Noto Sans TC', sans-serif;
      --font-expanded: 'Syne', 'Noto Sans TC', sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
      --font-body: 'Noto Sans TC', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    *, *::before, *::after {
      box-sizing: border-box;
    }

    html, body {
      margin: 0;
      padding: 0;
      background-color: var(--canvas);
      color: var(--ink);
      font-family: var(--font-body);
      -webkit-font-smoothing: antialiased;
      overflow-x: hidden;
    }

    /* Centered Mobile-First Poster Frame -> Responsive for iPad & Desktop */
    .app-shell {
      max-width: 460px;
      margin: 0 auto;
      min-height: 100vh;
      background-color: var(--canvas);
      position: relative;
      padding: 14px 14px 92px 14px;
    }

    /* Typography Helpers */
    .font-condensed { font-family: var(--font-condensed); font-weight: 900; }
    .font-expanded { font-family: var(--font-expanded); font-weight: 800; text-transform: uppercase; }
    .font-mono { font-family: var(--font-mono); font-weight: 700; text-transform: uppercase; }

    /* Tactile Pressable Behavior */
    .pressable {
      cursor: pointer;
      user-select: none;
      transition: transform 0.06s linear, box-shadow 0.06s linear;
    }
    .pressable:active {
      transform: translate(5px, 5px) !important;
      box-shadow: 0 0 0 var(--ink) !important;
    }
    .pressable-sm {
      cursor: pointer;
      user-select: none;
      transition: transform 0.06s linear, box-shadow 0.06s linear;
    }
    .pressable-sm:active {
      transform: translate(3px, 3px) !important;
      box-shadow: 0 0 0 var(--ink) !important;
    }

    /* Top Masthead Bar */
    .masthead {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      margin-bottom: 12px;
      padding-bottom: 10px;
      border-bottom: var(--border-thick);
    }
    .brand-title {
      font-family: var(--font-condensed);
      font-weight: 900;
      font-size: calc(22px * var(--fs-scale));
      letter-spacing: 0.5px;
      line-height: 1;
    }
    .brand-sub {
      font-family: var(--font-mono);
      font-size: calc(10px * var(--fs-scale));
      color: var(--secondary);
      margin-top: 3px;
    }
    .masthead-right {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-shrink: 0;
    }
    .live-clock-pill {
      background: var(--ink);
      color: var(--yellow);
      font-family: var(--font-mono);
      font-size: calc(11px * var(--fs-scale));
      padding: 5px 8px;
      border: var(--border-thin);
      text-align: right;
      line-height: 1.25;
      font-variant-numeric: tabular-nums;
    }
    .live-clock-date {
      display: block;
      font-size: calc(9px * var(--fs-scale));
      color: var(--steel);
    }
    .font-size-btn {
      background: var(--yellow);
      color: var(--ink);
      border: var(--border-thin);
      box-shadow: 3px 3px 0px var(--ink);
      width: 36px;
      height: 36px;
      font-family: var(--font-body);
      font-weight: 900;
      font-size: 15px;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
    }
    .font-size-btn.active {
      background: var(--ink);
      color: var(--yellow);
      box-shadow: 0 0 0 var(--ink);
      transform: translate(3px, 3px);
    }
    .font-drawer {
      background: var(--surface);
      border: var(--border-thick);
      box-shadow: var(--shadow-box);
      padding: 10px 12px;
      margin-bottom: 14px;
    }

    /* Inline Term Help Tag & Quick Glossary Popup */
    .inline-help-tag {
      display: inline-flex;
      align-items: center;
      gap: 3px;
      background: var(--pink);
      color: var(--ink);
      border: 1.5px solid var(--ink);
      box-shadow: 2px 2px 0px var(--ink);
      padding: 2px 6px;
      font-family: var(--font-body);
      font-weight: 900;
      font-size: calc(10px * var(--fs-scale));
      cursor: pointer;
      vertical-align: middle;
    }
    .term-popup-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(17, 17, 17, 0.78);
      z-index: 160;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 18px;
    }
    .term-popup-backdrop.open {
      display: flex;
    }
    .term-popup-card {
      width: 100%;
      max-width: 400px;
      background: var(--canvas);
      border: var(--border-thick);
      box-shadow: var(--shadow-poster);
      padding: 16px;
    }
    .term-example-box {
      background: var(--yellow);
      border: var(--border-thin);
      padding: 10px;
      margin-top: 10px;
      font-size: calc(12px * var(--fs-scale));
      line-height: 1.5;
    }
    .glossary-card {
      background: var(--surface);
      border: var(--border-thin);
      box-shadow: 3px 3px 0px var(--ink);
      padding: 12px;
      margin-bottom: 10px;
    }
    .glossary-term-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      margin-bottom: 5px;
    }
    .glossary-term-title {
      font-weight: 900;
      font-size: calc(15px * var(--fs-scale));
    }
    .glossary-term-desc {
      font-size: calc(12.5px * var(--fs-scale));
      line-height: 1.5;
      color: var(--ink);
    }

    /* Verification & Source Cross-check UI */
    .demo-banner {
      background: var(--surface);
      border: var(--border-thin);
      padding: 8px 10px;
      margin-bottom: 12px;
      font-size: calc(11px * var(--fs-scale));
      line-height: 1.45;
      display: flex;
      align-items: flex-start;
      gap: 8px;
    }
    .verify-badge {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      border: 1.5px solid var(--ink);
      padding: 2px 6px;
      font-family: var(--font-body);
      font-size: calc(10px * var(--fs-scale));
      font-weight: 900;
    }
    .verify-badge.verified { background: var(--green); color: var(--ink); }
    .verify-badge.single { background: var(--yellow); color: var(--ink); }
    .verify-badge.rumor { background: var(--pink); color: var(--ink); }

    .source-box {
      margin-top: 8px;
      padding-top: 8px;
      border-top: 1.5px dashed var(--ink);
    }
    .source-links {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 6px;
    }
    .source-link {
      display: inline-block;
      background: var(--surface);
      color: var(--ink);
      border: 1.5px solid var(--ink);
      box-shadow: 2px 2px 0px var(--ink);
      padding: 3px 8px;
      font-family: var(--font-mono);
      font-size: calc(10px * var(--fs-scale));
      font-weight: 800;
      text-decoration: none;
    }
    .source-link.crosscheck {
      background: var(--cobalt);
      color: var(--surface);
    }
    .news-summary-body {
      margin-top: 8px;
      padding: 10px;
      background: var(--canvas);
      border: var(--border-thin);
      font-size: calc(12.5px * var(--fs-scale));
      line-height: 1.55;
    }

    /* ==========================================================================
       GIG POSTER HERO
       ========================================================================== */
    .gig-poster {
      position: relative;
      background-color: var(--cobalt);
      border: var(--border-thick);
      box-shadow: var(--shadow-poster);
      padding: 16px 16px 20px 16px;
      margin-bottom: 18px;
      overflow: hidden;
    }
    .gig-poster.yellow-poster {
      background-color: var(--yellow);
    }
    .poster-eyebrow {
      font-family: var(--font-mono);
      font-size: calc(11px * var(--fs-scale));
      color: var(--yellow);
      letter-spacing: 0.5px;
      margin-bottom: 8px;
      position: relative;
      z-index: 2;
    }
    .yellow-poster .poster-eyebrow {
      color: var(--ink);
    }
    .poster-headline {
      font-family: var(--font-condensed);
      font-weight: 900;
      font-size: calc(40px * var(--fs-scale));
      line-height: 0.96;
      color: var(--surface);
      letter-spacing: -0.5px;
      position: relative;
      z-index: 2;
      margin-bottom: 12px;
    }
    .poster-headline .accent-line {
      color: var(--yellow);
      display: block;
    }
    .yellow-poster .poster-headline {
      color: var(--ink);
    }
    .yellow-poster .poster-headline .accent-line {
      color: var(--cobalt);
    }
    .poster-meta {
      font-family: var(--font-mono);
      font-size: calc(11px * var(--fs-scale));
      color: var(--surface);
      position: relative;
      z-index: 2;
      margin-bottom: 14px;
    }
    .yellow-poster .poster-meta {
      color: var(--ink);
    }
    .poster-summary {
      font-family: var(--font-body);
      font-weight: 700;
      font-size: calc(13px * var(--fs-scale));
      line-height: 1.5;
      color: var(--canvas);
      position: relative;
      z-index: 2;
      margin-bottom: 14px;
      max-width: 74%;
    }
    .yellow-poster .poster-summary {
      color: var(--ink);
    }
    .news-preview-summary {
      font-size: calc(12.5px * var(--fs-scale));
      line-height: 1.55;
      color: var(--ink);
      margin-top: 5px;
    }
    .news-highlights-box {
      margin-top: 8px;
      padding: 8px 10px;
      background: var(--canvas);
      border: 1.5px solid var(--ink);
      font-size: calc(12px * var(--fs-scale));
      line-height: 1.55;
    }
    .news-highlights-list {
      margin: 4px 0 0 0;
      padding-left: 16px;
    }
    .news-highlights-list li {
      margin-bottom: 4px;
    }
    .news-highlights-list li:last-child {
      margin-bottom: 0;
    }
    .pred-inline-card {
      margin-top: 7px;
      padding: 7px 9px;
      background: var(--canvas);
      border: 1.5px solid var(--ink);
      font-size: calc(11.5px * var(--fs-scale));
      line-height: 1.45;
    }
    .pred-bar-track {
      display: flex;
      height: 8px;
      border: 1.5px solid var(--ink);
      margin: 4px 0 5px 0;
      overflow: hidden;
    }
    .poster-svg-bg {
      position: absolute;
      right: -28px;
      bottom: -34px;
      width: 158px;
      height: 158px;
      z-index: 1;
      pointer-events: none;
    }

    /* Tilted Sticker */
    .sticker {
      display: inline-block;
      background-color: var(--green);
      color: var(--ink);
      border: 2.5px solid var(--ink);
      box-shadow: var(--shadow-sticker);
      padding: 4px 10px;
      font-family: var(--font-condensed);
      font-weight: 900;
      font-style: italic;
      font-size: calc(14px * var(--fs-scale));
      letter-spacing: 0.5px;
      transform: rotate(-4deg);
      position: relative;
      z-index: 2;
    }
    .sticker.pink { background-color: var(--pink); transform: rotate(3deg); }
    .sticker.tomato { background-color: var(--tomato); color: var(--surface); transform: rotate(-3deg); }
    .sticker.yellow { background-color: var(--yellow); transform: rotate(-5deg); }

    /* ==========================================================================
       GUITAR EFFECT PEDAL CARDS (3 PER ROW, 10PX RADIUS)
       ========================================================================== */
    .pedal-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      margin-bottom: 18px;
    }
    .pedal-card {
      border-radius: 10px;
      border: var(--border-thick);
      box-shadow: var(--shadow-box);
      padding: 10px 8px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: space-between;
      text-align: center;
      position: relative;
    }
    .pedal-card.tomato { background-color: var(--tomato); }
    .pedal-card.yellow { background-color: var(--yellow); }
    .pedal-card.green { background-color: var(--green); }
    .pedal-card.pink { background-color: var(--pink); }
    .pedal-card.surface { background-color: var(--surface); }

    .pedal-knobs {
      display: flex;
      justify-content: center;
      gap: 8px;
      margin-bottom: 10px;
      width: 100%;
    }
    .mini-knob {
      width: 18px;
      height: 18px;
      border-radius: 9999px;
      background-color: var(--ink);
      position: relative;
    }
    .mini-knob::after {
      content: '';
      position: absolute;
      top: 2px;
      left: 50%;
      width: 2.5px;
      height: 7px;
      background-color: var(--surface);
      transform: translateX(-50%);
    }

    .pedal-led-row {
      display: flex;
      align-items: center;
      gap: 5px;
      margin-bottom: 4px;
    }
    .pedal-led {
      width: 9px;
      height: 9px;
      border-radius: 9999px;
      border: 1.5px solid var(--ink);
      background-color: var(--steel);
    }
    .pedal-led.on {
      background-color: var(--green);
    }
    .pedal-card.green .pedal-led.on {
      background-color: var(--yellow);
    }
    .pedal-status {
      font-family: var(--font-mono);
      font-size: calc(9px * var(--fs-scale));
      color: var(--ink);
    }
    .pedal-name {
      font-family: var(--font-condensed);
      font-weight: 900;
      font-size: calc(17px * var(--fs-scale));
      line-height: 1.05;
      color: var(--ink);
      margin-bottom: 10px;
    }
    .pedal-stat-val {
      font-family: var(--font-condensed);
      font-weight: 900;
      font-size: calc(22px * var(--fs-scale));
      line-height: 1;
      color: var(--ink);
      margin-bottom: 8px;
    }
    .footswitch {
      width: 22px;
      height: 22px;
      border-radius: 5px;
      background-color: var(--steel);
      border: var(--border-thin);
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .footswitch::after {
      content: '';
      width: 6px;
      height: 6px;
      border-radius: 9999px;
      background-color: var(--ink);
    }

    /* ==========================================================================
       FILTER CHIPS
       ========================================================================== */
    .chip-row {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 16px;
    }
    .chip {
      background-color: var(--surface);
      color: var(--ink);
      border: var(--border-thin);
      box-shadow: 3px 3px 0px var(--ink);
      padding: 6px 10px;
      font-family: var(--font-body);
      font-weight: 900;
      font-size: calc(12px * var(--fs-scale));
      cursor: pointer;
    }
    .chip.active {
      background-color: var(--ink);
      color: var(--yellow);
      box-shadow: 0 0 0 var(--ink);
      transform: translate(3px, 3px);
    }
    .chip.disabled {
      background-color: var(--steel);
      color: var(--secondary);
      cursor: not-allowed;
      box-shadow: none;
    }

    /* ==========================================================================
       SETLIST BOX (SLAB HEADER + WHITE ROWS)
       ========================================================================== */
    .setlist-box {
      border: var(--border-thick);
      box-shadow: var(--shadow-box);
      background-color: var(--surface);
      margin-bottom: 18px;
    }
    .setlist-header {
      background-color: var(--ink);
      color: var(--canvas);
      padding: 10px 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .setlist-header-title {
      font-family: var(--font-expanded);
      font-weight: 800;
      font-size: calc(13px * var(--fs-scale));
      letter-spacing: 0.5px;
    }
    .setlist-header-count {
      font-family: var(--font-mono);
      font-size: calc(11px * var(--fs-scale));
      color: var(--yellow);
    }
    .setlist-row {
      padding: 12px;
      border-bottom: var(--border-thin);
      background-color: var(--surface);
      display: flex;
      align-items: flex-start;
      gap: 10px;
    }
    .setlist-row:last-child {
      border-bottom: none;
    }
    .row-index {
      font-family: var(--font-condensed);
      font-weight: 900;
      font-size: calc(24px * var(--fs-scale));
      line-height: 1;
      color: var(--ink);
      min-width: 24px;
    }
    .row-main {
      flex: 1;
      min-width: 0;
    }
    .row-title {
      font-weight: 900;
      font-size: calc(15px * var(--fs-scale));
      color: var(--ink);
      margin-bottom: 3px;
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }
    .row-sub {
      font-family: var(--font-mono);
      font-size: calc(10.5px * var(--fs-scale));
      color: var(--secondary);
      margin-bottom: 6px;
    }
    .row-tag-sq {
      min-width: 34px;
      min-height: 34px;
      padding: 2px 4px;
      border: var(--border-thin);
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: var(--font-condensed);
      font-weight: 900;
      font-size: calc(13px * var(--fs-scale));
      flex-shrink: 0;
    }
    .tag-tomato { background-color: var(--tomato); color: var(--surface); }
    .tag-yellow { background-color: var(--yellow); color: var(--ink); }
    .tag-green { background-color: var(--green); color: var(--ink); }
    .tag-pink { background-color: var(--pink); color: var(--ink); }
    .tag-steel { background-color: var(--steel); color: var(--ink); }
    .tag-cobalt { background-color: var(--cobalt); color: var(--surface); }

    /* Match Specific Elements */
    .form-dots {
      display: inline-flex;
      gap: 3px;
      align-items: center;
      margin-right: 6px;
    }
    .form-dot {
      width: 12px;
      height: 12px;
      border: 1.5px solid var(--ink);
      font-family: var(--font-mono);
      font-size: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 800;
    }
    .form-W { background-color: var(--green); color: var(--ink); }
    .form-D { background-color: var(--yellow); color: var(--ink); }
    .form-L { background-color: var(--tomato); color: var(--surface); }

    .odds-strip {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 6px;
      margin-top: 8px;
    }
    .odd-pill {
      border: var(--border-thin);
      background-color: var(--canvas);
      padding: 5px 6px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: var(--font-mono);
      font-size: calc(11px * var(--fs-scale));
    }
    .odd-pill.drop {
      background-color: var(--tomato);
      color: var(--surface);
    }
    .odd-pill.selected {
      background-color: var(--ink);
      color: var(--yellow);
    }
    .mini-badge {
      display: inline-block;
      border: 1.5px solid var(--ink);
      padding: 1px 5px;
      font-family: var(--font-mono);
      font-size: calc(9.5px * var(--fs-scale));
      font-weight: 800;
    }

    /* ==========================================================================
       INVERTED BLACK AMP PANEL (TAB 3)
       ========================================================================== */
    .amp-panel {
      background-color: var(--ink);
      color: var(--canvas);
      border: var(--border-thick);
      border-radius: 10px;
      box-shadow: var(--shadow-box);
      padding: 16px 12px;
      margin-bottom: 18px;
    }
    .amp-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 2px solid var(--secondary);
      padding-bottom: 8px;
      margin-bottom: 14px;
    }
    .amp-knobs-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      text-align: center;
    }
    .amp-knob-unit {
      display: flex;
      flex-direction: column;
      align-items: center;
    }
    .amp-knob-label {
      font-family: var(--font-mono);
      font-size: calc(10px * var(--fs-scale));
      color: var(--steel);
      margin-top: 4px;
    }
    .amp-knob-val {
      font-family: var(--font-condensed);
      font-weight: 900;
      font-size: calc(20px * var(--fs-scale));
      color: var(--yellow);
      line-height: 1.1;
    }

    /* ==========================================================================
       BUTTONS & INPUTS
       ========================================================================== */
    .btn-slab {
      width: 100%;
      background-color: var(--ink);
      color: var(--yellow);
      border: var(--border-thick);
      box-shadow: var(--shadow-box);
      padding: 14px;
      font-family: var(--font-expanded);
      font-weight: 800;
      font-size: calc(15px * var(--fs-scale));
      text-align: center;
      letter-spacing: 0.5px;
    }
    .btn-slab.yellow {
      background-color: var(--yellow);
      color: var(--ink);
    }
    .btn-slab.cobalt {
      background-color: var(--cobalt);
      color: var(--surface);
    }
    .btn-sm {
      background-color: var(--surface);
      color: var(--ink);
      border: var(--border-thin);
      box-shadow: 3px 3px 0px var(--ink);
      padding: 5px 8px;
      font-family: var(--font-mono);
      font-size: calc(11px * var(--fs-scale));
      font-weight: 800;
    }
    .input-box {
      width: 100%;
      border: var(--border-thick);
      background-color: var(--surface);
      color: var(--ink);
      padding: 10px;
      font-family: var(--font-mono);
      font-size: calc(14px * var(--fs-scale));
      font-weight: 700;
      outline: none;
    }
    .input-box:focus {
      background-color: var(--yellow);
    }

    /* ==========================================================================
       FLAT 7-DAY BAR CHART (TAB 4 - ZERO GRIDLINES, ZERO AXES)
       ========================================================================== */
    .chart-box {
      background-color: var(--surface);
      border: var(--border-thick);
      box-shadow: var(--shadow-box);
      padding: 14px 10px;
      margin-bottom: 18px;
    }
    .chart-bars {
      display: grid;
      grid-template-columns: repeat(7, 1fr);
      gap: 6px;
      align-items: end;
      height: 150px;
      padding-top: 22px;
    }
    .bar-col {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-end;
      height: 100%;
    }
    .bar-val {
      font-family: var(--font-mono);
      font-size: calc(9.5px * var(--fs-scale));
      color: var(--ink);
      margin-bottom: 4px;
      white-space: nowrap;
    }
    .bar-rect {
      width: 100%;
      background-color: var(--yellow);
      border: 2.5px solid var(--ink);
      min-height: 10px;
    }
    .bar-rect.today {
      background-color: var(--tomato);
    }
    .bar-rect.loss {
      background-color: var(--pink);
    }
    .bar-rect.off {
      background-color: transparent;
      border: 2px dashed var(--secondary);
      height: 22px !important;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: var(--font-mono);
      font-size: 9px;
      color: var(--secondary);
    }
    .bar-day {
      font-family: var(--font-mono);
      font-size: calc(10px * var(--fs-scale));
      margin-top: 6px;
      padding: 2px 4px;
      color: var(--ink);
    }
    .bar-day.today {
      background-color: var(--ink);
      color: var(--yellow);
    }

    /* ==========================================================================
       BOTTOM NAVIGATION BAR (STICKY)
       ========================================================================== */
    .bottom-nav-wrap {
      position: fixed;
      bottom: 0;
      left: 50%;
      transform: translateX(-50%);
      width: 100%;
      max-width: 460px;
      background-color: var(--canvas);
      border-top: var(--border-thick);
      padding: 10px 14px 12px 14px;
      z-index: 50;
    }
    .bottom-nav {
      display: flex;
      gap: 10px;
      min-height: 50px;
    }
    .nav-btn {
      min-width: calc(50px * var(--fs-scale));
      min-height: calc(50px * var(--fs-scale));
      padding: 6px 10px;
      background-color: var(--surface);
      color: var(--ink);
      border: var(--border-thick);
      box-shadow: 4px 4px 0px var(--ink);
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      position: relative;
      cursor: pointer;
      flex-shrink: 0;
    }
    .nav-btn svg {
      width: calc(20px * var(--fs-scale));
      height: calc(20px * var(--fs-scale));
      flex-shrink: 0;
    }
    .nav-btn.active {
      flex: 1;
      background-color: var(--ink);
      color: var(--yellow);
      box-shadow: 0 0 0 var(--ink);
      transform: translate(3px, 3px);
    }
    .nav-label {
      display: none;
      font-family: var(--font-expanded);
      font-weight: 800;
      font-size: calc(14px * var(--fs-scale));
      white-space: nowrap;
    }
    .nav-btn.active .nav-label {
      display: inline;
    }
    .nav-badge {
      position: absolute;
      top: -8px;
      right: -8px;
      background-color: var(--tomato);
      color: var(--surface);
      border: 2px solid var(--ink);
      font-family: var(--font-mono);
      font-size: calc(10px * var(--fs-scale));
      min-width: calc(20px * var(--fs-scale));
      height: calc(20px * var(--fs-scale));
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 0 3px;
    }

    /* ==========================================================================
       MATCH DETAIL MODAL / DRAWER
       ========================================================================== */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background-color: var(--ink);
      z-index: 100;
      display: none;
      justify-content: center;
      align-items: flex-end;
    }
    .modal-backdrop.open {
      display: flex;
    }
    .modal-sheet {
      width: 100%;
      max-width: 460px;
      max-height: 92vh;
      background-color: var(--canvas);
      border-top: var(--border-thick);
      border-left: var(--border-thick);
      border-right: var(--border-thick);
      overflow-y: auto;
      padding: 16px;
    }
    .market-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      margin-bottom: 12px;
    }
    .market-grid.cols-2 {
      grid-template-columns: repeat(2, 1fr);
    }
    .market-btn {
      background-color: var(--surface);
      border: var(--border-thin);
      box-shadow: 3px 3px 0px var(--ink);
      padding: 8px 6px;
      text-align: center;
      cursor: pointer;
    }
    .market-btn.picked {
      background-color: var(--ink);
      color: var(--yellow);
      box-shadow: 0 0 0 var(--ink);
      transform: translate(3px, 3px);
    }
    .market-btn .m-lbl {
      font-size: calc(11px * var(--fs-scale));
      font-weight: 900;
      display: block;
      margin-bottom: 2px;
    }
    .market-btn .m-odd {
      font-family: var(--font-mono);
      font-size: calc(14px * var(--fs-scale));
      font-weight: 800;
    }
    .market-btn .m-old {
      font-family: var(--font-mono);
      font-size: 9px;
      text-decoration: line-through;
      color: var(--secondary);
      margin-left: 3px;
    }
    .market-btn.picked .m-old {
      color: var(--steel);
    }

    /* Toast Notification */
    .toast {
      position: fixed;
      top: 16px;
      left: 50%;
      transform: translateX(-50%);
      background-color: var(--yellow);
      color: var(--ink);
      border: var(--border-thick);
      box-shadow: var(--shadow-box);
      padding: 10px 16px;
      font-family: var(--font-body);
      font-weight: 900;
      font-size: calc(13px * var(--fs-scale));
      z-index: 200;
      display: none;
      max-width: 90%;
      text-align: center;
    }
    .toast.show { display: block; }

    /* Utility */
    .hidden { display: none !important; }
    .section-title {
      font-family: var(--font-expanded);
      font-weight: 800;
      font-size: calc(12px * var(--fs-scale));
      letter-spacing: 0.5px;
      margin-bottom: 8px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .result-slab {
      background-color: var(--cobalt);
      color: var(--surface);
      border: var(--border-thick);
      box-shadow: var(--shadow-box);
      padding: 14px;
      margin-bottom: 14px;
    }
    .result-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }
    .res-item-lbl {
      font-family: var(--font-mono);
      font-size: calc(10px * var(--fs-scale));
      color: var(--yellow);
    }
    .res-item-val {
      font-family: var(--font-condensed);
      font-weight: 900;
      font-size: calc(26px * var(--fs-scale));
      line-height: 1.05;
    }

    /* Mode Switcher & Singles / Cash-Out Settlement UI */
    .mode-switch-bar {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      margin-bottom: 16px;
    }
    .mode-switch-btn {
      background-color: var(--surface);
      color: var(--ink);
      border: var(--border-thick);
      box-shadow: 4px 4px 0px var(--ink);
      padding: 11px 10px;
      font-family: var(--font-body);
      font-weight: 900;
      font-size: calc(13.5px * var(--fs-scale));
      text-align: center;
      cursor: pointer;
    }
    .mode-switch-btn.active {
      background-color: var(--ink);
      color: var(--yellow);
      box-shadow: 0 0 0 var(--ink);
      transform: translate(3px, 3px);
    }
    .single-row-card {
      padding: 12px;
      border-bottom: var(--border-thin);
      background-color: var(--surface);
    }
    .single-row-card:last-child {
      border-bottom: none;
    }
    .single-inputs-row {
      display: grid;
      grid-template-columns: 1fr 1fr auto;
      gap: 8px;
      align-items: end;
      margin-top: 8px;
    }
    .mini-input-label {
      font-family: var(--font-mono);
      font-size: calc(9.5px * var(--fs-scale));
      color: var(--secondary);
      margin-bottom: 3px;
      display: block;
    }
    .mini-num-input {
      width: 100%;
      border: var(--border-thin);
      background-color: var(--canvas);
      color: var(--ink);
      padding: 6px 8px;
      font-family: var(--font-mono);
      font-weight: 800;
      font-size: calc(13px * var(--fs-scale));
      outline: none;
    }
    .mini-num-input:focus {
      background-color: var(--yellow);
    }
    .status-mini-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 10px;
    }
    .status-mini-btn {
      background-color: var(--surface);
      color: var(--ink);
      border: 2px solid var(--ink);
      box-shadow: 2px 2px 0px var(--ink);
      padding: 4px 8px;
      font-family: var(--font-body);
      font-weight: 900;
      font-size: calc(11px * var(--fs-scale));
      cursor: pointer;
    }
    .status-mini-btn.active-open {
      background-color: var(--yellow);
      box-shadow: 0 0 0 var(--ink);
      transform: translate(2px, 2px);
    }
    .status-mini-btn.active-win {
      background-color: var(--green);
      box-shadow: 0 0 0 var(--ink);
      transform: translate(2px, 2px);
    }
    .status-mini-btn.active-loss {
      background-color: var(--tomato);
      color: var(--surface);
      box-shadow: 0 0 0 var(--ink);
      transform: translate(2px, 2px);
    }
    .status-mini-btn.active-void {
      background-color: var(--steel);
      box-shadow: 0 0 0 var(--ink);
      transform: translate(2px, 2px);
    }
    .status-mini-btn.active-cashout {
      background-color: var(--pink);
      box-shadow: 0 0 0 var(--ink);
      transform: translate(2px, 2px);
    }
    .cashout-box {
      margin-top: 8px;
      background-color: var(--pink);
      border: var(--border-thin);
      padding: 8px 10px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-wrap: wrap;
    }
    .settle-slab {
      background-color: var(--surface);
      color: var(--ink);
      border: var(--border-thick);
      box-shadow: var(--shadow-box);
      padding: 14px;
      margin-bottom: 14px;
    }
    .ft-score-badge {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      background-color: var(--ink);
      color: var(--yellow);
      border: 2px solid var(--ink);
      padding: 2px 7px;
      font-family: var(--font-mono);
      font-size: calc(10.5px * var(--fs-scale));
      font-weight: 800;
    }
    .auto-settled-tag {
      display: inline-block;
      background-color: var(--green);
      color: var(--ink);
      border: 1.5px solid var(--ink);
      padding: 1px 6px;
      font-family: var(--font-body);
      font-size: calc(9.5px * var(--fs-scale));
      font-weight: 900;
    }

    /* ==========================================================================
       TAB 4: LIVE PITCH VISUALIZER & STATS (即時戰況)
       ========================================================================== */
    .live-scoreboard {
      background-color: var(--ink);
      color: var(--canvas);
      border: var(--border-thick);
      box-shadow: var(--shadow-box);
      padding: 14px;
      margin-bottom: 14px;
    }
    .score-grid {
      display: grid;
      grid-template-columns: 1fr auto 1fr;
      align-items: center;
      gap: 10px;
      text-align: center;
    }
    .score-team {
      font-weight: 900;
      font-size: calc(16px * var(--fs-scale));
      line-height: 1.2;
    }
    .score-num {
      font-family: var(--font-condensed);
      font-weight: 900;
      font-size: calc(42px * var(--fs-scale));
      line-height: 1;
      color: var(--yellow);
      letter-spacing: 2px;
    }
    .live-min-pill {
      display: inline-block;
      background-color: var(--tomato);
      color: var(--surface);
      border: 2px solid var(--canvas);
      padding: 2px 8px;
      font-family: var(--font-mono);
      font-size: calc(11px * var(--fs-scale));
      margin-top: 6px;
    }
    .pitch-card {
      background-color: var(--surface);
      border: var(--border-thick);
      box-shadow: var(--shadow-poster);
      padding: 12px;
      margin-bottom: 16px;
    }
    .pitch-svg-wrap {
      width: 100%;
      border: var(--border-thick);
      background-color: var(--green);
      overflow: hidden;
      position: relative;
    }
    .pitch-svg {
      display: block;
      width: 100%;
      height: auto;
    }
    .live-action-banner {
      margin-top: 10px;
      background-color: var(--yellow);
      border: var(--border-thin);
      padding: 8px 10px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      font-weight: 900;
      font-size: calc(13px * var(--fs-scale));
    }
    .live-action-banner.danger {
      background-color: var(--tomato);
      color: var(--surface);
    }
    .live-action-banner.goal {
      background-color: var(--cobalt);
      color: var(--yellow);
    }
    .stat-row {
      margin-bottom: 11px;
    }
    .stat-row:last-child {
      margin-bottom: 0;
    }
    .stat-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: var(--font-mono);
      font-size: calc(11.5px * var(--fs-scale));
      margin-bottom: 4px;
    }
    .stat-label-mid {
      font-family: var(--font-body);
      font-weight: 900;
      font-size: calc(11.5px * var(--fs-scale));
    }
    .stat-track {
      display: flex;
      height: 14px;
      border: var(--border-thin);
      background-color: var(--canvas);
      overflow: hidden;
    }
    .stat-fill-home {
      background-color: var(--cobalt);
      border-right: 2px solid var(--ink);
      transition: width 0.35s ease;
    }
    .stat-fill-away {
      background-color: var(--tomato);
      transition: width 0.35s ease;
    }
    #liveEventsContainer {
      max-height: 440px;
      overflow-y: auto;
    }

    /* ==========================================================================
       RESPONSIVE OVERRIDES FOR IPAD & DESKTOP (PLACED LAST TO WIN CASCADE)
       ========================================================================== */
    @media (min-width: 640px) {
      body {
        background-color: #E6E0CE;
        padding: 16px;
      }
      .app-shell {
        max-width: 1200px;
        width: 100%;
        border: var(--border-thick);
        box-shadow: 8px 8px 0px var(--ink);
        min-height: calc(100vh - 32px);
        padding: 22px 26px 108px 26px;
      }
      /* Full-width Floating Dock Bottom Nav aligned with App Shell */
      .bottom-nav-wrap {
        width: calc(100% - 64px);
        max-width: 1148px;
        bottom: 14px;
        border: var(--border-thick);
        box-shadow: 6px 6px 0px var(--ink);
        padding: 10px 16px;
      }
      .bottom-nav {
        gap: 14px;
      }
      .nav-btn {
        flex: 1;
      }
      .nav-label {
        display: inline;
      }
      /* Wide Centered Modals on iPad & Desktop */
      .modal-backdrop {
        align-items: center;
        padding: 20px;
      }
      .modal-sheet {
        width: 96%;
        max-width: 1060px;
        max-height: 90vh;
        border: var(--border-thick);
        box-shadow: 8px 8px 0px var(--ink);
        padding: 24px;
      }
      .term-popup-card {
        max-width: 520px;
      }
    }

    @media (min-width: 768px) {
      .desktop-two-col {
        display: grid;
        grid-template-columns: 1.15fr 1fr;
        gap: 20px;
        align-items: start;
      }
      .desktop-two-col-equal {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 20px;
        align-items: start;
      }
      /* 2-Column HKJC Markets Grid inside Match Detail Modal */
      .modal-markets-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 16px 22px;
        align-items: start;
      }
      .modal-actions-row {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        margin-top: 16px;
      }
      /* Double-column setlists on iPad & Desktop */
      #matchListContainer,
      #newsListContainer,
      #liveEventsContainer {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
      }
      #matchListContainer .setlist-row,
      #newsListContainer .setlist-row,
      #liveEventsContainer .setlist-row {
        border-right: var(--border-thin);
        border-bottom: var(--border-thin);
      }
      #matchListContainer .setlist-row:nth-child(2n),
      #newsListContainer .setlist-row:nth-child(2n),
      #liveEventsContainer .setlist-row:nth-child(2n) {
        border-right: none;
      }
      #glossaryList {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 14px;
      }
      #glossaryList .glossary-card {
        margin-bottom: 0;
      }
      .poster-headline {
        font-size: calc(46px * var(--fs-scale));
      }
    }
  </style>
</head>
<body>
  <!-- Toast Banner -->
  <div id="toast" class="toast">已加入過關飛！</div>

  <div class="app-shell">
    <!-- Top Masthead -->
    <header class="masthead">
      <div>
        <div class="brand-title">MATCHDAY STOMP // 波友大台</div>
        <div class="brand-sub">HKJC ODDS · GLOBAL WIRE · LIVE PITCH</div>
      </div>
      <div class="masthead-right">
        <div id="hktClock" class="live-clock-pill">
          <span class="live-clock-date" id="hktDate">--/--</span>
          <span id="hktTime">--:--:--</span>
        </div>
        <button id="glossaryTopBtn" class="font-size-btn pressable-sm" style="background:var(--pink);" onclick="openGlossary()" aria-label="波友術語字典" title="波友術語字典">?</button>
        <button id="fontSizeBtn" class="font-size-btn pressable-sm" onclick="toggleFontDrawer()" aria-label="調節字體大小" title="調節字體大小">字</button>
      </div>
    </header>

    <!-- Collapsible Font Size Control Drawer -->
    <div id="fontDrawer" class="font-drawer hidden">
      <div class="section-title" style="margin-bottom:8px;">
        <span>FONT SIZE // 字體大小調節</span>
        <span class="font-mono" id="fontScaleLabel" style="font-size:10px;color:var(--cobalt);">100%</span>
      </div>
      <div class="chip-row" style="margin-bottom:0;" id="fontChips">
        <!-- Rendered by JS -->
      </div>
    </div>

    <!-- ======================================================================
         TAB 1: 今日賽程 (SETLIST & ODDS)
         ====================================================================== -->
    <section id="view-matches">
      <div class="desktop-two-col">
        <!-- Gig Poster Hero (Cobalt) — Dynamically synced to top real match -->
        <div id="heroMatchPoster" class="gig-poster pressable" onclick="openMatchModal('m1')">
          <div id="heroPosterBody">
            <div class="poster-eyebrow">載入焦點賽事中...</div>
            <div class="poster-headline">
              今日焦點
              <span class="accent-line">即將更新</span>
            </div>
            <div class="poster-meta">自動同步最新賽程與賠率</div>
            <div class="poster-summary">正在讀取今日最新真實賽事清單...</div>
            <span class="sticker">焦點大戰</span>
          </div>

          <!-- Concentric Circle Poster Graphic bleeding off bottom-right -->
          <svg class="poster-svg-bg" viewBox="0 0 180 180" aria-hidden="true">
            <circle cx="95" cy="95" r="82" fill="#FFD21F" stroke="#111111" stroke-width="3"/>
            <circle cx="95" cy="95" r="58" fill="#FF5A36" stroke="#111111" stroke-width="3"/>
            <circle cx="95" cy="95" r="34" fill="#F4F0E4" stroke="#111111" stroke-width="3"/>
            <g transform="rotate(-12 95 95)">
              <polygon points="95,73 113,86 106,108 84,108 77,86" fill="#111111"/>
            </g>
          </svg>
        </div>

        <div>
          <!-- 3 Guitar Effect Filter Pedals -->
          <div class="section-title">
            <span>FILTER PEDALS // 效果器篩選</span>
            <button class="inline-help-tag pressable-sm" onclick="openTermPopup('drop')">? 咩係跌水</button>
          </div>
          <div class="pedal-grid" id="pedalGrid">
            <!-- Rendered by JS -->
          </div>

          <!-- League Filter Chips -->
          <div class="chip-row" id="leagueChips">
            <!-- Rendered by JS -->
          </div>
        </div>
      </div>

      <!-- Setlist Box: Today's Matches -->
      <div class="setlist-box">
        <div class="setlist-header">
          <span class="setlist-header-title">TODAY'S SETLIST // 今日球賽與馬會盤口</span>
          <span class="setlist-header-count" id="matchCountLabel">06 MATCHES</span>
        </div>
        <div id="matchListContainer">
          <!-- Rendered by JS -->
        </div>
      </div>
    </section>

    <!-- ======================================================================
         TAB 2: 全球新聞 (GLOBAL WIRE & CROSS-CHECK)
         ====================================================================== -->
    <section id="view-news" class="hidden">
      <div class="desktop-two-col">
        <!-- Yellow Gig Poster Hero -->
        <div class="gig-poster yellow-poster">
          <div class="poster-eyebrow">DAILY GLOBAL WIRE · CANTONESE BRIEF</div>
          <div class="poster-headline">
            全球波經
            <span class="accent-line">傷停速報</span>
          </div>
          <div class="poster-meta">多源交叉核實 · 一鍵直達原始報導</div>
          <div id="newsHeroSummary" class="poster-summary">正在同步今日最新足球頭條消息...</div>
          <span class="sticker pink">防 AI 幻覺核對</span>

          <svg class="poster-svg-bg" viewBox="0 0 180 180" aria-hidden="true">
            <circle cx="95" cy="95" r="82" fill="#2743E8" stroke="#111111" stroke-width="3"/>
            <circle cx="95" cy="95" r="54" fill="#FF8FC7" stroke="#111111" stroke-width="3"/>
            <circle cx="95" cy="95" r="28" fill="#FFD21F" stroke="#111111" stroke-width="3"/>
          </svg>
        </div>

        <div>
          <div class="demo-banner">
            <span class="mini-badge" style="background:var(--green); flex-shrink:0;">防錯機制</span>
            <span>每則新聞均標註核實等級（<b>多源核實 / 單一來源 / 參考</b>）。展開後可直接點擊外國原始媒體連結或一鍵去 <b>Google 新聞</b> 交叉核實真偽。</span>
          </div>

          <div class="section-title">
            <span>NEWS FILTER // 新聞分類篩選</span>
          </div>
          <div class="chip-row" id="newsChips">
            <!-- Rendered by JS -->
          </div>
        </div>
      </div>

      <div class="setlist-box">
        <div class="setlist-header">
          <span class="setlist-header-title">GLOBAL WIRE // 今日重點消息</span>
          <span class="setlist-header-count" id="newsCountLabel">06 ITEMS</span>
        </div>
        <div id="newsListContainer">
          <!-- Rendered by JS -->
        </div>
      </div>
    </section>

    <!-- ======================================================================
         TAB 3: 注碼計數 (AMP / SINGLES + CASH OUT + HKJC ALL-UP CALCULATOR)
         ====================================================================== -->
    <section id="view-calc" class="hidden">
      <!-- Mode Switcher: Singles vs All-Up -->
      <div class="mode-switch-bar">
        <button id="modeBtn-singles" class="mode-switch-btn active" onclick="setCalcMode('singles')">
          分開散買 · 賣飛結算
        </button>
        <button id="modeBtn-allup" class="mode-switch-btn" onclick="setCalcMode('allup')">
          過關計數 (2串1 / 3串4)
        </button>
      </div>

      <div class="desktop-two-col-equal">
        <div>
          <!-- Inverted Black Amp Panel with 3 Dynamic 46px Knobs -->
          <div class="amp-panel">
            <div class="amp-header">
              <span class="font-expanded" id="ampHeaderTitle" style="font-size:calc(13px * var(--fs-scale));">SINGLES &amp; CASH OUT // 散買計數</span>
              <span class="font-mono" style="font-size:calc(10px * var(--fs-scale));color:var(--green);">● POWER ON</span>
            </div>
            <div class="amp-knobs-grid" id="ampKnobsGrid">
              <!-- 3 Dynamic SVG Knobs rendered by JS -->
            </div>
          </div>

          <!-- Selected Legs Setlist -->
          <div class="setlist-box">
            <div class="setlist-header">
              <span class="setlist-header-title" id="slipHeaderTitle">SINGLES SLIP // 今晚分開散買清單</span>
              <span class="setlist-header-count" id="slipCountLabel">02 BETS</span>
            </div>
            <div id="slipListContainer">
              <!-- Rendered by JS -->
            </div>
            <div style="padding:10px 12px; background:var(--canvas); border-top:var(--border-thin); display:flex; gap:8px; flex-wrap:wrap;">
              <button class="btn-sm pressable-sm" style="flex:1; background:var(--green);" onclick="simulateAllMatchesFinish()">⚡ 模擬完場自動對飛</button>
              <button class="btn-sm pressable-sm" style="flex:1; background:var(--yellow);" onclick="addCustomLeg()">+ 手動加入場次</button>
              <button class="btn-sm pressable-sm" style="background:var(--steel);" onclick="clearSlip()">清空今晚</button>
            </div>
          </div>
        </div>

        <div>
          <!-- SINGLES MODE SUMMARY PANEL -->
          <div id="calcSinglesRight">
            <div class="section-title">
              <span>TONIGHT SUMMARY // 今晚預計 vs 完場結算</span>
              <button class="inline-help-tag pressable-sm" onclick="openTermPopup('cashout')">? 咩係賣飛</button>
            </div>
            <div class="result-slab" id="singlesEstimateSlab">
              <!-- Rendered by JS -->
            </div>
            <div class="settle-slab" id="singlesSettledSlab">
              <!-- Rendered by JS -->
            </div>
            <div class="demo-banner">
              <span class="mini-badge" style="background:var(--pink); flex-shrink:0;">唔留底</span>
              <span>純即場試算板，<b>唔會長期記錄輸贏歷史</b>。每場可獨立填買幾多、隨時記低馬會「賣飛」實收金額，完場撳完「中/輸」睇完總數即可按「清空今晚」清零。</span>
            </div>
          </div>

          <!-- ALL-UP MODE CONTROLS PANEL -->
          <div id="calcAllUpRight" class="hidden">
            <!-- HKJC All-Up Formula Selector -->
            <div class="section-title">
              <span>ALL-UP FORMULA // 馬會過關方式</span>
              <button class="inline-help-tag pressable-sm" onclick="openTermPopup('allup')">? 咩係3串4</button>
            </div>
            <div class="chip-row" id="formulaChips">
              <!-- Rendered by JS -->
            </div>

            <!-- Unit Stake Input -->
            <div class="section-title">
              <span>UNIT STAKE // 每注金額 (HK$)</span>
            </div>
            <div style="margin-bottom:10px;">
              <input type="number" id="unitStakeInput" class="input-box" value="100" min="10" step="10" oninput="onStakeChange(this.value)">
            </div>
            <div class="chip-row" id="stakeChips">
              <button class="chip pressable-sm" onclick="setQuickStake(20)">$20</button>
              <button class="chip pressable-sm" onclick="setQuickStake(50)">$50</button>
              <button class="chip pressable-sm" onclick="setQuickStake(100)">$100</button>
              <button class="chip pressable-sm" onclick="setQuickStake(200)">$200</button>
              <button class="chip pressable-sm" onclick="setQuickStake(500)">$500</button>
            </div>

            <!-- Calculation Result Slab -->
            <div class="result-slab" id="calcResultSlab">
              <!-- Rendered by JS -->
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ======================================================================
         TAB 4: 即時戰況 (LIVE PITCH VISUALIZER & STATS)
         ====================================================================== -->
    <section id="view-live" class="hidden">
      <!-- Live Match Switcher -->
      <div class="section-title">
        <span>LIVE MATCHES // 滾球直播與真實戰況</span>
        <span id="liveModeBadge" class="sticker tomato" style="font-size:calc(11px * var(--fs-scale)); padding:2px 8px;">● LIVE 模擬實況</span>
      </div>
      <div class="chip-row" id="liveMatchChips">
        <!-- Rendered by JS -->
      </div>

      <div class="desktop-two-col">
        <div>
          <!-- Live Scoreboard -->
          <div class="live-scoreboard" id="liveScoreboard">
            <!-- Rendered by JS -->
          </div>

          <!-- 2D Live Pitch Visualizer -->
          <div class="pitch-card">
            <div class="section-title" style="margin-bottom:8px;">
              <span>PITCH RADAR // 攻防位置圖</span>
              <div id="livePitchControls" style="display:flex; gap:6px;">
                <button id="liveToggleBtn" class="btn-sm pressable-sm" style="background:var(--green);" onclick="toggleLiveSim()">⏸ 暫停實況</button>
                <button class="btn-sm pressable-sm" style="background:var(--yellow);" onclick="stepLiveEvent(true)">▶ 下一波攻勢</button>
              </div>
            </div>
            <div class="pitch-svg-wrap" id="livePitchWrap">
              <!-- SVG Pitch rendered by JS -->
            </div>
            <div id="liveActionBanner" class="live-action-banner">
              <!-- Live Attack/Defense Status -->
            </div>
          </div>
        </div>

        <div>
          <!-- Live Match Stats Comparison -->
          <div class="setlist-box" style="padding:14px;">
            <div class="section-title" style="margin-bottom:12px;">
              <span>MATCH STATS // 即時數據對比</span>
              <span class="font-mono" style="font-size:calc(10px * var(--fs-scale));">
                <span style="color:var(--cobalt);">■ 主隊</span> · <span style="color:var(--tomato);">■ 客隊</span>
              </span>
            </div>
            <div id="liveStatsContainer">
              <!-- Rendered by JS -->
            </div>
          </div>

          <!-- Honest Live Data Notice -->
          <div id="liveNoticeBanner" class="demo-banner">
            <span class="mini-badge" style="background:var(--green); flex-shrink:0;">互動示範</span>
            <span>球場畫面正自動模擬即時攻防走位。雲端更新後會自動切換為真實比數、真實控球／射門／角球數據及真實入球紅黃牌戰報。</span>
          </div>
        </div>
      </div>

      <!-- Live Play-by-Play Commentary Setlist -->
      <div class="setlist-box">
        <div class="setlist-header">
          <span class="setlist-header-title">LIVE COMMENTARY // 全場即時文字戰報（保留完整紀錄）</span>
          <span class="setlist-header-count" id="liveEventsCount">05 EVENTS</span>
        </div>
        <div id="liveEventsContainer">
          <!-- Rendered by JS -->
        </div>
      </div>
    </section>
  </div>

  <!-- ========================================================================
       STICKY BOTTOM NAVIGATION BAR
       ======================================================================== -->
  <nav class="bottom-nav-wrap">
    <div class="bottom-nav">
      <button class="nav-btn active" id="nav-matches" onclick="switchTab('matches')" aria-label="今日賽程">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
          <circle cx="12" cy="12" r="9"/><polygon points="12,7 16,10 14.5,15 9.5,15 8,10"/>
        </svg>
        <span class="nav-label">今日賽程</span>
      </button>
      <button class="nav-btn" id="nav-news" onclick="switchTab('news')" aria-label="全球新聞">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
          <rect x="3" y="4" width="18" height="16"/><line x1="7" y1="9" x2="17" y2="9"/><line x1="7" y1="13" x2="17" y2="13"/><line x1="7" y1="17" x2="12" y2="17"/>
        </svg>
        <span class="nav-label">全球新聞</span>
      </button>
      <button class="nav-btn" id="nav-calc" onclick="switchTab('calc')" aria-label="注碼計數">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
          <rect x="4" y="3" width="16" height="18"/><line x1="8" y1="7" x2="16" y2="7"/><line x1="8" y1="12" x2="10" y2="12"/><line x1="14" y1="12" x2="16" y2="12"/><line x1="8" y1="16" x2="10" y2="16"/><line x1="14" y1="16" x2="16" y2="16"/>
        </svg>
        <span class="nav-label">注碼計數</span>
        <span id="calcBadge" class="nav-badge">2</span>
      </button>
      <button class="nav-btn" id="nav-live" onclick="switchTab('live')" aria-label="即時戰況">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
          <rect x="2" y="5" width="20" height="14"/><line x1="12" y1="5" x2="12" y2="19"/><circle cx="12" cy="12" r="3"/>
        </svg>
        <span class="nav-label">即時戰況</span>
        <span class="nav-badge" style="background:var(--green); color:var(--ink);">LIVE</span>
      </button>
    </div>
  </nav>

  <!-- ========================================================================
       MATCH DETAIL & HKJC MARKETS MODAL
       ======================================================================== -->
  <div id="matchModal" class="modal-backdrop" onclick="closeMatchModal(event)">
    <div class="modal-sheet" onclick="event.stopPropagation()">
      <div id="modalContent">
        <!-- Rendered dynamically by JS -->
      </div>
    </div>
  </div>

  <!-- ========================================================================
       QUICK TERM POPUP (INLINE ? EXPLAINER)
       ======================================================================== -->
  <div id="termPopup" class="term-popup-backdrop" onclick="closeTermPopup(event)">
    <div class="term-popup-card" onclick="event.stopPropagation()" id="termPopupBody">
      <!-- Rendered by JS -->
    </div>
  </div>

  <!-- ========================================================================
       FULL GLOSSARY MODAL (波友術語字典)
       ======================================================================== -->
  <div id="glossaryModal" class="modal-backdrop" onclick="closeGlossary(event)">
    <div class="modal-sheet" onclick="event.stopPropagation()">
      <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:12px; border-bottom:var(--border-thick); padding-bottom:10px;">
        <div>
          <div class="font-mono" style="font-size:calc(10px * var(--fs-scale)); color:var(--cobalt);">BEGINNER GUIDE // 新手睇波字典</div>
          <div class="font-condensed" style="font-size:calc(28px * var(--fs-scale)); line-height:1.05;">波友術語白話字典</div>
        </div>
        <button class="btn-sm pressable-sm" style="background:var(--tomato); color:var(--surface);" onclick="closeGlossary()">✕ 關閉</button>
      </div>

      <div class="chip-row" id="glossaryChips">
        <!-- Rendered by JS -->
      </div>

      <div id="glossaryList">
        <!-- Rendered by JS -->
      </div>
    </div>
  </div>

  <script>
    /* ========================================================================
       DATA: 6 REALISTIC MATCHES WITH HKJC MARKETS & GLOBAL CONSENSUS
       ======================================================================== */
    const MATCHES = [
      {
        id: 'm1', league: '英超', leagueEn: 'EPL', code: 'FB2041',
        home: '阿仙奴', away: '利物浦', kickoff: '23:00 HKT', countdown: '2H 15M',
        oddsDrop: true, aiPick: true,
        formHome: ['W', 'W', 'D', 'W', 'W'],
        consensus: 'AI預測 2-1 · 市場主勝 68%',
        injuryShort: '利物浦主力中堅傷缺',
        injuryFull: '阿仙奴陣容齊整，右翼沙卡狀態大勇；利物浦主力中堅操練拉傷大腿確定缺陣，防線高空波同轉身速度受考驗。',
        markets: {
          had: [
            { label: '主勝', odd: 1.85, oldOdd: 2.05, drop: true },
            { label: '和局', odd: 3.45, oldOdd: 3.30, drop: false },
            { label: '客勝', odd: 3.65, oldOdd: 3.20, drop: false }
          ],
          hdc: [
            { label: '阿仙奴 -0.5', odd: 1.86 },
            { label: '利物浦 +0.5', odd: 1.94 }
          ],
          hilo: [
            { label: '大 2.5 球', odd: 1.72 },
            { label: '細 2.5 球', odd: 2.00 }
          ],
          corners: [
            { label: '角球大 10.5', odd: 1.88 },
            { label: '角球細 10.5', odd: 1.82 }
          ],
          fha: [
            { label: '主 / 主', odd: 2.95 },
            { label: '和 / 主', odd: 4.60 },
            { label: '客 / 客', odd: 5.80 }
          ],
          crs: [
            { label: '1 : 0', odd: 7.75 },
            { label: '2 : 1', odd: 7.50 },
            { label: '1 : 1', odd: 6.25 },
            { label: '2 : 0', odd: 8.50 },
            { label: '0 : 1', odd: 11.00 },
            { label: '2 : 2', odd: 12.50 }
          ]
        }
      },
      {
        id: 'm2', league: '英超', leagueEn: 'EPL', code: 'FB2042',
        home: '曼城', away: '車路士', kickoff: '01:30 HKT', countdown: '4H 45M',
        oddsDrop: false, aiPick: true,
        formHome: ['W', 'W', 'W', 'D', 'W'],
        consensus: 'AI預測 3-1 · 入球大熱度高',
        injuryShort: '車路士主力防中停賽',
        injuryFull: '曼城主場進攻火力全開，夏蘭特近 3 場入 4 球；車路士主力防守中場累積黃牌停賽，中路屏障削弱。',
        markets: {
          had: [
            { label: '主勝', odd: 1.52, oldOdd: 1.55, drop: false },
            { label: '和局', odd: 4.10, oldOdd: 4.00, drop: false },
            { label: '客勝', odd: 4.90, oldOdd: 4.80, drop: false }
          ],
          hdc: [
            { label: '曼城 -1', odd: 1.88 },
            { label: '車路士 +1', odd: 1.92 }
          ],
          hilo: [
            { label: '大 2.5 球', odd: 1.55 },
            { label: '細 2.5 球', odd: 2.25 }
          ],
          corners: [
            { label: '角球大 9.5', odd: 1.75 },
            { label: '角球細 9.5', odd: 1.95 }
          ],
          fha: [
            { label: '主 / 主', odd: 2.25 },
            { label: '和 / 主', odd: 4.30 },
            { label: '客 / 客', odd: 8.00 }
          ],
          crs: [
            { label: '2 : 0', odd: 7.00 },
            { label: '2 : 1', odd: 7.25 },
            { label: '3 : 1', odd: 9.75 },
            { label: '1 : 1', odd: 7.00 },
            { label: '3 : 0', odd: 10.50 },
            { label: '1 : 2', odd: 14.00 }
          ]
        }
      },
      {
        id: 'm3', league: '西甲', leagueEn: 'LA LIGA', code: 'FB2043',
        home: '皇家馬德里', away: '馬德里體育會', kickoff: '04:00 HKT', countdown: '7H 15M',
        oddsDrop: true, aiPick: false,
        formHome: ['W', 'D', 'W', 'W', 'L'],
        consensus: 'AI預測 1-1 · 細球及和局轉熱',
        injuryShort: '皇馬翼鋒或輪換',
        injuryFull: '馬德里打吡向來肉搏味濃。皇馬下週有歐聯任務，傳聞先收起部分前線主力；馬體會防守反擊極具紀律。',
        markets: {
          had: [
            { label: '主勝', odd: 1.98, oldOdd: 1.88, drop: false },
            { label: '和局', odd: 3.15, oldOdd: 3.40, drop: true },
            { label: '客勝', odd: 3.55, oldOdd: 3.60, drop: false }
          ],
          hdc: [
            { label: '皇馬 -0.5', odd: 1.98 },
            { label: '馬體會 +0.5', odd: 1.82 }
          ],
          hilo: [
            { label: '大 2.5 球', odd: 1.95 },
            { label: '細 2.5 球', odd: 1.75 }
          ],
          corners: [
            { label: '角球大 9.5', odd: 1.90 },
            { label: '角球細 9.5', odd: 1.80 }
          ],
          fha: [
            { label: '主 / 主', odd: 3.10 },
            { label: '和 / 和', odd: 4.50 },
            { label: '客 / 客', odd: 5.90 }
          ],
          crs: [
            { label: '1 : 0', odd: 6.50 },
            { label: '1 : 1', odd: 5.75 },
            { label: '2 : 1', odd: 8.00 },
            { label: '0 : 0', odd: 8.25 },
            { label: '2 : 0', odd: 8.75 },
            { label: '0 : 1', odd: 9.25 }
          ]
        }
      },
      {
        id: 'm4', league: '意甲', leagueEn: 'SERIE A', code: 'FB2044',
        home: '國際米蘭', away: 'AC米蘭', kickoff: '03:45 HKT', countdown: '7H 00M',
        oddsDrop: true, aiPick: true,
        formHome: ['W', 'W', 'W', 'W', 'D'],
        consensus: 'AI預測 2-0 · 歐洲大戶力捧主勝',
        injuryShort: '國米雙箭頭大勇',
        injuryFull: '米蘭打吡！國際米蘭近 5 仗 4 勝 1 和，陣容極之完整；AC米蘭作客防線偏鬆，面對國米快速反擊難有招架之力。',
        markets: {
          had: [
            { label: '主勝', odd: 1.68, oldOdd: 1.82, drop: true },
            { label: '和局', odd: 3.60, oldOdd: 3.50, drop: false },
            { label: '客勝', odd: 4.50, oldOdd: 4.10, drop: false }
          ],
          hdc: [
            { label: '國米 -0.5/1', odd: 1.85 },
            { label: 'AC米蘭 +0.5/1', odd: 1.95 }
          ],
          hilo: [
            { label: '大 2.5 球', odd: 1.78 },
            { label: '細 2.5 球', odd: 1.92 }
          ],
          corners: [
            { label: '角球大 9.5', odd: 1.85 },
            { label: '角球細 9.5', odd: 1.85 }
          ],
          fha: [
            { label: '主 / 主', odd: 2.55 },
            { label: '和 / 主', odd: 4.40 },
            { label: '客 / 客', odd: 7.25 }
          ],
          crs: [
            { label: '1 : 0', odd: 6.75 },
            { label: '2 : 0', odd: 7.50 },
            { label: '2 : 1', odd: 7.75 },
            { label: '1 : 1', odd: 6.75 },
            { label: '3 : 0', odd: 12.00 },
            { label: '0 : 1', odd: 12.00 }
          ]
        }
      },
      {
        id: 'm5', league: '英超', leagueEn: 'EPL', code: 'FB2045',
        home: '熱刺', away: '阿士東維拉', kickoff: '23:00 HKT', countdown: '2H 15M',
        oddsDrop: false, aiPick: false,
        formHome: ['W', 'L', 'W', 'D', 'W'],
        consensus: 'AI預測 2-2 · 角球大值得留意',
        injuryShort: '倫敦今晚預測大雨',
        injuryFull: '兩隊同踢高位防線，攻強守弱。倫敦北部今晚雨勢頗大，濕滑場地有利遠射及製造大量角球。',
        markets: {
          had: [
            { label: '主勝', odd: 2.15, oldOdd: 2.15, drop: false },
            { label: '和局', odd: 3.55, oldOdd: 3.55, drop: false },
            { label: '客勝', odd: 2.85, oldOdd: 2.90, drop: false }
          ],
          hdc: [
            { label: '熱刺 -0/0.5', odd: 1.90 },
            { label: '維拉 +0/0.5', odd: 1.90 }
          ],
          hilo: [
            { label: '大 2.5 球', odd: 1.48 },
            { label: '細 2.5 球', odd: 2.40 }
          ],
          corners: [
            { label: '角球大 11.5', odd: 1.92 },
            { label: '角球細 11.5', odd: 1.78 }
          ],
          fha: [
            { label: '主 / 主', odd: 3.30 },
            { label: '和 / 主', odd: 5.10 },
            { label: '客 / 客', odd: 4.50 }
          ],
          crs: [
            { label: '2 : 1', odd: 8.25 },
            { label: '2 : 2', odd: 9.75 },
            { label: '1 : 1', odd: 6.75 },
            { label: '3 : 2', odd: 16.00 },
            { label: '1 : 2', odd: 9.50 },
            { label: '3 : 1', odd: 14.50 }
          ]
        }
      },
      {
        id: 'm6', league: '歐聯', leagueEn: 'UCL', code: 'FB2046',
        home: '拜仁慕尼黑', away: '多蒙特', kickoff: '04:00 HKT', countdown: '7H 15M',
        oddsDrop: false, aiPick: true,
        formHome: ['W', 'W', 'W', 'L', 'W'],
        consensus: 'AI預測 3-1 · 主隊進攻火力強',
        injuryShort: '簡尼狀態火熱',
        injuryFull: '德國國家打吡！拜仁主場安聯球場一向火力驚人，簡尼及邊路快馬齊齊候命；多蒙特防線作客失球偏多。',
        markets: {
          had: [
            { label: '主勝', odd: 1.48, oldOdd: 1.50, drop: false },
            { label: '和局', odd: 4.30, oldOdd: 4.25, drop: false },
            { label: '客勝', odd: 5.10, oldOdd: 5.00, drop: false }
          ],
          hdc: [
            { label: '拜仁 -1/1.5', odd: 1.92 },
            { label: '多蒙特 +1/1.5', odd: 1.88 }
          ],
          hilo: [
            { label: '大 3.5 球', odd: 1.95 },
            { label: '細 3.5 球', odd: 1.75 }
          ],
          corners: [
            { label: '角球大 10.5', odd: 1.85 },
            { label: '角球細 10.5', odd: 1.85 }
          ],
          fha: [
            { label: '主 / 主', odd: 2.15 },
            { label: '和 / 主', odd: 4.40 },
            { label: '客 / 客', odd: 8.50 }
          ],
          crs: [
            { label: '2 : 1', odd: 7.50 },
            { label: '3 : 1', odd: 9.50 },
            { label: '2 : 0', odd: 8.00 },
            { label: '3 : 0', odd: 10.50 },
            { label: '2 : 2', odd: 12.00 },
            { label: '3 : 2', odd: 15.00 }
          ]
        }
      }
    ];

    /* ========================================================================
       DATA: GLOBAL FOOTBALL NEWS DIGEST (HK CANTONESE + CROSS-CHECK SOURCES)
       ======================================================================== */
    const NEWS_ITEMS = [
      {
        id: 'n1', cat: '傷停速報', impact: '高影響', impactClass: 'tag-tomato',
        verifyStatus: 'verified', verifyLabel: '✓ 多源核實 (3/3)',
        source: 'BBC SPORT · SKY · 官方傷停',
        title: '利物浦正選中堅訓練拉傷，確定無緣拆禮物日作客阿仙奴',
        summary: '綜合 BBC Sport 與 Sky Sports 賽前記者會實錄，利物浦主力中堅喺最後一課操練拉傷大腿肌肉，領隊已確認佢唔會隨隊南下倫敦。預料將由年輕小將頂上，馬會阿仙奴主勝賠率隨即由 2.05 急跌至 1.85。',
        sources: [
          { name: 'BBC Sport ↗', url: 'https://www.bbc.com/sport/football' },
          { name: 'Sky Sports ↗', url: 'https://www.skysports.com/football' },
          { name: '英超官方傷停 ↗', url: 'https://www.premierleague.com/news' }
        ],
        verifyQuery: 'Liverpool Arsenal injury news BBC Sport'
      },
      {
        id: 'n2', cat: '盤口風聲', impact: '高影響', impactClass: 'tag-tomato',
        verifyStatus: 'verified', verifyLabel: '✓ 數據核實 (2/2)',
        source: 'ODDSPORTAL · 馬會賠率異動',
        title: '歐洲大戶狂掃國際米蘭主勝，亞洲盤口連升兩格',
        summary: '米蘭打吡開波前出現明顯資金流向，多間外國大莊家錄得大額注碼落喺國際米蘭，讓球盤由讓半球升至讓半/一，反映市場對國米近況極具信心。',
        sources: [
          { name: 'OddsPortal ↗', url: 'https://www.oddsportal.com/football/' },
          { name: '馬會足球賠率 ↗', url: 'https://bet.hkjc.com/ch/football/home' }
        ],
        verifyQuery: 'Inter Milan AC Milan odds movement'
      },
      {
        id: 'n3', cat: '領隊言論', impact: '中影響', impactClass: 'tag-yellow',
        verifyStatus: 'single', verifyLabel: '⚠ 單一來源 (1/3)',
        source: 'MARCA · 45M AGO',
        title: '皇馬領隊暗示打吡戰或輪換翼鋒，留力下週中歐聯',
        summary: '西班牙《馬卡報》引述賽前記者會，皇馬主帥提到球隊賽程極度頻密，部分前線球員體能未到百份百。由於目前僅單一媒體推測正選名單，建議開波前 1 小時核對官方正選再落注。',
        sources: [
          { name: 'Marca ↗', url: 'https://www.marca.com/en/football/real-madrid.html' }
        ],
        verifyQuery: 'Real Madrid Atletico Madrid lineup rotation Marca'
      },
      {
        id: 'n4', cat: '傷停速報', impact: '中影響', impactClass: 'tag-yellow',
        verifyStatus: 'verified', verifyLabel: '✓ 官方紀律核實',
        source: 'SKY SPORTS · FA 停賽名單',
        title: '車路士鐵腰累積黃牌停賽，作客曼城中場屏障受考驗',
        summary: '根據英足總停賽紀錄，車路士主力防中上仗領黃必須停賽一場。面對曼城嘅中場傳控壓迫，藍軍中路防守硬度大減，分析師普遍睇好今場開出「入球大 2.5 球」。',
        sources: [
          { name: 'Sky Sports ↗', url: 'https://www.skysports.com/chelsea' },
          { name: '英足總停賽名單 ↗', url: 'https://www.thefa.com/football-rules-governance/discipline/suspensions' }
        ],
        verifyQuery: 'Chelsea suspension Man City midfield'
      },
      {
        id: 'n5', cat: '盤口風聲', impact: '參考', impactClass: 'tag-green',
        verifyStatus: 'verified', verifyLabel: '✓ 氣象局核實',
        source: 'UK MET OFFICE · 2H AGO',
        title: '倫敦今晚預測有大雨兼強風，熱刺對維拉角球數值得留意',
        summary: '英國氣象局預報顯示倫敦北部開波時段雨勢頗大，場地濕滑會令遠射同門將拍出底線嘅機會增加，配合熱刺同維拉兩隊邊路進攻為主，角球大 11.5 值得關注。',
        sources: [
          { name: 'UK Met Office ↗', url: 'https://www.metoffice.gov.uk/weather/forecast/gcpvj0v07' }
        ],
        verifyQuery: 'London weather forecast tonight Met Office'
      },
      {
        id: 'n6', cat: '領隊言論', impact: '參考', impactClass: 'tag-green',
        verifyStatus: 'rumor', verifyLabel: '? 媒體引述 · 參考',
        source: 'BILD · 3H AGO',
        title: '拜仁射手簡尼狀態火熱，揚言主場要大炒多蒙特',
        summary: '德國《圖片報》報導簡尼喺賽前訪問表示全隊士氣處於今季頂峰，尤其喺安聯球場擁有壓倒性優勢。屬於賽前士氣言論，僅作參考。',
        sources: [
          { name: 'BILD Sport ↗', url: 'https://www.bild.de/sport/fussball/' }
        ],
        verifyQuery: 'Bayern Munich Dortmund Harry Kane Bild'
      }
    ];

    /* ========================================================================
       APP STATE & LOCAL STORAGE
       ======================================================================== */
    const STORAGE_KEY_FAVS = 'matchday_stomp_favs_v1';
    const STORAGE_KEY_FONT = 'matchday_stomp_font_v1';

    const STOMP_FONT_PRESETS = [
      { label: '小 90%', scale: 0.9 },
      { label: '標準 100%', scale: 1.0 },
      { label: '大 115%', scale: 1.15 },
      { label: '特大 130%', scale: 1.3 }
    ];

    /* ========================================================================
       DATA: BEGINNER GLOSSARY (白話波友術語字典)
       ======================================================================== */
    const GLOSSARY = [
      {
        id: 'drop', cat: '盤口異動', term: '跌水 / 跌水異動',
        short: '賠率喺短時間內突然大幅下跌（即係派彩變少）。',
        example: '例如阿仙奴主勝由 2.05 跌到 1.85，通常代表對手有突發傷停或者有大戶落重注，提醒你第一時間睇新聞！'
      },
      {
        id: 'had', cat: '基本盤口', term: '主客和 (HAD)',
        short: '最簡單玩法：估 90 分鐘內主隊贏（主勝）、打和（和局）定客隊贏（客勝）。',
        example: '買 $100 主勝 1.85 倍，主隊贏波就派返 $185（淨賺 $85）。'
      },
      {
        id: 'hdc', cat: '基本盤口', term: '讓球 (HDC)',
        short: '強隊先「讓」幾球畀弱隊，等兩邊實力拉近再鬥。',
        example: '阿仙奴 -0.5 代表要贏至少 1 球先中；曼城 -1 贏 1 球叫「走盤」退回本金，贏 2 球或以上先算中。'
      },
      {
        id: 'hilo', cat: '基本盤口', term: '入球大細 (HiLo)',
        short: '唔理邊隊贏，淨係計兩隊加埋總入球多過定少過指定數字。',
        example: '「大 2.5 球」即係兩隊夾埋入 3 球或以上（例如 2-1、3-0）就中；0-0、1-0、1-1、2-0 就係「細 2.5 球」。'
      },
      {
        id: 'corners', cat: '基本盤口', term: '角球大細 (Corners)',
        short: '同入球大細一樣，不過數嘅係全場兩隊加埋開出幾多個角球。',
        example: '「角球大 10.5」即係全場總角球有 11 個或以上就中，落大雨或者兩隊狂攻邊路最容易開大。'
      },
      {
        id: 'fha', cat: '進階盤口', term: '半全場 (FHA)',
        short: '同時估中「上半場完場」同「全場完場」嘅主客和結果。',
        example: '「和 / 主」即係上半場打和，但踢完 90 分鐘係主隊贏波，賠率通常會高好多。'
      },
      {
        id: 'crs', cat: '進階盤口', term: '波膽 (CRS)',
        short: '直接估中 90 分鐘嘅準確比數，難度最高但賠率亦最吸引。',
        example: '買「2 : 1」7.50 倍，全場真係 2-1 就買 $100 派 $750。'
      },
      {
        id: 'allup', cat: '過關玩法', term: '過關 (2串1 / 3串4 / 4串11)',
        short: '將幾場波嘅賠率「相乘」博大派彩；3串4 / 4串11 係包埋部分組合，錯一場都仲有錢收。',
        example: '3串1 要 3 場全中先有派彩；3串4 係買晒 3 條「2串1」加 1 條「3串1」（共 4 注），中 2 場已經收返部分彩金！'
      },
      {
        id: 'cashout', cat: '注碼結算', term: '賣飛 / 即時派彩 (Cash Out)',
        short: '比賽未完場前，馬會開個即時價錢買返你張飛，幫你提早止賺或止蝕。',
        example: '買 $200 預計贏 $370，踢到 78 分鐘領先緊但好驚俾人追和，可以即時按賣飛先袋實 $280 走人。'
      },
      {
        id: 'void', cat: '注碼結算', term: '走盤 (Void / Push)',
        short: '賽果啱啱好撞正讓球線（例如讓 -1 但淨贏 1 球），唔贏唔輸，原銀退回本金。',
        example: '落注 $100 曼城 -1，完場曼城贏 2-1（剛好淨贏 1 球），馬會退返 $100 畀你。'
      }
    ];

    /* ========================================================================
       DATA: MATCH FINAL RESULTS (FOR AUTO-SETTLEMENT)
       ======================================================================== */
    const MATCH_FT_RESULTS = {
      m1: { finished: false, homeScore: 2, awayScore: 1, htHome: 1, htAway: 0, corners: 11 },
      m2: { finished: false, homeScore: 3, awayScore: 1, htHome: 2, htAway: 0, corners: 10 },
      m3: { finished: false, homeScore: 1, awayScore: 1, htHome: 0, htAway: 0, corners: 8 },
      m4: { finished: true,  homeScore: 2, awayScore: 0, htHome: 1, htAway: 0, corners: 9 },
      m5: { finished: false, homeScore: 2, awayScore: 2, htHome: 1, htAway: 1, corners: 13 },
      m6: { finished: false, homeScore: 3, awayScore: 1, htHome: 1, htAway: 1, corners: 11 }
    };

    /* ========================================================================
       DATA: LIVE PITCH MATCHES (SIMULATED 2D RADAR & PLAY-BY-PLAY)
       ======================================================================== */
    const LIVE_MATCHES = [
      {
        id: 'live1', league: 'EPL', home: '阿仙奴', away: '利物浦',
        homeScore: 1, awayScore: 1, minute: 68,
        ballX: 78, ballY: 36, side: 'home', phase: 'danger',
        actionText: '阿仙奴右路危險進攻！沙卡切入禁區準備起腳！',
        stats: { possH: 56, shotsH: 13, shotsA: 9, onTargetH: 6, onTargetA: 4, dangerH: 48, dangerA: 34, cornersH: 7, cornersA: 4 },
        events: [
          { min: "68'", tag: '危攻', tagClass: 'tag-tomato', text: '阿仙奴右路快速推進，沙卡擺脫防守直插禁區！' },
          { min: "61'", tag: '角球', tagClass: 'tag-yellow', text: '阿仙奴左路傳中被擋出底線，獲得今場第 7 個角球。' },
          { min: "52'", tag: '入球', tagClass: 'tag-cobalt', text: '利物浦反擊得手！禁區頂勁射破網追平 1-1！' },
          { min: "34'", tag: '射正', tagClass: 'tag-green', text: '奧迪加特禁區外遠射，門將飛身托出橫楣。' },
          { min: "19'", tag: '入球', tagClass: 'tag-cobalt', text: '阿仙奴先開紀錄！角球門前頭槌頂入 1-0！' },
          { min: "01'", tag: '開波', tagClass: 'tag-steel', text: '上半場正式開波，阿仙奴主場率先搶攻！' }
        ]
      },
      {
        id: 'live2', league: 'SERIE A', home: '國際米蘭', away: 'AC米蘭',
        homeScore: 2, awayScore: 0, minute: 74,
        ballX: 64, ballY: 54, side: 'home', phase: 'attack',
        actionText: '國際米蘭中場控球組織，穩住兩球領先優勢。',
        stats: { possH: 52, shotsH: 14, shotsA: 7, onTargetH: 7, onTargetA: 2, dangerH: 44, dangerA: 26, cornersH: 6, cornersA: 3 },
        events: [
          { min: "74'", tag: '進攻', tagClass: 'tag-green', text: '國米中場短傳滲透，慢慢消耗比賽時間。' },
          { min: "59'", tag: '入球', tagClass: 'tag-cobalt', text: '國米反擊單刀輕鬆射入，拉開比數至 2-0！' },
          { min: "27'", tag: '入球', tagClass: 'tag-cobalt', text: '國米禁區內補射建功，領先 1-0！' },
          { min: "01'", tag: '開波', tagClass: 'tag-steel', text: '米蘭打吡正式展開！' }
        ]
      },
      {
        id: 'live3', league: 'EPL', home: '熱刺', away: '阿士東維拉',
        homeScore: 2, awayScore: 2, minute: 81,
        ballX: 24, ballY: 62, side: 'away', phase: 'danger',
        actionText: '維拉左路危險反擊！落底傳中威脅熱刺大門！',
        stats: { possH: 58, shotsH: 16, shotsA: 14, onTargetH: 7, onTargetA: 6, dangerH: 54, dangerA: 49, cornersH: 8, cornersA: 6 },
        events: [
          { min: "81'", tag: '危攻', tagClass: 'tag-tomato', text: '維拉快攻打穿熱刺高位防線，左路強行傳中！' },
          { min: "70'", tag: '角球', tagClass: 'tag-yellow', text: '雨勢轉大，熱刺遠射被拍出底線，全場累積第 14 個角球！' },
          { min: "44'", tag: '入球', tagClass: 'tag-cobalt', text: '雙方對攻節奏極快，半場前已打成 2-2 平手！' },
          { min: "01'", tag: '開波', tagClass: 'tag-steel', text: '倫敦大雨下開波，兩隊一開波已經互有攻守！' }
        ]
      }
    ];

    /* ========================================================================
       APP STATE
       ======================================================================== */
    const AppState = {
      activeTab: 'matches',
      fontScale: parseFloat(localStorage.getItem(STORAGE_KEY_FONT) || '1'),
      pedals: { drop: false, epl: false, ai: false },
      leagueFilter: '全部',
      newsFilter: '全部',
      expandedNews: null,
      favorites: JSON.parse(localStorage.getItem(STORAGE_KEY_FAVS) || '["m1","m4"]'),
      calcMode: 'singles', // 'singles' or 'allup'
      slip: [
        { key: 'm1_had_主勝', matchId: 'm1', matchName: '阿仙奴 vs 利物浦', mKey: 'had', pick: '主勝', market: '主客和 · 主勝', odd: 1.85, stake: 200, status: 'OPEN', cashoutVal: 0, autoSettled: false },
        { key: 'm4_had_主勝', matchId: 'm4', matchName: '國際米蘭 vs AC米蘭', mKey: 'had', pick: '主勝', market: '主客和 · 主勝', odd: 1.68, stake: 100, status: 'OPEN', cashoutVal: 0, autoSettled: false }
      ],
      formula: '2串1',
      unitStake: 100,
      liveMatchId: 'live1',
      liveRunning: true,
      modalMatchId: null,
      glossaryCat: '全部'
    };

    /* ========================================================================
       CLOCK, FONT SCALE, TOAST & TAB NAVIGATION
       ======================================================================== */
    function updateClock() {
      const now = new Date();
      const dateStr = new Intl.DateTimeFormat('en-GB', {
        timeZone: 'Asia/Hong_Kong', weekday: 'short', day: '2-digit', month: 'short'
      }).format(now).toUpperCase();
      const timeStr = new Intl.DateTimeFormat('en-GB', {
        timeZone: 'Asia/Hong_Kong', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false
      }).format(now);
      const dEl = document.getElementById('hktDate');
      const tEl = document.getElementById('hktTime');
      if (dEl) dEl.textContent = `HKT ${dateStr}`;
      if (tEl) tEl.textContent = timeStr;
    }

    function applyStompFontScale(scale) {
      AppState.fontScale = scale;
      document.documentElement.style.setProperty('--fs-scale', scale);
      localStorage.setItem(STORAGE_KEY_FONT, String(scale));
      const lbl = document.getElementById('fontScaleLabel');
      if (lbl) lbl.textContent = `${Math.round(scale * 100)}%`;
      renderFontChips();
    }

    function toggleFontDrawer() {
      const drawer = document.getElementById('fontDrawer');
      const btn = document.getElementById('fontSizeBtn');
      const isHidden = drawer.classList.toggle('hidden');
      btn.classList.toggle('active', !isHidden);
    }

    function renderFontChips() {
      const el = document.getElementById('fontChips');
      if (!el) return;
      el.innerHTML = STOMP_FONT_PRESETS.map(p => {
        const active = Math.abs(p.scale - AppState.fontScale) < 0.02;
        return `<button class="chip pressable-sm ${active ? 'active' : ''}" onclick="applyStompFontScale(${p.scale}); showToast('字體已設為：${p.label}');">${p.label}</button>`;
      }).join('');
    }

    let toastTimer = null;
    function showToast(msg) {
      const t = document.getElementById('toast');
      if (!t) return;
      t.textContent = msg;
      t.classList.add('show');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => t.classList.remove('show'), 2200);
    }

    function switchTab(tab) {
      AppState.activeTab = tab;
      ['matches', 'news', 'calc', 'live'].forEach(t => {
        document.getElementById(`view-${t}`).classList.toggle('hidden', t !== tab);
        document.getElementById(`nav-${t}`).classList.toggle('active', t === tab);
      });
      window.scrollTo({ top: 0, behavior: 'instant' });
      if (tab === 'calc') renderCalcTab();
      if (tab === 'live') renderLiveTab();
    }

    /* ========================================================================
       TAB 1: FILTER PEDALS, LEAGUES, MATCHES & DETAIL MODAL
       ======================================================================== */
    function renderPedals() {
      const cfg = [
        { id: 'drop', name: '跌水異動', color: 'tomato', rot: [-40, 25, 65] },
        { id: 'epl',  name: '英超焦點', color: 'yellow', rot: [15, -30, 50] },
        { id: 'ai',   name: 'AI 重心',  color: 'green',  rot: [-20, 45, -10] }
      ];
      document.getElementById('pedalGrid').innerHTML = cfg.map(p => {
        const on = AppState.pedals[p.id];
        return `
          <div class="pedal-card ${p.color} pressable" onclick="togglePedal('${p.id}')">
            <div class="pedal-knobs">
              ${p.rot.map(r => `<div class="mini-knob" style="transform:rotate(${on ? r + 45 : r}deg);"></div>`).join('')}
            </div>
            <div class="pedal-led-row">
              <span class="pedal-led ${on ? 'on' : ''}"></span>
              <span class="pedal-status">${on ? 'ON' : 'BYPASS'}</span>
            </div>
            <div class="pedal-name">${p.name}</div>
            <div class="footswitch"></div>
          </div>
        `;
      }).join('');
    }

    function togglePedal(id) {
      AppState.pedals[id] = !AppState.pedals[id];
      renderPedals();
      renderMatches();
    }

    function renderLeagueChips() {
      const dynamicLeagues = Array.from(new Set(MATCHES.map(m => m.league))).slice(0, 6);
      const leagues = ['全部', '未開波', ...dynamicLeagues, '★ 收藏'];
      if (!leagues.includes(AppState.leagueFilter)) AppState.leagueFilter = '全部';
      document.getElementById('leagueChips').innerHTML = leagues.map(l => `
        <button class="chip pressable-sm ${AppState.leagueFilter === l ? 'active' : ''}" onclick="setLeagueFilter('${l}')">${l}</button>
      `).join('');
    }

    function setLeagueFilter(l) {
      AppState.leagueFilter = l;
      renderLeagueChips();
      renderMatches();
    }

    function toggleFav(e, matchId) {
      if (e) e.stopPropagation();
      const idx = AppState.favorites.indexOf(matchId);
      if (idx >= 0) AppState.favorites.splice(idx, 1);
      else AppState.favorites.push(matchId);
      localStorage.setItem(STORAGE_KEY_FAVS, JSON.stringify(AppState.favorites));
      renderMatches();
    }

    function renderHeroPoster() {
      const poster = document.getElementById('heroMatchPoster');
      const body = document.getElementById('heroPosterBody');
      if (!poster || !body) return;
      if (!MATCHES || MATCHES.length === 0) {
        poster.onclick = null;
        body.innerHTML = `
          <div class="poster-eyebrow">MATCHDAY HEADLINER</div>
          <div class="poster-headline">暫無賽事<span class="accent-line">稍後更新</span></div>
          <div class="poster-meta">系統每 15 分鐘自動更新最新賽程</div>
          <div class="poster-summary">今日暫時未有開盤賽事資料。</div>
          <span class="sticker">待更新</span>
        `;
        return;
      }

      // 優先揀未開波嘅焦點大賽，其次揀排最前嘅未開波賽事，最後退回第一場
      const isUpcoming = (m) => {
        const ft = MATCH_FT_RESULTS[m.id];
        return !(ft && ft.finished) && m.countdown !== '已完場';
      };
      const featured =
        MATCHES.find(m => isUpcoming(m) && (m.oddsDrop || m.aiPick)) ||
        MATCHES.find(m => isUpcoming(m)) ||
        MATCHES[0];

      const had = (featured.markets && featured.markets.had) ? featured.markets.had : [];
      const oddStr = had.length >= 3
        ? `主勝 ${Number(had[0].odd).toFixed(2)} · 和 ${Number(had[1].odd).toFixed(2)} · 客勝 ${Number(had[2].odd).toFixed(2)}`
        : '';
      const stickerTxt = featured.oddsDrop
        ? '跌水異動 · 必睇'
        : (featured.aiPick ? '今日焦點 · 必睇' : (featured.countdown === '未開波' ? '未開波 · 頭場' : featured.countdown));

      poster.onclick = () => openMatchModal(featured.id);
      body.innerHTML = `
        <div class="poster-eyebrow">${featured.league} · ${featured.leagueEn} · ${featured.kickoff}</div>
        <div class="poster-headline">
          ${featured.home} VS
          <span class="accent-line">${featured.away}</span>
        </div>
        <div class="poster-meta">${featured.consensus}${oddStr ? ' · ' + oddStr : ''}</div>
        <div class="poster-summary">${featured.injuryFull || featured.injuryShort || '點擊查看全部 6 種盤口與最新數據預測。'}</div>
        <span class="sticker">${stickerTxt}</span>
      `;
    }

    function renderMatches() {
      renderHeroPoster();
      const list = MATCHES.filter(m => {
        const ft = MATCH_FT_RESULTS[m.id];
        if (AppState.pedals.drop && !m.oddsDrop) return false;
        if (AppState.pedals.epl && m.league !== '英超') return false;
        if (AppState.pedals.ai && !m.aiPick) return false;
        if (AppState.leagueFilter === '未開波') return !(ft && ft.finished) && m.countdown !== '已完場' && !String(m.countdown).includes('直播中');
        if (AppState.leagueFilter === '★ 收藏') return AppState.favorites.includes(m.id);
        if (AppState.leagueFilter !== '全部') return m.league === AppState.leagueFilter;
        return true;
      });

      // Sort: 未開波 (0) -> 直播中 (1) -> 已完場 (2), then by kickoff timestamp
      const getStatusRank = (m) => {
        const ft = MATCH_FT_RESULTS[m.id];
        if ((ft && ft.finished) || m.countdown === '已完場') return 2;
        if (String(m.countdown).includes('直播中')) return 1;
        return 0;
      };
      list.sort((a, b) => {
        const diff = getStatusRank(a) - getStatusRank(b);
        if (diff !== 0) return diff;
        return (a.timestamp || 0) - (b.timestamp || 0);
      });

      document.getElementById('matchCountLabel').textContent = `${String(list.length).padStart(2, '0')} MATCHES`;

      if (list.length === 0) {
        document.getElementById('matchListContainer').innerHTML = `
          <div style="padding:24px; text-align:center; font-weight:700; color:var(--secondary); grid-column:1 / -1;">
            暫時無符合篩選條件嘅賽事，請撳返熄上方效果器踏板。
          </div>`;
        return;
      }

      document.getElementById('matchListContainer').innerHTML = list.map((m, idx) => {
        const isFav = AppState.favorites.includes(m.id);
        const ft = MATCH_FT_RESULTS[m.id];
        const ftBadge = ft && ft.finished ? `<span class="ft-score-badge">完場 ${ft.homeScore}-${ft.awayScore}</span>` : '';
        const pd = m.predDetail || {
          homePct: m.oddsDrop ? '58%' : '45%',
          drawPct: '24%',
          awayPct: m.oddsDrop ? '18%' : '31%',
          advice: m.consensus || '留意盤口走勢與傷停消息',
          attH: '68',
          attA: '54',
          defH: '62',
          defA: '50',
          formH: (m.formHome || ['W', 'D', 'W']).slice(0, 3).join(''),
          formA: 'WDL'
        };
        const predHtml = `
          <div class="pred-inline-card">
            <div style="display:flex; justify-content:space-between; font-family:var(--font-mono); font-size:calc(10px * var(--fs-scale));">
              <span style="color:var(--cobalt);">主 ${pd.homePct}</span>
              <span>和 ${pd.drawPct}</span>
              <span style="color:var(--tomato);">客 ${pd.awayPct}</span>
            </div>
            <div class="pred-bar-track">
              <div style="width:${parseInt(pd.homePct, 10) || 33}%; background:var(--cobalt);"></div>
              <div style="width:${parseInt(pd.drawPct, 10) || 33}%; background:var(--yellow);"></div>
              <div style="width:${parseInt(pd.awayPct, 10) || 34}%; background:var(--tomato);"></div>
            </div>
            ${pd.advice ? `<div style="font-weight:900; color:var(--ink);">💡 預測重點：${pd.advice}</div>` : ''}
            <div style="font-family:var(--font-mono); font-size:calc(10px * var(--fs-scale)); color:var(--secondary); margin-top:2px;">
              攻力 ${pd.attH} vs ${pd.attA} · 防守 ${pd.defH} vs ${pd.defA} · 近況 ${pd.formH} vs ${pd.formA}
            </div>
          </div>
        `;
        return `
          <div class="setlist-row" style="cursor:pointer;" onclick="openMatchModal('${m.id}')">
            <div class="row-index">${String(idx + 1).padStart(2, '0')}</div>
            <div class="row-main">
              <div class="row-title">
                <span>${m.home} vs ${m.away}</span>
                ${m.oddsDrop ? `<span class="mini-badge" style="background:var(--tomato); color:var(--surface);">跌水</span>` : ''}
                ${ftBadge}
              </div>
              <div class="row-sub">${m.leagueEn} · ${m.code} · ${m.kickoff} · ${m.countdown}</div>
              <div style="display:flex; align-items:center; flex-wrap:wrap; gap:4px; margin-bottom:4px;">
                <span class="form-dots">
                  ${(m.formHome || []).map(f => `<span class="form-dot form-${f}">${f}</span>`).join('')}
                </span>
                <span style="font-size:calc(11px * var(--fs-scale)); font-weight:700; color:var(--cobalt);">${m.consensus}</span>
              </div>
              <div style="font-size:calc(11px * var(--fs-scale)); color:var(--secondary);">${m.injuryShort}</div>
              ${predHtml}
              <div class="odds-strip">
                ${(m.markets.had || []).map(o => {
                  const key = `${m.id}_had_${o.label}`;
                  const picked = AppState.slip.some(s => s.key === key);
                  return `
                    <div class="odd-pill pressable-sm ${picked ? 'selected' : (o.drop ? 'drop' : '')}"
                         onclick="quickPickOdd(event, '${m.id}', 'had', '主客和', '${o.label}', ${o.odd})">
                      <span>${o.label}</span>
                      <span>${Number(o.odd).toFixed(2)}</span>
                    </div>`;
                }).join('')}
              </div>
            </div>
            <div style="display:flex; flex-direction:column; gap:6px; align-items:center;">
              <div class="row-tag-sq pressable-sm ${isFav ? 'tag-yellow' : 'tag-steel'}" onclick="toggleFav(event, '${m.id}')" title="收藏">★</div>
              <div class="row-tag-sq tag-cobalt" title="查看全部 6 種盤口" style="font-size:calc(11px * var(--fs-scale));">盤口</div>
            </div>
          </div>
        `;
      }).join('');
    }

    function quickPickOdd(e, matchId, mKey, marketTitle, pickLabel, oddVal) {
      if (e) e.stopPropagation();
      const m = MATCHES.find(x => x.id === matchId);
      if (!m) return;
      const key = `${matchId}_${mKey}_${pickLabel}`;
      const existing = AppState.slip.findIndex(s => s.key === key);

      if (existing >= 0) {
        AppState.slip.splice(existing, 1);
        showToast(`已移除：${m.home} (${pickLabel})`);
      } else {
        AppState.slip.push({
          key,
          matchId,
          matchName: `${m.home} vs ${m.away}`,
          mKey,
          pick: pickLabel,
          market: `${marketTitle} · ${pickLabel}`,
          odd: oddVal,
          stake: 100,
          status: 'OPEN',
          cashoutVal: 0,
          autoSettled: false
        });
        showToast(`已加入計數機：${m.home} ${pickLabel} @${Number(oddVal).toFixed(2)}`);
      }
      autoSettleFinishedMatches(false);
      autoSelectValidFormula();
      updateCalcBadge();
      renderMatches();
      if (AppState.modalMatchId === matchId) renderMatchModalContent(m);
    }

    function openMatchModal(matchId) {
      const m = MATCHES.find(x => x.id === matchId);
      if (!m) return;
      AppState.modalMatchId = matchId;
      renderMatchModalContent(m);
      document.getElementById('matchModal').classList.add('open');
    }

    function closeMatchModal(e) {
      if (e && e.target !== document.getElementById('matchModal')) return;
      document.getElementById('matchModal').classList.remove('open');
      AppState.modalMatchId = null;
    }

    function modalPickOdd(matchId, mKey, marketTitle, pickLabel, oddVal) {
      quickPickOdd(null, matchId, mKey, marketTitle, pickLabel, oddVal);
    }

    function renderMatchModalContent(m) {
      const ft = MATCH_FT_RESULTS[m.id];
      const renderGroup = (title, helpId, mKey, items, cols2 = false) => `
        <div>
          <div class="section-title" style="margin-bottom:6px;">
            <span>${title} <button class="inline-help-tag pressable-sm" onclick="openTermPopup('${helpId}')">?</button></span>
            <span class="font-mono" style="font-size:calc(9.5px * var(--fs-scale)); color:var(--secondary);">點擊加入計數</span>
          </div>
          <div class="market-grid ${cols2 ? 'cols-2' : ''}">
            ${(items || []).map(item => {
              const key = `${m.id}_${mKey}_${item.label}`;
              const picked = AppState.slip.some(s => s.key === key);
              return `
                <div class="market-btn pressable-sm ${picked ? 'picked' : ''}"
                     onclick="modalPickOdd('${m.id}', '${mKey}', '${title.split(' ')[0]}', '${item.label}', ${item.odd})">
                  <span class="m-lbl">${item.label}</span>
                  <span class="m-odd">${Number(item.odd).toFixed(2)}</span>
                  ${item.oldOdd && item.oldOdd !== item.odd ? `<span class="m-old">${Number(item.oldOdd).toFixed(2)}</span>` : ''}
                </div>`;
            }).join('')}
          </div>
        </div>
      `;

      document.getElementById('modalContent').innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:12px; border-bottom:var(--border-thick); padding-bottom:10px;">
          <div>
            <div class="font-mono" style="font-size:calc(10px * var(--fs-scale)); color:var(--cobalt);">${m.leagueEn} · ${m.code} · ${m.kickoff}</div>
            <div class="font-condensed" style="font-size:calc(30px * var(--fs-scale)); line-height:1.05;">
              ${m.home} VS ${m.away}
              ${ft && ft.finished ? `<span class="ft-score-badge" style="vertical-align:middle; margin-left:6px;">完場 ${ft.homeScore}-${ft.awayScore}</span>` : ''}
            </div>
          </div>
          <button class="btn-sm pressable-sm" style="background:var(--tomato); color:var(--surface);" onclick="closeMatchModal()">✕ 關閉</button>
        </div>

        <div style="background:var(--yellow); border:var(--border-thick); padding:10px 12px; margin-bottom:14px;">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:4px;">
            <span class="font-mono" style="font-size:calc(10px * var(--fs-scale));">PREDICTION &amp; INJURY REPORT // 數據預測與傷停</span>
            <div style="display:flex; gap:6px; flex-wrap:wrap;">
              <a href="https://www.google.com/search?q=${encodeURIComponent((m.homeEn || m.home) + ' ' + (m.awayEn || m.away) + ' injury lineup news')}&tbm=nws"
                 target="_blank" rel="noopener noreferrer"
                 class="btn-sm pressable-sm" style="background:var(--surface); text-decoration:none;">📰 查呢場最新傷停新聞 ↗</a>
            </div>
          </div>
          <div style="font-weight:900; font-size:calc(14px * var(--fs-scale)); margin-bottom:4px;">${m.consensus}</div>
          <div style="font-size:calc(12.5px * var(--fs-scale)); line-height:1.5;">${m.injuryFull}</div>
        </div>

        <div class="modal-markets-grid">
          ${renderGroup('主客和 (HAD - 初盤 vs 即時)', 'had', 'had', m.markets.had, false)}
          ${renderGroup('讓球 (HDC)', 'hdc', 'hdc', m.markets.hdc, true)}
          ${renderGroup('入球大細 (HiLo)', 'hilo', 'hilo', m.markets.hilo, true)}
          ${renderGroup('角球大細 (CORNERS)', 'corners', 'corners', m.markets.corners, true)}
          ${renderGroup('半全場 (FHA)', 'fha', 'fha', m.markets.fha, false)}
          ${renderGroup('波膽 (CRS)', 'crs', 'crs', m.markets.crs, false)}
        </div>

        <div class="modal-actions-row">
          <button class="btn-slab pressable" onclick="closeMatchModal(); switchTab('calc');">
            前往注碼計數機 (${AppState.slip.length} 場) →
          </button>
          <a href="https://bet.hkjc.com/ch/football/home" target="_blank" rel="noopener noreferrer"
             class="btn-slab yellow pressable" style="display:block; text-decoration:none;">
            馬會官網核對即時賠率 ↗
          </a>
        </div>
      `;
    }

    /* ========================================================================
       TAB 2: GLOBAL NEWS & CROSS-CHECK
       ======================================================================== */
    function renderNewsTab() {
      const cats = ['全部', '傷停速報', '盤口風聲', '領隊言論'];
      document.getElementById('newsChips').innerHTML = cats.map(c => `
        <button class="chip pressable-sm ${AppState.newsFilter === c ? 'active' : ''}" onclick="setNewsFilter('${c}')">${c}</button>
      `).join('');

      const heroNewsEl = document.getElementById('newsHeroSummary');
      if (heroNewsEl && NEWS_ITEMS.length > 0) {
        const topTitles = NEWS_ITEMS.slice(0, 2).map((n, i) => `${i + 1}. ${n.title}`).join(' ｜ ');
        heroNewsEl.textContent = `今日焦點頭條：${topTitles}`;
      }

      const list = NEWS_ITEMS.filter(n => AppState.newsFilter === '全部' || n.cat === AppState.newsFilter);
      document.getElementById('newsCountLabel').textContent = `${String(list.length).padStart(2, '0')} ITEMS`;

      document.getElementById('newsListContainer').innerHTML = list.map((n, idx) => {
        const gUrl = `https://www.google.com/search?q=${encodeURIComponent(n.verifyQuery)}&tbm=nws`;
        const highlights = Array.isArray(n.highlights) && n.highlights.length > 0
          ? n.highlights
          : [
              `核心焦點：${n.title}`,
              `重點摘要：${n.summary}`,
              `核實提示：${n.verifyLabel}（可按下方連結核對原文與最新陣容）`
            ];
        return `
          <div class="setlist-row">
            <div class="row-index">${String(idx + 1).padStart(2, '0')}</div>
            <div class="row-main">
              <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap; margin-bottom:4px;">
                <span class="verify-badge ${n.verifyStatus}">${n.verifyLabel}</span>
                <span class="font-mono" style="font-size:calc(9.5px * var(--fs-scale)); color:var(--secondary);">${n.source}</span>
              </div>
              <div class="row-title">${n.title}</div>
              <div class="news-preview-summary">${n.summary}</div>
              <div class="news-highlights-box">
                <div class="font-mono" style="font-size:calc(9.5px * var(--fs-scale)); color:var(--cobalt);">DETAILED BRIEF // 重點與預測展開</div>
                <ul class="news-highlights-list">
                  ${highlights.map(h => `<li>${h}</li>`).join('')}
                </ul>
              </div>
              <div class="source-box">
                <div class="source-links" style="margin-top:0;">
                  ${(n.sources || []).map(s => `<a class="source-link pressable-sm" href="${s.url}" target="_blank" rel="noopener noreferrer">${s.name}</a>`).join('')}
                  <a class="source-link crosscheck pressable-sm" href="${gUrl}" target="_blank" rel="noopener noreferrer">Google 新聞核實 ↗</a>
                </div>
              </div>
            </div>
            <div class="row-tag-sq ${n.impactClass}">${n.impact}</div>
          </div>
        `;
      }).join('');
    }

    function setNewsFilter(c) { AppState.newsFilter = c; renderNewsTab(); }
    function toggleNewsItem(id) { AppState.expandedNews = AppState.expandedNews === id ? null : id; renderNewsTab(); }

    /* ========================================================================
       TAB 3: SINGLES + CASH OUT + AUTO-SETTLE + HKJC ALL-UP CALCULATOR
       ======================================================================== */
    function updateCalcBadge() {
      const b = document.getElementById('calcBadge');
      if (!b) return;
      b.textContent = AppState.slip.length;
      b.classList.toggle('hidden', AppState.slip.length === 0);
    }

    function setCalcMode(mode) {
      AppState.calcMode = mode;
      document.getElementById('modeBtn-singles').classList.toggle('active', mode === 'singles');
      document.getElementById('modeBtn-allup').classList.toggle('active', mode === 'allup');
      document.getElementById('calcSinglesRight').classList.toggle('hidden', mode !== 'singles');
      document.getElementById('calcAllUpRight').classList.toggle('hidden', mode !== 'allup');
      document.getElementById('ampHeaderTitle').textContent = mode === 'singles'
        ? 'SINGLES & CASH OUT // 散買計數'
        : 'HKJC ALL-UP AMP // 過關擴音器';
      document.getElementById('slipHeaderTitle').textContent = mode === 'singles'
        ? 'SINGLES SLIP // 今晚分開散買清單'
        : 'ALL-UP LEGS // 過關已選場次';
      renderCalcTab();
    }

    function buildAmpKnobSVG(color, ratio, label, readout) {
      const clamped = Math.max(0, Math.min(1, ratio));
      const angle = -135 + clamped * 270;
      let ticks = '';
      for (let i = 0; i <= 10; i++) {
        const a = (-135 + i * 27) * (Math.PI / 180);
        const lit = i / 10 <= clamped && clamped > 0;
        const x1 = 36 + Math.sin(a) * 28;
        const y1 = 36 - Math.cos(a) * 28;
        const x2 = 36 + Math.sin(a) * 33;
        const y2 = 36 - Math.cos(a) * 33;
        ticks += `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${lit ? '#FFD21F' : '#5A574F'}" stroke-width="2.5"/>`;
      }
      return `
        <div class="amp-knob-unit">
          <svg width="72" height="72" viewBox="0 0 72 72" aria-hidden="true">
            ${ticks}
            <circle cx="36" cy="36" r="22" fill="${color}" stroke="#F4F0E4" stroke-width="2.5"/>
            <g transform="rotate(${angle} 36 36)">
              <line x1="36" y1="18" x2="36" y2="28" stroke="#111111" stroke-width="3.5"/>
            </g>
          </svg>
          <div class="amp-knob-val">${readout}</div>
          <div class="amp-knob-label">${label}</div>
        </div>
      `;
    }

    function combProducts(arr, k) {
      const out = [];
      function rec(start, depth, prod) {
        if (depth === k) { out.push(prod); return; }
        for (let i = start; i < arr.length; i++) rec(i + 1, depth + 1, prod * arr[i]);
      }
      rec(0, 0, 1);
      return out;
    }

    function computeAllUp(odds, formula, unit) {
      const n = odds.length;
      if (n === 0) return { lines: 0, totalStake: 0, maxReturn: 0, mult: 0 };
      let mults = [];
      if (formula === '單場') mults = combProducts(odds, 1);
      else if (formula === '2串1' && n >= 2) mults = combProducts(odds, 2);
      else if (formula === '3串1' && n >= 3) mults = combProducts(odds, 3);
      else if (formula === '3串4' && n >= 3) mults = [...combProducts(odds, 2), ...combProducts(odds, 3)];
      else if (formula === '4串1' && n >= 4) mults = combProducts(odds, 4);
      else if (formula === '4串11' && n >= 4) mults = [...combProducts(odds, 2), ...combProducts(odds, 3), ...combProducts(odds, 4)];
      else mults = combProducts(odds, 1);

      const lines = mults.length;
      const totalStake = lines * unit;
      const maxReturn = mults.reduce((a, b) => a + b, 0) * unit;
      const mult = totalStake > 0 ? maxReturn / totalStake : 0;
      return { lines, totalStake, maxReturn, mult };
    }

    function autoSelectValidFormula() {
      const n = AppState.slip.length;
      if (n <= 1) AppState.formula = '單場';
      else if (n === 2) AppState.formula = '2串1';
      else if (n === 3 && !['單場', '2串1', '3串1', '3串4'].includes(AppState.formula)) AppState.formula = '3串1';
      else if (n >= 4 && !['單場', '2串1', '3串1', '3串4', '4串1', '4串11'].includes(AppState.formula)) AppState.formula = '4串1';
    }

    /* Auto-Settle Engine: Evaluates HAD / HDC / HiLo / Corners / FHA / CRS against FT Results */
    function evaluateBetResult(leg, ft) {
      const h = ft.homeScore, a = ft.awayScore;
      const pick = leg.pick || '';
      const mKey = leg.mKey || 'had';

      if (mKey === 'had') {
        if (pick.includes('主')) return h > a ? 'WIN' : 'LOSS';
        if (pick.includes('和')) return h === a ? 'WIN' : 'LOSS';
        if (pick.includes('客')) return a > h ? 'WIN' : 'LOSS';
      } else if (mKey === 'hilo') {
        const mNum = pick.match(/([\d.]+)/);
        const line = mNum ? parseFloat(mNum[1]) : 2.5;
        const tot = h + a;
        if (pick.includes('大')) return tot > line ? 'WIN' : (tot === line ? 'VOID' : 'LOSS');
        if (pick.includes('細')) return tot < line ? 'WIN' : (tot === line ? 'VOID' : 'LOSS');
      } else if (mKey === 'corners') {
        const mNum = pick.match(/([\d.]+)/);
        const line = mNum ? parseFloat(mNum[1]) : 9.5;
        const tot = ft.corners || 0;
        if (tot === 0) return null;
        if (pick.includes('大')) return tot > line ? 'WIN' : 'LOSS';
        if (pick.includes('細')) return tot < line ? 'WIN' : 'LOSS';
      } else if (mKey === 'hdc') {
        const isHome = leg.matchName && pick.includes(leg.matchName.split(' ')[0]);
        const nums = pick.match(/([+-]?[\d.]+)/g);
        if (nums && nums.length > 0) {
          const line = parseFloat(nums[0]);
          const diff = isHome ? (h - a + line) : (a - h + line);
          return diff > 0 ? 'WIN' : (diff === 0 ? 'VOID' : 'LOSS');
        }
      } else if (mKey === 'fha') {
        const htRes = ft.htHome > ft.htAway ? '主' : (ft.htHome === ft.htAway ? '和' : '客');
        const ftRes = h > a ? '主' : (h === a ? '和' : '客');
        const parts = pick.split('/').map(s => s.trim());
        if (parts.length === 2) return (parts[0] === htRes && parts[1] === ftRes) ? 'WIN' : 'LOSS';
      } else if (mKey === 'crs') {
        const parts = pick.split(':').map(s => parseInt(s.trim(), 10));
        if (parts.length === 2) return (parts[0] === h && parts[1] === a) ? 'WIN' : 'LOSS';
      }
      return null;
    }

    function autoSettleFinishedMatches(notify = false) {
      let settledCount = 0;
      AppState.slip.forEach(leg => {
        const ft = MATCH_FT_RESULTS[leg.matchId];
        if (!ft || !ft.finished) return;
        // Respect manual Cash Out — never overwrite a cashed-out ticket!
        if (leg.status === 'CASHOUT') return;
        if (leg.status === 'OPEN') {
          const outcome = evaluateBetResult(leg, ft);
          if (outcome) {
            leg.status = outcome;
            leg.autoSettled = true;
            settledCount++;
          }
        }
      });
      if (notify && settledCount > 0) {
        showToast(`已自動對飛結算 ${settledCount} 場完場賽事！`);
      }
    }

    function simulateAllMatchesFinish() {
      Object.keys(MATCH_FT_RESULTS).forEach(k => {
        MATCH_FT_RESULTS[k].finished = true;
      });
      autoSettleFinishedMatches(true);
      renderMatches();
      renderCalcTab();
    }

    function renderCalcTab() {
      const n = AppState.slip.length;
      document.getElementById('slipCountLabel').textContent = `${String(n).padStart(2, '0')} ${AppState.calcMode === 'singles' ? 'BETS' : 'LEGS'}`;

      if (AppState.calcMode === 'singles') {
        let totalStake = 0, estMaxReturn = 0, settledStake = 0, settledReturn = 0, settledCnt = 0;
        AppState.slip.forEach(leg => {
          const st = Number(leg.stake) || 0;
          const od = Number(leg.odd) || 1;
          totalStake += st;
          estMaxReturn += st * od;
          if (leg.status === 'WIN') { settledStake += st; settledReturn += st * od; settledCnt++; }
          else if (leg.status === 'LOSS') { settledStake += st; settledCnt++; }
          else if (leg.status === 'VOID') { settledStake += st; settledReturn += st; settledCnt++; }
          else if (leg.status === 'CASHOUT') { settledStake += st; settledReturn += (Number(leg.cashoutVal) || 0); settledCnt++; }
        });
        const settledNet = Math.round(settledReturn - settledStake);

        document.getElementById('ampKnobsGrid').innerHTML =
          buildAmpKnobSVG('#FF5A36', Math.min(1, n / 6), '場數 BETS', `${n}`) +
          buildAmpKnobSVG('#FFD21F', Math.min(1, totalStake / 2000), '總本金', `$${totalStake}`) +
          buildAmpKnobSVG('#16C27A', Math.min(1, estMaxReturn / 5000), '全中派彩', `$${Math.round(estMaxReturn)}`);

        // Singles Slip Cards
        const slipEl = document.getElementById('slipListContainer');
        if (n === 0) {
          slipEl.innerHTML = `<div style="padding:20px; text-align:center; color:var(--secondary); font-weight:700;">暫未揀場次，請去「今日賽程」撳賠率或按下方手動加入。</div>`;
        } else {
          slipEl.innerHTML = AppState.slip.map((leg, idx) => {
            const st = Number(leg.stake) || 0;
            const od = Number(leg.odd) || 1;
            const estPay = Math.round(st * od);
            const estProfit = estPay - st;
            const ft = MATCH_FT_RESULTS[leg.matchId];
            return `
              <div class="single-row-card">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px;">
                  <div>
                    <div class="row-title">
                      <span class="font-condensed" style="font-size:calc(20px * var(--fs-scale));">${String(idx + 1).padStart(2, '0')}</span>
                      <span>${leg.matchName}</span>
                      ${ft && ft.finished ? `<span class="ft-score-badge">完場 ${ft.homeScore}-${ft.awayScore}</span>` : ''}
                      ${leg.autoSettled ? `<span class="auto-settled-tag">自動對飛</span>` : ''}
                    </div>
                    <div class="row-sub" style="margin-bottom:0;">
                      項目：${leg.pick || leg.market} · <span style="color:var(--cobalt);">預計派 $${estPay} (+$${estProfit})</span>
                    </div>
                  </div>
                  <button class="btn-sm pressable-sm" style="background:var(--tomato); color:var(--surface);" onclick="removeSlipLeg(${idx})">✕</button>
                </div>

                <div class="single-inputs-row">
                  <div>
                    <label class="mini-input-label">買幾多 (HK$)</label>
                    <input type="number" class="mini-num-input" value="${st}" min="0" step="10" oninput="updateSingleField(${idx}, 'stake', this.value)">
                  </div>
                  <div>
                    <label class="mini-input-label">賠率 (ODDS)</label>
                    <input type="number" class="mini-num-input" value="${od}" min="1" step="0.01" oninput="updateSingleField(${idx}, 'odd', this.value)">
                  </div>
                  <div style="display:flex; gap:4px;">
                    <button class="btn-sm pressable-sm" onclick="bumpSingleStake(${idx}, 50)">+50</button>
                    <button class="btn-sm pressable-sm" onclick="bumpSingleStake(${idx}, 100)">+100</button>
                  </div>
                </div>

                <div class="status-mini-row">
                  <button class="status-mini-btn ${leg.status === 'OPEN' ? 'active-open' : ''}" onclick="setSingleStatus(${idx}, 'OPEN')">未開</button>
                  <button class="status-mini-btn ${leg.status === 'WIN' ? 'active-win' : ''}" onclick="setSingleStatus(${idx}, 'WIN')">中 ✓</button>
                  <button class="status-mini-btn ${leg.status === 'LOSS' ? 'active-loss' : ''}" onclick="setSingleStatus(${idx}, 'LOSS')">輸 ✕</button>
                  <button class="status-mini-btn ${leg.status === 'VOID' ? 'active-void' : ''}" onclick="setSingleStatus(${idx}, 'VOID')">走盤</button>
                  <button class="status-mini-btn ${leg.status === 'CASHOUT' ? 'active-cashout' : ''}" onclick="setSingleStatus(${idx}, 'CASHOUT')">賣飛 (Cash Out)</button>
                </div>

                ${leg.status === 'CASHOUT' ? `
                  <div class="cashout-box">
                    <span style="font-weight:900; font-size:calc(12px * var(--fs-scale));">馬會賣飛實收 (HK$)：</span>
                    <input type="number" class="mini-num-input" style="width:110px; background:var(--surface);" value="${leg.cashoutVal || Math.round(st * 1.25)}"
                           oninput="updateSingleCashout(${idx}, this.value)">
                    <span class="font-mono" style="font-size:calc(11px * var(--fs-scale));">
                      淨計 ${(Number(leg.cashoutVal) - st) >= 0 ? '+' : ''}$${Math.round((Number(leg.cashoutVal) || 0) - st)}
                    </span>
                  </div>
                ` : ''}
              </div>
            `;
          }).join('');
        }

        // Right Summary Slabs
        document.getElementById('singlesEstimateSlab').innerHTML = `
          <div class="font-mono" style="font-size:calc(10px * var(--fs-scale)); color:var(--yellow); margin-bottom:8px;">ESTIMATED MAX // 全部中晒預計</div>
          <div class="result-grid">
            <div>
              <div class="res-item-lbl">今晚總本金</div>
              <div class="res-item-val">$${totalStake.toLocaleString()}</div>
            </div>
            <div>
              <div class="res-item-lbl">全中預計總派彩</div>
              <div class="res-item-val" style="color:var(--yellow);">$${Math.round(estMaxReturn).toLocaleString()}</div>
            </div>
          </div>
        `;

        document.getElementById('singlesSettledSlab').innerHTML = `
          <div class="font-mono" style="font-size:calc(10px * var(--fs-scale)); color:var(--cobalt); margin-bottom:8px;">SETTLED TONIGHT // 已完場及已賣飛實計 (${settledCnt}/${n} 場)</div>
          <div class="result-grid">
            <div>
              <div class="res-item-lbl" style="color:var(--secondary);">已結算實收</div>
              <div class="res-item-val">$${Math.round(settledReturn).toLocaleString()}</div>
            </div>
            <div>
              <div class="res-item-lbl" style="color:var(--secondary);">今晚淨賺 / 淨蝕</div>
              <div class="res-item-val" style="color:${settledNet >= 0 ? 'var(--green)' : 'var(--tomato)'};">
                ${settledNet >= 0 ? '+' : ''}$${settledNet.toLocaleString()}
              </div>
            </div>
          </div>
        `;
      } else {
        // ALL-UP MODE
        const res = computeAllUp(AppState.slip.map(s => Number(s.odd) || 1), AppState.formula, AppState.unitStake);
        document.getElementById('ampKnobsGrid').innerHTML =
          buildAmpKnobSVG('#FF5A36', Math.min(1, n / 6), '場數 LEGS', `${n}`) +
          buildAmpKnobSVG('#FFD21F', Math.min(1, res.lines / 11), '注數 LINES', `${res.lines}`) +
          buildAmpKnobSVG('#16C27A', Math.min(1, res.mult / 20), '總倍數 MULT', `${res.mult.toFixed(1)}x`);

        const slipEl = document.getElementById('slipListContainer');
        if (n === 0) {
          slipEl.innerHTML = `<div style="padding:20px; text-align:center; color:var(--secondary); font-weight:700;">暫未揀過關場次，請去「今日賽程」撳賠率。</div>`;
        } else {
          slipEl.innerHTML = AppState.slip.map((leg, idx) => `
            <div class="setlist-row">
              <div class="row-index">${String(idx + 1).padStart(2, '0')}</div>
              <div class="row-main">
                <div class="row-title">${leg.matchName}</div>
                <div class="row-sub">${leg.market} · 賠率 @${Number(leg.odd).toFixed(2)}</div>
              </div>
              <button class="btn-sm pressable-sm" style="background:var(--tomato); color:var(--surface);" onclick="removeSlipLeg(${idx})">✕</button>
            </div>
          `).join('');
        }

        const formulas = [
          { name: '單場', min: 1 }, { name: '2串1', min: 2 },
          { name: '3串1', min: 3 }, { name: '3串4', min: 3 },
          { name: '4串1', min: 4 }, { name: '4串11', min: 4 }
        ];
        document.getElementById('formulaChips').innerHTML = formulas.map(f => {
          const disabled = n < f.min;
          const active = AppState.formula === f.name && !disabled;
          return `<button class="chip ${active ? 'active' : ''} ${disabled ? 'disabled' : 'pressable-sm'}"
                    ${disabled ? 'disabled' : `onclick="setFormula('${f.name}')"`}>${f.name}</button>`;
        }).join('');

        document.getElementById('calcResultSlab').innerHTML = `
          <div class="font-mono" style="font-size:calc(10px * var(--fs-scale)); color:var(--yellow); margin-bottom:8px;">
            ${AppState.formula} · 共 ${res.lines} 注 · 每注 $${AppState.unitStake}
          </div>
          <div class="result-grid">
            <div>
              <div class="res-item-lbl">總投注成本</div>
              <div class="res-item-val">$${res.totalStake.toLocaleString()}</div>
            </div>
            <div>
              <div class="res-item-lbl">全中最高派彩</div>
              <div class="res-item-val" style="color:var(--yellow);">$${Math.round(res.maxReturn).toLocaleString()}</div>
            </div>
          </div>
        `;
      }
    }

    function updateSingleField(idx, field, val) {
      const num = parseFloat(val);
      if (!AppState.slip[idx]) return;
      AppState.slip[idx][field] = isNaN(num) || num < 0 ? 0 : num;
      renderCalcTab();
    }

    function bumpSingleStake(idx, add) {
      if (!AppState.slip[idx]) return;
      AppState.slip[idx].stake = (Number(AppState.slip[idx].stake) || 0) + add;
      renderCalcTab();
    }

    function setSingleStatus(idx, st) {
      if (!AppState.slip[idx]) return;
      AppState.slip[idx].status = st;
      AppState.slip[idx].autoSettled = false;
      if (st === 'CASHOUT' && !AppState.slip[idx].cashoutVal) {
        AppState.slip[idx].cashoutVal = Math.round((Number(AppState.slip[idx].stake) || 100) * 1.25);
      }
      renderCalcTab();
    }

    function updateSingleCashout(idx, val) {
      const num = parseFloat(val);
      if (!AppState.slip[idx]) return;
      AppState.slip[idx].cashoutVal = isNaN(num) || num < 0 ? 0 : num;
      renderCalcTab();
    }

    function removeSlipLeg(idx) {
      AppState.slip.splice(idx, 1);
      autoSelectValidFormula();
      updateCalcBadge();
      renderMatches();
      renderCalcTab();
    }

    function addCustomLeg() {
      const n = AppState.slip.length + 1;
      AppState.slip.push({
        key: 'custom_' + Date.now(),
        matchId: 'custom_' + Date.now(),
        matchName: `自訂心水場次 #${n}`,
        mKey: 'had',
        pick: '主勝',
        market: '自訂 · 主勝',
        odd: 1.90,
        stake: 100,
        status: 'OPEN',
        cashoutVal: 0,
        autoSettled: false
      });
      autoSelectValidFormula();
      updateCalcBadge();
      renderCalcTab();
      showToast('已加入自訂場次，可直接改金額同賠率');
    }

    function clearSlip() {
      AppState.slip = [];
      updateCalcBadge();
      renderMatches();
      renderCalcTab();
      showToast('已清空今晚清單');
    }

    function setFormula(f) { AppState.formula = f; renderCalcTab(); }
    function onStakeChange(v) {
      const num = parseFloat(v);
      AppState.unitStake = isNaN(num) || num < 0 ? 0 : num;
      renderCalcTab();
    }
    function setQuickStake(amt) {
      AppState.unitStake = amt;
      const inp = document.getElementById('unitStakeInput');
      if (inp) inp.value = amt;
      renderCalcTab();
    }

    /* ========================================================================
       TAB 4: LIVE PITCH 2D VISUALIZER & FULL COMMENTARY LOG
       ======================================================================== */
    function buildPitchSVG(lm) {
      const bx = (lm.ballX / 100) * 320;
      const by = (lm.ballY / 100) * 190;
      const zoneColor = lm.side === 'home' ? '#2743E8' : '#FF5A36';
      const arrowDir = lm.side === 'home' ? 1 : -1;
      // Compact subtle attack arrow beside the ball
      const ax1 = bx + arrowDir * 11;
      const ax2 = bx + arrowDir * 24;
      const arrowPoints = `${ax2},${by} ${ax2 - arrowDir * 6},${by - 4} ${ax2 - arrowDir * 6},${by + 4}`;

      return `
        <svg class="pitch-svg" viewBox="0 0 320 190" aria-label="即時球場位置圖">
          <!-- Flat Pitch Stripes -->
          <rect x="0" y="0" width="320" height="190" fill="#16C27A"/>
          <rect x="40" y="0" width="40" height="190" fill="#14B370"/>
          <rect x="120" y="0" width="40" height="190" fill="#14B370"/>
          <rect x="200" y="0" width="40" height="190" fill="#14B370"/>
          <rect x="280" y="0" width="40" height="190" fill="#14B370"/>

          <!-- Attacking Highlight Zone -->
          <rect x="${lm.side === 'home' ? 210 : 10}" y="10" width="100" height="170"
                fill="${zoneColor}" opacity="${lm.phase === 'danger' ? '0.32' : '0.16'}"/>

          <!-- Pitch Markings -->
          <rect x="10" y="10" width="300" height="170" fill="none" stroke="#111111" stroke-width="2.5"/>
          <line x1="160" y1="10" x2="160" y2="180" stroke="#111111" stroke-width="2"/>
          <circle cx="160" cy="95" r="26" fill="none" stroke="#111111" stroke-width="2"/>
          <circle cx="160" cy="95" r="3" fill="#111111"/>
          <rect x="10" y="48" width="46" height="94" fill="none" stroke="#111111" stroke-width="2"/>
          <rect x="264" y="48" width="46" height="94" fill="none" stroke="#111111" stroke-width="2"/>
          <rect x="10" y="70" width="16" height="50" fill="none" stroke="#111111" stroke-width="2"/>
          <rect x="294" y="70" width="16" height="50" fill="none" stroke="#111111" stroke-width="2"/>

          <!-- Compact Attack Direction Arrow -->
          <line x1="${ax1}" y1="${by}" x2="${ax2 - arrowDir * 4}" y2="${by}" stroke="#FFD21F" stroke-width="2.5"/>
          <polygon points="${arrowPoints}" fill="#FFD21F" stroke="#111111" stroke-width="1"/>

          <!-- Ball Marker -->
          <circle cx="${bx}" cy="${by}" r="9" fill="${zoneColor}" stroke="#111111" stroke-width="2"/>
          <circle cx="${bx}" cy="${by}" r="4.5" fill="#FFFFFF" stroke="#111111" stroke-width="1.5"/>
        </svg>
      `;
    }

    function renderLiveTab() {
      const lm = LIVE_MATCHES.find(x => x.id === AppState.liveMatchId) || LIVE_MATCHES[0];
      const badgeEl = document.getElementById('liveModeBadge');
      const ctrlEl = document.getElementById('livePitchControls');
      const noticeEl = document.getElementById('liveNoticeBanner');

      if (!lm) {
        if (badgeEl) { badgeEl.className = 'sticker'; badgeEl.textContent = '● 真實數據模式'; }
        document.getElementById('liveMatchChips').innerHTML = '';
        document.getElementById('liveScoreboard').innerHTML = `
          <div style="text-align:center; padding:18px 8px;">
            <div class="font-condensed" style="font-size:calc(24px * var(--fs-scale)); color:var(--yellow);">目前暫無直播中賽事</div>
            <div style="font-size:calc(12.5px * var(--fs-scale)); color:var(--steel); margin-top:6px;">
              系統已接通真實數據。一有球賽開波，呢頁就會自動顯示真實即時比數、數據統計同全場文字戰報！
            </div>
          </div>`;
        document.getElementById('livePitchWrap').innerHTML = '';
        document.getElementById('liveActionBanner').innerHTML = '<span>等待開波中 · 可按右上角刷新最新賽況</span>';
        document.getElementById('liveStatsContainer').innerHTML = '<div style="text-align:center; color:var(--secondary); padding:10px;">暫無進行中數據</div>';
        document.getElementById('liveEventsCount').textContent = '00 EVENTS';
        document.getElementById('liveEventsContainer').innerHTML = '';
        return;
      }

      const isReal = Boolean(lm.isReal);
      if (badgeEl) {
        badgeEl.className = isReal ? 'sticker' : 'sticker tomato';
        badgeEl.textContent = isReal ? (lm.isFinished ? '✓ 真實完場戰報' : '● REAL 真實直播') : '● LIVE 模擬實況';
      }
      if (ctrlEl) {
        ctrlEl.innerHTML = isReal
          ? `<button class="btn-sm pressable-sm" style="background:var(--green);" onclick="refreshRealLiveMatch()">🔄 刷新真實戰況</button>`
          : `<button id="liveToggleBtn" class="btn-sm pressable-sm" style="background:${AppState.liveRunning ? 'var(--green)' : 'var(--steel)'};" onclick="toggleLiveSim()">${AppState.liveRunning ? '⏸ 暫停實況' : '▶ 繼續實況'}</button>
             <button class="btn-sm pressable-sm" style="background:var(--yellow);" onclick="stepLiveEvent(true)">▶ 下一波攻勢</button>`;
      }
      if (noticeEl) {
        noticeEl.innerHTML = isReal
          ? `<span class="mini-badge" style="background:var(--green); flex-shrink:0;">真實數據</span>
             <span>目前顯示 <b>API-Football 真實數據</b>（真實比數、控球／射門／角球統計、入球／紅黃牌／換人紀錄）。2D 球場位置會跟隨最新一單真實事件跳動，唔會自己作假攻勢。</span>`
          : `<span class="mini-badge" style="background:var(--yellow); flex-shrink:0;">互動示範</span>
             <span>目前為互動示範模式，雲端有真實賽事數據時會自動切換。</span>`;
      }

      document.getElementById('liveMatchChips').innerHTML = LIVE_MATCHES.map(m => `
        <button class="chip pressable-sm ${m.id === lm.id ? 'active' : ''}" onclick="selectLiveMatch('${m.id}')">
          ${m.home} ${m.homeScore}-${m.awayScore} ${m.away} (${m.isFinished ? '完場' : m.minute + "'"})
        </button>
      `).join('');

      document.getElementById('liveScoreboard').innerHTML = `
        <div class="font-mono" style="font-size:calc(10px * var(--fs-scale)); color:var(--steel); text-align:center; margin-bottom:6px;">
          ${lm.league} · ${isReal ? 'REAL LIVE TRACKER' : 'DEMO TRACKER'}
        </div>
        <div class="score-grid">
          <div class="score-team">${lm.home}</div>
          <div>
            <div class="score-num">${lm.homeScore} - ${lm.awayScore}</div>
            <div class="live-min-pill" style="${lm.isFinished ? 'background:var(--steel); color:var(--ink);' : ''}">
              ${lm.isFinished ? 'FT 已完場' : `● ${lm.minute}' 進行中`}
            </div>
          </div>
          <div class="score-team">${lm.away}</div>
        </div>
      `;

      document.getElementById('livePitchWrap').innerHTML = buildPitchSVG(lm);
      const banner = document.getElementById('liveActionBanner');
      banner.className = `live-action-banner ${lm.phase === 'danger' ? 'danger' : (lm.phase === 'goal' ? 'goal' : '')}`;
      banner.innerHTML = `
        <span>${lm.actionText}</span>
        <span class="font-mono" style="font-size:calc(10px * var(--fs-scale)); flex-shrink:0;">${lm.side === 'home' ? '主隊事件' : '客隊事件'}</span>
      `;

      const s = lm.stats;
      const statBar = (label, hVal, aVal, unit = '') => {
        const tot = (hVal + aVal) || 1;
        const hPct = Math.round((hVal / tot) * 100);
        return `
          <div class="stat-row">
            <div class="stat-head">
              <span>${hVal}${unit}</span>
              <span class="stat-label-mid">${label}</span>
              <span>${aVal}${unit}</span>
            </div>
            <div class="stat-track">
              <div class="stat-fill-home" style="width:${hPct}%;"></div>
              <div class="stat-fill-away" style="width:${100 - hPct}%;"></div>
            </div>
          </div>
        `;
      };

      document.getElementById('liveStatsContainer').innerHTML =
        statBar('控球率', s.possH, 100 - s.possH, '%') +
        statBar(isReal ? '禁區內射門' : '危險進攻', s.dangerH, s.dangerA) +
        statBar('射門次數', s.shotsH, s.shotsA) +
        statBar('射正次數', s.onTargetH, s.onTargetA) +
        statBar('角球', s.cornersH, s.cornersA);

      document.getElementById('liveEventsCount').textContent = `${String(lm.events.length).padStart(2, '0')} EVENTS`;
      document.getElementById('liveEventsContainer').innerHTML = lm.events.map(ev => `
        <div class="setlist-row">
          <div class="row-index" style="font-size:calc(18px * var(--fs-scale)); min-width:32px;">${ev.min}</div>
          <div class="row-main">
            <div style="font-size:calc(13px * var(--fs-scale)); font-weight:700; line-height:1.45;">${ev.text}</div>
          </div>
          <div class="row-tag-sq ${ev.tagClass}">${ev.tag}</div>
        </div>
      `).join('');
    }

    async function refreshRealLiveMatch() {
      showToast('正在刷新最新真實戰況...');
      await syncFromJsonUrl(false);
    }

    function selectLiveMatch(id) { AppState.liveMatchId = id; renderLiveTab(); }
    function toggleLiveSim() { AppState.liveRunning = !AppState.liveRunning; renderLiveTab(); }

    function stepLiveEvent(manual = false) {
      const lm = LIVE_MATCHES.find(x => x.id === AppState.liveMatchId) || LIVE_MATCHES[0];
      if (!lm) return;
      if (lm.minute < 90) lm.minute += 1;
      const isHome = Math.random() < 0.55;
      const team = isHome ? lm.home : lm.away;
      const roll = Math.random();
      lm.side = isHome ? 'home' : 'away';

      if (roll < 0.35) {
        lm.phase = 'danger';
        lm.ballX = isHome ? 80 + Math.random() * 12 : 8 + Math.random() * 12;
        lm.ballY = 25 + Math.random() * 50;
        lm.actionText = `${team} 危險進攻！殺入禁區起腳威脅龍門！`;
        if (isHome) { lm.stats.dangerH++; lm.stats.shotsH++; } else { lm.stats.dangerA++; lm.stats.shotsA++; }
        lm.events.unshift({ min: `${lm.minute}'`, tag: '危攻', tagClass: 'tag-tomato', text: lm.actionText });
      } else if (roll < 0.65) {
        lm.phase = 'attack';
        lm.ballX = isHome ? 62 + Math.random() * 15 : 23 + Math.random() * 15;
        lm.ballY = 20 + Math.random() * 60;
        lm.actionText = `${team} 獲得角球機會，高大中堅壓上搶點！`;
        if (isHome) lm.stats.cornersH++; else lm.stats.cornersA++;
        lm.events.unshift({ min: `${lm.minute}'`, tag: '角球', tagClass: 'tag-yellow', text: lm.actionText });
      } else {
        lm.phase = 'attack';
        lm.ballX = 40 + Math.random() * 20;
        lm.ballY = 25 + Math.random() * 50;
        lm.actionText = `${team} 中場截波反擊，嘗試直塞搵前鋒！`;
        lm.events.unshift({ min: `${lm.minute}'`, tag: '進攻', tagClass: 'tag-green', text: lm.actionText });
      }
      renderLiveTab();
    }

    /* ========================================================================
       AUTO DATA SYNC (SILENT LOAD FROM ./data.json)
       ======================================================================== */
    async function syncFromJsonUrl(silent = false) {
      const url = './data.json';
      if (!silent) showToast('正在刷新最新賽程與戰況...');

      try {
        const resp = await fetch(`${url}?_t=${Date.now()}`);
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const data = await resp.json();

        if (Array.isArray(data.matches) && data.matches.length > 0) {
          MATCHES.splice(0, MATCHES.length, ...data.matches);
        }
        if (data.ftResults && typeof data.ftResults === 'object') {
          Object.assign(MATCH_FT_RESULTS, data.ftResults);
        }
        if (Array.isArray(data.liveMatches)) {
          if (data.liveMatches.length > 0 || data.liveIsReal) {
            LIVE_MATCHES.splice(0, LIVE_MATCHES.length, ...data.liveMatches);
            AppState.liveMatchId = LIVE_MATCHES[0] ? LIVE_MATCHES[0].id : null;
          }
        }
        if (Array.isArray(data.news) && data.news.length > 0) {
          NEWS_ITEMS.splice(0, NEWS_ITEMS.length, ...data.news);
          renderNewsTab();
        }

        autoSettleFinishedMatches(!silent);
        renderLeagueChips();
        renderMatches();
        renderCalcTab();
        if (AppState.activeTab === 'live') renderLiveTab();

        if (!silent) {
          showToast(`已更新最新數據（共 ${MATCHES.length} 場賽事）`);
        }
      } catch (err) {
        if (!silent) showToast('暫未能刷新最新數據，請稍後再試');
      }
    }

    /* ========================================================================
       INITIALIZE APP ON LOAD
       ======================================================================== */
    window.onload = function () {
      applyStompFontScale(AppState.fontScale);
      updateClock();
      setInterval(updateClock, 1000);
      setInterval(() => {
        const curLive = LIVE_MATCHES.find(x => x.id === AppState.liveMatchId) || LIVE_MATCHES[0];
        if (AppState.activeTab === 'live' && AppState.liveRunning && curLive && !curLive.isReal) {
          stepLiveEvent(false);
        }
      }, 3500);
      renderPedals();
      renderLeagueChips();
      autoSettleFinishedMatches(false);
      renderMatches();
      renderNewsTab();
      updateCalcBadge();

      // 放上 GitHub Pages 後，自動靜默嘗試同步同目錄嘅 ./data.json
      if (location.protocol.startsWith('http')) {
        syncFromJsonUrl(true);
      }
    };
  </script>
</body>
</html>
