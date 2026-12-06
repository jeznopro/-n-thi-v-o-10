const bcrypt = require('bcryptjs');

/**
 * Nạp các chương học và bài giảng theo chuẩn phân phối chương trình của Thầy cô
 */
async function seedSampleChaptersAndLessons(db) {
  try {
    let teacher = await db.prepare("SELECT id FROM users WHERE role = 'teacher' LIMIT 1").get();
    const teacherId = teacher ? teacher.id : 1;

    const standardChapters = [
      {
        title: 'Chương 1: Phương trình và hệ phương trình bậc nhất hai ẩn',
        description: 'Phương trình bậc nhất hai ẩn, hệ hai phương trình bậc nhất hai ẩn, các phương pháp giải hệ và giải bài toán bằng cách lập hệ phương trình.',
        order_index: 1
      },
      {
        title: 'Chương 2: Phương trình và bất phương trình bậc nhất 1 ẩn',
        description: 'Bất đẳng thức, bất phương trình bậc nhất một ẩn và các bài toán bất đẳng thức ôn thi vào 10.',
        order_index: 2
      },
      {
        title: 'Chương 3: Căn bậc hai và căn bậc ba',
        description: 'Căn bậc hai, căn bậc ba, các phép tính biến đổi căn thức và kỹ thuật rút gọn biểu thức chứa căn bậc hai.',
        order_index: 3
      },
      {
        title: 'Chương 4: Hệ thức lượng trong tam giác',
        description: 'Một số hệ thức về cạnh và đường cao trong tam giác vuông, tỉ số lượng giác góc nhọn và ứng dụng thực tế giải tam giác.',
        order_index: 4
      },
      {
        title: 'Chương 5: Đường tròn',
        description: 'Sự xác định của đường tròn, tính chất đối xứng, vị trí tương đối và tiếp tuyến của đường tròn.',
        order_index: 5
      },
      {
        title: 'Chương 6: Hàm số y = ax² (a ≠ 0). Phương trình bậc hai một ẩn',
        description: 'Hàm số y = ax² (a ≠ 0), đồ thị Parabol, phương trình bậc hai một ẩn, công thức nghiệm và định lý Vi-ét ứng dụng ôn thi vào 10.',
        order_index: 6
      },
      {
        title: 'Chương 7: Tần số và tần số tương đối',
        description: 'Bảng tần số, bảng tần số tương đối, biểu đồ tần số tương đối, biểu đồ đoạn thẳng và biểu đồ hình quạt tròn biểu diễn mẫu số liệu.',
        order_index: 7
      },
      {
        title: 'Chương 8: Xác suất của biến cố trong một số mô hình xác suất đơn giản',
        description: 'Không gian mẫu, biến cố ngẫu nhiên, xác suất của biến cố trong một số mô hình xác suất đơn giản (tung đồng xu, xúc xắc, rút thẻ...).',
        order_index: 8
      },
      {
        title: 'Chương 9: Đường tròn ngoại tiếp và đường tròn nội tiếp',
        description: 'Đường tròn ngoại tiếp và nội tiếp tam giác, tứ giác nội tiếp đường tròn, đa giác đều và các bài toán hình học ôn thi vào 10.',
        order_index: 9
      },
      {
        title: 'Chương 10: Một số hình khối trong thực tiễn',
        description: 'Hình trụ, hình nón, hình cầu, công thức tính diện tích xung quanh, diện tích toàn phần, thể tích và các bài toán thực tế.',
        order_index: 10
      },
      {
        title: 'Chuyên đề: Ôn tập Giữa học kỳ 1 (Đại số & Hình học)',
        description: 'Tổng hợp kiến thức trọng tâm giữa học kỳ 1: Rút gọn biểu thức chứa căn, hệ hai phương trình bậc nhất hai ẩn, giải bài toán bằng cách lập hệ phương trình và các hệ thức lượng trong tam giác vuông.',
        order_index: 11
      },
      {
        title: 'Chuyên đề: Ôn tập Cuối học kỳ 1 (Tổng ôn toàn diện HK1)',
        description: 'Tổng ôn toàn diện toàn bộ học kỳ 1: Phương trình & BPT bậc nhất 1 ẩn, bất đẳng thức Cô-si, sự xác định đường tròn, tính chất tiếp tuyến và các dạng toán ôn thi học kỳ 1 có đáp án chi tiết.',
        order_index: 12
      },
      {
        title: 'Chuyên đề: Ôn tập Giữa học kỳ 2 (Phương trình bậc hai & Xác suất Thống kê)',
        description: 'Trọng tâm giữa học kỳ 2: Hàm số y = ax² và đồ thị Parabol, sự tương giao (d) và (P), định lý Vi-ét ứng dụng, bảng tần số - biểu đồ thống kê và xác suất của biến cố đơn giản.',
        order_index: 13
      },
      {
        title: 'Chuyên đề: Ôn tập Cuối học kỳ 2 & Luyện đề tuyển sinh vào 10',
        description: 'Tổng ôn tập toàn bộ kiến thức Toán 9 cả năm: Tứ giác nội tiếp, các bài toán hình khối trong thực tiễn (trụ, nón, cầu), kỹ thuật chứng minh hình học 9 và bộ đề thi thử vào 10 cấu trúc chuẩn.',
        order_index: 14
      }
    ];

    const insertChapter = db.prepare(`
      INSERT INTO chapters (title, description, order_index, class_id, created_by)
      VALUES (?, ?, ?, NULL, ?)
    `);

    for (const c of standardChapters) {
      const existing = await db.prepare('SELECT id FROM chapters WHERE order_index = ? OR title = ?').get(c.order_index, c.title);
      if (!existing) {
        await insertChapter.run(c.title, c.description, c.order_index, teacherId);
      }
    }

    // Lấy ID các chương
    const ch1 = await db.prepare("SELECT id FROM chapters WHERE title LIKE '%Chương 1%' LIMIT 1").get();
    const ch2 = await db.prepare("SELECT id FROM chapters WHERE title LIKE '%Chương 2%' LIMIT 1").get();
    const ch3 = await db.prepare("SELECT id FROM chapters WHERE title LIKE '%Chương 3%' LIMIT 1").get();
    const ch4 = await db.prepare("SELECT id FROM chapters WHERE title LIKE '%Chương 4%' LIMIT 1").get();
    const ch5 = await db.prepare("SELECT id FROM chapters WHERE title LIKE '%Chương 5%' LIMIT 1").get();
    const ch6 = await db.prepare("SELECT id FROM chapters WHERE title LIKE '%Chương 6%' LIMIT 1").get();
    const ch7 = await db.prepare("SELECT id FROM chapters WHERE title LIKE '%Chương 7%' LIMIT 1").get();
    const ch8 = await db.prepare("SELECT id FROM chapters WHERE title LIKE '%Chương 8%' LIMIT 1").get();
    const ch9 = await db.prepare("SELECT id FROM chapters WHERE title LIKE '%Chương 9%' LIMIT 1").get();
    const ch10 = await db.prepare("SELECT id FROM chapters WHERE title LIKE '%Chương 10%' LIMIT 1").get();

    // 2. Gán các bài giảng hiện có vào các chương tương ứng nếu chưa có chapter_id
    if (ch3) {
      await db.prepare(`UPDATE lessons SET chapter_id = ?, order_index = 1 WHERE (id = 1 OR title LIKE '%Rút gọn%') AND (chapter_id IS NULL OR chapter_id = 0)`).run(ch3.id);
    }
    if (ch6) {
      await db.prepare(`UPDATE lessons SET chapter_id = ?, order_index = 1 WHERE (id = 2 OR title LIKE '%Vi-ét%') AND (chapter_id IS NULL OR chapter_id = 0 OR chapter_id = ${ch2 ? ch2.id : 0})`).run(ch6.id);
    }
    if (ch2) {
      await db.prepare(`UPDATE lessons SET chapter_id = ?, order_index = 1 WHERE (id = 4 OR title LIKE '%Cô-si%') AND (chapter_id IS NULL OR chapter_id = 0)`).run(ch2.id);
    }
    if (ch9) {
      await db.prepare(`UPDATE lessons SET chapter_id = ?, order_index = 1 WHERE (id = 3 OR title LIKE '%Tứ giác nội tiếp%') AND (chapter_id IS NULL OR chapter_id = 0 OR chapter_id = ${ch5 ? ch5.id : 0})`).run(ch9.id);
    }

    // 3. Bổ sung bài giảng mẫu cho Chương 1 và Chương 4 nếu chưa có
    const insertLesson = db.prepare(`
      INSERT INTO lessons (title, category, summary, content, key_formulas, video_url, document_url, chapter_id, order_index, class_id, created_by)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?)
    `);

    if (ch1) {
      const hasCh1Lessons = (await db.prepare('SELECT COUNT(*) AS count FROM lessons WHERE chapter_id = ?').get(ch1.id))?.count || 0;
      if (hasCh1Lessons === 0) {
        await insertLesson.run(
          'Bài 1: Khái niệm hệ hai phương trình bậc nhất hai ẩn & Phương pháp giải (Cộng đại số & Thế)',
          'Đại số',
          'Dạng tổng quát của hệ phương trình bậc nhất 2 ẩn, định lý về số nghiệm và 2 phương pháp giải cốt lõi: phương pháp cộng đại số và phương pháp thế.',
          `### I. Khái niệm Hệ hai phương trình bậc nhất hai ẩn

Dạng tổng quát:
$$\\begin{cases} ax + by = c \\\\ a'x + b'y = c' \\end{cases} \\quad (a^2+b^2 \\ne 0, \\; a'^2+b'^2 \\ne 0)$$

1. **Số nghiệm của hệ phương trình:**
   - Hệ có nghiệm duy nhất $\\Leftrightarrow \\frac{a}{a'} \\ne \\frac{b}{b'}$.
   - Hệ vô nghiệm $\\Leftrightarrow \\frac{a}{a'} = \\frac{b}{b'} \\ne \\frac{c}{c'}$.
   - Hệ có vô số nghiệm $\\Leftrightarrow \\frac{a}{a'} = \\frac{b}{b'} = \\frac{c}{c'}$.

---

### II. Hai phương pháp giải cơ bản

1. **Phương pháp thế:**
   - Từ một phương trình của hệ, biểu diễn một ẩn theo ẩn kia (ví dụ rút $y = \\dots$ theo $x$).
   - Thế biểu thức vừa rút vào phương trình còn lại để được phương trình bậc nhất 1 ẩn.
   - Giải phương trình 1 ẩn rồi tìm nốt ẩn còn lại.

2. **Phương pháp cộng đại số:**
   - Nhân cả hai vế của mỗi phương trình với một số thích hợp để hệ số của cùng một ẩn bằng nhau hoặc đối nhau.
   - Trừ hoặc cộng từng vế hai phương trình để triệt tiêu một ẩn.
   - Giải phương trình 1 ẩn thu được.`,
          `1. Dạng tổng quát: $\\begin{cases} ax + by = c \\\\ a'x + b'y = c' \\end{cases}$
2. Nghiệm duy nhất: $\\frac{a}{a'} \\ne \\frac{b}{b'}$
3. Vô nghiệm: $\\frac{a}{a'} = \\frac{b}{b'} \\ne \\frac{c}{c'}$
4. Vô số nghiệm: $\\frac{a}{a'} = \\frac{b}{b'} = \\frac{c}{c'}$`,
          'https://drive.google.com/file/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs/preview',
          'https://docs.google.com/document/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms/edit',
          ch1.id,
          1,
          teacherId
        );

        await insertLesson.run(
          'Bài 2: Giải bài toán bằng cách lập hệ phương trình (Toán năng suất & Chuyển động)',
          'Đại số',
          'Phương pháp 3 bước lập hệ phương trình cho 2 dạng toán thường gặp nhất trong đề thi vào 10: toán năng suất chung-riêng và toán chuyển động cùng/ngược chiều.',
          `### I. Quy trình 3 bước giải bài toán bằng cách lập hệ phương trình

- **Bước 1: Lập hệ phương trình:**
  - Chọn 2 ẩn số phù hợp và đặt điều kiện thích hợp cho ẩn (đơn vị đo, số tự nhiên, số dương...).
  - Biểu diễn các đại lượng chưa biết theo ẩn và các đại lượng đã biết.
  - Lập 2 phương trình biểu thị mối quan hệ giữa các đại lượng.

- **Bước 2: Giải hệ phương trình vừa lập.**

- **Bước 3: Đối chiếu điều kiện và trả lời bài toán.**

---

### II. Các công thức then chốt

1. **Toán chuyển động:**
   $$\\text{Quãng đường } S = v \\cdot t, \\quad v = \\frac{S}{t}, \\quad t = \\frac{S}{v}$$
   - Chuyển động xuôi dòng: $v_{\\text{xuôi}} = v_{\\text{thực}} + v_{\\text{dòng nước}}$
   - Chuyển động ngược dòng: $v_{\\text{ngược}} = v_{\\text{thực}} - v_{\\text{dòng nước}}$

2. **Toán năng suất - làm chung làm riêng:**
   - Coi toàn bộ công việc hoàn thành là $1$ đơn vị.
   - Năng suất trong 1 ngày (hoặc 1 giờ) là $\\frac{1}{x}$ và $\\frac{1}{y}$.`,
          `1. $S = v \\cdot t$
2. $v_{\\text{xuôi}} = v_{\\text{thực}} + v_{\\text{nước}}$
3. $v_{\\text{ngược}} = v_{\\text{thực}} - v_{\\text{nước}}$
4. Năng suất 1 đơn vị thời gian: $\\frac{1}{x} + \\frac{1}{y} = \\frac{1}{t_{\\text{chung}}}$`,
          'https://drive.google.com/file/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs/preview',
          'https://docs.google.com/document/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms/edit',
          ch1.id,
          2,
          teacherId
        );
      }
    }

    if (ch4) {
      const hasCh4Lessons = (await db.prepare('SELECT COUNT(*) AS count FROM lessons WHERE chapter_id = ?').get(ch4.id))?.count || 0;
      if (hasCh4Lessons === 0) {
        await insertLesson.run(
          'Bài 1: Các hệ thức lượng trong tam giác vuông & Tỉ số lượng giác',
          'Hình học',
          'Hệ thống 5 công thức hệ thức lượng trong tam giác vuông cùng định nghĩa $\\sin, \\cos, \\tan, \\cot$ và các hệ thức lượng giác cơ bản.',
          `### I. Các hệ thức về cạnh và đường cao trong tam giác vuông

Cho tam giác $ABC$ vuông tại $A$, đường cao $AH$. Đặt $BC = a, AC = b, AB = c, AH = h, BH = c', CH = b'$.

1. $b^2 = a \\cdot b', \\quad c^2 = a \\cdot c'$ (Bình phương cạnh góc vuông bằng tích cạnh huyền với hình chiếu)
2. $h^2 = b' \\cdot c'$ (Bình phương đường cao bằng tích hai hình chiếu)
3. $b \\cdot c = a \\cdot h$ (Tích hai cạnh góc vuông bằng tích cạnh huyền với đường cao)
4. $\\frac{1}{h^2} = \\frac{1}{b^2} + \\frac{1}{c^2}$ (Nghịch đảo bình phương đường cao)
5. $a^2 = b^2 + c^2$ (Định lý Pythagore)

---

### II. Tỉ số lượng giác của góc nhọn $\\alpha$

- $\\sin \\alpha = \\frac{\\text{Đối}}{\\text{Huyền}}$
- $\\cos \\alpha = \\frac{\\text{Kề}}{\\text{Huyền}}$
- $\\tan \\alpha = \\frac{\\text{Đối}}{\\text{Kề}}$
- $\\cot \\alpha = \\frac{\\text{Kề}}{\\text{Đối}}$

**Các công thức lượng giác cơ bản:**
$$\\sin^2 \\alpha + \\cos^2 \\alpha = 1, \\quad \\tan \\alpha = \\frac{\\sin \\alpha}{\\cos \\alpha}, \\quad \\tan \\alpha \\cdot \\cot \\alpha = 1$$`,
          `1. $b^2 = a \\cdot b', \\; c^2 = a \\cdot c'$
2. $h^2 = b' \\cdot c'$
3. $b \\cdot c = a \\cdot h$
4. $\\frac{1}{h^2} = \\frac{1}{b^2} + \\frac{1}{c^2}$
5. $\\sin^2 \\alpha + \\cos^2 \\alpha = 1$`,
          'https://drive.google.com/file/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs/preview',
          'https://docs.google.com/document/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms/edit',
          ch4.id,
          1,
          teacherId
        );
      }
    }

  } catch (err) {
    console.warn('⚠️ Lỗi nạp chương và bài giảng:', err.message);
  }
}

/**
 * Nạp 4 chuyên đề bài giảng lý thuyết ôn thi vào 10 nếu chưa có
 */
async function seedSampleLessonsIfEmpty(db) {
  await seedSampleChaptersAndLessons(db);
}

/**
 * Khởi tạo dữ liệu mẫu ban đầu
 * TUYỆT ĐỐI KHÔNG XÓA DỮ LIỆU ĐANG CÓ
 */
async function seedDatabase(customDb) {
  const db = customDb || require('./db');

  // 1. Kiểm tra an toàn: Nếu đã có dữ liệu người dùng, KHÔNG XÓA mà chỉ bổ sung bài giảng nếu thiếu
  const userCount = (await db.prepare('SELECT COUNT(*) AS count FROM users').get())?.count || 0;
  if (userCount > 0) {
    console.log('🛡️ Hệ thống đã có dữ liệu người dùng. Giữ nguyên toàn bộ dữ liệu hiện tại.');
    await seedSampleLessonsIfEmpty(db);
    return;
  }

  console.log('🔄 Bắt đầu nạp dữ liệu mẫu ban đầu cho hệ thống...');

  const saltRounds = 10;
  const teacherPasswordHash = bcrypt.hashSync('123456', saltRounds);
  const studentPasswordHash = bcrypt.hashSync('123456', saltRounds);

  const insertUser = db.prepare(`
    INSERT INTO users (username, password_hash, full_name, role, status, must_change_password)
    VALUES (?, ?, ?, ?, ?, ?)
  `);

  const insertClass = db.prepare(`
    INSERT INTO classes (name, code, description, created_by)
    VALUES (?, ?, ?, ?)
  `);

  const insertClassMember = db.prepare(`
    INSERT INTO class_members (class_id, student_id)
    VALUES (?, ?)
  `);

  const insertAssignment = db.prepare(`
    INSERT INTO assignments (title, content, max_score, time_limit_minutes, due_date, allow_resubmit, created_by)
    VALUES (?, ?, ?, ?, ?, ?, ?)
  `);

  const insertAssignmentTarget = db.prepare(`
    INSERT INTO assignment_targets (assignment_id, target_type, target_id, custom_content)
    VALUES (?, ?, ?, ?)
  `);

  const insertRubric = db.prepare(`
    INSERT INTO rubrics (assignment_id, criteria_name, description, max_score, order_index)
    VALUES (?, ?, ?, ?, ?)
  `);

  const insertAuditLog = db.prepare(`
    INSERT INTO audit_logs (user_id, action, target_type, target_id, ip_address, details)
    VALUES (?, ?, ?, ?, ?, ?)
  `);

  const runSeed = db.transaction(async () => {
    // 1. Giáo viên Toán
    await insertUser.run('giaovien', teacherPasswordHash, 'Thầy Nguyễn Văn Toán', 'teacher', 'active', 0);
    const teacher = await db.prepare('SELECT id FROM users WHERE username = ?').get('giaovien');

    // 2. Đúng 3 học sinh: Giáp, Dũng, Huy
    await insertUser.run('nguyenminhgiap123', studentPasswordHash, 'Nguyễn Minh Giáp', 'student', 'active', 0);
    await insertUser.run('nguyentiendung123', studentPasswordHash, 'Nguyễn Tiến Dũng', 'student', 'active', 0);
    await insertUser.run('dinhquanghuy123', studentPasswordHash, 'Đinh Quang Huy', 'student', 'active', 0);

    const studentGiap = await db.prepare('SELECT id FROM users WHERE username = ?').get('nguyenminhgiap123');
    const studentDung = await db.prepare('SELECT id FROM users WHERE username = ?').get('nguyentiendung123');
    const studentHuy = await db.prepare('SELECT id FROM users WHERE username = ?').get('dinhquanghuy123');

    // 3. Lớp học mẫu
    const classRes = await insertClass.run(
      'Lớp 9A - Ôn thi vào 10',
      'LOP9A2026',
      'Lớp luyện thi môn Toán vào lớp 10 THPT công lập',
      teacher.id
    );
    const classId = classRes.lastInsertRowid;

    // Thêm cả 3 học sinh vào lớp 9A
    await insertClassMember.run(classId, studentGiap.id);
    await insertClassMember.run(classId, studentDung.id);
    await insertClassMember.run(classId, studentHuy.id);

    // 4. Đề thi Toán chia theo từng câu hỏi
    const questions1 = [
      {
        id: 'q1',
        title: 'Câu 1 (2.0 điểm): Rút gọn biểu thức và tính giá trị',
        content: '<p>Cho hai biểu thức:</p><p>$$A = \\frac{\\sqrt{x} + 2}{\\sqrt{x} - 2}$$</p><p>$$B = \\frac{\\sqrt{x}}{\\sqrt{x} + 2} + \\frac{4\\sqrt{x}}{x - 4}$$ với $x \\ge 0, x \\ne 4$.</p><ol type="a"><li>Tính giá trị của biểu thức $A$ khi $x = 9$.</li><li>Rút gọn biểu thức $B$.</li><li>Tìm các giá trị nguyên của $x$ để $P = A \\cdot B$ nhận giá trị nguyên.</li></ol>',
        score: 2.0
      },
      {
        id: 'q2',
        title: 'Câu 2 (2.0 điểm): Giải bài toán bằng cách lập phương trình hoặc hệ phương trình',
        content: '<p>Một xưởng may theo kế hoạch phải may 1000 bộ quần áo trong một thời gian quy định. Nhờ cải tiến kỹ thuật, mỗi ngày xưởng đã may thêm được 10 bộ quần áo so với kế hoạch. Do đó xưởng đã hoàn thành trước kế hoạch 5 ngày. Hỏi theo kế hoạch, mỗi ngày xưởng phải may bao nhiêu bộ quần áo?</p>',
        score: 2.0
      },
      {
        id: 'q3',
        title: 'Câu 3 (2.0 điểm): Hệ phương trình & Phương trình bậc hai Vi-ét',
        content: '<ol><li>Giải hệ phương trình:<br>$$\\begin{cases} 2(x+y) + \\sqrt{x-1} = 7 \\\\ 3(x+y) - 2\\sqrt{x-1} = 7 \\end{cases}$$</li><li>Cho phương trình: $x^2 - 2(m-1)x + 2m - 5 = 0$ ($m$ là tham số). Tìm $m$ để phương trình có hai nghiệm phân biệt $x_1, x_2$ thỏa mãn: $$x_1^2 + x_2^2 + 2x_1x_2 = 16$$</li></ol>',
        score: 2.0
      },
      {
        id: 'q4',
        title: 'Câu 4 (3.5 điểm): Hình học tổng hợp (Đường tròn & Tứ giác nội tiếp)',
        content: '<p>Cho tam giác nhọn $ABC$ ($AB < AC$) nội tiếp đường tròn $(O)$. Hai đường cao $BE$ và $CF$ cắt nhau tại trực tâm $H$.</p><ol type="a"><li>Chứng minh tứ giác $AEHF$ và tứ giác $BCEF$ nội tiếp đường tròn.</li><li>Kẻ đường kính $AK$ của đường tròn $(O)$. Chứng minh tam giác $ABK$ đồng dạng với tam giác $AFC$ và tứ giác $BHCK$ là hình bình hành.</li><li>Gọi $M$ là trung điểm của $BC$. Chứng minh $H, M, K$ thẳng hàng và $AH = 2OM$.</li></ol>',
        score: 3.5
      },
      {
        id: 'q5',
        title: 'Câu 5 (0.5 điểm): Bất đẳng thức & Giá trị nhỏ nhất (Câu phân loại)',
        content: '<p>Cho các số thực dương $a, b, c$ thỏa mãn điều kiện $a + b + c \\le 3$.</p><p>Tìm giá trị nhỏ nhất của biểu thức:</p><p>$$P = \\frac{1}{a^2 + b^2 + c^2} + \\frac{2026}{ab + bc + ca}$$</p>',
        score: 0.5
      }
    ];

    const dueDate1 = new Date();
    dueDate1.setDate(dueDate1.getDate() + 7);

    const res1 = await insertAssignment.run(
      'Đề thi thử Toán vào 10 - Lần 1 (Đại số & Hình học)',
      JSON.stringify(questions1),
      10.0,
      120,
      dueDate1.toISOString(),
      0,
      teacher.id
    );
    const assign1Id = res1.lastInsertRowid;
    await insertAssignmentTarget.run(assign1Id, 'class', classId, null);

    for (let idx = 0; idx < questions1.length; idx++) {
      const q = questions1[idx];
      await insertRubric.run(assign1Id, q.title, `Chấm điểm chi tiết ${q.title}`, q.score, idx + 1);
    }

    await insertAuditLog.run(
      teacher.id,
      'SEED_DATABASE_QUESTIONS',
      'system',
      null,
      '127.0.0.1',
      JSON.stringify({ message: 'Khởi tạo dữ liệu bài tập dạng từng câu hỏi thành công' })
    );
  });

  await runSeed();

  // Nạp 4 bài giảng lý thuyết mẫu
  await seedSampleLessonsIfEmpty(db);

  console.log('✅ Nạp dữ liệu mẫu ban đầu thành công!');
}

if (require.main === module) {
  const db = require('./db');
  db.ready().then(() => seedDatabase(db)).catch(err => {
    console.error(err);
    process.exit(1);
  });
}

module.exports = seedDatabase;
