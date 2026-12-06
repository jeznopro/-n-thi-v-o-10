const path = require('path');
const fs = require('fs');
const { pathToFileURL } = require('url');
const { AsyncLocalStorage } = require('async_hooks');
require('dotenv').config();

const isRemoteTurso = Boolean(process.env.TURSO_DATABASE_URL && process.env.TURSO_DATABASE_URL.trim());

let client;
let resolvedDbPath = null;

if (isRemoteTurso) {
  // Dùng HTTP client thuần JS cho Turso trên Vercel Serverless (không cần binary C++)
  const { createClient } = require('@libsql/client/http');
  let url = process.env.TURSO_DATABASE_URL.trim();
  if (url.startsWith('libsql://')) {
    url = 'https://' + url.slice('libsql://'.length);
  }
  client = createClient({
    url,
    authToken: process.env.TURSO_AUTH_TOKEN ? process.env.TURSO_AUTH_TOKEN.trim() : undefined
  });
} else {
  const { createClient } = require('@libsql/client');
  const dbPath = process.env.DB_PATH || path.join(__dirname, '../../data/database.sqlite');
  resolvedDbPath = path.resolve(dbPath);
  const dbDir = path.dirname(resolvedDbPath);
  if (!fs.existsSync(dbDir)) {
    fs.mkdirSync(dbDir, { recursive: true });
  }
  client = createClient({
    url: pathToFileURL(resolvedDbPath).href
  });
}

// Theo dõi transaction đang hoạt động trên mỗi async context
const txStorage = new AsyncLocalStorage();

function getExecutor() {
  return txStorage.getStore() || client;
}

function sanitizeValue(val) {
  if (val === undefined) return null;
  if (typeof val === 'boolean') return val ? 1 : 0;
  return val;
}

function normalizeArgs(params) {
  if (!params || params.length === 0) return [];
  if (params.length === 1) {
    const p = params[0];
    if (Array.isArray(p)) {
      return p.map(sanitizeValue);
    }
    if (p !== null && typeof p === 'object' && !(p instanceof Uint8Array) && !Buffer.isBuffer(p) && !(p instanceof Date)) {
      const named = {};
      for (const [k, v] of Object.entries(p)) {
        named[k] = sanitizeValue(v);
      }
      return named;
    }
  }
  return params.map(sanitizeValue);
}

function normalizeRow(row) {
  if (!row) return undefined;
  const obj = {};
  for (const key of Object.keys(row)) {
    // Bỏ qua chỉ số mảng số nguyên nếu libsql Row có key '0', '1'...
    if (/^\d+$/.test(key)) continue;
    const val = row[key];
    obj[key] = typeof val === 'bigint' ? Number(val) : val;
  }
  return obj;
}

function splitSqlStatements(sql) {
  // Tách các câu lệnh SQL an toàn (bỏ qua comment -- và chuỗi '...')
  const stmts = [];
  let current = '';
  let inSingle = false;
  let inDouble = false;
  let inLineComment = false;

  for (let i = 0; i < sql.length; i++) {
    const ch = sql[i];
    const next = sql[i + 1];

    if (inLineComment) {
      if (ch === '\n') {
        inLineComment = false;
        current += ch;
      }
      continue;
    }

    if (!inSingle && !inDouble && ch === '-' && next === '-') {
      inLineComment = true;
      i++;
      continue;
    }

    if (!inDouble && ch === "'") {
      if (inSingle && next === "'") {
        current += "''";
        i++;
        continue;
      }
      inSingle = !inSingle;
      current += ch;
      continue;
    }

    if (!inSingle && ch === '"') {
      inDouble = !inDouble;
      current += ch;
      continue;
    }

    if (!inSingle && !inDouble && ch === ';') {
      const trimmed = current.trim();
      if (trimmed) stmts.push(trimmed);
      current = '';
      continue;
    }

    current += ch;
  }

  const tail = current.trim();
  if (tail) stmts.push(tail);
  return stmts;
}

const db = {
  isRemote: isRemoteTurso,
  dbPath: resolvedDbPath,
  rawClient: client,

  prepare(sql) {
    return {
      async get(...params) {
        const res = await getExecutor().execute({
          sql,
          args: normalizeArgs(params)
        });
        if (!res.rows || res.rows.length === 0) return undefined;
        return normalizeRow(res.rows[0]);
      },

      async all(...params) {
        const res = await getExecutor().execute({
          sql,
          args: normalizeArgs(params)
        });
        return (res.rows || []).map(normalizeRow);
      },

      async run(...params) {
        const res = await getExecutor().execute({
          sql,
          args: normalizeArgs(params)
        });
        return {
          changes: Number(res.rowsAffected || 0),
          lastInsertRowid: res.lastInsertRowid !== undefined && res.lastInsertRowid !== null
            ? Number(res.lastInsertRowid)
            : 0
        };
      }
    };
  },

  async exec(sql) {
    const executor = getExecutor();
    if (typeof executor.executeMultiple === 'function' && !isRemoteTurso) {
      return executor.executeMultiple(sql);
    }
    const stmts = splitSqlStatements(sql);
    for (const stmt of stmts) {
      await executor.execute(stmt);
    }
  },

  async pragma(str) {
    try {
      await getExecutor().execute(`PRAGMA ${str}`);
    } catch (e) {
      // Một số PRAGMA (như journal_mode=WAL) không cần thiết trên Turso HTTP
    }
  },

  transaction(asyncFn) {
    return async (...args) => {
      // Nếu đã đang nằm trong transaction, chạy tiếp trong transaction đó
      if (txStorage.getStore()) {
        return await asyncFn(...args);
      }
      const tx = await client.transaction('write');
      try {
        const result = await txStorage.run(tx, () => asyncFn(...args));
        await tx.commit();
        return result;
      } catch (err) {
        try {
          await tx.rollback();
        } catch (rbErr) {
          // Bỏ qua lỗi rollback nếu tx đã đóng
        }
        throw err;
      }
    };
  },

  async close() {
    if (client && typeof client.close === 'function') {
      client.close();
    }
  }
};

let initPromise = null;

async function initSchema() {
  if (!isRemoteTurso) {
    await db.pragma('journal_mode = WAL');
    await db.pragma('foreign_keys = ON');
  } else {
    // Fast-path cho Vercel + Turso: nếu schema đã khởi tạo đủ (có bảng stored_files, có users và slide lý thuyết),
    // bỏ qua ~70 câu lệnh CREATE/ALTER/SYNC thừa để cold start chỉ mất < 300ms!
    try {
      const fastCheck = await client.batch([
        "SELECT name FROM sqlite_master WHERE type='table' AND name='stored_files'",
        'SELECT COUNT(*) AS cnt FROM users',
        "SELECT COUNT(*) AS cnt FROM lessons WHERE html_filename IS NOT NULL AND html_filename != ''"
      ], 'read');
      const hasStoredFiles = fastCheck[0]?.rows?.length > 0;
      const userCount = Number(fastCheck[1]?.rows?.[0]?.cnt || 0);
      const slideCount = Number(fastCheck[2]?.rows?.[0]?.cnt || 0);
      if (hasStoredFiles && userCount > 0 && slideCount >= 20) {
        return;
      }
    } catch (e) {
      // CSDL mới chưa có bảng -> chạy full init bên dưới
    }
  }

  // Đảm bảo bảng chapters và các cột bổ sung trong lessons/assignments tồn tại trước khi chạy index
  try {
    await db.exec(`
      CREATE TABLE IF NOT EXISTS chapters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        order_index INTEGER DEFAULT 0,
        class_id INTEGER,
        created_by INTEGER,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
      );
    `);
  } catch (e) {}

  const alterStmts = [
    'ALTER TABLE lessons ADD COLUMN video_url TEXT DEFAULT NULL',
    'ALTER TABLE lessons ADD COLUMN document_url TEXT DEFAULT NULL',
    'ALTER TABLE lessons ADD COLUMN chapter_id INTEGER',
    'ALTER TABLE lessons ADD COLUMN order_index INTEGER DEFAULT 0',
    'ALTER TABLE lessons ADD COLUMN html_content TEXT DEFAULT NULL',
    'ALTER TABLE lessons ADD COLUMN html_filename TEXT DEFAULT NULL',
    'ALTER TABLE assignments ADD COLUMN chapter_id INTEGER DEFAULT NULL'
  ];
  for (const stmt of alterStmts) {
    try {
      await db.prepare(stmt).run();
    } catch (e) {
      // Cột đã tồn tại hoặc bảng chưa tạo -> bỏ qua an toàn
    }
  }

  // Đảm bảo cột due_date trong assignments cho phép NULL
  try {
    const tableInfo = await db.prepare('PRAGMA table_info(assignments)').all();
    const dueDateCol = tableInfo.find(c => c.name === 'due_date');
    if (dueDateCol && Number(dueDateCol.notnull) === 1) {
      await db.exec(`
        PRAGMA foreign_keys=off;
        CREATE TABLE assignments_migrated (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          title TEXT NOT NULL,
          content TEXT NOT NULL,
          max_score REAL NOT NULL DEFAULT 10.0,
          time_limit_minutes INTEGER DEFAULT NULL,
          due_date DATETIME DEFAULT NULL,
          allow_resubmit INTEGER NOT NULL DEFAULT 0,
          chapter_id INTEGER REFERENCES chapters(id) ON DELETE SET NULL,
          created_by INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        INSERT INTO assignments_migrated SELECT id, title, content, max_score, time_limit_minutes, due_date, allow_resubmit, chapter_id, created_by, created_at, updated_at FROM assignments;
        DROP TABLE assignments;
        ALTER TABLE assignments_migrated RENAME TO assignments;
        PRAGMA foreign_keys=on;
      `);
    }
  } catch (e) {
    console.warn('Lỗi migrate due_date assignments:', e.message);
  }

  const schemaPath = path.join(__dirname, 'schema.sql');
  const schemaSql = fs.readFileSync(schemaPath, 'utf8');
  await db.exec(schemaSql);

  // Tự động nạp dữ liệu mẫu ban đầu nếu cơ sở dữ liệu còn trống
  try {
    const row = await db.prepare('SELECT COUNT(*) AS count FROM users').get();
    const userCount = row ? Number(row.count) : 0;
    if (userCount === 0) {
      console.log('🌱 Phát hiện cơ sở dữ liệu mới, đang tự động nạp dữ liệu mẫu...');
      const seedDatabase = require('./seed');
      if (typeof seedDatabase === 'function') {
        await seedDatabase(db);
      }
    }
  } catch (err) {
    console.warn('Lỗi kiểm tra dữ liệu ban đầu:', err.message);
  }

  // Tự động bổ sung Slide Lý thuyết cho đủ 14 chương nếu còn thiếu (không ghi đè dữ liệu hiện có)
  try {
    const syncTheorySlides = require('./syncTheorySlides');
    await syncTheorySlides(db);
  } catch (err) {
    console.warn('Lỗi đồng bộ slide lý thuyết:', err.message);
  }
}

db.ready = function ready() {
  if (!initPromise) {
    initPromise = initSchema().catch(err => {
      initPromise = null;
      throw err;
    });
  }
  return initPromise;
};

module.exports = db;
