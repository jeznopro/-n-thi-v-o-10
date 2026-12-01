const db = require('../database/db');

/**
 * Lấy toàn bộ tiến độ làm bài trên Sách Tổng Ôn của người dùng hiện tại
 */
function getProgress(req, res, next) {
  try {
    const bookId = (req.query.bookId || 'toan9_tap1').trim();
    const rows = db.prepare(`
      SELECT exercise_id, answers_json, completed_json, flagged_json, status, updated_at
      FROM book_progress
      WHERE user_id = ? AND book_id = ?
    `).all(req.user.id, bookId);

    const progress = {};
    for (const r of rows) {
      let answers = {};
      let completed = [];
      let flagged = [];
      try { answers = JSON.parse(r.answers_json || '{}'); } catch (e) {}
      try { completed = JSON.parse(r.completed_json || '[]'); } catch (e) {}
      try { flagged = JSON.parse(r.flagged_json || '[]'); } catch (e) {}
      progress[r.exercise_id] = {
        answers,
        completed,
        flagged,
        status: r.status || 'in_progress',
        updated_at: r.updated_at
      };
    }

    return res.json({
      success: true,
      bookId,
      progress
    });
  } catch (error) {
    next(error);
  }
}

/**
 * Lưu / cập nhật tiến độ làm bài của 1 bài tập trong Sách Tổng Ôn
 */
function saveExerciseProgress(req, res, next) {
  try {
    const exerciseId = (req.params.exerciseId || '').trim();
    if (!exerciseId || exerciseId.length > 100) {
      return res.status(400).json({
        success: false,
        message: 'Mã bài tập trong sách không hợp lệ.'
      });
    }

    const bookId = (req.body.bookId || 'toan9_tap1').trim();
    const answers = req.body.answers && typeof req.body.answers === 'object' ? req.body.answers : {};
    const completed = Array.isArray(req.body.completed) ? req.body.completed : [];
    const flagged = Array.isArray(req.body.flagged) ? req.body.flagged : [];
    const status = ['in_progress', 'completed'].includes(req.body.status) ? req.body.status : 'in_progress';
    const updatedAt = req.body.updated_at || new Date().toISOString();

    db.prepare(`
      INSERT INTO book_progress (user_id, book_id, exercise_id, answers_json, completed_json, flagged_json, status, updated_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
      ON CONFLICT(user_id, book_id, exercise_id)
      DO UPDATE SET
        answers_json = excluded.answers_json,
        completed_json = excluded.completed_json,
        flagged_json = excluded.flagged_json,
        status = excluded.status,
        updated_at = excluded.updated_at
    `).run(
      req.user.id,
      bookId,
      exerciseId,
      JSON.stringify(answers),
      JSON.stringify(completed),
      JSON.stringify(flagged),
      status,
      updatedAt
    );

    return res.json({
      success: true,
      exerciseId,
      updated_at: updatedAt
    });
  } catch (error) {
    next(error);
  }
}

module.exports = {
  getProgress,
  saveExerciseProgress
};
