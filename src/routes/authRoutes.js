const express = require('express');
const router = express.Router();
const authController = require('../controllers/authController');
const { authenticate } = require('../middlewares/auth');
const { loginLimiter, checkLoginAttempts } = require('../middlewares/rateLimit');

// Đăng nhập (có bảo vệ chống dò mật khẩu)
router.post('/login', loginLimiter, checkLoginAttempts, authController.login);

// Đăng xuất
router.post('/logout', authenticate, authController.logout);

// Lấy thông tin tài khoản hiện tại
router.get('/me', authenticate, authController.getMe);

// Cập nhật hồ sơ cá nhân & xem thống kê học tập liên thông
router.put('/profile', authenticate, authController.updateProfile);
router.get('/my-summary', authenticate, authController.getMySummary);

// Đổi mật khẩu
router.post('/change-password', authenticate, authController.changePassword);

// Đăng nhập / Đăng xuất liên thông (Cross-site SSO với Web Sách Tổng Ôn Toán 9)
router.post('/sso-ticket', authenticate, authController.createSsoTicket);
router.get('/sso-exchange', authController.exchangeSsoTicket);
router.get('/sso-logout', authController.ssoLogout);

module.exports = router;
