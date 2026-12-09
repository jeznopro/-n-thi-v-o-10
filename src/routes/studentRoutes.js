const express = require('express');
const router = express.Router();
const teacherController = require('../controllers/teacherController');
const { authenticate, requireTeacher } = require('../middlewares/auth');
const upload = require('../middlewares/upload');

// Toàn bộ route quản lý học sinh yêu cầu quyền Giáo viên
router.use(authenticate, requireTeacher);

// Tải file mẫu, Xuất CSV & Import danh sách học sinh
router.get('/template/download', teacherController.downloadImportTemplate);
router.get('/export/csv', teacherController.exportStudentsCsv);
router.post('/import', upload.single('file'), teacherController.importStudents);

router.get('/', teacherController.getStudents);
router.get('/:id/detail', teacherController.getStudentDetail);
router.post('/', teacherController.createStudent);
router.put('/:id', teacherController.updateStudent);
router.patch('/:id/toggle-lock', teacherController.toggleLockStudent);
router.post('/:id/reset-password', teacherController.resetStudentPassword);
router.delete('/:id', teacherController.deleteStudent);

module.exports = router;
