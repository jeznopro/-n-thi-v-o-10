const fs = require('fs');
const path = require('path');

const CATALOG_PATH = path.join(__dirname, '../data/theory_slides_catalog.json');

const STANDARD_CHAPTERS = [
  {
    order_index: 1,
    title: 'Chương 1: Phương trình và hệ phương trình bậc nhất hai ẩn',
    description: 'Phương trình bậc nhất hai ẩn, hệ hai phương trình bậc nhất hai ẩn, các phương pháp giải hệ và giải bài toán bằng cách lập hệ phương trình.'
  },
  {
    order_index: 2,
    title: 'Chương 2: Phương trình và bất phương trình bậc nhất 1 ẩn',
    description: 'Bất đẳng thức, bất phương trình bậc nhất một ẩn và các bài toán bất đẳng thức ôn thi vào 10.'
  },
  {
    order_index: 3,
    title: 'Chương 3: Căn bậc hai và căn bậc ba',
    description: 'Căn bậc hai, căn bậc ba, các phép tính biến đổi căn thức và kỹ thuật rút gọn biểu thức chứa căn bậc hai.'
  },
  {
    order_index: 4,
    title: 'Chương 4: Hệ thức lượng trong tam giác',
    description: 'Một số hệ thức về cạnh và đường cao trong tam giác vuông, tỉ số lượng giác góc nhọn và ứng dụng thực tế giải tam giác.'
  },
  {
    order_index: 5,
    title: 'Chương 5: Đường tròn',
    description: 'Sự xác định của đường tròn, tính chất đối xứng, vị trí tương đối và tiếp tuyến của đường tròn.'
  },
  {
    order_index: 6,
    title: 'Chương 6: Hàm số y = ax² (a ≠ 0). Phương trình bậc hai một ẩn',
    description: 'Hàm số y = ax² (a ≠ 0), đồ thị Parabol, phương trình bậc hai một ẩn, công thức nghiệm và định lý Vi-ét ứng dụng ôn thi vào 10.'
  },
  {
    order_index: 7,
    title: 'Chương 7: Tần số và tần số tương đối',
    description: 'Bảng tần số, bảng tần số tương đối, biểu đồ tần số tương đối, biểu đồ đoạn thẳng và biểu đồ hình quạt tròn biểu diễn mẫu số liệu.'
  },
  {
    order_index: 8,
    title: 'Chương 8: Xác suất của biến cố trong một số mô hình xác suất đơn giản',
    description: 'Không gian mẫu, biến cố ngẫu nhiên, xác suất của biến cố trong một số mô hình xác suất đơn giản (tung đồng xu, xúc xắc, rút thẻ...).'
  },
  {
    order_index: 9,
    title: 'Chương 9: Đường tròn ngoại tiếp và đường tròn nội tiếp',
    description: 'Đường tròn ngoại tiếp và nội tiếp tam giác, tứ giác nội tiếp đường tròn, đa giác đều và các bài toán hình học ôn thi vào 10.'
  },
  {
    order_index: 10,
    title: 'Chương 10: Một số hình khối trong thực tiễn',
    description: 'Hình trụ, hình nón, hình cầu, công thức tính diện tích xung quanh, diện tích toàn phần, thể tích và các bài toán thực tế.'
  },
  {
    order_index: 11,
    title: 'Chuyên đề: Ôn tập Giữa học kỳ 1 (Đại số & Hình học)',
    description: 'Tổng hợp kiến thức trọng tâm giữa học kỳ 1: Rút gọn biểu thức chứa căn, hệ hai phương trình bậc nhất hai ẩn, giải bài toán bằng cách lập hệ phương trình và các hệ thức lượng trong tam giác vuông.'
  },
  {
    order_index: 12,
    title: 'Chuyên đề: Ôn tập Cuối học kỳ 1 (Tổng ôn toàn diện HK1)',
    description: 'Tổng ôn toàn diện toàn bộ học kỳ 1: Phương trình & BPT bậc nhất 1 ẩn, bất đẳng thức Cô-si, sự xác định đường tròn, tính chất tiếp tuyến và các dạng toán ôn thi học kỳ 1 có đáp án chi tiết.'
  },
  {
    order_index: 13,
    title: 'Chuyên đề: Ôn tập Giữa học kỳ 2 (Phương trình bậc hai & Xác suất Thống kê)',
    description: 'Trọng tâm giữa học kỳ 2: Hàm số y = ax² và đồ thị Parabol, sự tương giao (d) và (P), định lý Vi-ét ứng dụng, bảng tần số - biểu đồ thống kê và xác suất của biến cố đơn giản.'
  },
  {
    order_index: 14,
    title: 'Chuyên đề: Ôn tập Cuối học kỳ 2 & Luyện đề tuyển sinh vào 10',
    description: 'Tổng ôn tập toàn bộ kiến thức Toán 9 cả năm: Tứ giác nội tiếp, các bài toán hình khối trong thực tiễn (trụ, nón, cầu), kỹ thuật chứng minh hình học 9 và bộ đề thi thử vào 10 cấu trúc chuẩn.'
  }
];

/**
 * Đồng bộ không ghi đè (chỉ bổ sung phần còn thiếu) 14 chương chuẩn và các bài giảng Slide HTML lý thuyết.
 */
async function syncTheorySlides(db) {
  try {
    if (!fs.existsSync(CATALOG_PATH)) return { insertedChapters: 0, insertedLessons: 0 };
    const teacher = await db.prepare("SELECT id FROM users WHERE role = 'teacher' ORDER BY id ASC LIMIT 1").get();
    if (!teacher) return { insertedChapters: 0, insertedLessons: 0 };

    const catalog = JSON.parse(fs.readFileSync(CATALOG_PATH, 'utf8'));
    if (!Array.isArray(catalog) || catalog.length === 0) {
      return { insertedChapters: 0, insertedLessons: 0 };
    }

    let insertedChapters = 0;
    let insertedLessons = 0;

    const getChapterByOrder = db.prepare('SELECT id FROM chapters WHERE order_index = ? LIMIT 1');
    const getChapterByTitle = db.prepare('SELECT id FROM chapters WHERE title = ? LIMIT 1');
    const insertChapter = db.prepare(`
      INSERT INTO chapters (title, description, order_index, class_id, created_by)
      VALUES (?, ?, ?, NULL, ?)
    `);

    const chapterMap = new Map();
    for (const ch of STANDARD_CHAPTERS) {
      let row = (await getChapterByOrder.get(ch.order_index)) || (await getChapterByTitle.get(ch.title));
      if (!row) {
        const res = await insertChapter.run(ch.title, ch.description, ch.order_index, teacher.id);
        row = { id: res.lastInsertRowid };
        insertedChapters += 1;
      }
      chapterMap.set(ch.order_index, row.id);
    }

    const findExistingSlide = db.prepare('SELECT id FROM lessons WHERE html_filename = ? LIMIT 1');
    const insertLesson = db.prepare(`
      INSERT INTO lessons (title, category, summary, content, key_formulas, video_url, document_url, html_content, html_filename, chapter_id, order_index, class_id, created_by)
      VALUES (?, ?, ?, ?, ?, NULL, NULL, NULL, ?, ?, ?, NULL, ?)
    `);

    const runSync = db.transaction(async () => {
      for (const item of catalog) {
        if (!item.html_filename || !item.chapter_order) continue;
        const chapterId = chapterMap.get(Number(item.chapter_order));
        if (!chapterId) continue;

        const existing = await findExistingSlide.get(item.html_filename);
        if (existing) continue;

        await insertLesson.run(
          item.title,
          item.category || 'Đại số',
          item.summary || '',
          item.content || 'Bài giảng Slide Lý thuyết tương tác.',
          item.key_formulas || '',
          item.html_filename,
          chapterId,
          Number(item.order_index || 1),
          teacher.id
        );
        insertedLessons += 1;
      }
    });

    await runSync();
    if (insertedChapters > 0 || insertedLessons > 0) {
      console.log(`📚 Đã đồng bộ Slide Lý thuyết: +${insertedChapters} chương mới, +${insertedLessons} bài slide.`);
    }
    return { insertedChapters, insertedLessons };
  } catch (err) {
    console.warn('⚠️ Lỗi đồng bộ Slide Lý thuyết:', err.message);
    return { insertedChapters: 0, insertedLessons: 0 };
  }
}

module.exports = syncTheorySlides;
