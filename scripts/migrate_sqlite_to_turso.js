/**
 * Script chuyển toàn bộ dữ liệu hiện có từ file SQLite cục bộ (data/database.sqlite hoặc file chỉ định)
 * lên Turso Cloud (TURSO_DATABASE_URL + TURSO_AUTH_TOKEN) an toàn, KHÔNG mất dữ liệu.
 *
 * Cách chạy:
 *   TURSO_DATABASE_URL="libsql://..." TURSO_AUTH_TOKEN="..." node scripts/migrate_sqlite_to_turso.js [path/to/source.sqlite]
 */
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');
require('dotenv').config({ path: path.join(__dirname, '../.env') });

const { createClient: createLocalClient } = require('@libsql/client');
const { createClient: createHttpClient } = require('@libsql/client/http');

// Thứ tự bảng tôn trọng khóa ngoại (Foreign Keys)
const TABLES_ORDER = [
  'users',
  'classes',
  'class_members',
  'chapters',
  'lessons',
  'assignments',
  'assignment_targets',
  'rubrics',
  'submissions',
  'grades',
  'attachments',
  'audit_logs',
  'login_attempts',
  'system_settings',
  'ai_interactions',
  'ai_diagnostics',
  'book_progress',
  'book_submissions',
  'book_answer_overrides',
  'stored_files'
];

async function main() {
  const tursoUrlRaw = (process.env.TURSO_DATABASE_URL || '').trim();
  const tursoToken = (process.env.TURSO_AUTH_TOKEN || '').trim();

  if (!tursoUrlRaw || !tursoToken) {
    console.error('❌ Thiếu biến môi trường TURSO_DATABASE_URL hoặc TURSO_AUTH_TOKEN.');
    console.error('   Vui lòng thiết lập trong .env hoặc truyền trực tiếp khi chạy lệnh.');
    process.exit(1);
  }

  const sourcePath = path.resolve(
    process.argv[2] || path.join(__dirname, '../data/database.sqlite')
  );
  if (!fs.existsSync(sourcePath)) {
    console.error(`❌ Không tìm thấy file SQLite nguồn: ${sourcePath}`);
    process.exit(1);
  }

  const tursoUrl = tursoUrlRaw.startsWith('libsql://')
    ? 'https://' + tursoUrlRaw.slice('libsql://'.length)
    : tursoUrlRaw;

  console.log(`📦 Nguồn SQLite: ${sourcePath}`);
  console.log(`☁️  Đích Turso:  ${tursoUrl}`);

  const localClient = createLocalClient({ url: pathToFileURL(sourcePath).href });
  const remoteClient = createHttpClient({ url: tursoUrl, authToken: tursoToken });

  // 1. Nạp schema lên Turso trước
  const db = require('../src/database/db');
  await db.ready();

  await remoteClient.execute('PRAGMA foreign_keys = OFF');

  let totalMigrated = 0;
  for (const table of TABLES_ORDER) {
    let rows = [];
    try {
      const res = await localClient.execute(`SELECT * FROM ${table}`);
      rows = res.rows || [];
    } catch (e) {
      // Bảng không tồn tại ở file nguồn -> bỏ qua
      continue;
    }

    if (rows.length === 0) {
      console.log(`  - ${table}: 0 dòng (bỏ qua)`);
      continue;
    }

    const cols = Object.keys(rows[0]).filter(k => !/^\d+$/.test(k));
    const placeholders = cols.map(() => '?').join(', ');
    const sql = `INSERT OR IGNORE INTO ${table} (${cols.join(', ')}) VALUES (${placeholders})`;

    let inserted = 0;
    for (const row of rows) {
      const args = cols.map(c => {
        const v = row[c];
        if (v === undefined) return null;
        if (typeof v === 'bigint') return Number(v);
        return v;
      });
      const r = await remoteClient.execute({ sql, args });
      inserted += Number(r.rowsAffected || 0);
    }

    totalMigrated += inserted;
    console.log(`  ✅ ${table}: nguồn ${rows.length} dòng -> chèn mới ${inserted} dòng (giữ nguyên dữ liệu đã có)`);
  }

  // 2. Nạp thêm các file trong thư mục uploads/ lên stored_files nếu có
  const uploadsRoot = path.join(__dirname, '../uploads');
  if (fs.existsSync(uploadsRoot)) {
    const folders = ['assignments', 'submissions'];
    let filesMigrated = 0;
    for (const folder of folders) {
      const dir = path.join(uploadsRoot, folder);
      if (!fs.existsSync(dir)) continue;
      for (const fname of fs.readdirSync(dir)) {
        const full = path.join(dir, fname);
        if (!fs.statSync(full).isFile()) continue;
        const buf = fs.readFileSync(full);
        const ext = path.extname(fname).toLowerCase();
        const mime = ext === '.png' ? 'image/png'
          : (ext === '.jpg' || ext === '.jpeg') ? 'image/jpeg'
          : ext === '.webp' ? 'image/webp'
          : ext === '.pdf' ? 'application/pdf'
          : 'application/octet-stream';
        const r = await remoteClient.execute({
          sql: `INSERT OR IGNORE INTO stored_files (storage_key, mime_type, size_bytes, data) VALUES (?, ?, ?, ?)`,
          args: [`${folder}/${fname}`, mime, buf.length, buf]
        });
        filesMigrated += Number(r.rowsAffected || 0);
      }
    }
    if (filesMigrated > 0) {
      console.log(`  📎 stored_files: đã đẩy thêm ${filesMigrated} tệp upload lên Turso.`);
    }
  }

  await remoteClient.execute('PRAGMA foreign_keys = ON');
  localClient.close();
  console.log(`\n🎉 HOÀN TẤT DI CHUYỂN DỮ LIỆU LÊN TURSO! (Tổng dòng chèn mới: ${totalMigrated})`);
}

main().catch(err => {
  console.error('❌ Lỗi di chuyển dữ liệu:', err);
  process.exit(1);
});
