# -*- coding: utf-8 -*-
"""
Extractor & Builder cho bộ sách: Tổng Ôn Toán 9 – Tập 1 (153 file Word -> Web Book + Single HTML Book)
"""
import argparse
import base64
import html
import io
import json
import os
import re
import zipfile
import xml.etree.ElementTree as ET
from PIL import Image

SOURCE_ROOT = r"F:\Lớp 9\Toán\File Sách toán tổng ôn 9 Tập 1 - Word"
WEB_BOOK_DIR = r"F:\Toán 9\Web Ôn vào 10\public\book"
SINGLE_OUT_PATHS = [
    r"F:\Lớp 9\Toán\Sach_Tong_On_Toan_9_Tap_1.html",
    r"C:\Users\MinhTriet\Downloads\Sach_Tong_On_Toan_9_Tap_1.html",
]

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"

W = f"{{{W_NS}}}"
M = f"{{{M_NS}}}"
R = f"{{{R_NS}}}"
REL = f"{{{REL_NS}}}"

CHAPTER_TITLES = {
    0: "Chương 0. Ôn tập kiến thức lớp 8",
    1: "Chương 1. Phương trình và bất phương trình bậc nhất một ẩn",
    2: "Chương 2. Phương trình và hệ phương trình bậc nhất hai ẩn",
    3: "Chương 3. Giải toán bằng cách lập hệ phương trình",
    4: "Chương 4. Căn bậc hai và căn bậc ba",
    5: "Chương 5. Hệ thức lượng trong tam giác vuông",
    6: "Chương 6. Đường tròn",
    7: "Chương 7. Tổng hợp đề ôn thi Giữa học kì I, Đề ôn thi Học kì I",
}

TOPIC_TITLES = {
    (0, 1): "Chủ đề 01. Tổng ôn hằng đẳng thức",
    (0, 2): "Chủ đề 02. Tổng ôn phân tích đa thức thành nhân tử",
    (0, 3): "Chủ đề 03. Tổng ôn tam giác đồng dạng",
    (1, 1): "Chủ đề 01. Phương trình quy về phương trình bậc nhất",
    (1, 2): "Chủ đề 02. Bất đẳng thức và tính chất",
    (1, 3): "Chủ đề 03. Bất phương trình bậc nhất một ẩn",
    (1, 4): "Chủ đề 04. Giải bài toán bằng cách lập phương trình – Phần 1",
    (1, 5): "Chủ đề 05. Giải bài toán bằng cách lập phương trình – Phần 2",
    (1, 6): "Chủ đề 06. Giải bài toán bằng cách lập phương trình – Phần 3",
    (1, 7): "Chủ đề 07. Giải bài toán bằng cách lập bất phương trình",
    (1, 8): "Chủ đề 08. Ôn tập chương",
    (2, 1): "Chủ đề 01. Phương trình bậc nhất hai ẩn",
    (2, 2): "Chủ đề 02. Hệ hai phương trình bậc nhất hai ẩn",
    (2, 3): "Chủ đề 03. Giải hệ phương trình bằng phương pháp thế",
    (2, 4): "Chủ đề 04. Giải hệ phương trình bằng phương pháp cộng đại số",
    (2, 5): "Chủ đề 05. Giải hệ phương trình bằng phương pháp đặt ẩn phụ",
    (2, 6): "Chủ đề 06. Hệ phương trình chứa tham số",
    (2, 7): "Chủ đề 07. Ôn tập chương",
    (3, 1): "Chủ đề 01. Bài toán liên quan đến chuyển động",
    (3, 2): "Chủ đề 02. Bài toán làm chung – làm riêng công việc",
    (3, 3): "Chủ đề 03. Bài toán có nội dung hình học",
    (3, 4): "Chủ đề 04. Bài toán năng suất & tỉ lệ phần trăm",
    (3, 5): "Chủ đề 05. Bài toán tổng hợp",
    (4, 1): "Chủ đề 01. Căn bậc hai",
    (4, 2): "Chủ đề 02. Hằng đẳng thức √(A²) = |A|",
    (4, 3): "Chủ đề 03. Các phép biến đổi căn bậc hai",
    (4, 4): "Chủ đề 04. Trục căn thức ở mẫu",
    (4, 5): "Chủ đề 05. Giải phương trình chứa căn bậc hai – Phần 1",
    (4, 6): "Chủ đề 06. Giải phương trình chứa căn bậc hai – Phần 2",
    (4, 7): "Chủ đề 07. Giải phương trình chứa căn bậc hai – Phần 3",
    (4, 8): "Chủ đề 08. Rút gọn biểu thức chứa biến",
    (4, 9): "Chủ đề 09. Bài toán phụ liên quan đến rút gọn biểu thức – Phần 1 (Giải PT, BPT)",
    (4, 10): "Chủ đề 10. Bài toán phụ liên quan đến rút gọn biểu thức – Phần 2 (So sánh, giải BPT)",
    (4, 11): "Chủ đề 11. Bài toán phụ liên quan đến rút gọn biểu thức – Phần 3 (GTLN – GTNN)",
    (4, 12): "Chủ đề 12. Bài toán phụ liên quan đến rút gọn biểu thức – Phần 4 (Tìm x để P nguyên)",
    (4, 13): "Chủ đề 13. Bài toán phụ liên quan đến rút gọn biểu thức – Phần 5 (Tìm m để PT có nghiệm)",
    (4, 14): "Chủ đề 14. Căn bậc ba",
    (4, 15): "Chủ đề 15. Ôn tập chương",
    (5, 1): "Chủ đề 01. Tỉ số lượng giác của góc nhọn – Phần 1",
    (5, 2): "Chủ đề 02. Tỉ số lượng giác của góc nhọn – Phần 2",
    (5, 3): "Chủ đề 03. Một số hệ thức về cạnh và góc trong tam giác vuông",
    (5, 4): "Chủ đề 04. Ứng dụng trong bài toán thực tế",
    (5, 5): "Chủ đề 05. Ôn tập chương",
    (6, 1): "Chủ đề 01. Sự xác định của đường tròn. Tính chất đối xứng của đường tròn",
    (6, 2): "Chủ đề 02. Vị trí tương đối của đường thẳng và đường tròn",
    (6, 3): "Chủ đề 03. Tiếp tuyến của đường tròn",
    (6, 4): "Chủ đề 04. Tính chất của hai tiếp tuyến cắt nhau",
    (6, 5): "Chủ đề 05. Vị trí tương đối của hai đường tròn",
    (6, 6): "Chủ đề 06. Góc ở tâm. Số đo cung",
    (6, 7): "Chủ đề 07. Góc nội tiếp",
    (6, 8): "Chủ đề 08. Độ dài cung. Diện tích hình quạt tròn. Diện tích hình vành khuyên",
    (6, 9): "Chủ đề 09. Các bài toán trọng tâm liên quan đến đường tròn",
    (6, 10): "Chủ đề 10. Ôn tập chương",
    (7, 1): "Chủ đề 01. Đề ôn thi Giữa học kì I",
    (7, 2): "Chủ đề 02. Đề ôn thi Học kì I",
}

UNICODE_MATH_MAP = {
    "\u2212": "-",          # MINUS SIGN
    "\u2218": "\\circ ",    # RING OPERATOR
    "\u00b7": "\\cdot ",    # MIDDLE DOT
    "\u22c5": "\\cdot ",    # DOT OPERATOR
    "\u03b1": "\\alpha ",
    "\u03b2": "\\beta ",
    "\u03c0": "\\pi ",
    "\u03bb": "\\lambda ",
    "\u03a9": "\\Omega ",
    "\u0394": "\\Delta ",
    "\u2260": "\\ne ",
    "\u2265": "\\ge ",
    "\u2264": "\\le ",
    "\u2208": "\\in ",
    "\u27c2": "\\perp ",
    "\u22a5": "\\perp ",
    "\u2225": "\\parallel ",
    "\u223d": "\\backsim ",
    "\u25a1": "\\square ",
    "\u25fb": "\\square ",
    "\u00d7": "\\times ",
    "\u2217": "*",
    "\u2026": "\\dots ",
    "\u2032": "'",
    "\u2033": "''",
    "\u211d": "\\mathbb{R}",
    "\u2115": "\\mathbb{N}",
    "\u2124": "\\mathbb{Z}",
    "\u2248": "\\approx ",
    "\u21d2": "\\Rightarrow ",
    "\u2192": "\\to ",
    "\u2322": "\\frown ",
    "\u00a0": " ",
    "\u2009": " ",
}

VIET_CHAR_RE = re.compile(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ]")

QUESTION_RE = re.compile(
    r"^(Câu|Bài)\s+(\d+)(?:\s*\[(\d+)\])?(?:\s*\[([^\]]+)\])?\s*[:.]?\s*(.*)$",
    re.S,
)
EX_FILENAME_RE = re.compile(r"^(\d+)_\[(\d+)\]_(.+?)(?:\s*\(([^)]+)\))?\.docx$")


def _escape_latex_text(s: str) -> str:
    s = s.replace("\\", "\\textbackslash ")
    for ch in ("%", "&", "#", "_"):
        s = s.replace(ch, "\\" + ch)
    return s


def _map_math_text(txt: str, force_text: bool = False) -> str:
    if not txt:
        return ""
    if force_text or VIET_CHAR_RE.search(txt):
        cleaned = txt.replace("\u00a0", " ").replace("\u2009", " ")
        return f"\\text{{{_escape_latex_text(cleaned)}}}"
    out = []
    for ch in txt:
        if ch in UNICODE_MATH_MAP:
            out.append(UNICODE_MATH_MAP[ch])
        else:
            out.append(ch)
    res = "".join(out)
    # Clean redundant spaces after commands if followed by another symbol/bracket nicely
    return res


def _is_simple_atom(latex: str) -> bool:
    s = latex.strip()
    if len(s) == 1 and (s.isalnum()):
        return True
    return False


def _wrap_brace(latex: str) -> str:
    s = latex.strip()
    if s == "":
        return "{}"
    return "{" + s + "}"


def _needs_tall_delims(inner: str) -> bool:
    return any(tok in inner for tok in ("\\frac", "\\sqrt", "\\begin{cases}", "\\overset", "\\xrightarrow"))


def omml_to_latex(el: ET.Element) -> str:
    tag = el.tag.split("}")[-1]

    if tag in ("oMath", "oMathPara", "e", "num", "den", "sub", "sup", "deg", "lim"):
        # Container: concatenate all child elements
        parts = []
        for ch in el:
            ct = ch.tag.split("}")[-1]
            if ct in ("rPr", "ctrlPr", "argPr", "fPr", "radPr", "dPr", "accPr", "eqArrPr", "sSubPr", "sSupPr", "sSubSupPr", "limUppPr"):
                continue
            parts.append(omml_to_latex(ch))
        return "".join(parts)

    if tag == "r":
        rpr = el.find(f"{M}rPr")
        is_nor = False
        if rpr is not None:
            nor = rpr.find(f"{M}nor")
            sty = rpr.find(f"{M}sty")
            if nor is not None and nor.get(f"{M}val") != "0":
                is_nor = True
            elif sty is not None and sty.get(f"{M}val") in ("p",):
                # plain text only if multi-letter words or Vietnamese; single Roman letter stay normal
                pass
        txt = "".join(t.text or "" for t in el.findall(f"{M}t"))
        if is_nor:
            return _map_math_text(txt, force_text=True)
        return _map_math_text(txt, force_text=False)

    if tag == "f":
        fpr = el.find(f"{M}fPr")
        ftype = "bar"
        if fpr is not None:
            tp = fpr.find(f"{M}type")
            if tp is not None and tp.get(f"{M}val"):
                ftype = tp.get(f"{M}val")
        num_el = el.find(f"{M}num")
        den_el = el.find(f"{M}den")
        num_s = omml_to_latex(num_el).strip() if num_el is not None else ""
        den_s = omml_to_latex(den_el).strip() if den_el is not None else ""
        if ftype == "lin":
            return f"{num_s}/{den_s}"
        return f"\\frac{{{num_s}}}{{{den_s}}}"

    if tag == "rad":
        deg_el = el.find(f"{M}deg")
        e_el = el.find(f"{M}e")
        radpr = el.find(f"{M}radPr")
        deg_hide = False
        if radpr is not None:
            dh = radpr.find(f"{M}degHide")
            if dh is not None and dh.get(f"{M}val") in ("1", "true", "on", None):
                deg_hide = True
        deg_s = omml_to_latex(deg_el).strip() if deg_el is not None else ""
        e_s = omml_to_latex(e_el).strip() if e_el is not None else ""
        if deg_hide or not deg_s:
            return f"\\sqrt{{{e_s}}}"
        return f"\\sqrt[{deg_s}]{{{e_s}}}"

    if tag == "sSup":
        e_el = el.find(f"{M}e")
        sup_el = el.find(f"{M}sup")
        e_s = omml_to_latex(e_el).strip() if e_el is not None else ""
        sup_s = omml_to_latex(sup_el).strip() if sup_el is not None else ""
        return f"{e_s}^{{{sup_s}}}"

    if tag == "sSub":
        e_el = el.find(f"{M}e")
        sub_el = el.find(f"{M}sub")
        e_s = omml_to_latex(e_el).strip() if e_el is not None else ""
        sub_s = omml_to_latex(sub_el).strip() if sub_el is not None else ""
        return f"{e_s}_{{{sub_s}}}"

    if tag == "sSubSup":
        e_el = el.find(f"{M}e")
        sub_el = el.find(f"{M}sub")
        sup_el = el.find(f"{M}sup")
        e_s = omml_to_latex(e_el).strip() if e_el is not None else ""
        sub_s = omml_to_latex(sub_el).strip() if sub_el is not None else ""
        sup_s = omml_to_latex(sup_el).strip() if sup_el is not None else ""
        return f"{e_s}_{{{sub_s}}}^{{{sup_s}}}"

    if tag == "acc":
        e_el = el.find(f"{M}e")
        e_s = omml_to_latex(e_el).strip() if e_el is not None else ""
        accpr = el.find(f"{M}accPr")
        chr_val = "\u0302"
        if accpr is not None:
            cel = accpr.find(f"{M}chr")
            if cel is not None and cel.get(f"{M}val") is not None:
                chr_val = cel.get(f"{M}val")
        if chr_val in ("\u0302", "^"):
            return f"\\widehat{{{e_s}}}"
        if chr_val == "\u00af":
            return f"\\overline{{{e_s}}}"
        return f"\\widehat{{{e_s}}}"

    if tag == "limUpp":
        e_el = el.find(f"{M}e")
        lim_el = el.find(f"{M}lim")
        e_s = omml_to_latex(e_el).strip() if e_el is not None else ""
        lim_s = omml_to_latex(lim_el).strip() if lim_el is not None else ""
        if "\\frown" in lim_s:
            return f"\\overset{{\\frown}}{{{e_s}}}"
        if "\\to" in e_s:
            return f"\\xrightarrow{{{lim_s}}}"
        return f"\\overset{{{lim_s}}}{{{e_s}}}"

    if tag == "phant":
        return ""

    if tag == "eqArr":
        es = [omml_to_latex(e_el).strip() for e_el in el.findall(f"{M}e")]
        return " \\\\ ".join(es)

    if tag == "d":
        dpr = el.find(f"{M}dPr")
        beg = "("
        end = ")"
        sep_val = None
        if dpr is not None:
            b_el = dpr.find(f"{M}begChr")
            e_el = dpr.find(f"{M}endChr")
            s_el = dpr.find(f"{M}sepChr")
            if b_el is not None:
                beg = b_el.get(f"{M}val", "(")
            if e_el is not None:
                end = e_el.get(f"{M}val", ")")
            if s_el is not None:
                sep_val = s_el.get(f"{M}val", "")

        e_nodes = el.findall(f"{M}e")
        e_strs = [omml_to_latex(e_node).strip() for e_node in e_nodes]

        # Check if system of equations: { with empty endChr and eqArr inside
        if beg == "{" and end == "":
            has_eqarr = any(e_node.find(f"{M}eqArr") is not None for e_node in e_nodes)
            if has_eqarr:
                body_str = " \\\\ ".join(s for s in e_strs if s)
                return f"\\begin{{cases}} {body_str} \\end{{cases}}"
            body_str = ", ".join(s for s in e_strs if s)
            return f"\\left\\{{ {body_str} \\right."

        # Determine separator when multiple <m:e> elements exist
        if sep_val is not None:
            mapped_sep = _map_math_text(sep_val, force_text=False)
            # Strip trailing space from command mapping if not needed, keep clean spacing
            inner = mapped_sep.join(e_strs)
        else:
            inner = ", ".join(e_strs)

        def delim_pair(b_ch, e_ch, content):
            if b_ch == "{" and e_ch == "}":
                return f"\\left\\{{ {content} \\right\\}}"
            if b_ch == "|" and e_ch == "|":
                return f"\\left| {content} \\right|"
            if _needs_tall_delims(content):
                lb = f"\\left{b_ch}" if b_ch else "\\left."
                rb = f"\\right{e_ch}" if e_ch else "\\right."
                return f"{lb}{content}{rb}"
            return f"{b_ch}{content}{e_ch}"

        return delim_pair(beg, end, inner)

    # Fallback for any unknown wrapper tags
    return "".join(omml_to_latex(ch) for ch in el)


def extract_rels(z: zipfile.ZipFile) -> dict[str, str]:
    rels = {}
    if "word/_rels/document.xml.rels" in z.namelist():
        rel_root = ET.fromstring(z.read("word/_rels/document.xml.rels"))
        for r in rel_root.findall(f"{REL}Relationship"):
            rid = r.get("Id")
            target = r.get("Target", "")
            if rid:
                rels[rid] = target
    return rels


def save_webp_image(z: zipfile.ZipFile, target: str, out_filename: str, img_out_dir: str) -> str:
    zip_path = target if target.startswith("word/") else f"word/{target.lstrip('/')}"
    if zip_path not in z.namelist():
        return ""
    raw = z.read(zip_path)
    im = Image.open(io.BytesIO(raw))
    out_path = os.path.join(img_out_dir, out_filename)
    os.makedirs(img_out_dir, exist_ok=True)
    im.save(out_path, format="WEBP", quality=85, method=4)
    return f"images/{out_filename}"


def _rpr_flag(rpr, name: str) -> bool:
    if rpr is None:
        return False
    el = rpr.find(f"{W}{name}")
    if el is None:
        return False
    val = el.get(f"{W}val")
    return val not in ("0", "false", "off")


def extract_paragraph_parts(
    p_el: ET.Element,
    z: zipfile.ZipFile,
    rels: dict[str, str],
    ex_id: str,
    img_counter: list[int],
    img_out_dir: str,
) -> tuple[str, list[str], list[str]]:
    """
    Returns (html_text, plain_text_for_header, image_urls)
    """
    html_parts = []
    plain_parts = []
    images = []

    for ch in p_el:
        ctag = ch.tag.split("}")[-1]
        if ctag == "pPr":
            continue
        elif ctag == "r":
            rpr = ch.find(f"{W}rPr")
            bold = _rpr_flag(rpr, "b")
            italic = _rpr_flag(rpr, "i")
            for sub in ch:
                st = sub.tag.split("}")[-1]
                if st == "t":
                    txt = sub.text or ""
                    if txt:
                        esc = html.escape(txt)
                        if bold and italic:
                            html_parts.append(f"<strong><em>{esc}</em></strong>")
                        elif bold:
                            html_parts.append(f"<strong>{esc}</strong>")
                        elif italic:
                            html_parts.append(f"<em>{esc}</em>")
                        else:
                            html_parts.append(esc)
                        plain_parts.append(txt)
                elif st == "br":
                    html_parts.append("<br>")
                    plain_parts.append("\n")
                elif st == "tab":
                    html_parts.append(" ")
                    plain_parts.append(" ")
                elif st == "drawing":
                    for blip in sub.iter(f"{{{A_NS}}}blip"):
                        rid = blip.get(f"{R}embed")
                        if rid and rid in rels:
                            img_counter[0] += 1
                            fname = f"{ex_id}_{img_counter[0]}.webp"
                            url = save_webp_image(z, rels[rid], fname, img_out_dir)
                            if url:
                                images.append(url)
        elif ctag == "oMath":
            latex = omml_to_latex(ch).strip()
            if latex:
                html_parts.append(f"${html.escape(latex)}$")
                plain_parts.append(f"${latex}$")
        elif ctag == "oMathPara":
            om_list = ch.findall(f"{M}oMath")
            if om_list:
                latex = " \\\\ ".join(omml_to_latex(x).strip() for x in om_list if omml_to_latex(x).strip())
            else:
                latex = omml_to_latex(ch).strip()
            if latex:
                html_parts.append(f"$${html.escape(latex)}$$")
                plain_parts.append(f"$${latex}$$")
        elif ctag in ("hyperlink", "smartTag", "ins"):
            # recurse minimally for wrapped runs/oMath
            sub_h, sub_p, sub_imgs = extract_paragraph_parts(ch, z, rels, ex_id, img_counter, img_out_dir)
            html_parts.append(sub_h)
            plain_parts.append(sub_p)
            images.extend(sub_imgs)

    # Tidy spacing inside html string without destroying math
    html_str = "".join(html_parts).strip()
    plain_str = "".join(plain_parts).strip()
    return html_str, plain_str, images


def extract_cell_paragraphs(
    tc_el: ET.Element,
    z: zipfile.ZipFile,
    rels: dict[str, str],
    ex_id: str,
    img_counter: list[int],
    img_out_dir: str,
) -> list[dict]:
    res = []
    for p in tc_el.findall(f"{W}p"):
        h, pl, imgs = extract_paragraph_parts(p, z, rels, ex_id, img_counter, img_out_dir)
        if h or imgs:
            res.append({"html": h, "plain": pl, "images": imgs})
    return res


def classify_and_extract_table(
    tbl_el: ET.Element,
    z: zipfile.ZipFile,
    rels: dict[str, str],
    ex_id: str,
    img_counter: list[int],
    img_out_dir: str,
) -> dict:
    shds = [s.get(f"{W}fill", "").upper() for s in tbl_el.iter(f"{W}shd")]
    has_img = bool(list(tbl_el.iter(f"{W}drawing")))

    tblPr = tbl_el.find(f"{W}tblPr")
    has_tbl_border = False
    if tblPr is not None:
        tb = tblPr.find(f"{W}tblBorders")
        if tb is not None:
            for b in tb:
                if b.get(f"{W}val") not in (None, "none", "nil"):
                    has_tbl_border = True

    rows_data = []
    for tr in tbl_el.findall(f"{W}tr"):
        row_cells = []
        for tc in tr.findall(f"{W}tc"):
            # Check cell borders too (e.g. answer box has border on right cell)
            tcPr = tc.find(f"{W}tcPr")
            has_cell_border = False
            if tcPr is not None:
                tcb = tcPr.find(f"{W}tcBorders")
                if tcb is not None:
                    for b in tcb:
                        if b.get(f"{W}val") not in (None, "none", "nil"):
                            has_cell_border = True
            paras = extract_cell_paragraphs(tc, z, rels, ex_id, img_counter, img_out_dir)
            cell_html_parts = []
            for p in paras:
                if p["html"]:
                    cell_html_parts.append(p["html"])
                for im in p["images"]:
                    cell_html_parts.append(f'<img class="q-img" src="{im}" alt="Hình minh họa" loading="lazy" onclick="openLightbox(this.src)">')
            row_cells.append({
                "paras": paras,
                "html": "<br>".join(cell_html_parts),
                "plain": "\n".join(p["plain"] for p in paras if p["plain"]),
                "images": [im for p in paras for im in p["images"]],
                "has_border": has_cell_border,
            })
        rows_data.append(row_cells)

    all_plain = " ".join(c["plain"] for row in rows_data for c in row).strip()

    # 1. Banner table
    if "262626" in shds:
        return {"kind": "banner", "text": all_plain}

    # 2. Answer box
    if "✎" in all_plain or "Điền đáp" in all_plain or "Đáp số" in all_plain:
        label = all_plain.replace("✎", "").strip() or "Điền đáp số:"
        return {"kind": "answer_box", "label": label}

    # 3. Side-image 2-column layout (borderless table containing image in a cell)
    if has_img and not has_tbl_border and len(rows_data) == 1 and len(rows_data[0]) == 2:
        c0, c1 = rows_data[0]
        if c1["images"] and not c0["images"]:
            return {"kind": "side_image", "leftParas": c0["paras"], "sideImage": c1["images"][0]}
        elif c0["images"] and not c1["images"]:
            return {"kind": "side_image", "leftParas": c1["paras"], "sideImage": c0["images"][0]}

    # 4. Bordered table (True/False vs general data table)
    if has_tbl_border and rows_data:
        headers = [c["plain"].strip() for c in rows_data[0]]
        if any("Đúng" in h for h in headers) and any("Sai" in h for h in headers):
            tf_rows = []
            for r_idx, row in enumerate(rows_data[1:]):
                stmt_html = row[0]["html"].strip() if row else ""
                if stmt_html:
                    tf_rows.append({"key": str(r_idx + 1), "html": stmt_html})
            return {"kind": "tf", "rows": tf_rows}
        else:
            return {
                "kind": "table",
                "rows": [[c["html"] for c in row] for row in rows_data],
            }

    # 5. Borderless MCQ choices table (A., B., C., D.)
    flat_cells = [c for row in rows_data for c in row if c["html"] or c["plain"]]
    choice_re = re.compile(r"^\s*(?:<strong>)?([A-D])\.\s*(?:</strong>)?\s*(.*)$", re.S)
    mcq_matches = [choice_re.match(c["html"].strip()) for c in flat_cells]
    if flat_cells and all(m is not None for m in mcq_matches) and len(flat_cells) >= 2:
        choices = [{"key": m.group(1), "html": m.group(2).strip()} for m in mcq_matches]
        return {"kind": "choices", "choices": choices, "cols": len(rows_data[0]) if rows_data else 2}

    # 6. Borderless Checklist table (□ ...)
    if flat_cells and all(c["plain"].lstrip().startswith("□") for c in flat_cells):
        items = []
        for idx, c in enumerate(flat_cells):
            h = re.sub(r"^\s*(?:<strong>)?□(?:</strong>)?\s*", "", c["html"]).strip()
            items.append({"key": str(idx + 1), "html": h})
        return {"kind": "checklist", "items": items}

    # 7. Borderless Subparts table (a), b), c)...)
    sub_re = re.compile(r"^\s*([a-z0-9]+\))\s*(.*)$", re.S)
    sub_matches = [sub_re.match(c["html"].strip()) for c in flat_cells]
    if flat_cells and any(m is not None for m in sub_matches):
        items = []
        for c in flat_cells:
            h = c["html"].strip()
            m = sub_re.match(h)
            if m:
                items.append({"label": m.group(1), "html": m.group(2).strip()})
            else:
                items.append({"label": "", "html": h})
        return {"kind": "subparts", "items": items, "cols": len(rows_data[0]) if rows_data else 2}

    # Fallback: table block
    return {
        "kind": "table",
        "rows": [[c["html"] for c in row] for row in rows_data],
        "borderless": not has_tbl_border,
    }


def _strip_leading_q_prefix(html_str: str) -> str:
    # Remove leading <strong>Câu 1 [123456]:</strong> or similar from html string
    cleaned = re.sub(
        r"^\s*(?:<strong>)?(?:Câu|Bài)\s+\d+(?:\s*\[\d+\])?(?:\s*\[[^\]]+\])?\s*[:.]?(?:</strong>)?\s*",
        "",
        html_str,
        count=1,
    )
    return cleaned.strip()


def parse_docx_file(
    docx_path: str,
    chapter_idx: int,
    topic_idx: int,
    ex_order: int,
    img_out_dir: str,
) -> dict:
    fname = os.path.basename(docx_path)
    m_fn = EX_FILENAME_RE.match(fname)
    if m_fn:
        book_id = m_fn.group(2)
        ex_short_title = m_fn.group(3).strip()
        pages_label = (m_fn.group(4) or "").strip()
    else:
        book_id = f"ch{chapter_idx}_cd{topic_idx}_{ex_order}"
        ex_short_title = os.path.splitext(fname)[0]
        pages_label = ""

    ex_id = f"ex_{chapter_idx}_{topic_idx:02d}_{ex_order:02d}_{book_id}"
    img_counter = [0]

    with zipfile.ZipFile(docx_path) as z:
        rels = extract_rels(z)
        doc_root = ET.fromstring(z.read("word/document.xml"))

        body = doc_root.find(f"{W}body")
        banner_title = ""
        intro_blocks = []
        questions = []
        current_q = None
        pending_section = None

        def flush_question():
            nonlocal current_q
            if current_q is not None:
                # Infer final question type cleanly
                if current_q.get("choices"):
                    current_q["type"] = "mcq"
                elif current_q.get("tfRows"):
                    current_q["type"] = "tf"
                elif current_q.get("checklistItems"):
                    current_q["type"] = "checklist"
                elif current_q.get("answerBoxLabel"):
                    current_q["type"] = "fill"
                else:
                    current_q["type"] = "essay"
                questions.append(current_q)
                current_q = None

        def start_new_question(m_q: re.Match, raw_html: str, imgs: list[str], side_img: str | None = None):
            nonlocal current_q, pending_section
            flush_question()
            q_label = m_q.group(1)
            q_num = int(m_q.group(2))
            qid = m_q.group(3) or ""
            source_tag = m_q.group(4) or ""
            stem_html = _strip_leading_q_prefix(raw_html)
            stem_blocks = []
            if stem_html:
                stem_blocks.append({"type": "p", "html": stem_html})
            for im in imgs:
                stem_blocks.append({"type": "img", "src": im})
            current_q = {
                "id": f"{ex_id}_q{len(questions) + 1}",
                "label": f"{q_label} {q_num}",
                "num": q_num,
                "qid": qid,
                "sourceTag": source_tag,
                "sectionHeading": pending_section,
                "stemBlocks": stem_blocks,
                "sideImage": side_img,
                "choices": None,
                "tfRows": None,
                "checklistItems": None,
                "answerBoxLabel": None,
                "type": "essay",
            }
            pending_section = None

        para_choice_re = re.compile(r"^\s*(?:<strong>)?([A-D])\.\s*(?:</strong>)?\s*(.*)$", re.S)

        for child in body:
            ctag = child.tag.split("}")[-1]
            if ctag == "sectPr":
                continue

            if ctag == "p":
                h_str, pl_str, imgs = extract_paragraph_parts(child, z, rels, ex_id, img_counter, img_out_dir)
                if not h_str and not imgs:
                    continue

                m_q = QUESTION_RE.match(pl_str)
                if m_q:
                    start_new_question(m_q, h_str, imgs)
                    continue

                # Section header before a question? (e.g. PHẦN I..., I. TRẮC NGHIỆM...)
                if not imgs and (pl_str.startswith(("PHẦN ", "Dạng ", "I. ", "II. ", "III. "))):
                    pending_section = h_str
                    continue

                if current_q is None:
                    if h_str:
                        intro_blocks.append({"type": "p", "html": h_str})
                    for im in imgs:
                        intro_blocks.append({"type": "img", "src": im})
                else:
                    m_ch = para_choice_re.match(h_str)
                    if m_ch and not imgs:
                        key = m_ch.group(1)
                        if current_q["choices"] is None and key == "A":
                            current_q["choices"] = [{"key": key, "html": m_ch.group(2).strip()}]
                            continue
                        elif current_q["choices"] is not None and len(current_q["choices"]) < 4:
                            current_q["choices"].append({"key": key, "html": m_ch.group(2).strip()})
                            continue

                    if h_str:
                        current_q["stemBlocks"].append({"type": "p", "html": h_str})
                    for im in imgs:
                        current_q["stemBlocks"].append({"type": "img", "src": im})

            elif ctag == "tbl":
                tbl_info = classify_and_extract_table(child, z, rels, ex_id, img_counter, img_out_dir)
                kind = tbl_info["kind"]

                if kind == "banner":
                    if not banner_title:
                        banner_title = tbl_info["text"]
                    continue

                if kind == "side_image":
                    left_paras = tbl_info["leftParas"]
                    side_img = tbl_info["sideImage"]
                    if left_paras:
                        first_p = left_paras[0]
                        m_q = QUESTION_RE.match(first_p["plain"])
                        if m_q:
                            start_new_question(m_q, first_p["html"], first_p["images"], side_img=side_img)
                            for extra_p in left_paras[1:]:
                                m_ch = para_choice_re.match(extra_p["html"])
                                if m_ch and not extra_p["images"]:
                                    key = m_ch.group(1)
                                    if current_q["choices"] is None and key == "A":
                                        current_q["choices"] = [{"key": key, "html": m_ch.group(2).strip()}]
                                        continue
                                    elif current_q["choices"] is not None and len(current_q["choices"]) < 4:
                                        current_q["choices"].append({"key": key, "html": m_ch.group(2).strip()})
                                        continue
                                if extra_p["html"]:
                                    current_q["stemBlocks"].append({"type": "p", "html": extra_p["html"]})
                                for im in extra_p["images"]:
                                    current_q["stemBlocks"].append({"type": "img", "src": im})
                            continue
                    # Non-question side image block
                    if current_q is None:
                        for ep in left_paras:
                            if ep["html"]:
                                intro_blocks.append({"type": "p", "html": ep["html"]})
                        intro_blocks.append({"type": "img", "src": side_img})
                    else:
                        for ep in left_paras:
                            if ep["html"]:
                                current_q["stemBlocks"].append({"type": "p", "html": ep["html"]})
                        current_q["sideImage"] = side_img
                    continue

                if current_q is None:
                    if kind == "table":
                        intro_blocks.append({"type": "table", "rows": tbl_info["rows"], "borderless": tbl_info.get("borderless", False)})
                    elif kind == "subparts":
                        intro_blocks.append({"type": "subparts", "items": tbl_info["items"], "cols": tbl_info["cols"]})
                    continue

                if kind == "choices":
                    current_q["choices"] = tbl_info["choices"]
                elif kind == "tf":
                    current_q["tfRows"] = tbl_info["rows"]
                elif kind == "checklist":
                    current_q["checklistItems"] = tbl_info["items"]
                elif kind == "answer_box":
                    current_q["answerBoxLabel"] = tbl_info["label"]
                elif kind == "subparts":
                    current_q["stemBlocks"].append({"type": "subparts", "items": tbl_info["items"], "cols": tbl_info["cols"]})
                elif kind == "table":
                    current_q["stemBlocks"].append({"type": "table", "rows": tbl_info["rows"], "borderless": tbl_info.get("borderless", False)})

        flush_question()

    q_types = sorted({q["type"] for q in questions})
    is_online_only = len(questions) == 0

    return {
        "id": ex_id,
        "bookId": book_id,
        "title": ex_short_title,
        "banner": banner_title or ex_short_title,
        "pages": pages_label,
        "chapterIdx": chapter_idx,
        "topicIdx": topic_idx,
        "isOnlineIdOnly": is_online_only,
        "questionCount": len(questions),
        "imageCount": img_counter[0],
        "questionTypes": q_types,
        "introBlocks": intro_blocks,
        "questions": questions,
    }


def extract_all():
    data_dir = os.path.join(WEB_BOOK_DIR, "data")
    img_dir = os.path.join(WEB_BOOK_DIR, "images")
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(img_dir, exist_ok=True)

    # Clean old generated images & json to avoid stale files
    for old_f in os.listdir(img_dir):
        if old_f.endswith(".webp"):
            os.remove(os.path.join(img_dir, old_f))
    for old_f in os.listdir(data_dir):
        if old_f.endswith(".json"):
            os.remove(os.path.join(data_dir, old_f))

    chapters_meta = []
    total_exercises = 0
    total_questions = 0
    total_images = 0

    ch_dirs = sorted(
        d for d in os.listdir(SOURCE_ROOT)
        if os.path.isdir(os.path.join(SOURCE_ROOT, d)) and not d.startswith("_") and d.startswith("Chương ")
    )

    for ch_dir in ch_dirs:
        m_ch = re.match(r"Chương\s+(\d+)", ch_dir)
        if not m_ch:
            continue
        ch_idx = int(m_ch.group(1))
        ch_title = CHAPTER_TITLES.get(ch_idx, ch_dir)
        ch_path = os.path.join(SOURCE_ROOT, ch_dir)

        cd_dirs = sorted(
            d for d in os.listdir(ch_path)
            if os.path.isdir(os.path.join(ch_path, d)) and d.startswith("Chủ đề ")
        )

        topics_meta = []
        ch_exercises_full = []
        ch_q_count = 0

        for cd_dir in cd_dirs:
            m_cd = re.match(r"Chủ đề\s+(\d+)", cd_dir)
            if not m_cd:
                continue
            cd_idx = int(m_cd.group(1))
            cd_title = TOPIC_TITLES.get((ch_idx, cd_idx), cd_dir)
            cd_path = os.path.join(ch_path, cd_dir)

            docx_files = sorted(
                f for f in os.listdir(cd_path)
                if f.endswith(".docx") and not f.startswith("~")
            )

            ex_metas = []
            for ex_order, f in enumerate(docx_files, start=1):
                fp = os.path.join(cd_path, f)
                ex_data = parse_docx_file(fp, ch_idx, cd_idx, ex_order, img_dir)
                ch_exercises_full.append(ex_data)

                ex_metas.append({
                    "id": ex_data["id"],
                    "bookId": ex_data["bookId"],
                    "title": ex_data["title"],
                    "pages": ex_data["pages"],
                    "isOnlineIdOnly": ex_data["isOnlineIdOnly"],
                    "questionCount": ex_data["questionCount"],
                    "imageCount": ex_data["imageCount"],
                    "questionTypes": ex_data["questionTypes"],
                })
                total_exercises += 1
                total_questions += ex_data["questionCount"]
                total_images += ex_data["imageCount"]
                ch_q_count += ex_data["questionCount"]

            topics_meta.append({
                "topicIdx": cd_idx,
                "title": cd_title,
                "exercises": ex_metas,
            })

        # Save chapter JSON
        ch_json_path = os.path.join(data_dir, f"ch{ch_idx}.json")
        with open(ch_json_path, "w", encoding="utf-8") as fh:
            json.dump({
                "chapterIdx": ch_idx,
                "title": ch_title,
                "exercises": {ex["id"]: ex for ex in ch_exercises_full},
            }, fh, ensure_ascii=False)

        chapters_meta.append({
            "chapterIdx": ch_idx,
            "title": ch_title,
            "questionCount": ch_q_count,
            "exerciseCount": len(ch_exercises_full),
            "topics": topics_meta,
        })

    manifest = {
        "bookId": "toan9_tap1",
        "bookTitle": "Tổng Ôn Toán 9 – Tập 1",
        "bookSubtitle": "Bài tập tự luyện toàn diện • Theo chương trình mới",
        "totalChapters": len(chapters_meta),
        "totalTopics": sum(len(c["topics"]) for c in chapters_meta),
        "totalExercises": total_exercises,
        "totalQuestions": total_questions,
        "totalImages": total_images,
        "chapters": chapters_meta,
    }

    manifest_path = os.path.join(data_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False)

    print(
        f"Extracted {manifest['totalChapters']} chapters, "
        f"{manifest['totalTopics']} topics, "
        f"{total_exercises} exercises, "
        f"{total_questions} questions, "
        f"{total_images} WebP images."
    )


def bundle_single_file():
    index_path = os.path.join(WEB_BOOK_DIR, "index.html")
    if not os.path.exists(index_path):
        raise FileNotFoundError(f"Missing {index_path}. Build UI first.")

    with open(index_path, "r", encoding="utf-8") as fh:
        html_src = fh.read()

    data_dir = os.path.join(WEB_BOOK_DIR, "data")
    img_dir = os.path.join(WEB_BOOK_DIR, "images")

    with open(os.path.join(data_dir, "manifest.json"), "r", encoding="utf-8") as fh:
        manifest = json.load(fh)

    chapters = {}
    for ch_meta in manifest["chapters"]:
        cidx = ch_meta["chapterIdx"]
        with open(os.path.join(data_dir, f"ch{cidx}.json"), "r", encoding="utf-8") as fh:
            chapters[str(cidx)] = json.load(fh)

    images_b64 = {}
    if os.path.isdir(img_dir):
        for fname in sorted(os.listdir(img_dir)):
            if fname.endswith(".webp"):
                with open(os.path.join(img_dir, fname), "rb") as ifh:
                    b64 = base64.b64encode(ifh.read()).decode("ascii")
                    images_b64[f"images/{fname}"] = f"data:image/webp;base64,{b64}"

    payload = {
        "manifest": manifest,
        "chapters": chapters,
        "images": images_b64,
    }
    payload_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    marker = "<!-- __SINGLE_FILE_DATA_PLACEHOLDER__ -->"
    inject_script = f"<script>window.__SINGLE_FILE_BOOK__ = {payload_json};</script>"
    if marker in html_src:
        bundled = html_src.replace(marker, inject_script, 1)
    else:
        bundled = html_src.replace("</head>", f"{inject_script}\n</head>", 1)

    for out_p in SINGLE_OUT_PATHS:
        os.makedirs(os.path.dirname(out_p), exist_ok=True)
        with open(out_p, "w", encoding="utf-8") as fh:
            fh.write(bundled)
        size_mb = os.path.getsize(out_p) / (1024 * 1024)
        print(f"Created single-file HTML book: {out_p} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle-single-file", action="store_true", help="Chi dong goi thanh 1 file HTML doc lap")
    parser.add_argument("--extract-only", action="store_true", help="Chi trich xuat JSON va anh WebP")
    args = parser.parse_args()

    if args.bundle_single_file:
        bundle_single_file()
    else:
        extract_all()
