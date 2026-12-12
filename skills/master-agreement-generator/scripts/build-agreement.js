#!/usr/bin/env node
// Build a DRAFT master agreement from a template + JSON spec.
// Usage: node build-agreement.js <template.md> <spec.json> <out_dir>
//          [--markdown-only | --require-docx]
// Default requires pandoc to produce a nonempty DOCX (exit 1 if it cannot).
// --markdown-only explicitly skips DOCX. Unknown/duplicate/conflicting
// flags exit 2. Output is always a DRAFT.
// Dependency-free; Node >= 18. Output is always labelled DRAFT.
'use strict';
const fs = require('fs');
const { spawnSync } = require('child_process');
const path = require('path');

const BLANK = '______________________________';
// Illustrative placeholder wording only — replace with counsel-approved clauses.
const ROLES = {
  buyer: {
    FEE_TITLE: 'REFERRAL FEE',
    ROLE_CLAUSE: '{{CP_SHORT}} appoints Us, non-exclusively, to introduce counterparties; {{CP_SHORT}} pays the fee in Section 3 on Transactions with Protected Counterparties.',
    FEE_CLAUSE: '{{CP_SHORT}} pays Us a referral fee on each Transaction with a Protected Counterparty introduced by Us.',
  },
  supplier: {
    FEE_TITLE: 'SOURCING FEE',
    ROLE_CLAUSE: '{{CP_SHORT}} offers capacity to Us and to buyers We introduce, and pays the fee in Section 3 on Transactions with Protected Counterparties.',
    FEE_CLAUSE: '{{CP_SHORT}} pays Us a sourcing fee on each Transaction with a Protected Counterparty introduced by Us.',
  },
  mutual: {
    FEE_TITLE: 'REFERRAL AND SOURCING FEE',
    ROLE_CLAUSE: 'Each Party may introduce the other to counterparties; the Party that closes a Transaction with the other\'s Protected Counterparty pays the fee in Section 3.',
    FEE_CLAUSE: 'The closing Party pays the introducing Party the fee below on each Transaction with a Protected Counterparty.',
  },
};

function fail(msg) { console.error('error: ' + msg); process.exit(1); }

function escapeCell(value) {
  return String(value)
    .replace(/\r\n|\r|\n/g, ' ')
    .replace(/\\/g, '\\\\')
    .replace(/\|/g, '\\|')
    .replace(/`/g, '\\`')
    .replace(/</g, '&lt;');
}

function scheduleRows(schedule) {
  if (schedule === undefined || (Array.isArray(schedule) && schedule.length === 0)) {
    return '| | | *(no entries yet)* | | | |';
  }
  if (!Array.isArray(schedule)) fail('spec.schedule must be an array of six-cell rows');
  return schedule.map((row, i) => {
    if (!Array.isArray(row) || row.length !== 6) fail(`spec.schedule[${i}] must have exactly 6 cells`);
    const cells = row.map((cell, j) => {
      if (typeof cell !== 'string' && !(typeof cell === 'number' && Number.isFinite(cell))) {
        fail(`spec.schedule[${i}][${j}] must be text or a finite number`);
      }
      return escapeCell(cell);
    });
    return '| ' + cells.join(' | ') + ' |';
  }).join('\n');
}


const RESERVED = /^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?$/i;
function validateFileName(name) {
  if (!name || typeof name !== 'string') fail('spec.file is required (string)');
  if (/[/\\]/.test(name) || /^[a-zA-Z]:/.test(name) || name.startsWith('\\\\') ||
      /[\u0000-\u001f<>:"|?*]/.test(name) || /[. ]$/.test(name) || RESERVED.test(name)) {
    fail('spec.file must be a nonempty portable filename without directory components');
  }
}
function hasUnpairedSurrogate(text) {
  for (let i = 0; i < text.length; i++) {
    const c = text.charCodeAt(i);
    if (c >= 0xd800 && c <= 0xdbff) {
      const n = text.charCodeAt(i + 1);
      if (!(n >= 0xdc00 && n <= 0xdfff)) return true;
      i++;
    } else if (c >= 0xdc00 && c <= 0xdfff) return true;
  }
  return false;
}
function validateSchedule(schedule) {
  if (schedule === undefined) return;
  if (!Array.isArray(schedule)) fail('spec.schedule must be an array of six-cell rows');
  schedule.forEach((row, i) => {
    if (!Array.isArray(row) || row.length !== 6 || !(5 in row)) {
      fail(`spec.schedule[${i}] must be a dense array of exactly 6 cells`);
    }
    row.forEach((cell, j) => {
      const ok = (typeof cell === 'string' && !hasUnpairedSurrogate(cell)) ||
        (typeof cell === 'number' && Number.isFinite(cell));
      if (!ok) fail(`spec.schedule[${i}][${j}] must be valid Unicode text or a finite number`);
    });
  });
}
const CONVERTER = { encoding: 'utf8', timeout: 10000, maxBuffer: 1024 * 1024 };
function pandocAvailable() {
  const probe = spawnSync('pandoc', ['--version'], CONVERTER);
  return !probe.error && probe.status === 0;
}
function build(templatePath, specPath, outDir, options = {}) {
  const template = fs.readFileSync(templatePath, 'utf8');
  const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
  for (const key of ['short', 'role']) {
    if (!spec[key] || typeof spec[key] !== 'string') fail(`spec.${key} is required (string)`);
  }
  validateFileName(spec.file);
  validateSchedule(spec.schedule);
  const role = ROLES[spec.role];
  if (!role) fail(`unknown role "${spec.role}" (expected: ${Object.keys(ROLES).join(', ')})`);
  const supplement = spec.supplement ? `${spec.supplement}; ` : '';
  const values = {
    DATE: spec.date || new Date().toLocaleDateString('en-GB',
      { day: 'numeric', month: 'long', year: 'numeric' }),
    CP_SHORT: spec.short,
    CP_LEGAL: spec.legal || BLANK,
    CP_JURIS: spec.juris || spec.jurisdiction || BLANK,
    CP_JURISDICTION: spec.jurisdiction || spec.juris || BLANK,
    CP_ADDR: spec.addr || spec.address || BLANK,
    CP_ADDRESS: spec.address || spec.addr || BLANK,
    CP_SIGBLOCK: spec.legal || BLANK,
    CP_SIGNER: spec.signer || BLANK,
    CP_TITLE: spec.title || BLANK,
    CP_EMAIL: spec.email || BLANK,
    SUPPLEMENT_CLAUSE: supplement,
    SCHEDULE_ROWS: scheduleRows(spec.schedule),
    ...role,
  };
  let out = template.replace(/\{\{([A-Z_]+)\}\}/g, (match, name) => {
    if (!(name in values)) fail(`template placeholder {{${name}}} has no value in spec/roles`);
    return values[name];
  });
  out = out.replace(/\{\{CP_SHORT\}\}/g, spec.short);
  const leftover = out.match(/\{\{[A-Z_]+\}\}/);
  if (leftover) fail(`unfilled placeholder remains: ${leftover[0]}`);

  const resolvedOut = path.resolve(outDir);
  fs.mkdirSync(resolvedOut, { recursive: true });
  const mdPath = path.join(resolvedOut, `${spec.file} MASTER.md`);
  const docxPath = path.join(resolvedOut, `${spec.file} MASTER.docx`);
  for (const dest of [mdPath, docxPath]) {
    if (path.dirname(dest) !== resolvedOut) fail('output path escapes out_dir');
    try {
      if (fs.lstatSync(dest).isSymbolicLink()) fail('refusing to write through a symlink');
    } catch (e) { if (e.code !== 'ENOENT') throw e; }
  }
  const result = { markdown: mdPath, docx: null, docxSkipped: false, documentStatus: 'draft' };
  // Remove stale DOCX first so it can never masquerade as current output.
  try { fs.unlinkSync(docxPath); } catch (e) { if (e.code !== 'ENOENT') throw e; }
  const draft = '**DRAFT — for review only. Not an execution copy; not legal advice.**\n\n' + out;
  fs.writeFileSync(mdPath, draft, 'utf8');
  if (options.markdownOnly === true) {
    result.docxSkipped = true;
    return result;
  }
  const canConvert = options.pandoc === undefined ? pandocAvailable() : options.pandoc;
  if (!canConvert) {
    fail('DOCX required: pandoc unavailable; use --markdown-only for an explicit Markdown-only draft');
  }
  const converted = spawnSync('pandoc', [mdPath, '-o', docxPath], CONVERTER);
  if (converted.error || converted.status !== 0) {
    try { fs.unlinkSync(docxPath); } catch { /* partial output cleanup */ }
    fail('pandoc conversion failed; DOCX unavailable');
  }
  let stat;
  try { stat = fs.lstatSync(docxPath); } catch { fail('pandoc did not produce a DOCX artifact'); }
  if (!stat.isFile() || stat.size === 0) {
    try { fs.unlinkSync(docxPath); } catch { /* cleanup */ }
    fail('pandoc did not produce a nonempty regular DOCX artifact');
  }
  result.docx = docxPath;
  return result;
}
function main(argv) {
  const flags = argv.filter(a => a.startsWith('--'));
  const positional = argv.filter(a => !a.startsWith('--'));
  const known = ['--markdown-only', '--require-docx'];
  if (flags.some(f => !known.includes(f)) ||
      new Set(flags).size !== flags.length ||
      (flags.includes('--markdown-only') && flags.includes('--require-docx')) ||
      positional.length !== 3) {
    console.error('usage: node build-agreement.js <template.md> <spec.json> <out_dir> [--markdown-only|--require-docx]');
    process.exit(2);
  }
  const result = build(positional[0], positional[1], positional[2],
    { markdownOnly: flags.includes('--markdown-only') });
  console.log(JSON.stringify(result));
}
if (require.main === module) main(process.argv.slice(2));
module.exports = { build, validateFileName, validateSchedule };
