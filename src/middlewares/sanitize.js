const sanitizeHtml = require('sanitize-html');

const sanitizeOptions = {
  allowedTags: [
    'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'br', 'hr',
    'b', 'i', 'strong', 'em', 'u', 's', 'strike',
    'ul', 'ol', 'li', 'blockquote', 'pre', 'code',
    'table', 'thead', 'tbody', 'tfoot', 'tr', 'th', 'td',
    'span', 'div', 'img', 'sub', 'sup'
  ],
  allowedAttributes: {
    '*': ['style', 'class', 'id', 'data-*'],
    'img': ['src', 'alt', 'title', 'width', 'height', 'loading'],
    'td': ['colspan', 'rowspan', 'align'],
    'th': ['colspan', 'rowspan', 'align']
  },
  allowedStyles: {
    '*': {
      'color': [/^#(0x)?[0-9a-f]+$/i, /^rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)$/],
      'background-color': [/^#(0x)?[0-9a-f]+$/i, /^rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)$/],
      'text-align': [/^left$/, /^right$/, /^center$/, /^justify$/],
      'font-size': [/^\d+(?:px|em|rem|%)$/],
      'font-weight': [/^bold$/, /^normal$/, /^[1-9]00$/],
      'text-decoration': [/^underline$/, /^line-through$/, /^none$/],
      'max-width': [/^\d+(?:px|em|rem|%)$/],
      'max-height': [/^\d+(?:px|em|rem|%)$/],
      'width': [/^\d+(?:px|em|rem|%)$/],
      'height': [/^\d+(?:px|em|rem|%)$/],
      'border-radius': [/^\d+(?:px|em|rem|%)$/],
      'display': [/^block$/, /^inline$/, /^inline-block$/, /^flex$/],
      'margin': [/.*/],
      'border': [/.*/],
      'box-shadow': [/.*/]
    }
  },
  allowedSchemes: ['http', 'https', 'data']
};

/**
 * Làm sạch chuỗi HTML nhằm chống XSS
 * Tự động nhận diện chuỗi JSON (mảng câu hỏi hoặc đối tượng bài làm) để làm sạch
 * từng phần tử con bên trong mà không làm hỏng cấu trúc cú pháp JSON.
 * @param {string} dirtyHtml
 * @returns {string}
 */
function cleanHtml(dirtyHtml) {
  if (!dirtyHtml || typeof dirtyHtml !== 'string') return '';
  const trimmed = dirtyHtml.trim();

  // 1. Nếu là chuỗi JSON mảng câu hỏi đề thi: [{"id": 1, "title": "...", "content": "..."}]
  if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
    try {
      const parsed = JSON.parse(trimmed);
      if (Array.isArray(parsed)) {
        const cleanedArr = parsed.map(item => {
          if (item && typeof item === 'object') {
            const newItem = { ...item };
            if (typeof newItem.title === 'string') {
              newItem.title = sanitizeHtml(newItem.title, { allowedTags: [], allowedAttributes: {} }).trim();
            }
            if (typeof newItem.content === 'string') {
              newItem.content = sanitizeHtml(newItem.content, sanitizeOptions);
            }
            return newItem;
          }
          return item;
        });
        return JSON.stringify(cleanedArr);
      }
    } catch (e) {
      // Nếu không parse được JSON, tiếp tục xử lý thông thường
    }
  }

  // 2. Nếu là chuỗi JSON đối tượng (ví dụ bài làm tự luận của học sinh: {"answers": {...}})
  if (trimmed.startsWith('{') && trimmed.endsWith('}')) {
    try {
      const parsed = JSON.parse(trimmed);
      if (parsed && typeof parsed === 'object') {
        if (parsed.answers && typeof parsed.answers === 'object') {
          const cleanedAnswers = {};
          for (const [k, v] of Object.entries(parsed.answers)) {
            cleanedAnswers[k] = typeof v === 'string' ? sanitizeHtml(v, sanitizeOptions) : v;
          }
          parsed.answers = cleanedAnswers;
          return JSON.stringify(parsed);
        }
      }
    } catch (e) {
      // Tiếp tục xử lý thông thường
    }
  }

  // 3. Chuỗi HTML thông thường
  return sanitizeHtml(dirtyHtml, sanitizeOptions);
}

/**
 * Middleware tự động làm sạch trường content / description trong req.body
 */
function sanitizeRequestBody(req, res, next) {
  if (req.body) {
    if (typeof req.body.content === 'string') {
      req.body.content = cleanHtml(req.body.content);
    }
    if (typeof req.body.description === 'string') {
      req.body.description = cleanHtml(req.body.description);
    }
    if (typeof req.body.feedback === 'string') {
      req.body.feedback = cleanHtml(req.body.feedback);
    }
    if (typeof req.body.custom_content === 'string') {
      req.body.custom_content = cleanHtml(req.body.custom_content);
    }
  }
  next();
}

module.exports = {
  cleanHtml,
  sanitizeRequestBody
};
