const express = require('express');
const router = express.Router();
const bookController = require('../controllers/bookController');
const { authenticate } = require('../middlewares/auth');

// Lấy toàn bộ tiến độ sách của người dùng đang đăng nhập
router.get('/progress', authenticate, bookController.getProgress);

// Lưu / cập nhật tiến độ làm bài 1 bài tập trong sách
router.put('/progress/:exerciseId', authenticate, bookController.saveExerciseProgress);

module.exports = router;
