// A portable extract of the Google Apps Script import logic.
// The public version takes rows as arguments. No credentials or external calls.
'use strict';

function safeText(value) {
  const text = value == null ? '' : String(value);
  if (text.length > 10000) throw new Error('Unexpected field length.');
  return /^\s*[=+@\-]/.test(text) ? "'" + text : text;
}

// Call once per form, just as the live sync uses one worksheet per form.
function selectNewRows(form, existing, incoming) {
  const ids = new Set(existing.map(row => row.id));
  const refs = new Set(existing.map(row => row.reference).filter(Boolean));
  const additions = [];
  for (const row of incoming) {
    if (row.form !== form) continue;
    if (typeof row.id !== 'string' || !row.id.trim()) {
      throw new Error('Missing submission ID');
    }
    if (ids.has(row.id) || (row.reference && refs.has(row.reference))) continue;
    ids.add(row.id);
    if (row.reference) refs.add(row.reference);
    additions.push({
      id: row.id,
      reference: row.reference || '',
      category: safeText(row.category),
      status: row.state === 'spam' ? 'Needs review' : 'New',
      notes: ''
    });
  }
  return additions;
}

if (typeof module !== 'undefined') module.exports = { safeText, selectNewRows };
