/**
 * Script chuyển toàn bộ dữ liệu hiện có từ file SQLite cục bộ (data/database.sqlite hoặc file chỉ định)
 * lên Turso Cloud (TURSO_DATABASE_URL + TURSO_AUTH_TOKEN) giữ nguyên 100% ID & khóa ngoại.
 *
 * Cách chạy:
 *   node scripts/migrate_sqlite_to_turso.js [path/to/source.sqlite] [--fresh]
 *   (--fresh: xóa sạch bảng trên Turso mới tạo trước khi chép dữ liệu nguồn, tránh trùng ID seed mẫu)
 */
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');
require('dotenv').config({ path: path.join(__dirname, '../.env') });

const { createClient: createLocalClient } = require('@libsql/client');
const { createClient: createHttpClient } = require('@libsql/client/http');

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

function splitSqlStatements(sql) {
  const stmts = [];
  let cur = '';
  let inS = false, inD = false, inC = false;
  for (let i = 0; i < sql.length; i++) {
    const ch = sql[i], nx = sql[i + 1];
    if (inC) { if (ch === '\n') { inC = false; cur += ch; } continue; }
    if (!inS && !inD && ch === '-' && nx === '-') { inC = true; i++; continue; }
    if (!inD && ch === "'") { if (inS && nx === "'") { cur += "''"; i++; continue; } inS = !inS; cur += ch; continue; }
    if (!inS && ch === '"') { inD = !inD; cur += ch; continue; }
    if (!inS && !inD && ch === ';') { if (cur.trim()) stmts.push(cur.trim()); cur = ''; continue; }
    cur += ch;
  }
  if (cur.trim()) stmts.push(cur.trim());
  return stmts;
}

async function main() {
  const args = process.argv.slice(2);
  const isFresh = args.includes('--fresh');
  const positional = args.filter(a => !a.startsWith('--'));

  const tursoUrlRaw = (process.env.TURSO_DATABASE_URL || '').trim();
  const tursoToken = (process.env.TURSO_AUTH_TOKEN || '').trim();

  if (!tursoUrlRaw || !tursoToken) {
    console.error('❌ Thiếu biến môi trường TURSO_DATABASE_URL hoặc TURSO_AUTH_TOKEN.');
    process.exit(1);
  }

  const sourcePath = path.resolve(
    positional[0] || path.join(__dirname, '../data/database.sqlite')
  );
  if (!fs.existsSync(sourcePath)) {
    console.error(`❌ Không tìm thấy file SQLite nguồn: ${sourcePath}`);
    process.exit(1);
  }

  const tursoUrl = tursoUrlRaw.startsWith('libsql://')
    ? 'https://' + tursoUrlRaw.slice('libsql://'.length)
    : tursoUrlRaw;

  console.log(`📦 Nguồn SQLite: ${sourcePath}`);
  console.log(`☁️  Đích Turso:  ${tursoUrl} (fresh=${isFresh})`);

  const localClient = createLocalClient({ url: pathToFileURL(sourcePath).href });
  const remoteClient = createHttpClient({ url: tursoUrl, authToken: tursoToken });

  // 1. Nạp schema trực tiếp (KHÔNG chạy seed mẫu!)
  const schemaSql = fs.readFileSync(path.join(__dirname, '../src/database/schema.sql'), 'utf8');
  const schemaStmts = splitSqlStatements(schemaSql);
  await remoteClient.batch(schemaStmts, 'write');

  // 2. Nếu --fresh (chỉ dùng cho DB Turso mới tạo), làm sạch theo thứ tự ngược khóa ngoại
  if (isFresh) {
    const clearStmts = ['PRAGMA foreign_keys = OFF'];
    for (const t of [...TABLES_ORDER].reverse()) {
      clearStmts.push(`DELETE FROM ${t}`);
    }
    clearStmts.push('PRAGMA foreign_keys = ON');
    await remoteClient.batch(clearStmts, 'write');
    console.log('🧹 Đã làm sạch dữ liệu seed mẫu trên Turso mới.');
  }

  // 3. Chép từng bảng bằng batch (giữ nguyên toàn bộ ID gốc)
  let totalMigrated = 0;
  for (const table of TABLES_ORDER) {
    let rows = [];
    try {
      const res = await localClient.execute(`SELECT * FROM ${table}`);
      rows = res.rows || [];
    } catch (e) {
      continue;
    }

    if (rows.length === 0) {
      console.log(`  - ${table}: 0 dòng`);
      continue;
    }

    const cols = Object.keys(rows[0]).filter(k => !/^\d+$/.test(k));
    const placeholders = cols.map(() => '?').join(', ');
    const sql = `INSERT OR IGNORE INTO ${table} (${cols.join(', ')}) VALUES (${placeholders})`;

    // Gửi theo batch 50 dòng kèm PRAGMA foreign_keys=OFF trong cùng transaction
    const CHUNK = 50;
    let inserted = 0;
    for (let i = 0; i < rows.length; i += CHUNK) {
      const slice = rows.slice(i, i + CHUNK);
      const batchStmts = [{ sql: 'PRAGMA foreign_keys = OFF', args: [] }];
      for (const row of slice) {
        const rowArgs = cols.map(c => {
          const v = row[c];
          if (v === undefined) return null;
          if (typeof v === 'bigint') return Number(v);
          return v;
        });
        batchStmts.push({ sql, args: rowArgs });
      }
      batchStmts.push({ sql: 'PRAGMA foreign_keys = ON', args: [] });
      const results = await remoteClient.batch(batchStmts, 'write');
      for (let j = 1; j < results.length - 1; j++) {
        inserted += Number(results[j].rowsAffected || 0);
      }
    }

    totalMigrated += inserted;
    console.log(`  ✅ ${table}: nguồn ${rows.length} dòng -> đã đồng bộ ${inserted} dòng`);
  }

  // 4. Nạp các file trong thư mục uploads/ lên stored_files nếu có
  const uploadsRoot = path.join(__dirname, '../uploads');
  if (fs.existsSync(uploadsRoot)) {
    let filesMigrated = 0;
    for (const folder of ['assignments', 'submissions']) {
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
          sql: 'INSERT OR IGNORE INTO stored_files (storage_key, mime_type, size_bytes, data) VALUES (?, ?, ?, ?)',
          args: [`${folder}/${fname}`, mime, buf.length, buf]
        });
        filesMigrated += Number(r.rowsAffected || 0);
      }
    }
    if (filesMigrated > 0) {
      console.log(`  📎 stored_files: đã đẩy ${filesMigrated} tệp upload lên Turso.`);
    }
  }

  localClient.close();
  console.log(`\n🎉 HOÀN TẤT DI CHUYỂN DỮ LIỆU LÊN TURSO! (Tổng dòng đã đẩy: ${totalMigrated})`);
}

main().catch(err => {
  console.error('❌ Lỗi di chuyển dữ liệu:', err);
  process.exit(1);
});
