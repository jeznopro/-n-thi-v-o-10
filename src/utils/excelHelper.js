const ExcelJS = require('exceljs');

function cellToStr(cell) {
  if (!cell || cell.value === null || cell.value === undefined) return '';
  const v = cell.value;
  if (typeof v === 'object') {
    if (v.text !== undefined) return String(v.text).trim();
    if (Array.isArray(v.richText)) return v.richText.map(r => r.text || '').join('').trim();
    if (v.result !== undefined) return String(v.result).trim();
  }
  return String(v).trim();
}

/**
 * Đọc danh sách học sinh từ file Excel hoặc CSV (hỗ trợ cả mẫu 4 cột cũ và mẫu 11 cột đầy đủ hồ sơ)
 * @param {string|Buffer} fileInput Đường dẫn file hoặc Buffer
 * @returns {Promise<Array<Object>>}
 */
async function parseStudentsFromExcel(fileInput, originalName = '') {
  const workbook = new ExcelJS.Workbook();
  const isCsv = (typeof fileInput === 'string' && fileInput.endsWith('.csv')) ||
    (originalName && originalName.toLowerCase().endsWith('.csv'));

  if (Buffer.isBuffer(fileInput)) {
    if (isCsv) {
      const { Readable } = require('stream');
      await workbook.csv.read(Readable.from([fileInput]));
    } else {
      await workbook.xlsx.load(fileInput);
    }
  } else if (isCsv) {
    await workbook.csv.readFile(fileInput);
  } else {
    await workbook.xlsx.readFile(fileInput);
  }

  const worksheet = workbook.worksheets[0];
  if (!worksheet) {
    throw new Error('File Excel không có sheet nào.');
  }

  const students = [];
  // Dòng 1 là tiêu đề:
  // 1: Họ và tên | 2: Tên đăng nhập | 3: Mật khẩu | 4: Mã lớp
  // 5: Năm sinh | 6: SĐT học sinh | 7: Trường THCS | 8: Mục tiêu cấp 3
  // 9: Họ tên phụ huynh | 10: SĐT phụ huynh | 11: Ghi chú
  worksheet.eachRow((row, rowNumber) => {
    if (rowNumber === 1) return; // Bỏ qua tiêu đề

    const fullName = cellToStr(row.getCell(1));
    const username = cellToStr(row.getCell(2));
    const password = cellToStr(row.getCell(3)) || 'Hocsinh@123';
    const classCode = cellToStr(row.getCell(4));
    const birthYear = cellToStr(row.getCell(5)) || null;
    const phone = cellToStr(row.getCell(6)) || null;
    const school = cellToStr(row.getCell(7)) || null;
    const targetSchool = cellToStr(row.getCell(8)) || null;
    const parentName = cellToStr(row.getCell(9)) || null;
    const parentPhone = cellToStr(row.getCell(10)) || null;
    const notes = cellToStr(row.getCell(11)) || null;

    if (fullName && username) {
      students.push({
        full_name: fullName,
        username: username.toLowerCase(),
        password,
        class_code: classCode,
        birth_year: birthYear,
        phone,
        school,
        target_school: targetSchool,
        parent_name: parentName,
        parent_phone: parentPhone,
        notes
      });
    }
  });

  return students;
}

/**
 * Tạo file mẫu Excel đầy đủ 11 cột (tương thích ngược với mẫu 4 cột cơ bản)
 * @returns {Promise<Buffer>}
 */
async function generateStudentImportTemplate() {
  const workbook = new ExcelJS.Workbook();
  const worksheet = workbook.addWorksheet('DanhSachHocSinh');

  worksheet.columns = [
    { header: 'Họ và tên (*)', key: 'full_name', width: 26 },
    { header: 'Tên đăng nhập (*)', key: 'username', width: 20 },
    { header: 'Mật khẩu (mặc định Hocsinh@123)', key: 'password', width: 28 },
    { header: 'Mã lớp (VD: TOAN9A)', key: 'class_code', width: 18 },
    { header: 'Năm sinh', key: 'birth_year', width: 12 },
    { header: 'SĐT học sinh', key: 'phone', width: 16 },
    { header: 'Trường THCS', key: 'school', width: 24 },
    { header: 'Mục tiêu trường cấp 3', key: 'target_school', width: 24 },
    { header: 'Họ tên phụ huynh', key: 'parent_name', width: 24 },
    { header: 'SĐT phụ huynh', key: 'parent_phone', width: 16 },
    { header: 'Ghi chú giáo viên', key: 'notes', width: 28 }
  ];

  // Dữ liệu mẫu minh họa
  worksheet.addRow({
    full_name: 'Trần Văn Bình',
    username: 'hs_tranvanb',
    password: 'Hocsinh@123',
    class_code: 'TOAN9A',
    birth_year: '2011',
    phone: '0912345678',
    school: 'THCS Chu Văn An',
    target_school: 'THPT Chu Văn An',
    parent_name: 'Trần Văn An',
    parent_phone: '0987654321',
    notes: 'Học tốt Đại số, cần ôn Hình tròn'
  });
  worksheet.addRow({
    full_name: 'Lê Thị Cúc',
    username: 'hs_lethic',
    password: 'Hocsinh@123',
    class_code: 'TOAN9A',
    birth_year: '2011',
    phone: '',
    school: 'THCS Nguyễn Trường Tộ',
    target_school: 'THPT Yên Hòa',
    parent_name: 'Nguyễn Thị Mai',
    parent_phone: '0901234567',
    notes: ''
  });
  worksheet.addRow({
    full_name: 'Phạm Văn Dũng',
    username: 'hs_phamvand',
    password: '',
    class_code: 'TOAN9A',
    birth_year: '',
    phone: '',
    school: '',
    target_school: '',
    parent_name: '',
    parent_phone: '',
    notes: ''
  });

  // Định dạng hàng tiêu đề
  worksheet.getRow(1).font = { bold: true, color: { argb: 'FFFFFFFF' } };
  worksheet.getRow(1).fill = {
    type: 'pattern',
    pattern: 'solid',
    fgColor: { argb: 'FF556B2F' }
  };
  worksheet.getRow(1).alignment = { vertical: 'middle', horizontal: 'center' };
  worksheet.getRow(1).height = 26;

  return await workbook.xlsx.writeBuffer();
}

/**
 * Xuất bảng điểm bài tập ra file Excel
 * @param {Object} data Dữ liệu bài tập, rubric và kết quả làm bài của học sinh
 * @returns {Promise<Buffer>}
 */
async function exportGradebookToExcel({ assignment, rubrics, submissions }) {
  const workbook = new ExcelJS.Workbook();
  workbook.creator = 'He Thong Tu Luan Toan THCS';
  workbook.created = new Date();

  const worksheet = workbook.addWorksheet('Bảng Điểm');

  // Tiêu đề lớn
  worksheet.mergeCells('A1', 'F1');
  const titleCell = worksheet.getCell('A1');
  titleCell.value = `DANH SÁCH BÀI NỘP VÀ NHẬN XÉT: ${assignment.title.toUpperCase()}`;
  titleCell.font = { name: 'Calibri', size: 16, bold: true, color: { argb: 'FF1E3A8A' } };
  titleCell.alignment = { horizontal: 'center', vertical: 'middle' };
  worksheet.getRow(1).height = 35;

  // Thông tin phụ
  worksheet.mergeCells('A2', 'F2');
  const infoCell = worksheet.getCell('A2');
  infoCell.value = `Hạn nộp: ${assignment.due_date} | Thời gian làm bài: ${assignment.time_limit_minutes ? assignment.time_limit_minutes + ' phút' : 'Không giới hạn'}`;
  infoCell.font = { italic: true, size: 11 };
  infoCell.alignment = { horizontal: 'center' };
  worksheet.getRow(2).height = 22;

  // Cấu hình các cột
  const columns = [
    { header: 'STT', key: 'stt', width: 8 },
    { header: 'Tên đăng nhập', key: 'username', width: 18 },
    { header: 'Họ và tên học sinh', key: 'full_name', width: 26 },
    { header: 'Lớp', key: 'class_name', width: 16 },
    { header: 'Trạng thái', key: 'status_text', width: 22 },
    { header: 'Thời gian nộp', key: 'submitted_at', width: 22 },
    { header: 'Nhận xét của Giáo viên', key: 'feedback', width: 45 }
  ];

  worksheet.getRow(4).values = columns.map(c => c.header);
  worksheet.getRow(4).font = { bold: true, color: { argb: 'FFFFFFFF' } };
  worksheet.getRow(4).fill = {
    type: 'pattern',
    pattern: 'solid',
    fgColor: { argb: 'FF2563EB' }
  };
  worksheet.getRow(4).alignment = { horizontal: 'center', vertical: 'middle' };
  worksheet.getRow(4).height = 28;

  // Ghi từng dòng học sinh
  submissions.forEach((item, index) => {
    const rowValues = [
      index + 1,
      item.username,
      item.full_name,
      item.class_name || 'Tự do',
      item.status_display,
      item.submitted_at || 'Chưa nộp',
      item.feedback || ''
    ];

    const addedRow = worksheet.addRow(rowValues);
    addedRow.alignment = { vertical: 'middle' };

    // Căn giữa cột STT và Trạng thái
    addedRow.getCell(1).alignment = { horizontal: 'center' };
    addedRow.getCell(5).alignment = { horizontal: 'center' };
  });

  // Kẻ viền (Borders) cho toàn bộ bảng
  const rowCount = 4 + submissions.length;
  const colCount = columns.length;
  for (let r = 4; r <= rowCount; r++) {
    for (let c = 1; c <= colCount; c++) {
      worksheet.getCell(r, c).border = {
        top: { style: 'thin', color: { argb: 'FFCBD5E1' } },
        left: { style: 'thin', color: { argb: 'FFCBD5E1' } },
        bottom: { style: 'thin', color: { argb: 'FFCBD5E1' } },
        right: { style: 'thin', color: { argb: 'FFCBD5E1' } }
      };
    }
  }

  // Tự động căn chỉnh độ rộng cột
  columns.forEach((col, index) => {
    worksheet.getColumn(index + 1).width = col.width || 18;
  });

  return await workbook.xlsx.writeBuffer();
}

module.exports = {
  parseStudentsFromExcel,
  generateStudentImportTemplate,
  exportGradebookToExcel
};
