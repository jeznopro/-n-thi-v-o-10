# -*- coding: utf-8 -*-
import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import os
import shutil

def build_exam_docx(output_path, title, subtitle, questions_data, time_limit="90 phút"):
    doc = docx.Document()

    # Setup margins 2cm (0.8 inch)
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

    # 1. Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(2)
    run_title = p_title.add_run(title)
    run_title.bold = True
    run_title.font.name = 'Times New Roman'
    run_title.font.size = Pt(15)
    run_title.font.color.rgb = RGBColor(30, 58, 138)

    # 2. Subtitle
    if subtitle:
        p_sub = doc.add_paragraph()
        p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_sub.paragraph_format.space_after = Pt(3)
        run_sub = p_sub.add_run(subtitle)
        run_sub.bold = True
        run_sub.font.name = 'Times New Roman'
        run_sub.font.size = Pt(12)
        run_sub.font.color.rgb = RGBColor(15, 118, 110)

    # 3. Time limit
    p_time = doc.add_paragraph()
    p_time.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_time.paragraph_format.space_after = Pt(10)
    run_time = p_time.add_run(f'Thời gian làm bài: {time_limit} (Không kể thời gian phát đề) - Môn: Toán THCS')
    run_time.italic = True
    run_time.font.name = 'Times New Roman'
    run_time.font.size = Pt(11)

    # 4. Notice Box Table
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.8)

    shd_xml = f'<w:shd {nsdecls("w")} w:fill="F0FDF4"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shd_xml))

    borders_xml = f'''<w:tcBorders {nsdecls("w")}>
        <w:top w:val="single" w:sz="6" w:space="0" w:color="86EFAC"/>
        <w:left w:val="single" w:sz="24" w:space="0" w:color="16A34A"/>
        <w:bottom w:val="single" w:sz="6" w:space="0" w:color="86EFAC"/>
        <w:right w:val="single" w:sz="6" w:space="0" w:color="86EFAC"/>
    </w:tcBorders>'''
    cell._tc.get_or_add_tcPr().append(parse_xml(borders_xml))

    cp = cell.paragraphs[0]
    cp.paragraph_format.space_before = Pt(4)
    cp.paragraph_format.space_after = Pt(4)
    cp.paragraph_format.left_indent = Inches(0.1)
    cp.paragraph_format.right_indent = Inches(0.1)

    r_box_title = cp.add_run('📌 HƯỚNG DẪN SOẠN ĐỀ CHUẨN ĐỂ HỆ THỐNG VÀ AI NHẬN DIỆN TỰ ĐỘNG:\n')
    r_box_title.bold = True
    r_box_title.font.name = 'Times New Roman'
    r_box_title.font.size = Pt(10.5)
    r_box_title.font.color.rgb = RGBColor(22, 101, 52)

    r_box_body = cp.add_run(
        '1. Tên mỗi câu hỏi bắt đầu bằng: Câu 1 (X điểm): hoặc Bài 1 (X.X điểm): để hệ thống tự động bóc tách từng câu và thang điểm.\n'
        '2. Công thức Toán học: Đặt trong cặp dấu $...$ (ví dụ: $AB \\parallel CD$, $\\widehat{A} = 110^\\circ$, $\\sqrt{x}$, $\\Delta ABC$).\n'
        '3. Hình ảnh minh họa: Đã được chèn trực tiếp dưới câu hỏi, hệ thống sẽ tự động trích xuất hiển thị sắc nét trên bài thi của học sinh!'
    )
    r_box_body.font.name = 'Times New Roman'
    r_box_body.font.size = Pt(10)
    r_box_body.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # 5. Questions
    for q in questions_data:
        # Header line: Câu X (X.X điểm): Tiêu đề
        p_q = doc.add_paragraph()
        p_q.paragraph_format.space_before = Pt(8)
        p_q.paragraph_format.space_after = Pt(3)
        p_q.paragraph_format.line_spacing = 1.15
        
        r_q_head = p_q.add_run(q['header'])
        r_q_head.bold = True
        r_q_head.font.name = 'Times New Roman'
        r_q_head.font.size = Pt(12)
        r_q_head.font.color.rgb = RGBColor(30, 58, 138)

        # Content lines
        for line in q['lines']:
            p_line = doc.add_paragraph()
            p_line.paragraph_format.space_before = Pt(0)
            p_line.paragraph_format.space_after = Pt(2)
            p_line.paragraph_format.line_spacing = 1.2
            
            r_line = p_line.add_run(line)
            r_line.font.name = 'Times New Roman'
            r_line.font.size = Pt(11.5)

        # If question has an image
        if 'image_path' in q and os.path.exists(q['image_path']):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(4)
            p_img.paragraph_format.space_after = Pt(4)
            
            width_in = q.get('image_width', Inches(3.2))
            p_img.add_run().add_picture(q['image_path'], width=width_in)

    # 6. End of exam
    p_end = doc.add_paragraph()
    p_end.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_end.paragraph_format.space_before = Pt(14)
    p_end.paragraph_format.space_after = Pt(14)
    r_end = p_end.add_run('------------ HẾT ------------')
    r_end.bold = True
    r_end.italic = True
    r_end.font.name = 'Times New Roman'
    r_end.font.size = Pt(11)
    r_end.font.color.rgb = RGBColor(100, 116, 139)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    print(f"Created Word exam: {output_path}")

if __name__ == '__main__':
    img_dir = 'F:/Toán 9/Web Ôn vào 10/public/images/geometry'

    # --- 20 CÂU TRẮC NGHIỆM ---
    trac_nghiem_20 = [
        {
            'header': 'Câu 1 (0.25 điểm): Tỉ số độ dài hai cạnh và chu vi hình bình hành',
            'lines': [
                'Tỉ số độ dài hai cạnh của một hình bình hành là $3:4$, còn chu vi của nó bằng $2,8\\text{ m}$. Độ dài các cạnh của hình bình hành là:',
                'A. $5\\text{ dm}$ và $9\\text{ dm}$.',
                'B. $6\\text{ dm}$ và $8\\text{ dm}$.',
                'C. $4,5\\text{ dm}$ và $6\\text{ dm}$.',
                'D. $5\\text{ dm}$ và $10\\text{ dm}$.'
            ]
        },
        {
            'header': 'Câu 2 (0.25 điểm): Định nghĩa hình bình hành',
            'lines': [
                'Chọn khẳng định đúng trong các khẳng định sau về hình bình hành:',
                'A. Tứ giác có hai cạnh đối song song là hình bình hành.',
                'B. Tứ giác có hai cạnh đối bằng nhau là hình bình hành.',
                'C. Tứ giác có hai góc đối bằng nhau là hình bình hành.',
                'D. Tứ giác có các cạnh đối song song là hình bình hành.'
            ]
        },
        {
            'header': 'Câu 3 (0.25 điểm): Nhận biết mệnh đề sai về hình bình hành (Dấu hiệu 1)',
            'lines': [
                'Hãy chọn câu trả lời "sai":',
                'A. Tứ giác có hai cặp cạnh đối song song là hình bình hành.',
                'B. Hình thang có hai góc kề một đáy bằng nhau là hình bình hành.',
                'C. Tứ giác có hai cặp cạnh đối bằng nhau là hình bình hành.',
                'D. Tứ giác có hai cặp góc đối bằng nhau là hình bình hành.'
            ]
        },
        {
            'header': 'Câu 4 (0.25 điểm): Nhận biết mệnh đề sai về hình bình hành (Dấu hiệu 2)',
            'lines': [
                'Hãy chọn câu trả lời "sai":',
                'A. Tứ giác có hai cạnh đối song song và bằng nhau là hình bình hành.',
                'B. Hình thang có hai cạnh bên song song là hình bình hành.',
                'C. Hình thang có hai đường chéo bằng nhau là hình bình hành.',
                'D. Tứ giác có hai đường chéo cắt nhau tại trung điểm của mỗi đường là hình bình hành.'
            ]
        },
        {
            'header': 'Câu 5 (0.25 điểm): Tính chất góc của hình bình hành',
            'lines': [
                'Có hình bình hành $ABCD$ thỏa mãn điều kiện nào sau đây:',
                'A. Tất cả các góc đều nhọn.',
                'B. $\\widehat{A} + \\widehat{B} = 180^\\circ$.',
                'C. Góc $\\widehat{B}$ và góc $\\widehat{C}$ đều nhọn.',
                'D. Góc $\\widehat{A}$ vuông còn góc $\\widehat{B}$ nhọn.'
            ]
        },
        {
            'header': 'Câu 6 (0.25 điểm): Tính chất cạnh và góc của hình bình hành',
            'lines': [
                'Hãy chọn câu trả lời "sai":',
                'A. Trong hình bình hành các cạnh đối bằng nhau.',
                'B. Trong hình bình hành các góc đối bằng nhau.',
                'C. Trong hình bình hành hai đường chéo cắt nhau tại trung điểm của mỗi đường.',
                'D. Trong hình bình hành các cạnh đối không bằng nhau.'
            ]
        },
        {
            'header': 'Câu 7 (0.25 điểm): Tâm đối xứng của hình bình hành',
            'lines': [
                'Hãy chọn câu trả lời đúng:',
                'A. Trong hình bình hành hai đường chéo bằng nhau.',
                'B. Trong hình bình hành hai góc kề một cạnh phụ nhau.',
                'C. Đường thẳng đi qua giao điểm của hai đường chéo là trục đối xứng của hình bình hành đó.',
                'D. Trong hình bình hành hai đường chéo cắt nhau tại trung điểm của mỗi đường và giao điểm này là tâm đối xứng của hình bình hành đó.'
            ]
        },
        {
            'header': 'Câu 8 (0.25 điểm): Tính số đo các góc còn lại của hình bình hành',
            'lines': [
                'Cho hình bình hành $ABCD$ có $\\widehat{A} = 120^\\circ$, các góc còn lại của hình bình hành là:',
                'A. $\\widehat{B} = 60^\\circ; \\widehat{C} = 120^\\circ; \\widehat{D} = 60^\\circ$.',
                'B. $\\widehat{B} = 110^\\circ; \\widehat{C} = 80^\\circ; \\widehat{D} = 60^\\circ$.',
                'C. $\\widehat{B} = 80^\\circ; \\widehat{C} = 120^\\circ; \\widehat{D} = 80^\\circ$.',
                'D. $\\widehat{B} = 120^\\circ; \\widehat{C} = 60^\\circ; \\widehat{D} = 120^\\circ$.'
            ]
        },
        {
            'header': 'Câu 9 (0.25 điểm): Đoạn thẳng đối xứng qua tâm của hình bình hành',
            'lines': [
                'Cho hình bình hành $ABCD$. Qua giao điểm $O$ của các đường chéo, vẽ một đường thẳng cắt các cạnh đối $BC$ và $AD$ theo thứ tự ở $E$ và $F$ (đường thẳng này không đi qua trung điểm của $BC$ và $AD$). Ta có:',
                'A. $AF = CE$.',
                'B. $AF = BE$.',
                'C. $DF = CE$.',
                'D. $DF = DE$.'
            ]
        },
        {
            'header': 'Câu 10 (0.25 điểm): Hình chiếu vuông góc lên đường chéo hình bình hành',
            'lines': [
                'Cho hình bình hành $ABCD$. Gọi $H, K$ lần lượt là hình chiếu của $A, C$ trên đường thẳng $BD$. Khi đó:',
                'A. $AH = HC$.',
                'B. $AH \\parallel BC$.',
                'C. $AH = AK$.',
                'D. $AHCK$ là hình bình hành.'
            ]
        },
        {
            'header': 'Câu 11 (0.25 điểm): Khẳng định sai về tính chất của hình bình hành',
            'lines': [
                'Hãy chọn câu trả lời "sai". Cho $ABCD$ là hình bình hành. Khi đó:',
                'A. $AB = CD$.',
                'B. $AD = BC$.',
                'C. $\\widehat{A} = \\widehat{C}; \\widehat{B} = \\widehat{D}$.',
                'D. $AC = BD$.'
            ]
        },
        {
            'header': 'Câu 12 (0.25 điểm): Điền từ thích hợp vào dấu hiệu nhận biết',
            'lines': [
                'Điền cụm từ thích hợp vào chỗ trống: "Tứ giác có hai đường chéo ... thì tứ giác đó là hình bình hành".',
                'A. bằng nhau.',
                'B. cắt nhau.',
                'C. cắt nhau tại trung điểm mỗi đường.',
                'D. song song.'
            ]
        },
        {
            'header': 'Câu 13 (0.25 điểm): Điều kiện để tứ giác là hình bình hành',
            'lines': [
                'Tứ giác $ABCD$ là hình bình hành nếu thỏa mãn điều kiện nào sau đây:',
                'A. $\\widehat{A} = \\widehat{C}$.',
                'B. $\\widehat{B} = \\widehat{D}$.',
                'C. $AB \\parallel CD; BC = AD$.',
                'D. $\\widehat{A} = \\widehat{C}; \\widehat{B} = \\widehat{D}$.'
            ]
        },
        {
            'header': 'Câu 14 (0.25 điểm): Tính độ dài đường chéo từ chu vi hình bình hành và tam giác',
            'lines': [
                'Chu vi của hình bình hành $ABCD$ bằng $10\\text{ cm}$, chu vi của tam giác $\\Delta ABD$ bằng $9\\text{ cm}$, khi đó độ dài đường chéo $BD$ là:',
                'A. $4\\text{ cm}$.',
                'B. $6\\text{ cm}$.',
                'C. $2\\text{ cm}$.',
                'D. $1\\text{ cm}$.'
            ]
        },
        {
            'header': 'Câu 15 (0.25 điểm): Tứ giác tạo bởi trung điểm các cạnh tam giác',
            'lines': [
                'Cho $\\Delta ABC$. Gọi $D, M, E$ theo thứ tự là trung điểm của $AB, BC, CA$. Tứ giác $ADME$ là:',
                'A. Hình thang.',
                'B. Hình bình hành.',
                'C. Hình thang cân.',
                'D. Hình thang vuông.'
            ]
        },
        {
            'header': 'Câu 16 (0.25 điểm): Tìm số đo góc hình bình hành khi biết hiệu số hai góc kề',
            'lines': [
                'Hình bình hành $ABCD$ có $\\widehat{A} - \\widehat{B} = 20^\\circ$. Số đo góc $\\widehat{A}$ bằng:',
                'A. $80^\\circ$.',
                'B. $90^\\circ$.',
                'C. $100^\\circ$.',
                'D. $110^\\circ$.'
            ]
        },
        {
            'header': 'Câu 17 (0.25 điểm): Tìm số đo các góc hình bình hành khi biết tỉ số hai góc kề',
            'lines': [
                'Cho hình bình hành $ABCD$ có $\\widehat{A} = 3\\widehat{B}$. Số đo các góc của hình bình hành là:',
                'A. $\\widehat{A} = \\widehat{C} = 90^\\circ; \\widehat{B} = \\widehat{D} = 30^\\circ$.',
                'B. $\\widehat{A} = \\widehat{D} = 135^\\circ; \\widehat{B} = \\widehat{C} = 45^\\circ$.',
                'C. $\\widehat{A} = \\widehat{D} = 90^\\circ; \\widehat{B} = \\widehat{C} = 30^\\circ$.',
                'D. $\\widehat{A} = \\widehat{C} = 135^\\circ; \\widehat{B} = \\widehat{D} = 45^\\circ$.'
            ]
        },
        {
            'header': 'Câu 18 (0.25 điểm): Nhận diện mệnh đề sai từ hình vẽ hình bình hành',
            'lines': [
                'Hãy chọn câu trả lời "sai". Cho hình vẽ dưới đây, ta có:',
                'A. $ABCD$ là hình bình hành.',
                'B. $AB \\parallel CD$.',
                'C. $ABCD$ là hình thang cân.',
                'D. $BC \\parallel AD$.'
            ],
            'image_path': f'{img_dir}/hinh_cau18_trac_nghiem.png',
            'image_width': Inches(3.6)
        },
        {
            'header': 'Câu 19 (0.25 điểm): Tứ giác tạo bởi trung điểm các đoạn thẳng nối giao điểm',
            'lines': [
                'Cho tứ giác $ABCD$. Gọi $E, F$ lần lượt là giao điểm của $AB$ và $CD$, $AD$ và $BC$; $M, N, P, Q$ lần lượt là trung điểm của $AE, EC, CF, FA$. Khi đó tứ giác $MNPQ$ là hình gì?',
                'A. Hình bình hành.',
                'B. Hình thang vuông.',
                'C. Hình thang cân.',
                'D. Hình thang.'
            ]
        },
        {
            'header': 'Câu 20 (0.25 điểm): Tứ giác tạo bởi trung điểm các đoạn thẳng nối đỉnh và giao điểm',
            'lines': [
                'Cho tứ giác $ABCD$. Gọi $E, F$ lần lượt là giao điểm của $AB$ và $CD$; $M, N, P, Q$ lần lượt là trung điểm của $AF, EC, BF, DE$. Khi đó $MNPQ$ là hình gì?',
                'A. Hình thang.',
                'B. Cả 3 đáp án đều sai.',
                'C. Hình thang cân.',
                'D. Hình bình hành.'
            ]
        }
    ]

    # --- 25 CÂU TỰ LUYỆN (TỰ LUẬN) ---
    tu_luan_25 = [
        {
            'header': 'Câu 1 (0.5 điểm): Các khẳng định về hình bình hành',
            'lines': [
                'Các câu sau đúng hay sai?',
                'a) Hình thang có hai cạnh đáy bằng nhau là hình bình hành.',
                'b) Hình thang có hai cạnh bên song song là hình bình hành.',
                'c) Tứ giác có hai cạnh đối bằng nhau là hình bình hành.',
                'd) Hình thang có hai cạnh bên bằng nhau là hình bình hành.'
            ]
        },
        {
            'header': 'Câu 2 (0.5 điểm): Điều kiện để tứ giác là hình bình hành',
            'lines': [
                'Tứ giác $ABCD$ là hình bình hành nếu:',
                '(A) $AB = CD$;',
                '(B) $AD = BC$;',
                '(C) $AB \\parallel CD$ và $AD = BC$;',
                '(D) $AB = BC$ và $CD = DA$;',
                '(E) $AB = CD$ và $AD = BC$.',
                'Hãy chọn phương án đúng.'
            ]
        },
        {
            'header': 'Câu 3 (0.5 điểm): Nhận biết hình bình hành qua góc và cạnh',
            'lines': [
                'Trong các tứ giác trên Hình 27, tứ giác nào là hình bình hành? Giải thích vì sao.'
            ],
            'image_path': f'{img_dir}/hinh27.png',
            'image_width': Inches(4.5)
        },
        {
            'header': 'Câu 4 (0.5 điểm): Phân giác hai góc đối của hình bình hành',
            'lines': [
                'Cho hình bình hành $ABCD$. Tia phân giác của góc $A$ cắt $CD$ ở $M$. Tia phân giác của góc $C$ cắt $AB$ ở $N$. Chứng minh rằng tứ giác $AMCN$ là hình bình hành.'
            ]
        },
        {
            'header': 'Câu 5 (0.5 điểm): Chứng minh tứ giác hình bình hành có các đường vuông góc',
            'lines': [
                'Trên Hình 28, cho $ABCD$ là hình bình hành. Kẻ $AE \\perp BD$ tại $E$ và $CF \\perp BD$ tại $F$. Chứng minh rằng tứ giác $AECF$ là hình bình hành.'
            ],
            'image_path': f'{img_dir}/hinh28.png',
            'image_width': Inches(3.2)
        },
        {
            'header': 'Câu 6 (0.5 điểm): Đối xứng qua trung điểm cạnh tam giác',
            'lines': [
                'Cho tam giác $ABC$, $D$ là trung điểm của $AB$, $E$ là trung điểm của $AC$. Gọi $O$ là một điểm bất kì nằm bên trong tam giác $ABC$. Vẽ điểm $M$ đối xứng với $O$ qua $D$, vẽ điểm $N$ đối xứng với $O$ qua $E$. Chứng minh rằng tứ giác $MNCB$ là hình bình hành.'
            ]
        },
        {
            'header': 'Câu 7 (0.5 điểm): Đường thẳng qua tâm hình bình hành',
            'lines': [
                'Cho hình bình hành $ABCD$, $O$ là giao điểm của hai đường chéo. Qua $O$, vẽ đường thẳng cắt hai cạnh $AB, CD$ ở $E, F$. Qua $O$ vẽ đường thẳng cắt hai cạnh $AD, BC$ ở $G, H$. Chứng minh rằng tứ giác $EGFH$ là hình bình hành.'
            ]
        },
        {
            'header': 'Câu 8 (0.5 điểm): Tính số đo các góc của hình bình hành',
            'lines': [
                'Tính các góc của hình bình hành $ABCD$, biết:',
                'a) $\\widehat{A} = 110^\\circ$;',
                'b) $\\widehat{A} - \\widehat{B} = 20^\\circ$.'
            ]
        },
        {
            'header': 'Câu 9 (0.5 điểm): Nối trung điểm hai cạnh đối của hình bình hành',
            'lines': [
                'Cho hình bình hành $ABCD$. Gọi $E$ là trung điểm của $AB$, $F$ là trung điểm của $CD$. Chứng minh rằng $DE = BF$.'
            ]
        },
        {
            'header': 'Câu 10 (0.5 điểm): Trung tuyến tam giác và đường vuông góc',
            'lines': [
                'Cho tam giác $ABC$ ($AB < BC$), đường trung tuyến $BM$. Gọi $D$ và $E$ là chân các đường vuông góc kẻ từ $A$ và $C$ đến đường thẳng $BM$. Chứng minh rằng $AE \\parallel CD$.'
            ]
        },
        {
            'header': 'Câu 11 (0.5 điểm): Chu vi hình bình hành và tam giác',
            'lines': [
                'Chu vi hình bình hành $ABCD$ bằng $10\\text{ cm}$, chu vi tam giác $ABD$ bằng $9\\text{ cm}$. Tính độ dài đường chéo $BD$.'
            ]
        },
        {
            'header': 'Câu 12 (0.5 điểm): Chứng minh hai đoạn thẳng song song trên đường chéo',
            'lines': [
                'Trên Hình 29, cho $ABCD$ là hình bình hành. Trên đường chéo $BD$ lấy hai điểm $E$ và $F$ sao cho $DF = BE$. Chứng minh rằng $AE \\parallel CF$.'
            ],
            'image_path': f'{img_dir}/hinh29.png',
            'image_width': Inches(3.0)
        },
        {
            'header': 'Câu 13 (0.5 điểm): Đoạn thẳng qua tâm đối xứng của hình bình hành',
            'lines': [
                'Cho hình bình hành $ABCD$, $O$ là giao điểm của hai đường chéo. Đường thẳng đi qua $O$ cắt hai cạnh đối $AD, BC$ ở $E, F$. Chứng minh rằng các điểm $E$ và $F$ đối xứng với nhau qua điểm $O$.'
            ]
        },
        {
            'header': 'Câu 14 (0.5 điểm): Đối xứng qua tâm của chân đường vuông góc',
            'lines': [
                'Cho Hình 30, trong đó $ABCD$ là hình bình hành tâm $O$. Kẻ $AH \\perp BD$ tại $H$ và $CK \\perp BD$ tại $K$. Chứng minh rằng các điểm $H$ và $K$ đối xứng với nhau qua điểm $O$.'
            ],
            'image_path': f'{img_dir}/hinh30.png',
            'image_width': Inches(3.0)
        },
        {
            'header': 'Câu 15 (0.5 điểm): Dựng tam giác đều ra phía ngoài hình bình hành',
            'lines': [
                'Cho hình bình hành $ABCD$ có $\\widehat{A} = \\alpha > 90^\\circ$. Ở phía ngoài hình bình hành, vẽ các tam giác đều $ADF$ và $ABE$.',
                'a) Tính số đo góc $\\widehat{EAF}$ theo $\\alpha$.',
                'b) Chứng minh rằng tam giác $CEF$ là tam giác đều.'
            ]
        },
        {
            'header': 'Câu 16 (0.5 điểm): Tam giác vuông cân và hình bình hành ngoài',
            'lines': [
                'Cho tam giác $ABC$. Ở phía ngoài tam giác, vẽ các tam giác vuông cân tại $A$ là $\\Delta ABD$ và $\\Delta ACE$. Vẽ hình bình hành $ADIE$. Chứng minh rằng:',
                'a) $IA = BC$;',
                'b) $IA \\perp BC$.'
            ]
        },
        {
            'header': 'Câu 17 (0.5 điểm): Tính đáy hình thang dựa vào góc và cạnh',
            'lines': [
                'Cho hình thang $ABCD$ ($AB \\parallel CD$) có $\\widehat{C} = 55^\\circ$, $\\widehat{D} = 70^\\circ$, $AB = 1\\text{ cm}$, $AD = 4\\text{ cm}$. Tính độ dài đáy $CD$.'
            ]
        },
        {
            'header': 'Câu 18 (0.5 điểm): Diện tích tứ giác ghép từ tam giác vuông và hình bình hành',
            'lines': [
                'Cho tam giác $ABC$ vuông tại $A$, $AB = 6\\text{ cm}$, $BC = 10\\text{ cm}$, điểm $D$ thuộc cạnh $BC$. Vẽ hình bình hành $ACDE$. Tính diện tích tứ giác $AEBD$.'
            ]
        },
        {
            'header': 'Câu 19 (0.5 điểm): Tính diện tích hình bình hành biết góc xen giữa',
            'lines': [
                'Tính diện tích hình bình hành có hai cạnh là $6\\text{ cm}$ và $10\\text{ cm}$, góc xen giữa hai cạnh đó bằng $30^\\circ$.'
            ]
        },
        {
            'header': 'Câu 20 (0.5 điểm): Khoảng cách từ trung điểm cạnh bên đến cạnh đáy',
            'lines': [
                'Cho hình thang $ABCD$ có đáy $AD = 6\\text{ cm}$, khoảng cách từ trung điểm $M$ của cạnh $BC$ đến $AD$ bằng $3\\text{ cm}$. Qua $M$ kẻ đường thẳng song song với $AD$ cắt các đường thẳng $AB$ và $CD$ lần lượt ở $E$ và $F$.',
                'a) Tứ giác $AEFD$ là hình gì?',
                'b) Tính diện tích hình thang $ABCD$.'
            ]
        },
        {
            'header': 'Câu 21 (0.5 điểm): Tỉ số diện tích trong hình bình hành',
            'lines': [
                'Cho hình bình hành $ABCD$ có diện tích bằng $S$, điểm $M$ là trung điểm của $AD$. Gọi $I$ là giao điểm của $BM$ và $AC$. Tính diện tích tứ giác $MICD$ theo $S$.'
            ]
        },
        {
            'header': 'Câu 22 (0.5 điểm): Đối xứng điểm qua đỉnh hình bình hành',
            'lines': [
                'Cho Hình 31, trong đó $ABCD$ là hình bình hành. Lấy điểm $M$ sao cho $B$ là trung điểm của $AM$, lấy điểm $N$ sao cho $D$ là trung điểm của $AN$. Chứng minh rằng điểm $M$ đối xứng với điểm $N$ qua điểm $C$.'
            ],
            'image_path': f'{img_dir}/hinh31.png',
            'image_width': Inches(2.8)
        },
        {
            'header': 'Câu 23 (0.5 điểm): Đối xứng điểm trong tam giác có đường thẳng song song',
            'lines': [
                'Cho Hình 32, trong đó điểm $D$ thuộc cạnh $BC$ của tam giác $ABC$, $DE \\parallel AB$ ($E \\in AC$), $DF \\parallel AC$ ($F \\in AB$), $I$ là trung điểm của đoạn thẳng $AD$. Chứng minh rằng điểm $E$ đối xứng với điểm $F$ qua điểm $I$.'
            ],
            'image_path': f'{img_dir}/hinh32.png',
            'image_width': Inches(2.8)
        },
        {
            'header': 'Câu 24 (0.5 điểm): Hình bình hành tạo bởi giao điểm các đoạn thẳng',
            'lines': [
                'Cho hình bình hành $ABCD$. Gọi $E, F$ theo thứ tự là trung điểm của $AB, CD$. Gọi $M$ là giao điểm của $AF$ và $DE$, $N$ là giao điểm của $BF$ và $CE$. Chứng minh rằng:',
                'a) Tứ giác $EMFN$ là hình bình hành;',
                'b) Các đường thẳng $AC, EF, MN$ đồng quy tại một điểm.'
            ]
        },
        {
            'header': 'Câu 25 (0.5 điểm): Tính chất đồng quy của các đường chéo tứ giác nội tiếp',
            'lines': [
                'Trên Hình 33, cho tứ giác $ABCD$ là hình bình hành. Lấy các điểm $E, G, F, H$ lần lượt trên các cạnh $AB, BC, CD, DA$ sao cho $AE = CF$ và $DH = BG$. Chứng minh rằng:',
                'a) Tứ giác $EGFH$ là hình bình hành;',
                'b) Bốn đường thẳng $AC, BD, EF, GH$ cùng đồng quy tại một điểm.'
            ],
            'image_path': f'{img_dir}/hinh33.png',
            'image_width': Inches(3.0)
        }
    ]

    # --- 45 CÂU FULL (TRẮC NGHIỆM + TỰ LUẬN ĐÁNH SỐ TỪ CÂU 1 ĐẾN CÂU 45) ---
    full_45 = []
    # 20 câu trắc nghiệm đầu
    for q in trac_nghiem_20:
        full_45.append(q)

    # 25 câu tự luận sau đánh số tiếp Câu 21 -> Câu 45
    for i, q in enumerate(tu_luan_25):
        num = 21 + i
        # Replace header "Câu X (0.5 điểm):" with "Câu {num} (0.5 điểm):"
        orig_header = q['header']
        parts = orig_header.split(':', 1)
        sub_title = parts[1].strip() if len(parts) > 1 else ''
        new_header = f'Câu {num} (0.5 điểm): {sub_title}'
        new_q = {
            'header': new_header,
            'lines': q['lines']
        }
        if 'image_path' in q:
            new_q['image_path'] = q['image_path']
            new_q['image_width'] = q['image_width']
        full_45.append(new_q)

    # Thư mục đích: Downloads của người dùng và public/samples/ của Web
    user_downloads = 'C:/Users/MinhTriet/Downloads'
    public_samples = 'F:/Toán 9/Web Ôn vào 10/public/samples'

    # 1. FILE TỰ LUẬN 25 CÂU
    f1_dl = f'{user_downloads}/De_Thi_Hinh_Binh_Hanh_Tu_Luan_25_Cau.docx'
    f1_pub = f'{public_samples}/De_Thi_Hinh_Binh_Hanh_Tu_Luan_25_Cau.docx'
    f1_std = f'{user_downloads}/de_thi_hinh_binh_hanh_chuan.docx'
    f1_std_pub = f'{public_samples}/de_thi_hinh_binh_hanh_chuan.docx'

    build_exam_docx(f1_dl, 'ĐỀ BÀI TẬP TỰ LUYỆN TOÁN 8 & 9 - HÌNH BÌNH HÀNH', 'CHUYÊN ĐỀ: TỨ GIÁC & HÌNH BÌNH HÀNH (25 CÂU TỰ LUẬN CÓ HÌNH)', tu_luan_25, time_limit="90 phút")
    shutil.copyfile(f1_dl, f1_pub)
    shutil.copyfile(f1_dl, f1_std)
    shutil.copyfile(f1_dl, f1_std_pub)

    # 2. FILE TRẮC NGHIỆM 20 CÂU
    f2_dl = f'{user_downloads}/De_Thi_Hinh_Binh_Hanh_Trac_Nghiem_20_Cau.docx'
    f2_pub = f'{public_samples}/De_Thi_Hinh_Binh_Hanh_Trac_Nghiem_20_Cau.docx'
    build_exam_docx(f2_dl, 'ĐỀ BÀI TẬP TRẮC NGHIỆM TOÁN 8 & 9 - HÌNH BÌNH HÀNH', 'CHUYÊN ĐỀ: BÀI TẬP TRẮC NGHIỆM HÌNH BÌNH HÀNH (20 CÂU CÓ HÌNH)', trac_nghiem_20, time_limit="45 phút")
    shutil.copyfile(f2_dl, f2_pub)

    # 3. FILE FULL TỔNG HỢP 45 CÂU
    f3_dl = f'{user_downloads}/De_Thi_Hinh_Binh_Hanh_Full_45_Cau.docx'
    f3_pub = f'{public_samples}/De_Thi_Hinh_Binh_Hanh_Full_45_Cau.docx'
    build_exam_docx(f3_dl, 'BÀI TẬP TOÀN DIỆN MÔN TOÁN: HÌNH BÌNH HÀNH (FULL 45 CÂU)', 'CHUYÊN ĐỀ TỔNG HỢP: 20 CÂU TRẮC NGHIỆM & 25 CÂU TỰ LUYỆN CÓ HÌNH', full_45, time_limit="120 phút")
    shutil.copyfile(f3_dl, f3_pub)

    print("\nALL WORD EXAMS CREATED SUCCESSFULLY!")
