#!/usr/bin/env python3
"""
Xuất bộ Sách Đáp Án & Lời Giải Chi Tiết (chỉ dành cho Giáo viên)
ra các tệp HTML độc lập (đọc offline, in ra PDF đẹp, công thức KaTeX đầy đủ)
tại: F:\\Lớp 9\\Toán\\Dap_An_Sach_Tong_On_Toan_9_Tap_1\\
"""
import base64
import html
import json
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BOOK_DATA_DIR = ROOT_DIR / "public" / "book" / "data"
BOOK_IMG_DIR = ROOT_DIR / "public" / "book" / "images"
ANSWERS_DIR = ROOT_DIR / "src" / "data" / "book_answers"
OUT_DIR = Path(r"F:\Lớp 9\Toán\Dap_An_Sach_Tong_On_Toan_9_Tap_1")


def img_to_data_uri(rel_path):
    if not rel_path:
        return ""
    name = rel_path.replace("images/", "").lstrip("/")
    p = BOOK_IMG_DIR / name
    if not p.exists():
        return ""
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    ext = p.suffix.lower().lstrip(".") or "webp"
    return f"data:image/{ext};base64,{b64}"


def inline_images_html(raw_html):
    if not raw_html or "images/" not in raw_html:
        return raw_html or ""
    return re.sub(
        r'src="(images/[^"]+)"',
        lambda m: f'src="{img_to_data_uri(m.group(1))}"',
        raw_html,
    )


def format_sol_html(raw):
    if not raw:
        return '<span style="color:#64748b;">Chưa có lời giải.</span>'
    s = html.escape(str(raw))
    s = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", s)
    s = s.replace("\n", "<br>")
    return s


def render_question_block(q, ans):
    parts = []
    for b in q.get("stemBlocks") or []:
        t = b.get("type")
        if t == "p":
            parts.append(f'<div class="stem-p">{inline_images_html(b.get("html"))}</div>')
        elif t == "img":
            uri = img_to_data_uri(b.get("src"))
            if uri:
                parts.append(f'<img class="q-img" src="{uri}" alt="Hình minh họa">')
        elif t == "subparts":
            cols = "cols-2" if b.get("cols", 1) >= 2 else ""
            sub_items = "".join(
                f'<div class="sub-item"><strong>{html.escape(it.get("label", ""))}</strong> {inline_images_html(it.get("html"))}</div>'
                for it in (b.get("items") or [])
            )
            parts.append(f'<div class="subparts {cols}">{sub_items}</div>')
        elif t == "table":
            rows_html = "".join(
                "<tr>" + "".join(f"<td>{inline_images_html(c)}</td>" for c in r) + "</tr>"
                for r in (b.get("rows") or [])
            )
            parts.append(f'<table class="q-table">{rows_html}</table>')

    if q.get("sideImage"):
        uri = img_to_data_uri(q["sideImage"])
        if uri:
            parts.append(f'<img class="q-img side" src="{uri}" alt="Hình vẽ">')

    if q.get("choices"):
        ch_html = " &nbsp;&nbsp; ".join(
            f'<span><strong>{html.escape(c["key"])}.</strong> {inline_images_html(c.get("html"))}</span>'
            for c in q["choices"]
        )
        parts.append(f'<div class="choices-row">{ch_html}</div>')
    elif q.get("tfRows"):
        tf_html = "".join(f'<li>{inline_images_html(r.get("html"))}</li>' for r in q["tfRows"])
        parts.append(f'<ul class="tf-list">{tf_html}</ul>')

    cor = ans.get("correctAnswer")
    cor_str = json.dumps(cor, ensure_ascii=False) if isinstance(cor, dict) else (str(cor) if cor is not None else "")
    short_ans = html.escape(str(ans.get("shortAnswer") or ""))
    sol_html = format_sol_html(ans.get("solution") or "")
    warn = '<span class="warn-tag">⚠️ Có hình vẽ</span>' if ans.get("needsImageCheck") else ""

    return f"""
    <article class="q-card">
      <div class="q-hdr">
        <div>
          <strong>{html.escape(q.get("label", ""))}</strong>
          {f'<span class="qid">ID {html.escape(q["qid"])}</span>' if q.get("qid") else ''}
          <span class="qtype">{html.escape(q.get("type", "essay").upper())}</span>
          {warn}
        </div>
      </div>
      <div class="q-stem">{''.join(parts)}</div>
      <div class="sol-box">
        {f'<div class="ans-line"><strong>Đáp án tự chấm:</strong> {html.escape(cor_str)}</div>' if cor_str else ''}
        {f'<div class="ans-line"><strong>Đáp số / Kết luận:</strong> {short_ans}</div>' if short_ans else ''}
        <div class="sol-body"><strong>Lời giải chi tiết:</strong><br>{sol_html}</div>
      </div>
    </article>
    """


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
  <style>
    body {{ font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; background:#f8fafc; color:#1e293b; margin:0; padding:24px; line-height:1.6; }}
    .wrap {{ max-width: 980px; margin: 0 auto; }}
    .hero {{ background:#fff; border:1px solid #cbd5e1; border-radius:14px; padding:20px 24px; margin-bottom:20px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; }}
    .hero h1 {{ margin:0 0 4px; font-size:1.35rem; color:#0f172a; }}
    .hero p {{ margin:0; color:#475569; font-size:0.9rem; }}
    .btn {{ padding:8px 14px; border-radius:8px; border:1px solid #2563eb; background:#2563eb; color:#fff; font-weight:600; cursor:pointer; text-decoration:none; font-size:0.86rem; }}
    .btn.sec {{ background:#fff; color:#1e293b; border-color:#cbd5e1; }}
    .ex-hdr {{ background:#eff6ff; border-left:5px solid #2563eb; padding:10px 14px; border-radius:8px; margin:22px 0 12px; font-weight:700; color:#1e3a8a; }}
    .ch-hdr {{ background:#0f172a; color:#fff; padding:12px 16px; border-radius:10px; margin:28px 0 14px; font-size:1.15rem; font-weight:700; }}
    .q-card {{ background:#fff; border:1px solid #cbd5e1; border-radius:12px; padding:14px 18px; margin-bottom:12px; }}
    .q-hdr {{ display:flex; justify-content:space-between; margin-bottom:8px; }}
    .qid, .qtype, .warn-tag {{ display:inline-block; padding:2px 7px; border-radius:999px; font-size:0.74rem; font-weight:700; margin-left:6px; }}
    .qid {{ background:#f1f5f9; color:#475569; }}
    .qtype {{ background:#dbeafe; color:#1e40af; }}
    .warn-tag {{ background:#fef3c7; color:#92400e; }}
    .q-img {{ max-width:340px; max-height:240px; border:1px solid #cbd5e1; border-radius:6px; margin:6px 0; display:block; background:#fff; }}
    .subparts.cols-2 {{ display:grid; grid-template-columns:1fr 1fr; gap:6px 14px; }}
    .q-table {{ border-collapse:collapse; width:100%; margin:6px 0; font-size:0.88rem; }}
    .q-table td {{ border:1px solid #cbd5e1; padding:5px 8px; }}
    .choices-row {{ margin:6px 0; color:#334155; }}
    .sol-box {{ margin-top:10px; padding:10px 14px; border-radius:8px; background:#fefce8; border:1px dashed #ca8a04; }}
    .ans-line {{ color:#92400e; margin-bottom:4px; }}
    @media print {{
      .no-print {{ display:none !important; }}
      body {{ background:#fff; padding:0; }}
      .q-card {{ break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
      </div>
      <div class="no-print" style="display:flex; gap:8px;">
        <button class="btn" onclick="window.print()">🖨️ In / Lưu thành PDF</button>
      </div>
    </div>
    {body}
  </div>
  <script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>
  <script>
    renderMathInElement(document.body, {{
      delimiters: [
        {{left: '$$', right: '$$', display: true}},
        {{left: '$', right: '$', display: false}},
        {{left: '\\\\(', right: '\\\\)', display: false}},
        {{left: '\\\\[', right: '\\\\]', display: true}}
      ],
      throwOnError: false
    }});
  </script>
</body>
</html>
"""


def build_chapter_body(ch_idx, manifest):
    ch_path = BOOK_DATA_DIR / f"ch{ch_idx}.json"
    ans_path = ANSWERS_DIR / f"ch{ch_idx}_answers.json"
    if not ch_path.exists():
        return "", 0
    ch_data = json.loads(ch_path.read_text(encoding="utf-8"))
    ans_map = {}
    if ans_path.exists():
        ans_map = json.loads(ans_path.read_text(encoding="utf-8")).get("answers", {})

    ch_meta = next((c for c in manifest["chapters"] if c["chapterIdx"] == ch_idx), None)
    chunks = []
    q_cnt = 0
    if ch_meta:
        for tp in ch_meta.get("topics") or []:
            for ex_m in tp.get("exercises") or []:
                if ex_m.get("isOnlineIdOnly"):
                    continue
                ex = (ch_data.get("exercises") or {}).get(ex_m["id"])
                if not ex or not ex.get("questions"):
                    continue
                chunks.append(
                    f'<div class="ex-hdr">{html.escape(tp["title"])} — {html.escape(ex.get("banner") or ex.get("title", ""))} [ID {html.escape(ex.get("bookId", ""))}]</div>'
                )
                for q in ex["questions"]:
                    q_cnt += 1
                    chunks.append(render_question_block(q, ans_map.get(q["id"], {})))
    return "\n".join(chunks), q_cnt


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((BOOK_DATA_DIR / "manifest.json").read_text(encoding="utf-8"))

    all_chapters_html = []
    total_qs = 0
    toc_links = []

    for ch_idx in range(7):
        ch_meta = next((c for c in manifest["chapters"] if c["chapterIdx"] == ch_idx), None)
        ch_title = ch_meta["title"] if ch_meta else f"Chương {ch_idx}"
        body_html, cnt = build_chapter_body(ch_idx, manifest)
        total_qs += cnt

        out_ch = OUT_DIR / f"Chuong_{ch_idx}_Dap_An.html"
        out_ch.write_text(
            HTML_TEMPLATE.format(
                title=f"Đáp án & Lời giải — {ch_title}",
                subtitle=f"Tài liệu riêng dành cho Giáo viên · {cnt} câu hỏi · Hỗ trợ KaTeX & In PDF",
                body=body_html,
            ),
            encoding="utf-8",
        )
        toc_links.append(f'<li><a href="Chuong_{ch_idx}_Dap_An.html"><strong>{html.escape(ch_title)}</strong> ({cnt} câu)</a></li>')
        all_chapters_html.append(f'<div class="ch-hdr">{html.escape(ch_title)} ({cnt} câu)</div>\n' + body_html)
        print(f"Đã xuất {out_ch} ({cnt} câu)")

    index_nav = f'<div class="q-card"><h3>📑 Mục lục từng chương (bấm để mở file riêng gọn nhẹ)</h3><ul>{"".join(toc_links)}</ul></div>'
    out_all = OUT_DIR / "Tong_Hop_Dap_An_Toan_9_Tap_1.html"
    out_all.write_text(
        HTML_TEMPLATE.format(
            title="Tổng hợp Đáp án & Lời giải Chi tiết — Sách Tổng Ôn Toán 9 (Tập 1)",
            subtitle=f"Bộ đầy đủ Chương 0–6 ({total_qs} câu) dành riêng cho Giáo viên",
            body=index_nav + "\n" + "\n".join(all_chapters_html),
        ),
        encoding="utf-8",
    )
    print(f"Đã xuất tổng hợp: {out_all} ({total_qs} câu)")


if __name__ == "__main__":
    main()
