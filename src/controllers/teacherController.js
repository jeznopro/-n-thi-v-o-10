const bcrypt = require('bcryptjs');
const db = require('../database/db');
const { logAction } = require('../utils/logger');
const { parseStudentsFromExcel, generateStudentImportTemplate } = require('../utils/excelHelper');
const { ensureUserProfileColumns } = require('./authController');
const fs = require('fs');

function cleanOptField(val, maxLen = 150) {
  if (val === undefined || val === null) return null;
  const s = String(val).trim();
  return s ? s.slice(0, maxLen) : null;
}

/**
 * Thống kê tổng quan cho màn hình Dashboard Giáo viên
 */
async function getDashboardStats(req, res, next) {
  try {
    const totalStudents = (await db.prepare("SELECT COUNT(*) AS count FROM users WHERE role = 'student'").get()).count;
    const totalClasses = (await db.prepare("SELECT COUNT(*) AS count FROM classes").get()).count;
    const totalAssignments = (await db.prepare("SELECT COUNT(*) AS count FROM assignments").get()).count;
    const pendingGrading = (await db.prepare("SELECT COUNT(*) AS count FROM submissions WHERE status = 'submitted'").get()).count;

    let pendingBookReviews = 0;
    let totalBookSubmissions = 0;
    try {
      const bStat = await db.prepare(`
        SELECT COUNT(*) AS total,
               COUNT(CASE WHEN teacher_reviewed_at IS NULL THEN 1 END) AS pending
        FROM book_submissions
      `).get();
      totalBookSubmissions = Number(bStat?.total || 0);
      pendingBookReviews = Number(bStat?.pending || 0);
    } catch (e) {}

    // Lấy 5 hoạt động gần nhất
    const recentLogs = await db.prepare(`
      SELECT al.*, u.full_name, u.username
      FROM audit_logs al
      LEFT JOIN users u ON al.user_id = u.id
      ORDER BY al.created_at DESC LIMIT 5
    `).all();

    return res.json({
      success: true,
      stats: {
        totalStudents,
        totalClasses,
        totalAssignments,
        pendingGrading,
        pendingBookReviews,
        totalBookSubmissions
      },
      recentLogs
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Lấy danh sách toàn bộ học sinh (kèm hồ sơ liên hệ & tiến độ học tập liên thông 2 web)
 */
async function getStudents(req, res, next) {
  try {
    await ensureUserProfileColumns();
    const { search, class_id, status } = req.query;

    let query = `
      SELECT u.id, u.username, u.full_name, u.status, u.created_at,
             u.phone, u.school, u.birth_year, u.parent_name, u.parent_phone,
             u.target_school, u.notes,
             c.id AS class_id, c.name AS class_name, c.code AS class_code
      FROM users u
      LEFT JOIN class_members cm ON u.id = cm.student_id
      LEFT JOIN classes c ON cm.class_id = c.id
      WHERE u.role = 'student'
    `;
    const params = [];

    if (class_id === 'unassigned') {
      query += ` AND cm.class_id IS NULL`;
    } else if (class_id) {
      query += ` AND cm.class_id = ?`;
      params.push(class_id);
    }

    if (status === 'active' || status === 'locked') {
      query += ` AND u.status = ?`;
      params.push(status);
    }

    if (search) {
      query += ` AND (
        u.full_name LIKE ? OR u.username LIKE ? OR
        IFNULL(u.phone, '') LIKE ? OR IFNULL(u.parent_name, '') LIKE ? OR
        IFNULL(u.parent_phone, '') LIKE ? OR IFNULL(u.school, '') LIKE ? OR
        IFNULL(u.target_school, '') LIKE ?
      )`;
      const like = `%${search}%`;
      params.push(like, like, like, like, like, like, like);
    }

    query += ` ORDER BY u.id DESC`;

    const students = await db.prepare(query).all(...params);

    // Thống kê tổng quan toàn bộ học sinh (không phụ thuộc filter)
    const allCounts = await db.prepare(`
      SELECT
        COUNT(DISTINCT u.id) AS total,
        COUNT(DISTINCT CASE WHEN u.status = 'active' THEN u.id END) AS active,
        COUNT(DISTINCT CASE WHEN u.status = 'locked' THEN u.id END) AS locked,
        COUNT(DISTINCT CASE WHEN cm.class_id IS NULL THEN u.id END) AS unassigned
      FROM users u
      LEFT JOIN class_members cm ON u.id = cm.student_id
      WHERE u.role = 'student'
    `).get();

    // Tổng hợp thống kê bài tập tự luận theo student_id
    const assignMap = new Map();
    try {
      const aRows = await db.prepare(`
        SELECT s.student_id,
               COUNT(CASE WHEN s.status IN ('submitted', 'graded') THEN 1 END) AS submitted_cnt,
               COUNT(CASE WHEN s.status = 'graded' AND g.total_score IS NOT NULL THEN 1 END) AS graded_cnt,
               AVG(CASE WHEN s.status = 'graded' AND g.total_score IS NOT NULL THEN g.total_score END) AS avg_score
        FROM submissions s
        LEFT JOIN grades g ON g.submission_id = s.id
        GROUP BY s.student_id
      `).all();
      for (const r of aRows) {
        assignMap.set(Number(r.student_id), {
          submitted: Number(r.submitted_cnt || 0),
          graded: Number(r.graded_cnt || 0),
          avgScore: r.avg_score !== null && r.avg_score !== undefined ? Number(Number(r.avg_score).toFixed(2)) : null
        });
      }
    } catch (e) {}

    // Tổng hợp tiến độ Sách Tổng Ôn (Tập 1 & Tập 2) theo user_id
    const bookMap = new Map();
    try {
      const bpRows = await db.prepare(`
        SELECT user_id, exercise_id, completed_json
        FROM book_progress
      `).all();
      for (const r of bpRows) {
        const uid = Number(r.user_id);
        let arr = [];
        try { arr = JSON.parse(r.completed_json || '[]'); } catch (e) {}
        const cnt = Array.isArray(arr) ? arr.length : 0;
        if (!bookMap.has(uid)) bookMap.set(uid, { tap1: 0, tap2: 0, subs: 0 });
        const entry = bookMap.get(uid);
        const m = String(r.exercise_id || '').match(/^ex_(\d+)_/);
        if (m && Number(m[1]) >= 8) entry.tap2 += cnt;
        else entry.tap1 += cnt;
      }
      const bsRows = await db.prepare(`
        SELECT user_id, COUNT(*) AS cnt
        FROM book_submissions
        GROUP BY user_id
      `).all();
      for (const r of bsRows) {
        const uid = Number(r.user_id);
        if (!bookMap.has(uid)) bookMap.set(uid, { tap1: 0, tap2: 0, subs: 0 });
        bookMap.get(uid).subs = Number(r.cnt || 0);
      }
    } catch (e) {}

    // Lần đăng nhập gần nhất
    const loginMap = new Map();
    try {
      const lRows = await db.prepare(`
        SELECT user_id, MAX(created_at) AS last_login
        FROM audit_logs
        WHERE action IN ('LOGIN', 'SSO_LOGIN')
        GROUP BY user_id
      `).all();
      for (const r of lRows) {
        loginMap.set(Number(r.user_id), r.last_login);
      }
    } catch (e) {}

    const enriched = students.map(s => {
      const uid = Number(s.id);
      const aStat = assignMap.get(uid) || { submitted: 0, graded: 0, avgScore: null };
      const bStat = bookMap.get(uid) || { tap1: 0, tap2: 0, subs: 0 };
      return {
        ...s,
        assignment_submitted: aStat.submitted,
        assignment_graded: aStat.graded,
        assignment_avg_score: aStat.avgScore,
        book_tap1_completed: bStat.tap1,
        book_tap2_completed: bStat.tap2,
        book_completed_q: bStat.tap1 + bStat.tap2,
        book_submissions_count: bStat.subs,
        last_login_at: loginMap.get(uid) || null
      };
    });

    return res.json({
      success: true,
      students: enriched,
      summary: {
        total: Number(allCounts?.total || 0),
        active: Number(allCounts?.active || 0),
        locked: Number(allCounts?.locked || 0),
        unassigned: Number(allCounts?.unassigned || 0)
      }
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Lấy hồ sơ chi tiết 1 học sinh (Thông tin cá nhân, phụ huynh, kết quả bài tập & tiến độ Sách Tổng Ôn 9)
 */
async function getStudentDetail(req, res, next) {
  try {
    await ensureUserProfileColumns();
    const { id } = req.params;

    const student = await db.prepare(`
      SELECT u.id, u.username, u.full_name, u.status, u.created_at, u.updated_at,
             u.phone, u.school, u.birth_year, u.parent_name, u.parent_phone,
             u.target_school, u.notes,
             c.id AS class_id, c.name AS class_name, c.code AS class_code
      FROM users u
      LEFT JOIN class_members cm ON u.id = cm.student_id
      LEFT JOIN classes c ON cm.class_id = c.id
      WHERE u.id = ? AND u.role = 'student'
    `).get(id);

    if (!student) {
      return res.status(404).json({
        success: false,
        message: 'Không tìm thấy học sinh.'
      });
    }

    const submissions = await db.prepare(`
      SELECT s.id, s.assignment_id, s.status, g.total_score, s.submitted_at, g.graded_at,
             a.title AS assignment_title, a.max_score
      FROM submissions s
      JOIN assignments a ON a.id = s.assignment_id
      LEFT JOIN grades g ON g.submission_id = s.id
      WHERE s.student_id = ?
      ORDER BY s.submitted_at DESC
      LIMIT 20
    `).all(id);

    const submittedCount = submissions.filter(r => r.status === 'submitted' || r.status === 'graded').length;
    const gradedRows = submissions.filter(r => r.status === 'graded' && r.total_score !== null && r.total_score !== undefined);
    const avgScore = gradedRows.length > 0
      ? Number((gradedRows.reduce((acc, r) => acc + Number(r.total_score), 0) / gradedRows.length).toFixed(2))
      : null;

    let bookTap1 = 0;
    let bookTap2 = 0;
    let bookSubmissions = [];
    try {
      const bpRows = await db.prepare(`
        SELECT exercise_id, completed_json FROM book_progress WHERE user_id = ?
      `).all(id);
      for (const r of bpRows) {
        let arr = [];
        try { arr = JSON.parse(r.completed_json || '[]'); } catch (e) {}
        const cnt = Array.isArray(arr) ? arr.length : 0;
        const m = String(r.exercise_id || '').match(/^ex_(\d+)_/);
        if (m && Number(m[1]) >= 8) bookTap2 += cnt;
        else bookTap1 += cnt;
      }
      bookSubmissions = await db.prepare(`
        SELECT id, exercise_id, chapter_idx, exercise_title, auto_correct, auto_total,
               essay_answered, essay_count, teacher_score, teacher_feedback, submitted_at
        FROM book_submissions
        WHERE user_id = ?
        ORDER BY submitted_at DESC
        LIMIT 15
      `).all(id);
    } catch (e) {}

    let recentLogs = [];
    try {
      recentLogs = await db.prepare(`
        SELECT action, ip_address, created_at
        FROM audit_logs
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT 8
      `).all(id);
    } catch (e) {}

    return res.json({
      success: true,
      student,
      stats: {
        assignmentSubmitted: submittedCount,
        assignmentGraded: gradedRows.length,
        assignmentAvgScore: avgScore,
        bookTap1Completed: bookTap1,
        bookTap2Completed: bookTap2,
        bookTotalCompleted: bookTap1 + bookTap2,
        bookSubmissionsCount: bookSubmissions.length
      },
      submissions,
      bookSubmissions,
      recentLogs
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Xuất danh sách học sinh ra file CSV (UTF-8 BOM mở chuẩn Tiếng Việt trên Excel)
 */
async function exportStudentsCsv(req, res, next) {
  try {
    await ensureUserProfileColumns();
    const rows = await db.prepare(`
      SELECT u.id, u.username, u.full_name, u.status, u.phone, u.birth_year,
             u.school, u.parent_name, u.parent_phone, u.target_school, u.notes, u.created_at,
             c.name AS class_name, c.code AS class_code
      FROM users u
      LEFT JOIN class_members cm ON u.id = cm.student_id
      LEFT JOIN classes c ON cm.class_id = c.id
      WHERE u.role = 'student'
      ORDER BY IFNULL(c.name, 'ZZZ'), u.full_name ASC
    `).all();

    const csvEsc = (v) => {
      const s = String(v ?? '').replace(/"/g, '""');
      return `"${s}"`;
    };

    const headers = [
      'STT', 'Họ và tên', 'Tên đăng nhập', 'Lớp', 'Mã lớp', 'Trạng thái',
      'SĐT học sinh', 'Năm sinh', 'Trường THCS', 'Phụ huynh', 'SĐT phụ huynh',
      'Mục tiêu vào 10', 'Ghi chú giáo viên', 'Ngày tạo'
    ];
    const lines = [headers.map(csvEsc).join(',')];
    rows.forEach((r, idx) => {
      lines.push([
        idx + 1,
        r.full_name,
        r.username,
        r.class_name || 'Chưa xếp lớp',
        r.class_code || '',
        r.status === 'active' ? 'Hoạt động' : 'Đã khóa',
        r.phone || '',
        r.birth_year || '',
        r.school || '',
        r.parent_name || '',
        r.parent_phone || '',
        r.target_school || '',
        r.notes || '',
        r.created_at || ''
      ].map(csvEsc).join(','));
    });

    const csvContent = '\uFEFF' + lines.join('\r\n');
    res.setHeader('Content-Type', 'text/csv; charset=utf-8');
    res.setHeader('Content-Disposition', 'attachment; filename="Danh_sach_hoc_sinh_Toan9.csv"');
    return res.send(csvContent);
  } catch (error) {
    next(error);
  }
}

/**
 * Tạo một tài khoản học sinh mới
 */
async function createStudent(req, res, next) {
  try {
    await ensureUserProfileColumns();
    const {
      username, full_name, password, class_id,
      phone, school, birth_year, parent_name, parent_phone, target_school, notes
    } = req.body;
    const ip = req.ip || req.connection.remoteAddress || '127.0.0.1';

    if (!username || !full_name) {
      return res.status(400).json({
        success: false,
        message: 'Tên đăng nhập và Họ tên học sinh là bắt buộc.'
      });
    }

    const normUsername = username.trim().toLowerCase();
    const existing = await db.prepare('SELECT id FROM users WHERE username = ?').get(normUsername);
    if (existing) {
      return res.status(400).json({
        success: false,
        message: `Tên đăng nhập "${normUsername}" đã tồn tại trên hệ thống.`
      });
    }

    const rawPassword = password && password.trim() ? password.trim() : 'Hocsinh@123';
    const passwordHash = bcrypt.hashSync(rawPassword, 10);

    const result = await db.prepare(`
      INSERT INTO users (
        username, password_hash, full_name, role, status, must_change_password,
        phone, school, birth_year, parent_name, parent_phone, target_school, notes
      )
      VALUES (?, ?, ?, 'student', 'active', 0, ?, ?, ?, ?, ?, ?, ?)
    `).run(
      normUsername,
      passwordHash,
      full_name.trim(),
      cleanOptField(phone, 30),
      cleanOptField(school, 150),
      cleanOptField(birth_year, 20),
      cleanOptField(parent_name, 120),
      cleanOptField(parent_phone, 30),
      cleanOptField(target_school, 150),
      cleanOptField(notes, 500)
    );

    const studentId = result.lastInsertRowid;

    // Gán vào lớp nếu có chọn
    if (class_id) {
      await db.prepare(`
        INSERT OR IGNORE INTO class_members (class_id, student_id)
        VALUES (?, ?)
      `).run(class_id, studentId);
    }

    await logAction({
      userId: req.user.id,
      action: 'CREATE_STUDENT',
      targetType: 'users',
      targetId: studentId,
      ipAddress: ip,
      details: { username: normUsername, full_name, class_id }
    });

    return res.json({
      success: true,
      message: 'Tạo tài khoản học sinh thành công!',
      student: {
        id: studentId,
        username: normUsername,
        full_name: full_name.trim()
      }
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Cập nhật thông tin học sinh
 */
async function updateStudent(req, res, next) {
  try {
    await ensureUserProfileColumns();
    const { id } = req.params;
    const {
      username, full_name, class_id,
      phone, school, birth_year, parent_name, parent_phone, target_school, notes
    } = req.body;
    const ip = req.ip || req.connection.remoteAddress || '127.0.0.1';

    if (!full_name) {
      return res.status(400).json({
        success: false,
        message: 'Họ và tên học sinh không được để trống.'
      });
    }

    const currentStudent = await db.prepare("SELECT * FROM users WHERE id = ? AND role = 'student'").get(id);
    if (!currentStudent) {
      return res.status(404).json({
        success: false,
        message: 'Không tìm thấy học sinh.'
      });
    }

    let newUsername = currentStudent.username;
    if (username && username.trim()) {
      newUsername = username.trim().toLowerCase();
      // Kiểm tra xem tên đăng nhập mới có bị trùng với tài khoản khác không
      const existing = await db.prepare('SELECT id FROM users WHERE username = ? AND id != ?').get(newUsername, id);
      if (existing) {
        return res.status(400).json({
          success: false,
          message: `Tên đăng nhập "${newUsername}" đã được sử dụng bởi tài khoản khác.`
        });
      }
    }

    await db.prepare(`
      UPDATE users
      SET username = ?, full_name = ?,
          phone = ?, school = ?, birth_year = ?,
          parent_name = ?, parent_phone = ?, target_school = ?, notes = ?,
          updated_at = CURRENT_TIMESTAMP
      WHERE id = ? AND role = 'student'
    `).run(
      newUsername,
      full_name.trim(),
      phone !== undefined ? cleanOptField(phone, 30) : currentStudent.phone,
      school !== undefined ? cleanOptField(school, 150) : currentStudent.school,
      birth_year !== undefined ? cleanOptField(birth_year, 20) : currentStudent.birth_year,
      parent_name !== undefined ? cleanOptField(parent_name, 120) : currentStudent.parent_name,
      parent_phone !== undefined ? cleanOptField(parent_phone, 30) : currentStudent.parent_phone,
      target_school !== undefined ? cleanOptField(target_school, 150) : currentStudent.target_school,
      notes !== undefined ? cleanOptField(notes, 500) : currentStudent.notes,
      id
    );

    // Cập nhật lớp học
    if (class_id !== undefined) {
      await db.prepare('DELETE FROM class_members WHERE student_id = ?').run(id);
      if (class_id) {
        await db.prepare('INSERT INTO class_members (class_id, student_id) VALUES (?, ?)').run(class_id, id);
      }
    }

    await logAction({
      userId: req.user.id,
      action: 'UPDATE_STUDENT',
      targetType: 'users',
      targetId: id,
      ipAddress: ip,
      details: { username: newUsername, full_name, class_id }
    });

    return res.json({
      success: true,
      message: 'Cập nhật thông tin học sinh thành công!',
      student: {
        id,
        username: newUsername,
        full_name: full_name.trim()
      }
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Khóa hoặc mở khóa tài khoản học sinh
 */
async function toggleLockStudent(req, res, next) {
  try {
    const { id } = req.params;
    const ip = req.ip || req.connection.remoteAddress || '127.0.0.1';

    const student = await db.prepare("SELECT id, status, username FROM users WHERE id = ? AND role = 'student'").get(id);
    if (!student) {
      return res.status(404).json({
        success: false,
        message: 'Không tìm thấy học sinh.'
      });
    }

    const newStatus = student.status === 'active' ? 'locked' : 'active';
    await db.prepare('UPDATE users SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?').run(newStatus, id);

    await logAction({
      userId: req.user.id,
      action: newStatus === 'locked' ? 'LOCK_STUDENT' : 'UNLOCK_STUDENT',
      targetType: 'users',
      targetId: id,
      ipAddress: ip,
      details: { username: student.username, newStatus }
    });

    return res.json({
      success: true,
      message: newStatus === 'locked' ? 'Đã khóa tài khoản học sinh.' : 'Đã mở khóa tài khoản học sinh.',
      newStatus
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Đặt lại mật khẩu cho học sinh
 */
async function resetStudentPassword(req, res, next) {
  try {
    const { id } = req.params;
    const { new_password } = req.body;
    const ip = req.ip || req.connection.remoteAddress || '127.0.0.1';

    const defaultPwd = new_password && new_password.trim() ? new_password.trim() : 'Hocsinh@123';
    const passwordHash = bcrypt.hashSync(defaultPwd, 10);

    const result = await db.prepare(`
      UPDATE users SET password_hash = ?, updated_at = CURRENT_TIMESTAMP
      WHERE id = ? AND role = 'student'
    `).run(passwordHash, id);

    if (result.changes === 0) {
      return res.status(404).json({
        success: false,
        message: 'Không tìm thấy học sinh.'
      });
    }

    await logAction({
      userId: req.user.id,
      action: 'RESET_PASSWORD_STUDENT',
      targetType: 'users',
      targetId: id,
      ipAddress: ip
    });

    return res.json({
      success: true,
      message: `Đã đặt lại mật khẩu cho học sinh thành: "${defaultPwd}"`
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Xóa học sinh khỏi hệ thống
 */
async function deleteStudent(req, res, next) {
  try {
    const { id } = req.params;
    const ip = req.ip || req.connection.remoteAddress || '127.0.0.1';

    const result = await db.prepare("DELETE FROM users WHERE id = ? AND role = 'student'").run(id);
    if (result.changes === 0) {
      return res.status(404).json({
        success: false,
        message: 'Không tìm thấy học sinh.'
      });
    }

    await logAction({
      userId: req.user.id,
      action: 'DELETE_STUDENT',
      targetType: 'users',
      targetId: id,
      ipAddress: ip
    });

    return res.json({
      success: true,
      message: 'Đã xóa tài khoản học sinh thành công.'
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Tải file Excel mẫu import danh sách học sinh
 */
async function downloadImportTemplate(req, res, next) {
  try {
    const buffer = await generateStudentImportTemplate();
    res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
    res.setHeader('Content-Disposition', 'attachment; filename="Mau_Danh_Sach_Hoc_Sinh.xlsx"');
    return res.send(buffer);
  } catch (error) {
    next(error);
  }
}

/**
 * Import danh sách học sinh từ file Excel hoặc CSV
 */
async function importStudents(req, res, next) {
  try {
    if (!req.file) {
      return res.status(400).json({
        success: false,
        message: 'Vui lòng chọn tệp Excel hoặc CSV để tải lên.'
      });
    }

    const students = await parseStudentsFromExcel(req.file.buffer || req.file.path, req.file.originalname);

    // Xóa file tạm sau khi đọc xong
    if (req.file.path && fs.existsSync(req.file.path)) {
      fs.unlinkSync(req.file.path);
    }

    if (students.length === 0) {
      return res.status(400).json({
        success: false,
        message: 'File không chứa dòng dữ liệu học sinh hợp lệ nào.'
      });
    }

    await ensureUserProfileColumns();
    let successCount = 0;
    let updatedCount = 0;
    let skippedCount = 0;

    const insertUserStmt = db.prepare(`
      INSERT INTO users (
        username, password_hash, full_name, role, status, must_change_password,
        phone, school, birth_year, parent_name, parent_phone, target_school, notes
      )
      VALUES (?, ?, ?, 'student', 'active', 0, ?, ?, ?, ?, ?, ?, ?)
    `);

    const updateProfileStmt = db.prepare(`
      UPDATE users
      SET phone = COALESCE(?, phone),
          school = COALESCE(?, school),
          birth_year = COALESCE(?, birth_year),
          parent_name = COALESCE(?, parent_name),
          parent_phone = COALESCE(?, parent_phone),
          target_school = COALESCE(?, target_school),
          notes = COALESCE(?, notes),
          updated_at = CURRENT_TIMESTAMP
      WHERE id = ?
    `);

    const findClassStmt = db.prepare('SELECT id FROM classes WHERE code = ? OR name = ?');
    const insertMemberStmt = db.prepare('INSERT OR IGNORE INTO class_members (class_id, student_id) VALUES (?, ?)');

    const tx = db.transaction(async () => {
      for (const item of students) {
        const normUsername = item.username.trim().toLowerCase();
        const existing = await db.prepare('SELECT id FROM users WHERE username = ?').get(normUsername);

        const pPhone = cleanOptField(item.phone, 30);
        const pSchool = cleanOptField(item.school, 120);
        const pBirthYear = cleanOptField(item.birth_year, 10);
        const pParentName = cleanOptField(item.parent_name, 100);
        const pParentPhone = cleanOptField(item.parent_phone, 30);
        const pTargetSchool = cleanOptField(item.target_school, 120);
        const pNotes = cleanOptField(item.notes, 500);
        const hasAnyProfile = Boolean(pPhone || pSchool || pBirthYear || pParentName || pParentPhone || pTargetSchool || pNotes);

        let studentId = null;

        if (existing) {
          studentId = existing.id;
          if (hasAnyProfile) {
            await updateProfileStmt.run(
              pPhone, pSchool, pBirthYear, pParentName, pParentPhone, pTargetSchool, pNotes,
              studentId
            );
            updatedCount++;
          } else {
            skippedCount++;
          }
        } else {
          const rawPwd = item.password || 'Hocsinh@123';
          const pwdHash = bcrypt.hashSync(rawPwd, 10);
          const res = await insertUserStmt.run(
            normUsername, pwdHash, item.full_name,
            pPhone, pSchool, pBirthYear, pParentName, pParentPhone, pTargetSchool, pNotes
          );
          studentId = res.lastInsertRowid;
          successCount++;
        }

        // Nếu có mã lớp, gán vào lớp
        if (item.class_code && studentId) {
          const cls = await findClassStmt.get(item.class_code, item.class_code);
          if (cls) {
            await insertMemberStmt.run(cls.id, studentId);
          }
        }
      }
    });

    await tx();

    await logAction({
      userId: req.user.id,
      action: 'IMPORT_STUDENTS',
      targetType: 'users',
      ipAddress: req.ip,
      details: { total: students.length, added: successCount, updated: updatedCount, skipped: skippedCount }
    });

    return res.json({
      success: true,
      message: `Nhập dữ liệu hoàn tất: Thêm mới ${successCount} HS${updatedCount ? `, cập nhật hồ sơ ${updatedCount} HS` : ''}, bỏ qua ${skippedCount} tài khoản đã tồn tại.`,
      stats: { total: students.length, added: successCount, updated: updatedCount, skipped: skippedCount }
    });
  } catch (error) {
    if (req.file && req.file.path && fs.existsSync(req.file.path)) {
      fs.unlinkSync(req.file.path);
    }
    next(error);
  }
}

/**
 * Quản lý Lớp học: Lấy danh sách lớp
 */
async function getClasses(req, res, next) {
  try {
    const classes = await db.prepare(`
      SELECT c.*, COUNT(cm.student_id) AS student_count
      FROM classes c
      LEFT JOIN class_members cm ON c.id = cm.class_id
      GROUP BY c.id
      ORDER BY c.name ASC
    `).all();

    return res.json({
      success: true,
      classes
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Quản lý Lớp học: Tạo lớp mới
 */
async function createClass(req, res, next) {
  try {
    const { name, code, description } = req.body;
    const ip = req.ip || req.connection.remoteAddress || '127.0.0.1';

    if (!name || !code) {
      return res.status(400).json({
        success: false,
        message: 'Tên lớp và Mã lớp không được để trống.'
      });
    }

    const normCode = code.trim().toUpperCase();
    const existing = await db.prepare('SELECT id FROM classes WHERE code = ?').get(normCode);
    if (existing) {
      return res.status(400).json({
        success: false,
        message: `Mã lớp "${normCode}" đã tồn tại.`
      });
    }

    const result = await db.prepare(`
      INSERT INTO classes (name, code, description, created_by)
      VALUES (?, ?, ?, ?)
    `).run(name.trim(), normCode, description ? description.trim() : null, req.user.id);

    await logAction({
      userId: req.user.id,
      action: 'CREATE_CLASS',
      targetType: 'classes',
      targetId: result.lastInsertRowid,
      ipAddress: ip,
      details: { name, code: normCode }
    });

    return res.json({
      success: true,
      message: 'Tạo lớp học mới thành công!',
      classId: result.lastInsertRowid
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Quản lý Lớp học: Sửa thông tin lớp
 */
async function updateClass(req, res, next) {
  try {
    const { id } = req.params;
    const { name, code, description } = req.body;

    if (!name) {
      return res.status(400).json({
        success: false,
        message: 'Tên lớp không được để trống.'
      });
    }

    const currentClass = await db.prepare('SELECT * FROM classes WHERE id = ?').get(id);
    if (!currentClass) {
      return res.status(404).json({
        success: false,
        message: 'Không tìm thấy lớp học.'
      });
    }

    let newCode = currentClass.code;
    if (code && code.trim()) {
      newCode = code.trim().toUpperCase();
      const existing = await db.prepare('SELECT id FROM classes WHERE code = ? AND id != ?').get(newCode, id);
      if (existing) {
        return res.status(400).json({
          success: false,
          message: `Mã lớp "${newCode}" đã được sử dụng bởi lớp khác.`
        });
      }
    }

    await db.prepare(`
      UPDATE classes SET name = ?, code = ?, description = ?, updated_at = CURRENT_TIMESTAMP
      WHERE id = ?
    `).run(name.trim(), newCode, description !== undefined ? (description ? description.trim() : null) : currentClass.description, id);

    return res.json({
      success: true,
      message: 'Cập nhật thông tin lớp học thành công!'
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Quản lý Lớp học: Xóa lớp
 */
async function deleteClass(req, res, next) {
  try {
    const { id } = req.params;
    await db.prepare('DELETE FROM classes WHERE id = ?').run(id);

    return res.json({
      success: true,
      message: 'Đã xóa lớp học thành công.'
    });
  } catch (error) {
    next(error);
  }
}

module.exports = {
  getDashboardStats,
  getStudents,
  getStudentDetail,
  exportStudentsCsv,
  createStudent,
  updateStudent,
  toggleLockStudent,
  resetStudentPassword,
  deleteStudent,
  downloadImportTemplate,
  importStudents,
  getClasses,
  createClass,
  updateClass,
  deleteClass
};
