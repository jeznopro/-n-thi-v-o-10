#!/usr/bin/env python3
"""
Biên dịch các tệp JSON Slide Lý thuyết (tác giả Antigravity) thành:
  1. public/slides/<html_filename>  (slide HTML5 tương tác chuẩn 16:9 + responsive + KaTeX + SVG + Chart.js)
  2. src/data/theory_slides_catalog.json  (mục lục tự động đồng bộ vào 14 Chương trong CSDL)
  3. F:\\Lớp 9\\Toán\\Slide_Ly_Thuyet_Toan_9\\  (thư mục ngoại tuyến để GV mở dạy trên lớp)
"""
import html
import json
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DECKS_DIR = Path(r"C:\Users\MinhTriet\.gemini\antigravity\brain\7fe70d67-e1df-422b-9b14-f6bca848ed76\scratch\slide_decks")
PUBLIC_SLIDES_DIR = ROOT_DIR / "public" / "slides"
CATALOG_PATH = ROOT_DIR / "src" / "data" / "theory_slides_catalog.json"
OFFLINE_DIR = Path(r"F:\Lớp 9\Toán\Slide_Ly_Thuyet_Toan_9")

# Thư viện SVG hình học & đồ thị sắc nét
SVG_DIAGRAMS = {
    "he_phuong_trinh_giao_diem": """
      <svg viewBox="0 0 320 210" class="slide-svg" role="img" aria-label="Minh họa nghiệm hệ phương trình">
        <line x1="25" y1="175" x2="300" y2="175" stroke="currentColor" stroke-width="1.5"/>
        <line x1="65" y1="15" x2="65" y2="195" stroke="currentColor" stroke-width="1.5"/>
        <text x="292" y="168" font-size="12" fill="currentColor">x</text>
        <text x="72" y="25" font-size="12" fill="currentColor">y</text>
        <line x1="35" y1="155" x2="275" y2="35" stroke="#2D4A3E" stroke-width="2.6"/>
        <line x1="40" y1="45" x2="265" y2="165" stroke="#B85D3B" stroke-width="2.6"/>
        <circle cx="155" cy="95" r="5.5" fill="#C29B38" stroke="#fff" stroke-width="1.5"/>
        <line x1="155" y1="95" x2="155" y2="175" stroke="#94a3b8" stroke-dasharray="4 3"/>
        <line x1="65" y1="95" x2="155" y2="95" stroke="#94a3b8" stroke-dasharray="4 3"/>
        <text x="163" y="88" font-size="12" font-weight="bold" fill="#B85D3B">M(x₀; y₀)</text>
        <text x="150" y="190" font-size="11" fill="currentColor">x₀</text>
        <text x="45" y="99" font-size="11" fill="currentColor">y₀</text>
        <text x="220" y="34" font-size="11" fill="#2D4A3E">(d₁)</text>
        <text x="225" y="155" font-size="11" fill="#B85D3B">(d₂)</text>
      </svg>
    """,
    "chuyen_dong": """
      <svg viewBox="0 0 340 160" class="slide-svg" role="img" aria-label="Sơ đồ toán chuyển động">
        <line x1="30" y1="85" x2="310" y2="85" stroke="#2D4A3E" stroke-width="3"/>
        <circle cx="40" cy="85" r="6" fill="#B85D3B"/>
        <circle cx="300" cy="85" r="6" fill="#2D4A3E"/>
        <text x="34" y="110" font-size="13" font-weight="bold" fill="currentColor">A</text>
        <text x="294" y="110" font-size="13" font-weight="bold" fill="currentColor">B</text>
        <path d="M55,62 L135,62" stroke="#2D4A3E" stroke-width="2.4" marker-end="url(#arr1)"/>
        <text x="65" y="52" font-size="12" font-weight="bold" fill="#2D4A3E">v₁ (km/h)</text>
        <path d="M285,62 L205,62" stroke="#B85D3B" stroke-width="2.4"/>
        <polygon points="205,57 195,62 205,67" fill="#B85D3B"/>
        <polygon points="135,57 145,62 135,67" fill="#2D4A3E"/>
        <text x="208" y="52" font-size="12" font-weight="bold" fill="#B85D3B">v₂ (km/h)</text>
        <text x="135" y="135" font-size="12" fill="currentColor">Quãng đường S = v · t</text>
      </svg>
    """,
    "he_thuc_luong_tgv": """
      <svg viewBox="0 0 330 200" class="slide-svg" role="img" aria-label="Tam giác vuông ABC đường cao AH">
        <polygon points="40,160 115,38 290,160" fill="rgba(45,74,62,0.08)" stroke="#2D4A3E" stroke-width="2.5"/>
        <line x1="115" y1="38" x2="115" y2="160" stroke="#B85D3B" stroke-width="2.2" stroke-dasharray="5 3"/>
        <polyline points="115,148 127,148 127,160" fill="none" stroke="#B85D3B" stroke-width="1.6"/>
        <polyline points="106,50 118,57 125,45" fill="none" stroke="#2D4A3E" stroke-width="1.6"/>
        <text x="110" y="28" font-size="14" font-weight="bold" fill="currentColor">A</text>
        <text x="26" y="170" font-size="14" font-weight="bold" fill="currentColor">B</text>
        <text x="294" y="170" font-size="14" font-weight="bold" fill="currentColor">C</text>
        <text x="109" y="178" font-size="14" font-weight="bold" fill="#B85D3B">H</text>
        <text x="64" y="92" font-size="13" font-weight="bold" fill="#2D4A3E">c</text>
        <text x="205" y="92" font-size="13" font-weight="bold" fill="#2D4A3E">b</text>
        <text x="122" y="108" font-size="13" font-weight="bold" fill="#B85D3B">h</text>
        <text x="72" y="176" font-size="12" fill="currentColor">c'</text>
        <text x="200" y="176" font-size="12" fill="currentColor">b'</text>
        <text x="165" y="194" font-size="12" font-weight="bold" fill="currentColor">a = b' + c'</text>
      </svg>
    """,
    "duong_tron_day_khoang_cach": """
      <svg viewBox="0 0 260 220" class="slide-svg" role="img" aria-label="Đường tròn đường kính vuông góc dây cung">
        <circle cx="130" cy="110" r="82" fill="rgba(45,74,62,0.06)" stroke="#2D4A3E" stroke-width="2.5"/>
        <line x1="130" y1="28" x2="130" y2="192" stroke="#64748b" stroke-width="1.8" stroke-dasharray="5 3"/>
        <line x1="59" y1="150" x2="201" y2="150" stroke="#B85D3B" stroke-width="2.6"/>
        <line x1="130" y1="110" x2="201" y2="150" stroke="#2D4A3E" stroke-width="1.8"/>
        <polyline points="130,138 142,138 142,150" fill="none" stroke="#B85D3B" stroke-width="1.6"/>
        <circle cx="130" cy="110" r="3.5" fill="currentColor"/>
        <circle cx="130" cy="150" r="3.5" fill="#B85D3B"/>
        <text x="116" y="106" font-size="13" font-weight="bold" fill="currentColor">O</text>
        <text x="135" y="166" font-size="13" font-weight="bold" fill="#B85D3B">H</text>
        <text x="45" y="155" font-size="13" font-weight="bold" fill="#B85D3B">C</text>
        <text x="206" y="155" font-size="13" font-weight="bold" fill="#B85D3B">D</text>
        <text x="168" y="124" font-size="12" font-weight="bold" fill="#2D4A3E">R</text>
        <text x="125" y="21" font-size="12" fill="currentColor">A</text>
        <text x="125" y="208" font-size="12" fill="currentColor">B</text>
      </svg>
    """,
    "goc_o_tam_quat_tron": """
      <svg viewBox="0 0 260 220" class="slide-svg" role="img" aria-label="Góc ở tâm và hình quạt tròn">
        <circle cx="130" cy="115" r="80" fill="none" stroke="#cbd5e1" stroke-width="2"/>
        <path d="M130,115 L199,75 A80,80 0 0,0 130,35 Z" fill="rgba(184,93,59,0.22)" stroke="#B85D3B" stroke-width="2.5"/>
        <path d="M150,103 A23,23 0 0,0 130,92" fill="none" stroke="#2D4A3E" stroke-width="2"/>
        <circle cx="130" cy="115" r="3.5" fill="currentColor"/>
        <text x="115" y="128" font-size="13" font-weight="bold" fill="currentColor">O</text>
        <text x="126" y="26" font-size="13" font-weight="bold" fill="#B85D3B">A</text>
        <text x="204" y="76" font-size="13" font-weight="bold" fill="#B85D3B">B</text>
        <text x="142" y="86" font-size="12" font-weight="bold" fill="#2D4A3E">n°</text>
        <text x="172" y="45" font-size="12" font-weight="bold" fill="#B85D3B">l = πRn/180</text>
      </svg>
    """,
    "hai_tiep_tuyen_cat_nhau": """
      <svg viewBox="0 0 320 210" class="slide-svg" role="img" aria-label="Hai tiếp tuyến cắt nhau">
        <circle cx="210" cy="105" r="65" fill="rgba(45,74,62,0.06)" stroke="#2D4A3E" stroke-width="2.4"/>
        <line x1="45" y1="105" x2="180" y2="48" stroke="#B85D3B" stroke-width="2.3"/>
        <line x1="45" y1="105" x2="180" y2="162" stroke="#B85D3B" stroke-width="2.3"/>
        <line x1="45" y1="105" x2="210" y2="105" stroke="#64748b" stroke-width="1.6" stroke-dasharray="4 3"/>
        <line x1="210" y1="105" x2="180" y2="48" stroke="#2D4A3E" stroke-width="1.8"/>
        <line x1="210" y1="105" x2="180" y2="162" stroke="#2D4A3E" stroke-width="1.8"/>
        <line x1="180" y1="48" x2="180" y2="162" stroke="#C29B38" stroke-width="1.8"/>
        <circle cx="45" cy="105" r="4" fill="#B85D3B"/>
        <circle cx="210" cy="105" r="3.5" fill="currentColor"/>
        <text x="27" y="109" font-size="14" font-weight="bold" fill="#B85D3B">M</text>
        <text x="177" y="38" font-size="13" font-weight="bold" fill="currentColor">A</text>
        <text x="177" y="179" font-size="13" font-weight="bold" fill="currentColor">B</text>
        <text x="217" y="109" font-size="13" font-weight="bold" fill="currentColor">O</text>
      </svg>
    """,
    "parabol_duong_thang": """
      <svg viewBox="0 0 300 220" class="slide-svg" role="img" aria-label="Đồ thị Parabol và đường thẳng">
        <line x1="30" y1="175" x2="275" y2="175" stroke="currentColor" stroke-width="1.5"/>
        <line x1="150" y1="18" x2="150" y2="205" stroke="currentColor" stroke-width="1.5"/>
        <path d="M 65 25 Q 150 325 235 25" fill="none" stroke="#2D4A3E" stroke-width="2.8"/>
        <line x1="55" y1="145" x2="255" y2="45" stroke="#B85D3B" stroke-width="2.3"/>
        <circle cx="94" cy="126" r="4.5" fill="#C29B38" stroke="#fff" stroke-width="1.2"/>
        <circle cx="207" cy="69" r="4.5" fill="#C29B38" stroke="#fff" stroke-width="1.2"/>
        <text x="266" y="168" font-size="12" fill="currentColor">x</text>
        <text x="157" y="25" font-size="12" fill="currentColor">y</text>
        <text x="154" y="190" font-size="11" fill="currentColor">O</text>
        <text x="80" y="118" font-size="12" font-weight="bold" fill="#B85D3B">A</text>
        <text x="212" y="62" font-size="12" font-weight="bold" fill="#B85D3B">B</text>
        <text x="228" y="34" font-size="11" font-weight="bold" fill="#2D4A3E">(P): y = ax²</text>
      </svg>
    """,
    "tu_giac_noi_tiep": """
      <svg viewBox="0 0 260 220" class="slide-svg" role="img" aria-label="Tứ giác nội tiếp đường tròn">
        <circle cx="130" cy="110" r="82" fill="rgba(45,74,62,0.05)" stroke="#2D4A3E" stroke-width="2.3"/>
        <polygon points="82,43 195,60 198,155 62,155" fill="rgba(194,155,56,0.12)" stroke="#B85D3B" stroke-width="2.3"/>
        <line x1="82" y1="43" x2="198" y2="155" stroke="#64748b" stroke-dasharray="4 3" stroke-width="1.5"/>
        <line x1="195" y1="60" x2="62" y2="155" stroke="#64748b" stroke-dasharray="4 3" stroke-width="1.5"/>
        <circle cx="130" cy="110" r="3" fill="currentColor"/>
        <text x="72" y="35" font-size="13" font-weight="bold" fill="currentColor">A</text>
        <text x="200" y="56" font-size="13" font-weight="bold" fill="currentColor">B</text>
        <text x="204" y="165" font-size="13" font-weight="bold" fill="currentColor">C</text>
        <text x="46" y="165" font-size="13" font-weight="bold" fill="currentColor">D</text>
        <text x="115" y="106" font-size="12" fill="currentColor">O</text>
      </svg>
    """,
    "hinh_khoi_thuc_tien": """
      <svg viewBox="0 0 340 190" class="slide-svg" role="img" aria-label="Hình trụ Hình nón Hình cầu">
        <!-- Hình trụ -->
        <ellipse cx="62" cy="48" rx="34" ry="11" fill="rgba(45,74,62,0.12)" stroke="#2D4A3E" stroke-width="2"/>
        <line x1="28" y1="48" x2="28" y2="138" stroke="#2D4A3E" stroke-width="2"/>
        <line x1="96" y1="48" x2="96" y2="138" stroke="#2D4A3E" stroke-width="2"/>
        <path d="M28,138 A34,11 0 0,0 96,138" fill="none" stroke="#2D4A3E" stroke-width="2"/>
        <path d="M28,138 A34,11 0 0,1 96,138" fill="none" stroke="#2D4A3E" stroke-dasharray="3 3"/>
        <text x="42" y="170" font-size="12" font-weight="bold" fill="#2D4A3E">Hình trụ</text>
        <!-- Hình nón -->
        <polygon points="170,35 134,138 206,138" fill="rgba(184,93,59,0.1)" stroke="none"/>
        <line x1="170" y1="35" x2="134" y2="138" stroke="#B85D3B" stroke-width="2"/>
        <line x1="170" y1="35" x2="206" y2="138" stroke="#B85D3B" stroke-width="2"/>
        <line x1="170" y1="35" x2="170" y2="138" stroke="#64748b" stroke-dasharray="4 3"/>
        <path d="M134,138 A36,10 0 0,0 206,138" fill="none" stroke="#B85D3B" stroke-width="2"/>
        <path d="M134,138 A36,10 0 0,1 206,138" fill="none" stroke="#B85D3B" stroke-dasharray="3 3"/>
        <text x="148" y="170" font-size="12" font-weight="bold" fill="#B85D3B">Hình nón</text>
        <!-- Hình cầu -->
        <circle cx="282" cy="95" r="46" fill="rgba(194,155,56,0.12)" stroke="#C29B38" stroke-width="2"/>
        <path d="M236,95 A46,13 0 0,0 328,95" fill="none" stroke="#C29B38" stroke-width="1.8"/>
        <path d="M236,95 A46,13 0 0,1 328,95" fill="none" stroke="#C29B38" stroke-dasharray="3 3"/>
        <text x="257" y="170" font-size="12" font-weight="bold" fill="#8C6D23">Hình cầu</text>
      </svg>
    """,
}


def render_inline_markup(s):
    if s is None:
        return ""
    esc = html.escape(str(s))
    esc = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc)
    esc = esc.replace("\n", "<br>")
    return esc


def render_slide_inner(sl, sl_idx):
    stype = sl.get("type", "cards")
    heading = render_inline_markup(sl.get("heading") or sl.get("title") or "")
    sub = render_inline_markup(sl.get("subtitle") or "")

    if stype == "cover":
        pills = "".join(f'<span class="cover-pill">{render_inline_markup(p)}</span>' for p in (sl.get("pills") or []))
        return f"""
        <div class="slide-cover">
          <div class="cover-badge">{render_inline_markup(sl.get("badge") or "BÀI GIẢNG LÝ THUYẾT TOÁN 9")}</div>
          <h1 class="cover-title">{heading}</h1>
          {f'<p class="cover-sub">{sub}</p>' if sub else ''}
          {f'<div class="cover-pills">{pills}</div>' if pills else ''}
          <button type="button" class="start-btn" onclick="nextSlide()">Bắt đầu bài học →</button>
        </div>
        """

    hdr = f"""
      <div class="slide-hdr">
        <div>
          {f'<span class="slide-kicker">{render_inline_markup(sl.get("kicker"))}</span>' if sl.get("kicker") else ''}
          <h2>{heading}</h2>
        </div>
        {f'<p class="slide-sub">{sub}</p>' if sub else ''}
      </div>
    """

    if stype in ("objectives", "cards"):
        items = sl.get("items") or sl.get("cards") or []
        cols = "cols-3" if len(items) == 3 else ("cols-2" if len(items) != 1 else "cols-1")
        cards_html = "".join(
            f"""
            <div class="info-card">
              <div class="card-top">
                <span class="card-icon">{html.escape(str(it.get("icon") or "📘"))}</span>
                <h3>{render_inline_markup(it.get("title") or "")}</h3>
              </div>
              <div class="card-body">{render_inline_markup(it.get("body") or "")}</div>
              {f'<div class="card-note">💡 {render_inline_markup(it.get("note"))}</div>' if it.get("note") else ''}
            </div>
            """
            for it in items
        )
        return hdr + f'<div class="slide-body"><div class="card-grid {cols}">{cards_html}</div></div>'

    if stype == "formula-grid":
        items = sl.get("formulas") or sl.get("items") or []
        cards_html = "".join(
            f"""
            <div class="formula-card">
              <div class="formula-name">{render_inline_markup(it.get("name") or it.get("title") or "")}</div>
              <div class="formula-math">{render_inline_markup(it.get("formula") or it.get("body") or "")}</div>
              {f'<div class="formula-cond">{render_inline_markup(it.get("condition"))}</div>' if it.get("condition") else ''}
            </div>
            """
            for it in items
        )
        return hdr + f'<div class="slide-body"><div class="card-grid cols-2">{cards_html}</div></div>'

    if stype == "two-col":
        left_items = "".join(f"<li>{render_inline_markup(x)}</li>" for x in (sl.get("leftItems") or []))
        right_html = ""
        dkey = sl.get("diagramKey")
        chart_cfg = sl.get("chartData")
        if chart_cfg:
            cid = f"slide-chart-{sl_idx}"
            right_html = f'<div class="chart-box"><canvas id="{cid}" data-chart="{html.escape(json.dumps(chart_cfg, ensure_ascii=False))}"></canvas></div>'
        elif dkey and dkey in SVG_DIAGRAMS:
            right_html = f'<div class="diagram-box">{SVG_DIAGRAMS[dkey]}</div>'
        else:
            r_items = "".join(f"<li>{render_inline_markup(x)}</li>" for x in (sl.get("rightItems") or []))
            right_html = f"""
              <div class="col-box accent">
                <h3>{render_inline_markup(sl.get("rightTitle") or "Lưu ý & Minh họa")}</h3>
                <ul>{r_items}</ul>
              </div>
            """
        return hdr + f"""
          <div class="slide-body">
            <div class="two-col-grid">
              <div class="col-box">
                <h3>{render_inline_markup(sl.get("leftTitle") or "Kiến thức cốt lõi")}</h3>
                <ul>{left_items}</ul>
              </div>
              {right_html}
            </div>
          </div>
        """

    if stype == "steps":
        steps = sl.get("steps") or sl.get("items") or []
        steps_html = "".join(
            f"""
            <div class="step-row">
              <div class="step-badge">Bước {idx}</div>
              <div class="step-content">
                <strong>{render_inline_markup(st.get("title") or "")}</strong>
                <div>{render_inline_markup(st.get("body") or st.get("desc") or "")}</div>
              </div>
            </div>
            """
            for idx, st in enumerate(steps, 1)
        )
        return hdr + f'<div class="slide-body"><div class="steps-list">{steps_html}</div></div>'

    if stype == "example-reveal":
        steps = sl.get("steps") or []
        dkey = sl.get("diagramKey")
        diag = f'<div class="diagram-box small">{SVG_DIAGRAMS[dkey]}</div>' if dkey and dkey in SVG_DIAGRAMS else ""
        steps_html = "".join(
            f'<div class="sol-step" id="ex-{sl_idx}-step-{i}"><strong>Bước {i + 1}:</strong> '
            f'{render_inline_markup((st.get("body") or st.get("text") or st.get("title") or "") if isinstance(st, dict) else st)}</div>'
            for i, st in enumerate(steps)
        )
        final_ans = render_inline_markup(sl.get("finalAnswer") or "")
        return hdr + f"""
          <div class="slide-body">
            <div class="ex-layout {'' if diag else 'single'}">
              <div class="problem-box">
                <div class="problem-tag">📝 Đề bài</div>
                <div class="problem-text">{render_inline_markup(sl.get("problem") or "")}</div>
              </div>
              {diag}
            </div>
            <div class="reveal-bar">
              <button type="button" class="reveal-btn" onclick="revealNextStep({sl_idx}, {len(steps)})">👁️ Hiện bước tiếp theo</button>
              <button type="button" class="reveal-btn sec" onclick="revealAllSteps({sl_idx}, {len(steps)})">⚡ Hiện toàn bộ lời giải</button>
              <button type="button" class="reveal-btn sec" onclick="resetReveal({sl_idx}, {len(steps)})">↺ Ẩn lại</button>
            </div>
            <div class="solution-drawer" id="sol-drawer-{sl_idx}">
              {steps_html}
              {f'<div class="sol-final" id="ex-{sl_idx}-final">✅ <strong>Kết luận:</strong> {final_ans}</div>' if final_ans else ''}
            </div>
          </div>
        """

    if stype == "pitfalls":
        rows = sl.get("items") or sl.get("pitfalls") or []
        rows_html = "".join(
            f"""
            <div class="pitfall-row">
              <div class="pit-bad"><strong>❌ Dễ sai:</strong> {render_inline_markup(r.get("wrong") or "")}</div>
              <div class="pit-good"><strong>✅ Chuẩn xác:</strong> {render_inline_markup(r.get("right") or "")}</div>
            </div>
            """
            for r in rows
        )
        return hdr + f'<div class="slide-body"><div class="pitfalls-wrap">{rows_html}</div></div>'

    if stype == "quiz":
        qs = sl.get("questions") or []
        qs_html = []
        for qi, q in enumerate(qs):
            cor = int(q.get("correctIdx", 0))
            opts = "".join(
                f'<button type="button" class="qz-opt" onclick="pickQuizOpt({sl_idx},{qi},{oi},{cor},this)">'
                f'<span class="qz-key">{chr(65 + oi)}</span><span>{render_inline_markup(ch)}</span></button>'
                for oi, ch in enumerate(q.get("choices") or [])
            )
            qs_html.append(
                f"""
                <div class="qz-card">
                  <div class="qz-stem"><strong>Câu {qi + 1}:</strong> {render_inline_markup(q.get("stem") or "")}</div>
                  <div class="qz-opts">{opts}</div>
                  <div class="qz-exp" id="qz-exp-{sl_idx}-{qi}" style="display:none;">💡 {render_inline_markup(q.get("explanation") or "")}</div>
                </div>
                """
            )
        return hdr + f'<div class="slide-body"><div class="qz-list">{"".join(qs_html)}</div></div>'

    # summary fallback
    items = sl.get("items") or []
    list_html = "".join(
        f'<li>{render_inline_markup((x.get("text") or x.get("body") or x.get("title") or "") if isinstance(x, dict) else x)}</li>'
        for x in items
    )
    return hdr + f"""
      <div class="slide-body">
        <div class="summary-card">
          <h3>📌 Tổng kết kiến thức trọng tâm</h3>
          <ul>{list_html}</ul>
          {f'<div class="summary-cta">🎯 {render_inline_markup(sl.get("takeaway"))}</div>' if sl.get("takeaway") else ''}
        </div>
      </div>
    """


SLIDE_HTML_SHELL = """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{doc_title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,600..700;1,6..72,600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <style>
    :root {{
      --bg-outer: #EFE9DC;
      --bg-slide: #FFFCF5;
      --bg-card: #F8F3EA;
      --bg-card-2: #FFFFFF;
      --text-main: #2A2824;
      --text-muted: #655F56;
      --primary: #2D4A3E;
      --primary-soft: #E5EFEA;
      --accent: #B85D3B;
      --accent-soft: #FAEDE7;
      --gold: #B78B28;
      --gold-soft: #FAF4E1;
      --danger: #B91C1C;
      --danger-soft: #FEE2E2;
      --success: #15803D;
      --success-soft: #DCFCE7;
      --border: #E0D7C6;
      --font-sans: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      --font-serif: 'Newsreader', Georgia, serif;
    }}
    body.dark-board {{
      --bg-outer: #0F1714;
      --bg-slide: #18231E;
      --bg-card: #203029;
      --bg-card-2: #1E2C26;
      --text-main: #F3EFE6;
      --text-muted: #B6C0BA;
      --primary: #6EC49C;
      --primary-soft: #1E3A2F;
      --accent: #F0936E;
      --accent-soft: #3B241D;
      --gold: #F0C65A;
      --gold-soft: #362E18;
      --danger: #FCA5A5;
      --danger-soft: #451B1B;
      --success: #86EFAC;
      --success-soft: #173A24;
      --border: #30443B;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ height: 100%; width: 100%; overflow: hidden; }}
    body {{
      font-family: var(--font-sans);
      background: var(--bg-outer);
      color: var(--text-main);
      display: flex;
      flex-direction: column;
    }}
    .progress-track {{
      position: fixed; top: 0; left: 0; right: 0; height: 4px; background: rgba(0,0,0,0.08); z-index: 200;
    }}
    .progress-fill {{
      height: 100%; width: 0%; background: linear-gradient(90deg, var(--primary), var(--accent)); transition: width 0.25s ease;
    }}
    .deck-topbar {{
      height: 46px;
      padding: 0 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      background: var(--bg-slide);
      border-bottom: 1px solid var(--border);
      flex-shrink: 0;
      z-index: 100;
    }}
    .deck-brand {{
      font-weight: 700;
      font-size: 0.86rem;
      color: var(--primary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .deck-controls {{ display: flex; align-items: center; gap: 6px; flex-shrink: 0; }}
    .ctrl-btn {{
      border: 1px solid var(--border);
      background: var(--bg-card);
      color: var(--text-main);
      border-radius: 7px;
      padding: 4px 10px;
      font-size: 0.78rem;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }}
    .ctrl-btn:hover {{ border-color: var(--primary); background: var(--primary-soft); }}
    .slide-counter {{
      font-size: 0.8rem; font-weight: 700; color: var(--text-muted); padding: 0 6px;
    }}

    .stage-wrap {{
      flex: 1;
      min-height: 0;
      padding: 10px 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      position: relative;
    }}
    .slide-deck {{
      width: 100%;
      height: 100%;
      max-width: 1180px;
      background: var(--bg-slide);
      border: 1.5px solid var(--border);
      border-radius: 16px;
      box-shadow: 0 10px 28px rgba(30, 30, 20, 0.08);
      position: relative;
      overflow: hidden;
    }}
    .slide {{
      position: absolute;
      inset: 0;
      padding: 22px 28px;
      display: flex;
      flex-direction: column;
      opacity: 0;
      visibility: hidden;
      transform: translateX(16px);
      transition: opacity 0.25s ease, transform 0.25s ease;
    }}
    .slide.active {{
      opacity: 1;
      visibility: visible;
      transform: translateX(0);
    }}

    /* COVER */
    .slide-cover {{
      margin: auto;
      text-align: center;
      max-width: 820px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 14px;
    }}
    .cover-badge {{
      display: inline-block;
      padding: 5px 14px;
      border-radius: 999px;
      background: var(--primary-soft);
      color: var(--primary);
      border: 1px solid var(--border);
      font-size: 0.82rem;
      font-weight: 800;
      letter-spacing: 0.04em;
    }}
    .cover-title {{
      font-family: var(--font-serif);
      font-size: clamp(1.55rem, 3.1vw, 2.45rem);
      line-height: 1.2;
      color: var(--text-main);
    }}
    .cover-sub {{ font-size: clamp(0.95rem, 1.4vw, 1.12rem); color: var(--text-muted); max-width: 680px; }}
    .cover-pills {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-top: 4px; }}
    .cover-pill {{
      background: var(--bg-card); border: 1px solid var(--border); border-radius: 999px;
      padding: 5px 12px; font-size: 0.82rem; font-weight: 600; color: var(--accent);
    }}
    .start-btn {{
      margin-top: 8px; padding: 10px 22px; border-radius: 10px; border: none;
      background: var(--primary); color: #fff; font-weight: 700; font-size: 0.96rem; cursor: pointer;
    }}
    .start-btn:hover {{ opacity: 0.92; }}

    /* HEADER & BODY */
    .slide-hdr {{
      border-bottom: 2px solid var(--border);
      padding-bottom: 10px;
      margin-bottom: 14px;
      flex-shrink: 0;
    }}
    .slide-kicker {{
      display: inline-block;
      font-size: 0.74rem;
      font-weight: 800;
      text-transform: uppercase;
      color: var(--accent);
      letter-spacing: 0.05em;
      margin-bottom: 2px;
    }}
    .slide-hdr h2 {{
      font-family: var(--font-serif);
      font-size: clamp(1.2rem, 2.2vw, 1.65rem);
      color: var(--primary);
      line-height: 1.25;
    }}
    .slide-sub {{ font-size: 0.88rem; color: var(--text-muted); margin-top: 3px; }}

    .slide-body {{
      flex: 1;
      min-height: 0;
      overflow-y: auto;
      padding-right: 4px;
    }}

    /* GRIDS & CARDS */
    .card-grid {{ display: grid; gap: 12px; }}
    .card-grid.cols-1 {{ grid-template-columns: 1fr; }}
    .card-grid.cols-2 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .card-grid.cols-3 {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
    .info-card {{
      background: var(--bg-card);
      border: 1.5px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    .card-top {{ display: flex; align-items: center; gap: 8px; }}
    .card-icon {{ font-size: 1.2rem; }}
    .info-card h3 {{ font-size: 0.98rem; color: var(--primary); }}
    .card-body {{ font-size: 0.92rem; line-height: 1.55; }}
    .card-note {{
      margin-top: auto;
      padding: 6px 10px;
      border-radius: 8px;
      background: var(--gold-soft);
      font-size: 0.82rem;
      font-weight: 600;
    }}

    .formula-card {{
      background: var(--bg-card);
      border: 1.5px solid var(--border);
      border-left: 5px solid var(--primary);
      border-radius: 12px;
      padding: 13px 16px;
    }}
    .formula-name {{ font-weight: 800; color: var(--primary); font-size: 0.94rem; margin-bottom: 6px; }}
    .formula-math {{ font-size: 1.02rem; background: var(--bg-card-2); padding: 8px 10px; border-radius: 8px; border: 1px solid var(--border); overflow-x: auto; }}
    .formula-cond {{ font-size: 0.82rem; color: var(--accent); margin-top: 6px; font-weight: 600; }}

    .two-col-grid {{
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 14px;
      align-items: stretch;
    }}
    .col-box {{
      background: var(--bg-card);
      border: 1.5px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
    }}
    .col-box.accent {{ border-color: var(--accent); background: var(--accent-soft); }}
    .col-box h3 {{ font-size: 0.96rem; color: var(--primary); margin-bottom: 8px; }}
    .col-box ul {{ padding-left: 18px; display: flex; flex-direction: column; gap: 7px; font-size: 0.91rem; line-height: 1.5; }}

    .diagram-box {{
      background: var(--bg-card-2);
      border: 1.5px solid var(--border);
      border-radius: 12px;
      padding: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .slide-svg {{ width: 100%; max-height: 250px; height: auto; color: var(--text-main); }}
    .chart-box {{
      background: var(--bg-card-2);
      border: 1.5px solid var(--border);
      border-radius: 12px;
      padding: 10px;
      min-height: 230px;
      position: relative;
    }}

    /* STEPS */
    .steps-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .step-row {{
      display: flex; gap: 12px; align-items: flex-start;
      background: var(--bg-card); border: 1.5px solid var(--border); border-radius: 12px; padding: 11px 14px;
    }}
    .step-badge {{
      background: var(--primary); color: #fff; font-weight: 800; font-size: 0.78rem;
      padding: 4px 10px; border-radius: 999px; flex-shrink: 0; margin-top: 2px;
    }}
    .step-content {{ font-size: 0.92rem; line-height: 1.5; }}

    /* WORKED EXAMPLE REVEAL */
    .ex-layout {{ display: grid; grid-template-columns: 1.3fr 0.7fr; gap: 12px; margin-bottom: 10px; }}
    .ex-layout.single {{ grid-template-columns: 1fr; }}
    .problem-box {{
      background: var(--bg-card); border: 1.5px solid var(--primary); border-radius: 12px; padding: 12px 15px;
    }}
    .problem-tag {{ font-size: 0.78rem; font-weight: 800; color: var(--primary); text-transform: uppercase; margin-bottom: 4px; }}
    .problem-text {{ font-size: 0.95rem; line-height: 1.55; }}
    .reveal-bar {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }}
    .reveal-btn {{
      padding: 6px 13px; border-radius: 8px; border: 1px solid var(--primary);
      background: var(--primary); color: #fff; font-weight: 700; font-size: 0.82rem; cursor: pointer;
    }}
    .reveal-btn.sec {{ background: var(--bg-card); color: var(--text-main); border-color: var(--border); }}
    .solution-drawer {{ display: flex; flex-direction: column; gap: 7px; }}
    .sol-step {{
      display: none;
      background: var(--bg-card-2);
      border: 1px solid var(--border);
      border-left: 4px solid var(--accent);
      border-radius: 9px;
      padding: 9px 13px;
      font-size: 0.9rem;
      line-height: 1.5;
    }}
    .sol-step.shown {{ display: block; }}
    .sol-final {{
      display: none;
      background: var(--success-soft);
      border: 1.5px solid var(--success);
      border-radius: 9px;
      padding: 9px 13px;
      font-size: 0.92rem;
    }}
    .sol-final.shown {{ display: block; }}

    /* PITFALLS */
    .pitfalls-wrap {{ display: flex; flex-direction: column; gap: 10px; }}
    .pitfall-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
    .pit-bad {{ background: var(--danger-soft); border: 1px solid var(--danger); border-radius: 10px; padding: 10px 13px; font-size: 0.89rem; }}
    .pit-good {{ background: var(--success-soft); border: 1px solid var(--success); border-radius: 10px; padding: 10px 13px; font-size: 0.89rem; }}

    /* QUIZ */
    .qz-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .qz-card {{ background: var(--bg-card); border: 1.5px solid var(--border); border-radius: 12px; padding: 12px 14px; }}
    .qz-stem {{ font-size: 0.92rem; margin-bottom: 8px; }}
    .qz-opts {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px; }}
    .qz-opt {{
      display: flex; align-items: center; gap: 8px; padding: 7px 10px;
      border-radius: 8px; border: 1.5px solid var(--border); background: var(--bg-card-2);
      color: var(--text-main); cursor: pointer; text-align: left; font-size: 0.87rem;
    }}
    .qz-opt:hover {{ border-color: var(--primary); }}
    .qz-opt.right {{ background: var(--success-soft); border-color: var(--success); font-weight: 700; }}
    .qz-opt.wrong {{ background: var(--danger-soft); border-color: var(--danger); }}
    .qz-key {{
      width: 22px; height: 22px; border-radius: 50%; background: var(--bg-card); border: 1px solid var(--border);
      display: inline-flex; align-items: center; justify-content: center; font-weight: 800; font-size: 0.76rem; flex-shrink: 0;
    }}
    .qz-exp {{ margin-top: 8px; padding: 7px 10px; border-radius: 8px; background: var(--gold-soft); font-size: 0.84rem; }}

    /* SUMMARY */
    .summary-card {{
      background: var(--bg-card); border: 1.5px solid var(--primary); border-radius: 14px; padding: 18px 22px;
    }}
    .summary-card h3 {{ color: var(--primary); margin-bottom: 10px; }}
    .summary-card ul {{ padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 0.94rem; }}
    .summary-cta {{
      margin-top: 14px; padding: 10px 14px; border-radius: 10px;
      background: var(--primary-soft); border: 1px solid var(--primary); font-weight: 700; font-size: 0.9rem;
    }}

    /* OVERVIEW MODAL */
    .overview-modal {{
      display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.65); z-index: 500;
      align-items: center; justify-content: center; padding: 20px;
    }}
    .overview-modal.open {{ display: flex; }}
    .overview-box {{
      background: var(--bg-slide); border: 1.5px solid var(--border); border-radius: 14px;
      max-width: 820px; width: 100%; max-height: 82vh; overflow-y: auto; padding: 18px;
    }}
    .overview-grid {{
      display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 10px; margin-top: 12px;
    }}
    .ov-item {{
      border: 1.5px solid var(--border); background: var(--bg-card); border-radius: 10px; padding: 10px;
      cursor: pointer; text-align: left; color: var(--text-main); font-size: 0.83rem;
    }}
    .ov-item.current {{ border-color: var(--primary); background: var(--primary-soft); font-weight: 700; }}

    @media (max-width: 780px) {{
      .slide {{ padding: 14px 16px; }}
      .card-grid.cols-2, .card-grid.cols-3, .two-col-grid, .ex-layout, .pitfall-row, .qz-opts {{
        grid-template-columns: 1fr;
      }}
      .hide-sm {{ display: none; }}
    }}

    @media print {{
      html, body, .stage-wrap, .slide-deck, .slide, .slide-body {{
        height: auto !important; overflow: visible !important; position: static !important;
      }}
      .deck-topbar, .progress-track, .reveal-bar, .start-btn {{ display: none !important; }}
      .slide {{
        opacity: 1 !important; visibility: visible !important; transform: none !important;
        page-break-after: always; border: 1px solid #cbd5e1; margin-bottom: 16px;
      }}
      .sol-step, .sol-final, .qz-exp {{ display: block !important; }}
    }}
  </style>
</head>
<body>
  <div class="progress-track"><div class="progress-fill" id="progress-fill"></div></div>
  <header class="deck-topbar">
    <div class="deck-brand">📚 {doc_title}</div>
    <div class="deck-controls">
      <button type="button" class="ctrl-btn" onclick="prevSlide()" title="Slide trước (←)">◀</button>
      <span class="slide-counter" id="slide-counter">1 / {slide_count}</span>
      <button type="button" class="ctrl-btn" onclick="nextSlide()" title="Slide tiếp (→)">▶</button>
      <button type="button" class="ctrl-btn" onclick="toggleOverview()" title="Mục lục Slide">☰ <span class="hide-sm">Mục lục</span></button>
      <button type="button" class="ctrl-btn" id="btn-theme" onclick="toggleBoardTheme()" title="Chế độ Bảng đen">🌙</button>
      <button type="button" class="ctrl-btn hide-sm" onclick="toggleFullscreen()" title="Toàn màn hình">⛶</button>
      <button type="button" class="ctrl-btn hide-sm" onclick="window.print()" title="In / Lưu PDF">🖨️</button>
    </div>
  </header>

  <div class="stage-wrap">
    <div class="slide-deck" id="slide-deck">
      {slides_html}
    </div>
  </div>

  <div class="overview-modal" id="overview-modal" onclick="if(event.target===this) toggleOverview()">
    <div class="overview-box">
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <strong>📑 Mục lục {slide_count} Slides</strong>
        <button type="button" class="ctrl-btn" onclick="toggleOverview()">✕</button>
      </div>
      <div class="overview-grid" id="overview-grid">{overview_items}</div>
    </div>
  </div>

  <script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>
  <script>
    const slides = Array.from(document.querySelectorAll('.slide'));
    let curIdx = 0;
    const storeKey = 'slide_pos_{deck_key}';
    const renderedCharts = new Set();

    function showSlide(idx) {{
      if (!slides.length) return;
      curIdx = Math.max(0, Math.min(idx, slides.length - 1));
      slides.forEach((s, i) => s.classList.toggle('active', i === curIdx));
      document.getElementById('slide-counter').textContent = (curIdx + 1) + ' / ' + slides.length;
      document.getElementById('progress-fill').style.width = (((curIdx + 1) / slides.length) * 100) + '%';
      document.querySelectorAll('.ov-item').forEach((b, i) => b.classList.toggle('current', i === curIdx));
      try {{ sessionStorage.setItem(storeKey, String(curIdx)); }} catch (e) {{}}
      initChartsInSlide(slides[curIdx]);
    }}

    function nextSlide() {{ showSlide(curIdx + 1); }}
    function prevSlide() {{ showSlide(curIdx - 1); }}

    function toggleOverview() {{
      document.getElementById('overview-modal').classList.toggle('open');
    }}

    function toggleBoardTheme() {{
      const on = document.body.classList.toggle('dark-board');
      document.getElementById('btn-theme').textContent = on ? '☀️' : '🌙';
    }}

    function toggleFullscreen() {{
      if (!document.fullscreenElement) {{
        document.documentElement.requestFullscreen?.();
      }} else {{
        document.exitFullscreen?.();
      }}
    }}

    function revealNextStep(slIdx, total) {{
      for (let i = 0; i < total; i++) {{
        const el = document.getElementById('ex-' + slIdx + '-step-' + i);
        if (el && !el.classList.contains('shown')) {{
          el.classList.add('shown');
          return;
        }}
      }}
      const fin = document.getElementById('ex-' + slIdx + '-final');
      if (fin) fin.classList.add('shown');
    }}

    function revealAllSteps(slIdx, total) {{
      for (let i = 0; i < total; i++) {{
        const el = document.getElementById('ex-' + slIdx + '-step-' + i);
        if (el) el.classList.add('shown');
      }}
      const fin = document.getElementById('ex-' + slIdx + '-final');
      if (fin) fin.classList.add('shown');
    }}

    function resetReveal(slIdx, total) {{
      for (let i = 0; i < total; i++) {{
        const el = document.getElementById('ex-' + slIdx + '-step-' + i);
        if (el) el.classList.remove('shown');
      }}
      const fin = document.getElementById('ex-' + slIdx + '-final');
      if (fin) fin.classList.remove('shown');
    }}

    function pickQuizOpt(slIdx, qi, oi, corIdx, btn) {{
      const card = btn.closest('.qz-card');
      if (!card) return;
      card.querySelectorAll('.qz-opt').forEach((b, idx) => {{
        b.classList.remove('right', 'wrong');
        if (idx === corIdx) b.classList.add('right');
        else if (idx === oi) b.classList.add('wrong');
      }});
      const exp = document.getElementById('qz-exp-' + slIdx + '-' + qi);
      if (exp) exp.style.display = 'block';
    }}

    function initChartsInSlide(slideEl) {{
      if (!slideEl || typeof Chart === 'undefined') return;
      slideEl.querySelectorAll('canvas[data-chart]').forEach(canvas => {{
        if (renderedCharts.has(canvas.id)) return;
        renderedCharts.add(canvas.id);
        try {{
          const cfg = JSON.parse(canvas.getAttribute('data-chart'));
          new Chart(canvas.getContext('2d'), cfg);
        }} catch (e) {{}}
      }});
    }}

    document.addEventListener('keydown', (e) => {{
      if (e.target && ['INPUT', 'TEXTAREA'].includes(e.target.tagName)) return;
      if (e.key === 'ArrowRight' || e.key === ' ') {{ e.preventDefault(); nextSlide(); }}
      else if (e.key === 'ArrowLeft') {{ e.preventDefault(); prevSlide(); }}
      else if (e.key === 'Home') {{ e.preventDefault(); showSlide(0); }}
      else if (e.key === 'End') {{ e.preventDefault(); showSlide(slides.length - 1); }}
    }});

    let touchStartX = 0;
    document.getElementById('slide-deck').addEventListener('touchstart', e => {{ touchStartX = e.changedTouches[0].screenX; }}, {{passive:true}});
    document.getElementById('slide-deck').addEventListener('touchend', e => {{
      const dx = e.changedTouches[0].screenX - touchStartX;
      if (dx < -45) nextSlide();
      else if (dx > 45) prevSlide();
    }}, {{passive:true}});

    window.addEventListener('DOMContentLoaded', () => {{
      if (typeof renderMathInElement === 'function') {{
        renderMathInElement(document.body, {{
          delimiters: [
            {{ left: '$$', right: '$$', display: true }},
            {{ left: '$', right: '$', display: false }},
            {{ left: '\\\\(', right: '\\\\)', display: false }},
            {{ left: '\\\\[', right: '\\\\]', display: true }}
          ],
          throwOnError: false
        }});
      }}
      let startAt = 0;
      try {{ startAt = parseInt(sessionStorage.getItem(storeKey) || '0', 10) || 0; }} catch (e) {{}}
      showSlide(startAt);
    }});
  </script>
</body>
</html>
"""


def compile_deck(deck_path: Path):
    deck = json.loads(deck_path.read_text(encoding="utf-8"))
    slides = deck.get("slides") or []
    slides_html = []
    overview_items = []

    for i, sl in enumerate(slides):
        inner = render_slide_inner(sl, i)
        slides_html.append(f'<section class="slide{" active" if i == 0 else ""}" data-idx="{i}">{inner}</section>')
        ov_title = html.escape(str(sl.get("heading") or sl.get("title") or f"Slide {i + 1}"))
        overview_items.append(
            f'<button type="button" class="ov-item" onclick="showSlide({i}); toggleOverview();">'
            f'<div style="font-size:0.72rem; color:var(--accent); font-weight:800;">Slide {i + 1}</div>'
            f'<div>{ov_title}</div></button>'
        )

    out_html = SLIDE_HTML_SHELL.format(
        doc_title=html.escape(str(deck.get("title") or deck["key"])),
        slide_count=len(slides),
        slides_html="\n".join(slides_html),
        overview_items="\n".join(overview_items),
        deck_key=re.sub(r"[^a-zA-Z0-9_]", "_", deck["key"]),
    )

    fname = deck["html_filename"]
    PUBLIC_SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    OFFLINE_DIR.mkdir(parents=True, exist_ok=True)

    (PUBLIC_SLIDES_DIR / fname).write_text(out_html, encoding="utf-8")
    (OFFLINE_DIR / fname).write_text(out_html, encoding="utf-8")

    return {
        "key": deck["key"],
        "chapter_order": deck["chapter_order"],
        "order_index": deck["order_index"],
        "title": deck["title"],
        "category": deck["category"],
        "summary": deck["summary"],
        "key_formulas": deck["key_formulas"],
        "content": deck["content"],
        "html_filename": fname,
        "slide_count": len(slides),
    }


def main():
    deck_files = sorted(DECKS_DIR.glob("*.json"))
    if not deck_files:
        raise RuntimeError(f"Không tìm thấy tệp JSON slide nào trong {DECKS_DIR}")

    catalog = []
    for df in deck_files:
        meta = compile_deck(df)
        catalog.append(meta)
        print(f"Compiled {meta['html_filename']:42s} ({meta['slide_count']:2d} slides) -> ch.{meta['chapter_order']}")

    catalog.sort(key=lambda x: (x["chapter_order"], x["order_index"]))
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")

    # Tạo index.html ngoại tuyến để GV mở dạy trực tiếp
    cards = "".join(
        f'<a class="card" href="{html.escape(c["html_filename"])}">'
        f'<div class="tag">Chương {c["chapter_order"]} • {html.escape(c["category"])} • {c["slide_count"]} slides</div>'
        f'<h3>{html.escape(c["title"])}</h3>'
        f'<p>{html.escape(c["summary"])}</p></a>'
        for c in catalog
    )
    index_html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Bộ Slide Lý thuyết Toán 9 (GDPT 2018)</title>
<style>body{{font-family:system-ui,sans-serif;background:#F5F1E8;color:#2A2824;margin:0;padding:28px;}}.wrap{{max-width:1100px;margin:0 auto;}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px;margin-top:20px;}}
.card{{display:block;text-decoration:none;color:inherit;background:#FFFCF5;border:1.5px solid #E0D7C6;border-radius:12px;padding:16px;transition:transform .15s;}}
.card:hover{{transform:translateY(-2px);border-color:#2D4A3E;}}.tag{{font-size:12px;font-weight:700;color:#B85D3B;margin-bottom:6px;}}
.card h3{{margin:0 0 6px;font-size:16px;color:#2D4A3E;}}.card p{{margin:0;font-size:13px;color:#655F56;line-height:1.45;}}</style></head>
<body><div class="wrap"><h1>📚 Bộ {len(catalog)} Slide Lý thuyết Toán 9 (Đủ 14 Chương &amp; Chuyên đề vào 10)</h1>
<p>Nguồn: SGK KNTT + Chuyên đề Nâng cao &amp; Bổ trợ + Đề kiểm tra/Thi thử (Thầy Đỗ Văn Bảo)</p><div class="grid">{cards}</div></div></body></html>"""
    (OFFLINE_DIR / "index.html").write_text(index_html, encoding="utf-8")
    print(f"DONE: {len(catalog)} slide decks -> {PUBLIC_SLIDES_DIR}, {CATALOG_PATH}, and {OFFLINE_DIR}")


if __name__ == "__main__":
    main()
