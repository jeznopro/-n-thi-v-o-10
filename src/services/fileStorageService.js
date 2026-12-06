const fs = require('fs');
const path = require('path');
const db = require('../database/db');

const UPLOADS_ROOT = path.join(__dirname, '../../uploads');

function useDbStorage() {
  return Boolean(process.env.VERCEL || db.isRemote);
}

/**
 * Lưu file upload an toàn (lên bảng stored_files trong Turso/SQLite nếu chạy Vercel/Turso, hoặc lưu ổ đĩa cục bộ)
 * Trả về đường dẫn public dạng '/uploads/<folder>/<filename>'
 */
async function saveUploadedFile({ folder, filename, buffer, diskPath, mimeType }) {
  const safeFolder = String(folder || 'misc').replace(/[^a-zA-Z0-9_-]/g, '');
  const safeName = path.basename(String(filename || `file-${Date.now()}`));
  const storageKey = `${safeFolder}/${safeName}`;
  const relPath = `/uploads/${storageKey}`;

  if (useDbStorage()) {
    const fileBuf = buffer || (diskPath && fs.existsSync(diskPath) ? fs.readFileSync(diskPath) : null);
    if (!fileBuf) {
      throw new Error('Không đọc được dữ liệu tệp tải lên.');
    }
    await db.prepare(`
      INSERT INTO stored_files (storage_key, mime_type, size_bytes, data, created_at)
      VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
      ON CONFLICT(storage_key) DO UPDATE SET
        mime_type = excluded.mime_type,
        size_bytes = excluded.size_bytes,
        data = excluded.data,
        created_at = CURRENT_TIMESTAMP
    `).run(storageKey, mimeType || 'application/octet-stream', fileBuf.length, fileBuf);
    return relPath;
  }

  // Chế độ ổ đĩa cục bộ: nếu mới chỉ có buffer thì ghi ra đĩa
  const destDir = path.join(UPLOADS_ROOT, safeFolder);
  if (!fs.existsSync(destDir)) {
    fs.mkdirSync(destDir, { recursive: true });
  }
  const destPath = path.join(destDir, safeName);
  if (buffer && (!diskPath || path.resolve(diskPath) !== path.resolve(destPath))) {
    fs.writeFileSync(destPath, buffer);
  }
  return relPath;
}

/**
 * Đọc file đã lưu từ stored_files (Turso/SQLite) hoặc từ ổ đĩa cục bộ
 */
async function readStoredFile(relPath) {
  const cleanRel = String(relPath || '').replace(/^\/+/, '');
  const storageKey = cleanRel.startsWith('uploads/') ? cleanRel.slice('uploads/'.length) : cleanRel;

  try {
    const row = await db.prepare('SELECT mime_type, data FROM stored_files WHERE storage_key = ?').get(storageKey);
    if (row && row.data) {
      const buf = Buffer.isBuffer(row.data) ? row.data : Buffer.from(row.data);
      return { buffer: buf, mimeType: row.mime_type || 'application/octet-stream' };
    }
  } catch (e) {
    // Bảng chưa tồn tại -> fallback đĩa
  }

  const diskPath = path.join(UPLOADS_ROOT, storageKey);
  if (fs.existsSync(diskPath)) {
    return { buffer: fs.readFileSync(diskPath), mimeType: null, diskPath };
  }
  return null;
}

/**
 * Xóa file đã lưu (cả trong DB lẫn ổ đĩa nếu có)
 */
async function deleteStoredFile(relPath) {
  const cleanRel = String(relPath || '').replace(/^\/+/, '');
  const storageKey = cleanRel.startsWith('uploads/') ? cleanRel.slice('uploads/'.length) : cleanRel;

  try {
    await db.prepare('DELETE FROM stored_files WHERE storage_key = ?').run(storageKey);
  } catch (e) {}

  try {
    const diskPath = path.join(UPLOADS_ROOT, storageKey);
    if (fs.existsSync(diskPath)) {
      fs.unlinkSync(diskPath);
    }
  } catch (e) {}
}

module.exports = {
  useDbStorage,
  saveUploadedFile,
  readStoredFile,
  deleteStoredFile
};
