#!/usr/bin/env node
// Validates a design-evidence record: contract present, every target
// viewport has a rendered artifact, accessibility/responsive observations
// recorded, and each content state passed or justified as not applicable.
// It checks completeness of the record, not design quality.
'use strict';
const fs = require('node:fs');
const path = require('node:path');

const STATES = ['loading', 'empty', 'error', 'partial', 'success', 'permission'];
const isText = v => typeof v === 'string' && v.trim().length > 0;
const isObj = v => v !== null && typeof v === 'object' && !Array.isArray(v);
const key = v => v.trim().toLowerCase().replace(/\s+/g, '');

function problems(report) {
  if (!isObj(report)) return ['report must be a JSON object'];
  const out = [];
  if (!isText(report.contract)) out.push('contract is required');
  const targets = Array.isArray(report.targetViewports) ? report.targetViewports : [];
  if (!targets.length || !targets.every(isText)) out.push('targetViewports must be a nonempty list of strings');
  const renders = Array.isArray(report.renderedEvidence) ? report.renderedEvidence : [];
  if (!renders.length) out.push('renderedEvidence is required');
  for (const t of new Set(targets.filter(isText).map(key))) {
    if (!renders.some(r => isObj(r) && isText(r.viewport) && key(r.viewport) === t)) {
      out.push(`no rendered evidence for viewport ${t}`);
    }
  }
  const check = (name, item, allowNA) => {
    if (isObj(item) && item.status === 'pass' && isText(item.evidence)) return;
    if (allowNA && isObj(item) && item.status === 'not-applicable' && isText(item.reason)) return;
    out.push(`${name} needs status "pass" with evidence${allowNA ? ' or "not-applicable" with a reason' : ''}`);
  };
  check('accessibility', report.accessibility, false);
  check('responsive', report.responsive, false);
  const states = isObj(report.contentStates) ? report.contentStates : {};
  for (const s of STATES) check(`contentStates.${s}`, states[s], true);
  renders.forEach((r, i) => {
    if (!isObj(r) || !isText(r.viewport) || !isText(r.artifact) || !isText(r.observation)) {
      out.push(`renderedEvidence[${i}] needs viewport, artifact and observation`);
    }
  });
  return out;
}

function main() {
  const file = process.argv[2];
  if (!file || process.argv.length !== 3) {
    console.error('Usage: node check-evidence.js <report.json>');
    process.exit(1);
  }
  let report;
  try { report = JSON.parse(fs.readFileSync(file, 'utf8')); }
  catch (e) { console.error(`Cannot read report: ${e.message}`); process.exit(1); }
  const errs = problems(report);
  const root = fs.realpathSync(path.dirname(path.resolve(file)));
  if (!errs.length) {
    for (const r of report.renderedEvidence) {
      // Reject anything that is not a plain relative path inside the report
      // directory: absolute (POSIX or Windows), drive/ADS colon forms, and
      // parent-directory segments in either separator style.
      const segments = r.artifact.split(/[\\/]/);
      if (path.isAbsolute(r.artifact) || path.win32.isAbsolute(r.artifact)
          || r.artifact.includes(':') || segments.includes('..')) {
        errs.push(`artifact must stay inside the report directory: ${r.artifact}`); continue;
      }
      try {
        const abs = path.resolve(root, r.artifact);
        const st = fs.lstatSync(abs);
        if (st.isSymbolicLink() || !st.isFile() || st.size === 0) {
          errs.push(`artifact is not a nonempty regular file: ${r.artifact}`); continue;
        }
        // Resolve symlinks in intermediate directories too: the real file
        // must still live under the real report directory.
        const real = fs.realpathSync(abs);
        const rel = path.relative(root, real);
        if (rel === '..' || rel.startsWith(`..${path.sep}`) || path.isAbsolute(rel)) {
          errs.push(`artifact escapes report directory: ${r.artifact}`);
        }
      } catch { errs.push(`artifact missing: ${r.artifact}`); }
    }
  }
  if (errs.length) { console.error(errs.join('\n')); process.exit(1); }
  console.log('Evidence record complete. Visual quality still requires rendered inspection.');
}
if (require.main === module) main();
module.exports = { problems };
