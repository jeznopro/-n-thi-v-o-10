const db = require('../database/db');
const fs = require('fs');
const path = require('path');
const { logAction } = require('../utils/logger');

/**
 * Tải bản sao lưu toàn bộ dữ liệu hệ thống (JSON hoặc SQLite)
 */
async function downloadBackup(req, res, next) {
  try {
    const { format } = req.query;
    const dbPath = process.env.DB_PATH || path.join(__dirname, '../../data/database.sqlite');

    if (format === 'sqlite') {
      if (db.isRemote || !fs.existsSync(dbPath)) {
        return res.status(400).json({
          success: false,
          message: 'Hệ thống đang dùng CSDL đám mây Turso. Vui lòng chọn xuất sao lưu dạng JSON để tải về đầy đủ.'
        });
      }
      res.setHeader('Content-Disposition', `attachment; filename="database-backup-${Date.now()}.sqlite"`);
      res.setHeader('Content-Type', 'application/x-sqlite3');
      return res.sendFile(path.resolve(dbPath));
    }

    // Mặc định xuất dạng JSON đầy đủ mọi bảng
    const tables = [
      'users', 'classes', 'class_members', 'assignments',
      'assignment_targets', 'rubrics', 'submissions', 'grades',
      'chapters', 'lessons', 'book_progress', 'book_submissions', 'book_answer_overrides'
    ];

    const backupData = {
      version: '1.1',
      exported_at: new Date().toISOString(),
      system: 'Hệ thống Ôn thi vào 10 môn Toán',
      data: {}
    };

    for (const table of tables) {
      try {
        backupData.data[table] = await db.prepare(`SELECT * FROM ${table}`).all();
      } catch (e) {
        backupData.data[table] = [];
      }
    }

    await logAction({
      userId: req.user.id,
      action: 'EXPORT_BACKUP',
      targetType: 'system',
      targetId: null,
      ipAddress: req.ip,
      details: { format: 'json', tablesCount: tables.length }
    });

    const fileName = `backup-math10-${new Date().toISOString().slice(0, 10)}.json`;
    res.setHeader('Content-Disposition', `attachment; filename="${fileName}"`);
    res.setHeader('Content-Type', 'application/json');
    return res.send(JSON.stringify(backupData, null, 2));
  } catch (error) {
    next(error);
  }
}

/**
 * Khôi phục dữ liệu từ bản sao lưu JSON
 */
async function restoreBackup(req, res, next) {
  try {
    const backup = req.body;
    if (!backup || !backup.data) {
      return res.status(400).json({
        success: false,
        message: 'Dữ liệu sao lưu không đúng định dạng chuẩn.'
      });
    }

    const { data } = backup;
    const teacherId = req.user.id;

    const restoreTx = db.transaction(async () => {
      if (Array.isArray(data.users)) {
        const stmtUser = db.prepare(`
          INSERT OR REPLACE INTO users (id, username, password_hash, full_name, role, status, must_change_password)
          VALUES (?, ?, ?, ?, ?, ?, ?)
        `);
        for (const u of data.users) {
          await stmtUser.run(u.id, u.username, u.password_hash, u.full_name, u.role, u.status, u.must_change_password ?? 0);
        }
      }

      if (Array.isArray(data.classes)) {
        const stmtClass = db.prepare(`
          INSERT OR REPLACE INTO classes (id, name, code, description, created_by)
          VALUES (?, ?, ?, ?, ?)
        `);
        for (const c of data.classes) {
          await stmtClass.run(c.id, c.name, c.code, c.description ?? null, c.created_by ?? null);
        }
      }

      if (Array.isArray(data.class_members)) {
        const stmtMember = db.prepare(`
          INSERT OR REPLACE INTO class_members (id, class_id, student_id)
          VALUES (?, ?, ?)
        `);
        for (const m of data.class_members) {
          await stmtMember.run(m.id, m.class_id, m.student_id);
        }
      }

      if (Array.isArray(data.chapters)) {
        const stmtChapter = db.prepare(`
          INSERT OR REPLACE INTO chapters (id, title, description, order_index, class_id, created_by)
          VALUES (?, ?, ?, ?, ?, ?)
        `);
        for (const c of data.chapters) {
          await stmtChapter.run(c.id, c.title, c.description ?? null, c.order_index ?? 0, c.class_id ?? null, c.created_by ?? teacherId);
        }
      }

      if (Array.isArray(data.assignments)) {
        const stmtAssign = db.prepare(`
          INSERT OR REPLACE INTO assignments (id, title, content, max_score, time_limit_minutes, due_date, allow_resubmit, chapter_id, created_by)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        `);
        for (const a of data.assignments) {
          await stmtAssign.run(a.id, a.title, a.content, a.max_score ?? 10, a.time_limit_minutes ?? null, a.due_date ?? null, a.allow_resubmit ?? 0, a.chapter_id ?? null, a.created_by ?? teacherId);
        }
      }

      if (Array.isArray(data.assignment_targets)) {
        const stmtTarget = db.prepare(`
          INSERT OR REPLACE INTO assignment_targets (id, assignment_id, target_type, target_id, custom_content)
          VALUES (?, ?, ?, ?, ?)
        `);
        for (const t of data.assignment_targets) {
          await stmtTarget.run(t.id, t.assignment_id, t.target_type, t.target_id, t.custom_content ?? null);
        }
      }

      if (Array.isArray(data.rubrics)) {
        const stmtRubric = db.prepare(`
          INSERT OR REPLACE INTO rubrics (id, assignment_id, criteria_name, description, max_score, order_index)
          VALUES (?, ?, ?, ?, ?, ?)
        `);
        for (const r of data.rubrics) {
          await stmtRubric.run(r.id, r.assignment_id, r.criteria_name, r.description ?? null, r.max_score, r.order_index ?? 0);
        }
      }

      if (Array.isArray(data.submissions)) {
        const stmtSub = db.prepare(`
          INSERT OR REPLACE INTO submissions (id, assignment_id, student_id, content, word_count, status, started_at, submitted_at, is_late, attempt_number)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        `);
        for (const s of data.submissions) {
          await stmtSub.run(s.id, s.assignment_id, s.student_id, s.content ?? '', s.word_count ?? 0, s.status ?? 'draft', s.started_at ?? null, s.submitted_at ?? null, s.is_late ?? 0, s.attempt_number ?? 1);
        }
      }

      if (Array.isArray(data.grades)) {
        const stmtGrade = db.prepare(`
          INSERT OR REPLACE INTO grades (id, submission_id, teacher_id, total_score, feedback, rubric_breakdown)
          VALUES (?, ?, ?, ?, ?, ?)
        `);
        for (const g of data.grades) {
          await stmtGrade.run(g.id, g.submission_id, g.teacher_id ?? teacherId, g.total_score, g.feedback ?? null, g.rubric_breakdown ?? null);
        }
      }

      if (Array.isArray(data.lessons)) {
        const stmtLesson = db.prepare(`
          INSERT OR REPLACE INTO lessons (id, title, category, summary, content, key_formulas, video_url, document_url, html_content, html_filename, class_id, chapter_id, order_index, attachment_url, created_by)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        `);
        for (const l of data.lessons) {
          await stmtLesson.run(l.id, l.title, l.category ?? 'Đại số', l.summary ?? null, l.content ?? '', l.key_formulas ?? null, l.video_url ?? null, l.document_url ?? null, l.html_content ?? null, l.html_filename ?? null, l.class_id ?? null, l.chapter_id ?? null, l.order_index ?? 0, l.attachment_url ?? null, l.created_by ?? teacherId);
        }
      }

      if (Array.isArray(data.book_progress)) {
        const stmtBp = db.prepare(`
          INSERT OR REPLACE INTO book_progress (id, user_id, book_id, exercise_id, answers_json, completed_json, flagged_json, status, updated_at)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        `);
        for (const b of data.book_progress) {
          await stmtBp.run(b.id, b.user_id, b.book_id ?? 'toan9_tap1', b.exercise_id, b.answers_json ?? '{}', b.completed_json ?? '[]', b.flagged_json ?? '[]', b.status ?? 'in_progress', b.updated_at ?? null);
        }
      }

      if (Array.isArray(data.book_submissions)) {
        const stmtBs = db.prepare(`
          INSERT OR REPLACE INTO book_submissions (id, user_id, book_id, exercise_id, chapter_idx, exercise_title, answers_json, grading_json, auto_total, auto_correct, essay_count, essay_answered, teacher_score, teacher_feedback, teacher_reviewed_at, teacher_id, submitted_at, updated_at)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        `);
        for (const b of data.book_submissions) {
          await stmtBs.run(b.id, b.user_id, b.book_id ?? 'toan9_tap1', b.exercise_id, b.chapter_idx ?? 0, b.exercise_title ?? null, b.answers_json ?? '{}', b.grading_json ?? '{}', b.auto_total ?? 0, b.auto_correct ?? 0, b.essay_count ?? 0, b.essay_answered ?? 0, b.teacher_score ?? null, b.teacher_feedback ?? null, b.teacher_reviewed_at ?? null, b.teacher_id ?? null, b.submitted_at ?? null, b.updated_at ?? null);
        }
      }
    });

    await restoreTx();

    await logAction({
      userId: teacherId,
      action: 'RESTORE_BACKUP',
      targetType: 'system',
      targetId: null,
      ipAddress: req.ip,
      details: { message: 'Khôi phục toàn bộ CSDL từ file sao lưu thành công' }
    });

    return res.json({
      success: true,
      message: 'Khôi phục toàn bộ dữ liệu hệ thống thành công!'
    });
  } catch (error) {
    next(error);
  }
}

module.exports = {
  downloadBackup,
  restoreBackup
};
