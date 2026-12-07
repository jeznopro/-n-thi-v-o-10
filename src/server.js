const express = require('express');
const path = require('path');
const fs = require('fs');
const cookieParser = require('cookie-parser');
require('dotenv').config();

const db = require('./database/db');
const { apiLimiter } = require('./middlewares/rateLimit');
const errorHandler = require('./middlewares/errorHandler');

// Nhập các route
const authRoutes = require('./routes/authRoutes');
const studentRoutes = require('./routes/studentRoutes');
const classRoutes = require('./routes/classRoutes');
const assignmentRoutes = require('./routes/assignmentRoutes');
const submissionRoutes = require('./routes/submissionRoutes');
const gradingRoutes = require('./routes/gradingRoutes');
const auditRoutes = require('./routes/auditRoutes');
const aiRoutes = require('./routes/aiRoutes');
const lessonRoutes = require('./routes/lessonRoutes');
const chapterRoutes = require('./routes/chapterRoutes');
const systemRoutes = require('./routes/systemRoutes');
const parentRoutes = require('./routes/parentRoutes');
const bookRoutes = require('./routes/bookRoutes');

const app = express();
const PORT = process.env.PORT || 3000;
const { readStoredFile } = require('./services/fileStorageService');

// Tin cậy proxy (Vercel / Render) để lấy đúng req.ip cho rate-limit và audit log
app.set('trust proxy', 1);

// Đảm bảo thư mục lưu file upload tồn tại khi chạy local/VPS (tránh ghi đĩa read-only trên Vercel)
if (!process.env.VERCEL) {
  const uploadDirs = [
    path.join(__dirname, '../uploads/assignments'),
    path.join(__dirname, '../uploads/submissions')
  ];
  uploadDirs.forEach(dir => {
    try {
      if (!fs.existsSync(dir)) {
        fs.mkdirSync(dir, { recursive: true });
      }
    } catch (e) {}
  });
}

// Middleware cơ bản
app.use(express.json({ limit: '50mb' }));
app.use(express.urlencoded({ extended: true, limit: '50mb' }));
app.use(cookieParser());

// Đảm bảo CSDL (Turso hoặc SQLite cục bộ) đã khởi tạo schema & đồng bộ slide trước khi xử lý API/uploads
app.use(async (req, res, next) => {
  if (req.path.startsWith('/api') || req.path.startsWith('/uploads')) {
    try {
      await db.ready();
    } catch (err) {
      return next(err);
    }
  }
  next();
});

// Health check nhanh (hữu ích cho Vercel / Render / Uptime monitor)
app.get('/api/health', (req, res) => {
  res.json({
    ok: true,
    dbMode: db.isRemote ? 'turso' : 'local-sqlite',
    platform: process.env.VERCEL ? 'vercel' : 'node'
  });
});

// Áp dụng giới hạn tần suất request (chống DoS)
app.use('/api', apiLimiter);

// Phục vụ tệp tĩnh Frontend và Tệp upload (ưu tiên stored_files trong DB cho Vercel/Turso, fallback ổ đĩa)
app.use(express.static(path.join(__dirname, '../public')));
app.get('/uploads/:folder/:filename', async (req, res, next) => {
  try {
    const safeFolder = String(req.params.folder || '').replace(/[^a-zA-Z0-9_-]/g, '');
    const safeName = path.basename(String(req.params.filename || ''));
    const found = await readStoredFile(`/uploads/${safeFolder}/${safeName}`);
    if (found && found.buffer) {
      if (found.mimeType) res.setHeader('Content-Type', found.mimeType);
      res.setHeader('Cache-Control', 'public, max-age=31536000, immutable');
      return res.send(found.buffer);
    }
    next();
  } catch (err) {
    next(err);
  }
});
app.use('/uploads', express.static(path.join(__dirname, '../uploads')));

// Đăng ký các API Routes
app.use('/api/auth', authRoutes);
app.use('/api/students', studentRoutes);
app.use('/api/classes', classRoutes);
app.use('/api/assignments', assignmentRoutes);
app.use('/api/submissions', submissionRoutes);
app.use('/api/grading', gradingRoutes);
app.use('/api/teacher', auditRoutes);
app.use('/api/ai', aiRoutes);
app.use('/api/chapters', chapterRoutes);
app.use('/api/lessons', lessonRoutes);
app.use('/api/system', systemRoutes);
app.use('/api/parent', parentRoutes);
app.use('/api/book', bookRoutes);

// Route mặc định điều hướng trang chính
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, '../public/index.html'));
});

// Sách Tổng Ôn Toán 9 - Tập 1 đã tách sang web độc lập (dùng chung CSDL Turso)
const BOOK_WEB_URL = process.env.BOOK_WEB_URL || 'https://sach-tong-on-toan-9.vercel.app';
app.get('/sach-tong-on-9', (req, res) => {
  res.redirect(302, `${BOOK_WEB_URL}/`);
});
app.use('/book', (req, res) => {
  res.redirect(302, `${BOOK_WEB_URL}/`);
});
app.get('/teacher/book-submissions.html', (req, res) => {
  res.redirect(302, `${BOOK_WEB_URL}/teacher/book-submissions.html`);
});

// Route Focus OS — Quiet Academic Edition
app.get('/focus', (req, res) => {
  res.sendFile(path.join(__dirname, '../public/focus/index.html'));
});

// Bắt lỗi tập trung
app.use(errorHandler);

// Khởi chạy server nếu chạy trực tiếp
if (require.main === module) {
  app.listen(PORT, '0.0.0.0', () => {
    console.log('============================================================');
    console.log(`🚀 HỆ THỐNG LÀM BÀI TỰ LUẬN MÔN TOÁN THCS ĐANG CHẠY`);
    console.log(`📡 Địa chỉ máy tính:    http://localhost:${PORT}`);
    console.log(`🌐 Mạng nội bộ (LAN):  http://<IP_MÁY_BẠN>:${PORT}`);
    console.log('============================================================');
  });
}

module.exports = app;
