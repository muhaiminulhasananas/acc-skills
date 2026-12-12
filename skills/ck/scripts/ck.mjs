#!/usr/bin/env node
// ck — per-project context keeper. Single-file implementation, Node stdlib only.
// Usage: node ck.mjs <init|save|resume|info|list|forget|migrate|hook> [arg]
// Data root: $CK_HOME or ~/.claude/ck
import { existsSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { basename, isAbsolute, join, relative, resolve, sep } from 'node:path';
import { spawnSync } from 'node:child_process';
import { createHash, randomBytes } from 'node:crypto';

const HOME = process.env.CK_HOME ? resolve(process.env.CK_HOME) : join(homedir(), '.claude', 'ck');
const CONTEXTS = join(HOME, 'contexts');
const REGISTRY = join(HOME, 'projects.json');
const CURRENT_SESSION = join(HOME, 'current-session.json');
const cwd = resolve(process.env.PWD || process.cwd());
const fail = (msg) => { console.log(msg); process.exit(1); };
const today = () => new Date().toISOString().slice(0, 10);

function readJson(path, fallback) {
  if (!existsSync(path)) return fallback;
  try { return JSON.parse(readFileSync(path, 'utf8')); }
  catch { fail(`ck: ${path} is not valid JSON. Fix it or move it aside, then retry.`); }
}
function writeAtomic(path, text) {
  mkdirSync(join(path, '..'), { recursive: true });
  const tmp = `${path}.tmp-${process.pid}`;
  writeFileSync(tmp, text);
  renameSync(tmp, path);
}
const writeJson = (path, data) => writeAtomic(path, JSON.stringify(data, null, 2) + '\n');
const registry = () => readJson(REGISTRY, {});
const slugify = (name) => name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '') || 'project';
const samePath = (a, b) => process.platform === 'win32'
  ? resolve(a).toLowerCase() === resolve(b).toLowerCase() : resolve(a) === resolve(b);

function entries() {
  return Object.entries(registry())
    .map(([path, info]) => ({ path, ...info }))
    .sort((a, b) => String(a.contextDir).localeCompare(String(b.contextDir)));
}
function contextFile(dir) { return join(CONTEXTS, dir, 'context.json'); }
function loadContext(dir) { return readJson(contextFile(dir), null); }

function resolveProject(arg) {
  const all = entries();
  if (arg) {
    if (/^\d+$/.test(arg)) return all[Number(arg) - 1] || null;
    const q = arg.toLowerCase();
    return all.find((e) => e.name.toLowerCase() === q || e.contextDir === arg)
      || all.find((e) => e.name.toLowerCase().startsWith(q))
      || all.find((e) => e.name.toLowerCase().includes(q)) || null;
  }
  // Exact path, else the registered ancestor closest to cwd.
  return all.filter((e) => samePath(e.path, cwd) || cwd.startsWith(resolve(e.path) + sep))
    .sort((a, b) => b.path.length - a.path.length)[0] || null;
}
function requireProject(arg) {
  const found = resolveProject(arg);
  if (!found) fail(arg ? `No project matching "${arg}". Run list to see registered projects.`
                        : 'This directory is not registered. Run init first.');
  const ctx = loadContext(found.contextDir);
  if (!ctx) fail(`ck: context data for "${found.name}" is missing or unreadable.`);
  return { entry: found, ctx };
}


// --- shared helpers: dates, ids, git, native memory ------------------------
const shortId = () => randomBytes(4).toString('hex');
function daysAgoLabel(dateStr) {
  if (!dateStr) return 'unknown';
  const diff = Math.floor((Date.now() - new Date(dateStr)) / 86400000);
  return diff <= 0 ? 'Today' : diff === 1 ? '1 day ago' : `${diff} days ago`;
}
function staleness(dateStr) {
  if (!dateStr) return ['○', 'Stale'];
  const diff = Math.floor((Date.now() - new Date(dateStr)) / 86400000);
  return diff < 1 ? ['●', 'Active'] : diff <= 5 ? ['◐', 'Warm'] : ['○', 'Stale'];
}
function runGit(args, dir) {
  try {
    const r = spawnSync('git', ['-C', dir, ...args], { timeout: 3000, encoding: 'utf8' });
    return r.status === 0 ? r.stdout.trim() : null;
  } catch { return null; }
}
function gitCommitsSince(dir, since) {
  if (!since || !existsSync(join(dir, '.git'))) return 0;
  const log = runGit(['log', '--oneline', `--since=${since}`], dir);
  return log ? log.split('\n').filter(Boolean).length : 0;
}
function gitActivitySummary(dir, since) {
  const commits = gitCommitsSince(dir, since);
  if (!commits) return null;
  const count = Number(runGit(['rev-list', '--count', 'HEAD', `--since=${since}`], dir)) || commits;
  const diff = runGit(['diff', '--shortstat', `HEAD~${Math.min(count, 50)}..HEAD`], dir);
  const files = diff?.match(/(\d+) file/)?.[1];
  const base = `${commits} commit${commits === 1 ? '' : 's'}`;
  return files ? `${base}, ${files} file${files === '1' ? '' : 's'} changed` : base;
}
// Host native-memory directory: path with every non-alphanumeric char -> '-'
const nativeMemoryDir = (abs) => join(homedir(), '.claude', 'projects', abs.replace(/[^A-Za-z0-9]/g, '-'), 'memory');
function currentSessionId() {
  try { return JSON.parse(readFileSync(CURRENT_SESSION, 'utf8')).sessionId || shortId(); }
  catch { return shortId(); }
}
const displayName = (ctx) => ctx.displayName ?? ctx.name;
const lastSession = (ctx) => (ctx.sessions || []).at(-1);

function renderMd(ctx) {
  const latest = lastSession(ctx);
  const lines = ['<!-- Generated by ck — edit via the ck commands, not by hand -->',
    `# Project: ${displayName(ctx)}`, `> Path: ${ctx.path}`];
  if (ctx.repo) lines.push(`> Repo: ${ctx.repo}`);
  lines.push(`> Last Session: ${latest?.date || 'never'} | Sessions: ${(ctx.sessions || []).length}`, '',
    '## What This Is', ctx.description || '_Not set._', '',
    '## Tech Stack', ctx.stack?.length ? ctx.stack.join(', ') : '_Not set._', '',
    '## Current Goal', ctx.goal || '_Not set._', '',
    '## Where I Left Off', latest?.leftOff || '_Not yet recorded. Save after your first session._', '',
    '## Next Steps', ...(latest?.nextSteps?.length ? latest.nextSteps.map((n, i) => `${i + 1}. ${n}`) : ['_Not yet recorded._']), '',
    '## Blockers', ...(latest?.blockers?.length ? latest.blockers.map((b) => `- ${b}`) : ['- None']), '',
    '## Do Not Do', ...(ctx.constraints?.length ? ctx.constraints.map((c) => `- ${c}`) : ['- None specified']), '');
  const decisions = (ctx.sessions || []).flatMap((x) => (x.decisions || []).map((d) => ({ ...d, date: x.date })));
  lines.push('## Decisions Made', '| Decision | Why | Date |', '|----------|-----|------|',
    ...(decisions.length ? decisions.map((d) => `| ${d.what} | ${d.why || ''} | ${d.date || ''} |`) : ['| _(none yet)_ | | |']), '');
  if ((ctx.sessions || []).length > 1) {
    lines.push('## Session History');
    for (const x of [...ctx.sessions].reverse()) {
      lines.push(`### ${x.date} — ${x.summary || 'Session'}`);
      if (x.gitActivity) lines.push(`_${x.gitActivity}_`);
      if (x.leftOff) lines.push(`**Left off:** ${x.leftOff}`);
    }
    lines.push('');
  }
  return lines.join('\n') + '\n';
}
function persist(entry, ctx) {
  ctx.updatedAt = today();
  writeJson(contextFile(entry.contextDir), ctx);
  writeAtomic(join(CONTEXTS, entry.contextDir, 'CONTEXT.md'), renderMd(ctx));
  const reg = registry();
  if (reg[entry.path]) { reg[entry.path].lastUpdated = ctx.updatedAt; writeJson(REGISTRY, reg); }
}
function briefing(ctx) {
  const last = lastSession(ctx) || {};
  const W = 57;
  const pad = (v, w) => { const t = String(v ?? ''); return t.length > w ? t.slice(0, w - 1) + '…' : t.padEnd(w); };
  const row = (label, value) => `│  ${label} → ${pad(value, W - label.length - 7)}│`;
  const lines = [`┌${'─'.repeat(W)}┐`,
    `│  RESUMING: ${pad(displayName(ctx), W - 12)}│`,
    `│  Last session: ${pad(`${daysAgoLabel(last.date)}  |  Sessions: ${(ctx.sessions || []).length}`, W - 16)}│`];
  if (last.id) lines.push(`│  Session ID: ${pad(String(last.id).slice(0, 8), W - 14)}│`);
  lines.push(`├${'─'.repeat(W)}┤`, row('WHAT IT IS', ctx.description || '—'),
    row('STACK     ', ctx.stack?.join(', ') || '—'), row('PATH      ', ctx.path));
  if (ctx.repo) lines.push(row('REPO      ', ctx.repo));
  lines.push(row('GOAL      ', ctx.goal || '—'), `├${'─'.repeat(W)}┤`,
    `│  WHERE I LEFT OFF${' '.repeat(W - 18)}│`,
    ...(last.leftOff || '—').split('\n').filter(Boolean).map((l) => `│    • ${pad(l, W - 7)}│`),
    `├${'─'.repeat(W)}┤`, `│  NEXT STEPS${' '.repeat(W - 12)}│`,
    ...(last.nextSteps?.length ? last.nextSteps.map((n, i) => `│    ${i + 1}. ${pad(n, W - 8)}│`) : [`│    —${' '.repeat(W - 5)}│`]),
    `│  BLOCKERS → ${pad(last.blockers?.length ? last.blockers.join(', ') : 'None', W - 13)}│`);
  if (last.gitActivity) lines.push(`│  GIT      → ${pad(last.gitActivity, W - 13)}│`);
  if (ctx.constraints?.length) lines.push(`│  DO NOT   → ${pad(ctx.constraints.join('; '), W - 13)}│`);
  lines.push(`└${'─'.repeat(W)}┘`);
  return lines.join('\n');
}
function infoBlock(ctx) {
  const last = lastSession(ctx) || {};
  const sepLine = '─'.repeat(44);
  const lines = [`ck: ${displayName(ctx)}`, sepLine, `PATH     ${ctx.path}`];
  if (ctx.repo) lines.push(`REPO     ${ctx.repo}`);
  if (last.id) lines.push(`SESSION  ${String(last.id).slice(0, 8)}`);
  lines.push(`GOAL     ${ctx.goal || '—'}`, sepLine, 'WHERE I LEFT OFF',
    ...(last.leftOff || '—').split('\n').filter(Boolean).map((l) => `  • ${l}`), 'NEXT STEPS',
    ...(last.nextSteps?.length ? last.nextSteps.map((n, i) => `  ${i + 1}. ${n}`) : ['  —']), 'BLOCKERS',
    ...(last.blockers?.length ? last.blockers.map((b) => `  • ${b}`) : ['  • None']));
  return lines.join('\n');
}
function listTable(all) {
  const rows = all.map((e, i) => {
    const ctx = loadContext(e.contextDir);
    const last = ctx ? lastSession(ctx) || {} : {};
    const [icon, label] = staleness(last.date);
    return [String(i + 1), ((ctx ? displayName(ctx) : e.name) + (samePath(e.path, cwd) ? ' <-' : '')).slice(0, 18),
      `${icon} ${label}`, daysAgoLabel(last.date).slice(0, 10),
      last.id ? String(last.id).slice(0, 8) : '—', (last.summary || '—').slice(0, 34)];
  });
  const head = ['#', 'Project', 'Status', 'Last Seen', 'Session', 'Last Summary'];
  const widths = head.map((h, i) => Math.max(h.length, ...rows.map((r) => r[i].length)));
  const hr = '+' + widths.map((w) => '-'.repeat(w + 2)).join('+') + '+';
  const fmt = (r) => '|' + r.map((c, i) => ` ${c.padEnd(widths[i])} `).join('|') + '|';
  return [hr, fmt(head), hr, ...rows.map(fmt), hr].join('\n');
}

// --- init: detect, print JSON draft for confirmation -----------------------
function detect() {
  const draft = { name: basename(cwd).toLowerCase().replace(/\s+/g, '-'), path: cwd, description: null, stack: [], goal: null,
                  constraints: [], repo: null, alreadyRegistered: !!resolveProject() };
  const read = (f) => existsSync(join(cwd, f)) ? readFileSync(join(cwd, f), 'utf8') : null;
  const pkgRaw = read('package.json');
  if (pkgRaw) {
    try {
      const pkg = JSON.parse(pkgRaw);
      if (pkg.name) draft.name = pkg.name.replace(/^@[^/]+\//, '');
      draft.description = pkg.description || null;
      const deps = { ...pkg.dependencies, ...pkg.devDependencies };
      const known = { next: 'Next.js', react: 'React', vue: 'Vue', svelte: 'Svelte', astro: 'Astro',
        express: 'Express', fastify: 'Fastify', hono: 'Hono', nestjs: 'NestJS', typescript: 'TypeScript',
        prisma: 'Prisma', drizzle: 'Drizzle ORM', '@neondatabase/serverless': 'Neon',
        '@upstash/redis': 'Upstash Redis', '@clerk/nextjs': 'Clerk', stripe: 'Stripe',
        tailwindcss: 'Tailwind CSS' };
      for (const [dep, label] of Object.entries(known)) if (deps[dep]) draft.stack.push(label);
      if (!draft.stack.includes('Node.js')) draft.stack.unshift('Node.js');
    } catch { /* malformed package.json: keep defaults */ }
  }
  for (const [file, label] of [['pyproject.toml', 'Python'], ['requirements.txt', 'Python'],
      ['go.mod', 'Go'], ['Cargo.toml', 'Rust'], ['pubspec.yaml', 'Flutter/Dart'], ['Gemfile', 'Ruby']]) {
    if (existsSync(join(cwd, file)) && !draft.stack.includes(label)) draft.stack.push(label);
  }
  if (existsSync(join(cwd, 'tsconfig.json')) && !draft.stack.includes('TypeScript')) draft.stack.push('TypeScript');
  // Manifest names (only fill when package.json gave none worth keeping)
  const goMod = read('go.mod');
  if (goMod && draft.name === basename(cwd)) draft.name = goMod.match(/^module\s+(\S+)/m)?.[1].split('/').pop() || draft.name;
  for (const f of ['Cargo.toml', 'pyproject.toml']) {
    const raw = read(f);
    if (raw && draft.name === basename(cwd)) draft.name = raw.match(/^name\s*=\s*"(.+?)"/m)?.[1] || draft.name;
  }
  // CLAUDE.md sections: Current Goal / Do Not Do / Tech Stack / What This Is|About
  const claudeMd = read('CLAUDE.md');
  if (claudeMd) {
    const section = (h) => claudeMd.match(new RegExp(`## ${h}\\n([\\s\\S]*?)(?=\\n## |$)`))?.[1]?.trim() || null;
    const goal = section('Current Goal');
    if (goal && !draft.goal) draft.goal = goal.split('\n')[0].trim();
    const doNot = section('Do Not Do');
    if (doNot) draft.constraints = doNot.split('\n').filter((l) => /^[-*]\s+/.test(l)).map((l) => l.replace(/^[-*]\s+/, '').trim());
    const stackSec = section('Tech Stack');
    if (stackSec && !draft.stack.length) draft.stack = stackSec.split(/[,\n]/).map((x) => x.replace(/^[-*]\s+/, '').trim()).filter(Boolean);
    const what = section('What This Is') || section('About');
    if (what && !draft.description) draft.description = what.split('\n')[0].trim();
  }
  if (!draft.description) {
    const readme = read('README.md');
    // First non-header, non-badge, non-quote, non-link paragraph line
    const line = readme?.split('\n').map((l) => l.trim())
      .find((l) => l && !l.startsWith('#') && !l.startsWith('!') && !l.startsWith('>')
        && !l.startsWith('[') && l !== '---' && l !== '___');
    if (line) draft.description = line.slice(0, 120);
  }
  const gitConfig = read(join('.git', 'config'));
  draft.repo = gitConfig?.match(/url\s*=\s*(\S+)/)?.[1] || null;
  return draft;
}

// --- save: JSON on stdin ----------------------------------------------------
function readStdinJson() {
  let raw = '';
  try { raw = readFileSync(0, 'utf8').trim(); } catch { /* no stdin */ }
  if (!raw) fail('ck save: expected JSON on stdin.');
  try { return JSON.parse(raw); } catch (e) {
    console.error(`ck save: invalid JSON on stdin — ${e.message}`);
    console.log('Expected schema (save):  {"summary":"...","leftOff":"...","nextSteps":["..."],"decisions":[{"what":"...","why":"..."}],"blockers":["..."]}');
    console.log('Expected schema (--init): {"name":"...","path":"...","description":"...","stack":["..."],"goal":"...","constraints":["..."]}');
    process.exit(1);
  }
}
const strList = (v) => Array.isArray(v) ? v.filter((x) => typeof x === 'string' && x.trim()).map((x) => x.trim()) : [];

function saveInit(input) {
  if (!input.name || !input.path) fail('ck save --init: "name" and "path" are required.');
  const projectPath = resolve(input.path);
  const reg = registry();
  const existingKey = Object.keys(reg).find((p) => samePath(p, projectPath));
  if (existingKey) {
    const prev = loadContext(reg[existingKey].contextDir);
    const readable = Array.isArray(prev?.sessions) && prev.sessions.every((x) => x && typeof x === 'object');
    if (!readable && existsSync(contextFile(reg[existingKey].contextDir)))
      fail(`ck init: ${contextFile(reg[existingKey].contextDir)} is not a readable ck context. Nothing changed; fix or move it, then retry.`);
    if (!readable && existsSync(join(CONTEXTS, reg[existingKey].contextDir, 'CONTEXT.md')))
      fail('ck init: this project has v1 data (CONTEXT.md, no context.json). Nothing changed; run migrate first.');
  }
  // Names with no ASCII letters/digits slugify to 'project'; disambiguate by path hash
  let contextDir = existingKey ? reg[existingKey].contextDir
    : (slugify(input.name) === 'project' && !/[a-z0-9]/i.test(input.name)
        ? `project-${createHash('sha256').update(projectPath).digest('hex').slice(0, 8)}`
        : slugify(input.name));
  if (!existingKey) {
    const taken = new Set(Object.values(reg).map((r) => r.contextDir));
    let n = 2; const base = contextDir;
    while (taken.has(contextDir)) contextDir = `${base}-${n++}`;
  }
  const previous = loadContext(contextDir);
  const ctx = { version: 2, name: contextDir, displayName: String(input.name), path: projectPath,
    description: input.description || null,
    stack: Array.isArray(input.stack) ? strList(input.stack) : (input.stack ? [String(input.stack)] : []),
    goal: input.goal || null, constraints: strList(input.constraints),
    repo: input.repo || null, createdAt: previous?.createdAt || today(),
    sessions: previous?.sessions || [] };
  reg[existingKey ?? projectPath] = { name: ctx.displayName, contextDir, lastUpdated: today() };
  writeJson(REGISTRY, reg);
  persist({ path: projectPath, contextDir }, ctx);
  console.log(`✓ Project '${ctx.displayName}' registered.`);
  console.log('  Use save to record session state and resume to reload it next time.');
}
function saveSession(input) {
  const { entry, ctx } = requireProject();
  ctx.sessions = ctx.sessions || [];
  const sessionId = currentSessionId();
  const gitActivity = gitActivitySummary(cwd, lastSession(ctx)?.date);
  const session = { id: sessionId, date: today(),
    summary: String(input.summary || 'Session saved'),
    leftOff: input.leftOff || null,
    nextSteps: Array.isArray(input.nextSteps) ? strList(input.nextSteps)
      : (input.nextSteps ? [String(input.nextSteps)] : []),
    decisions: (Array.isArray(input.decisions) ? input.decisions : [])
      .filter((d) => d && d.what).map((d) => ({ what: String(d.what), why: String(d.why || '') })),
    blockers: strList(input.blockers),
    ...(gitActivity ? { gitActivity } : {}) };
  const existingIdx = ctx.sessions.findIndex((x) => x.id === sessionId);
  if (existingIdx >= 0) ctx.sessions[existingIdx] = session; // re-save replaces, never duplicates
  else ctx.sessions.push(session);
  if (typeof input.goal === 'string' && input.goal.trim() && input.goal.trim() !== ctx.goal) ctx.goal = input.goal.trim();
  persist(entry, ctx);
  // Native-memory entry (best effort: failure warns, never blocks the save)
  try {
    const memDir = nativeMemoryDir(cwd);
    mkdirSync(memDir, { recursive: true });
    const block = (items, fmt) => items.length ? items.map(fmt).join('\n') : '- None';
    writeFileSync(join(memDir, `ck_${today()}_${String(sessionId).slice(0, 8)}.md`), [
      '---', `name: ${JSON.stringify(`Session ${today()} — ${session.summary}`)}`,
      `description: Key decisions and outcomes from ck session ${String(sessionId).slice(0, 8)}`,
      'type: project', 'source: ck', `sessionId: ${sessionId}`, '---', '',
      `# Session: ${session.summary}`, '', '## Decisions',
      session.decisions.length ? block(session.decisions, (d) => `- **${d.what}**: ${d.why}`) : '- None this session',
      '', '## Left Off', session.leftOff || '—', '', '## Next Steps',
      session.nextSteps.length ? block(session.nextSteps, (n, i) => `${i + 1}. ${n}`) : '- None recorded',
      '', '## Blockers', block(session.blockers, (b) => `- ${b}`), '',
      ...(gitActivity ? ['## Git Activity', gitActivity, ''] : []),
    ].join('\n'));
  } catch (e) { process.stderr.write(`ck: warning — could not write native memory entry: ${e.message}
`); }
  console.log(`✓ Saved. Session: ${String(sessionId).slice(0, 8)}`);
  if (gitActivity) console.log(`  Git: ${gitActivity}`);
  console.log('  See you next time.');
}

// --- migrate: v1 (meta.json + CONTEXT.md) -> v2 context.json ---------------
function migrate(dryRun) {
  if (dryRun) console.log('ck migrate — DRY RUN (no files will be written)\n');
  const reg = registry();
  let migrated = 0, skipped = 0, errors = 0;
  const bulletRe = /^(?:[-*]|\d+\.)\s+/;
  const sectionOf = (md, h) => md.match(new RegExp(`## ${h}[ \\t]*\\r?\\n([\\s\\S]*?)(?=\\r?\\n## |$)`))?.[1]?.trim() || null;
  const bullets = (text) => !text ? [] : text.split(/\r?\n/).map((l) => l.trim())
    .filter((l) => bulletRe.test(l)).map((l) => l.replace(bulletRe, '').trim()).filter(Boolean);
  const decisionsTable = (text) => {
    if (!text) return [];
    const rows = [];
    for (const line of text.split('\n')) {
      if (!line.startsWith('|') || /^[|\s-]+$/.test(line)) continue;
      const cols = line.split('|').map((c) => c.trim()).slice(1, 4);
      if (cols[0] && !cols[0].startsWith('Decision') && !cols[0].startsWith('_'))
        rows.push({ what: cols[0], why: cols[1] || '', date: cols[2] || '' });
    }
    return rows;
  };
  // "Where I Left Off" may hold several "Session N (date):" blocks
  const parseLeftOff = (text) => {
    if (!text) return [{ leftOff: null }];
    const norm = (body) => body.split(/\r?\n/).map((l) => l.trim()).filter(Boolean)
      .map((l) => l.replace(bulletRe, '').trim()).filter(Boolean).join('\n');
    const blocks = text.split(/(?=Session \d+)/).filter((b) => b.trim());
    if (blocks.length > 1) return blocks.map((b) => ({
      date: b.match(/\((\d{4}-\d{2}-\d{2})\)/)?.[1] || null,
      leftOff: norm(b.replace(/^Session \d+[^\r\n]*(?:\r?\n|$)/, '')) }));
    return [{ leftOff: norm(text) }];
  };
  for (const [projectPath, info] of Object.entries(reg)) {
    const dir = info.contextDir;
    const metaPath = join(CONTEXTS, dir, 'meta.json');
    if (existsSync(contextFile(dir))) {
      let existing = null;
      try { existing = JSON.parse(readFileSync(contextFile(dir), 'utf8')); } catch { /* unreadable */ }
      if (existing?.version === 2 && Array.isArray(existing.sessions)
          && existing.sessions.every((x) => x && typeof x === 'object')) {
        console.log(`  ✓ ${dir} — already v2, skipping`); skipped++;
      } else { console.log(`  ✗ ${dir}: context.json is not a readable ck context; skipping without changes`); errors++; }
      continue;
    }
    console.log(`\n  → Migrating: ${dir}`);
    try {
      const md = existsSync(join(CONTEXTS, dir, 'CONTEXT.md'))
        ? readFileSync(join(CONTEXTS, dir, 'CONTEXT.md'), 'utf8').replace(/\r\n/g, '\n') : '';
      let meta = {};
      if (existsSync(metaPath)) {
        try { meta = JSON.parse(readFileSync(metaPath, 'utf8')); }
        catch (e) { console.warn(`  ! ${dir}: invalid meta.json, continuing with defaults (${e.message})`); }
      }
      const description = sectionOf(md, 'What This Is') || sectionOf(md, 'About') || meta.description || null;
      const stack = (sectionOf(md, 'Tech Stack') || '').split(/[,\n]/)
        .map((x) => x.replace(/^[-*]\s+/, '').trim()).filter(Boolean);
      const goal = (sectionOf(md, 'Current Goal') || '').split('\n')[0].trim() || meta.goal || null;
      const constraints = bullets(sectionOf(md, 'Do Not Do'));
      const decisions = decisionsTable(sectionOf(md, 'Decisions Made'));
      const nextSteps = bullets(sectionOf(md, 'Next Steps'));
      const blockers = bullets(sectionOf(md, 'Blockers')).filter((b) => b.toLowerCase() !== 'none');
      const leftOffs = parseLeftOff(sectionOf(md, 'Where I Left Off'));
      const sessions = leftOffs.map((lo, i) => {
        const isLast = i === leftOffs.length - 1;
        return { id: isLast && meta.lastSessionId ? String(meta.lastSessionId).slice(0, 8) : shortId(),
          date: lo.date || meta.lastUpdated || today(),
          summary: isLast ? (meta.lastSessionSummary || 'Migrated from v1') : `Session ${i + 1} (migrated)`,
          leftOff: lo.leftOff, nextSteps: isLast ? nextSteps : [],
          decisions: isLast ? decisions : [], blockers: isLast ? blockers : [] };
      });
      const ctx = { version: 2, name: dir, displayName: info.name || meta.name || dir,
        path: meta.path || projectPath, description,
        stack: stack.length ? stack : strList(meta.stack), goal, constraints,
        repo: meta.repo || null, createdAt: meta.lastUpdated || today(), sessions };
      if (dryRun) {
        console.log(`    description: ${description?.slice(0, 60) || '(none)'}`);
        console.log(`    stack:       ${ctx.stack.join(', ') || '(none)'}`);
        console.log(`    goal:        ${goal?.slice(0, 60) || '(none)'}`);
        console.log(`    sessions:    ${sessions.length}`);
        console.log(`    decisions:   ${decisions.length}`);
        console.log(`    nextSteps:   ${nextSteps.length}`);
        migrated++; continue;
      }
      if (existsSync(metaPath)) renameSync(metaPath, `${metaPath}.v1-backup`);
      writeJson(contextFile(dir), ctx);
      writeAtomic(join(CONTEXTS, dir, 'CONTEXT.md'), renderMd(ctx));
      reg[projectPath].lastUpdated = today();
      console.log(`    ✓ Migrated — ${sessions.length} session(s), ${decisions.length} decision(s)`);
      migrated++;
    } catch (e) { console.log(`    ✗ Error: ${e.message}`); errors++; }
  }
  if (!dryRun && migrated > 0) writeJson(REGISTRY, reg);
  console.log(`\nck migrate: ${migrated} migrated, ${skipped} already v2, ${errors} errors`);
  if (dryRun) console.log('Run without --dry-run to apply.');
  if (errors > 0) process.exit(1);
}

// --- hook: SessionStart injection -------------------------------------------
// Reads host JSON on stdin (session_id), records current-session.json, and
// emits {"additionalContext": ...}: compact brief for a registered project
// (with unsaved-session, git-activity, and goal-mismatch warnings), or a
// mini portfolio of the 3 most recent projects elsewhere. Silent when empty.
function hook() {
  let sessionId = null;
  try { sessionId = JSON.parse(readFileSync(0, 'utf8')).session_id || null; } catch { /* no stdin */ }
  const found = resolveProject();
  const prev = (() => { try { return JSON.parse(readFileSync(CURRENT_SESSION, 'utf8')); } catch { return null; } })();
  try {
    mkdirSync(HOME, { recursive: true });
    writeFileSync(CURRENT_SESSION, JSON.stringify(
      { sessionId, projectPath: cwd, projectName: found?.name || null, startedAt: new Date().toISOString() }, null, 2));
  } catch { /* non-fatal */ }
  const parts = [];
  const ctx = found && loadContext(found.contextDir);
  if (ctx) {
    const last = lastSession(ctx) || {};
    const sessionDate = last.date || ctx.createdAt;
    const lines = [
      `ck: ${displayName(ctx)} | ${daysAgoLabel(sessionDate).toLowerCase()} | ${(ctx.sessions || []).length} session${(ctx.sessions || []).length === 1 ? '' : 's'}`,
      `Goal: ${ctx.goal || '—'}`,
      last.leftOff ? `Left off: ${last.leftOff.split('\n')[0]}` : null,
      last.nextSteps?.length ? `Next: ${last.nextSteps.slice(0, 2).join(' · ')}` : null,
    ].filter(Boolean);
    if (prev?.sessionId && prev.sessionId !== sessionId
        && !(ctx.sessions || []).some((x) => x.id === prev.sessionId))
      lines.push("WARNING Last session wasn't saved — run /ck:save to capture it");
    const commits = gitCommitsSince(cwd, sessionDate);
    if (commits) lines.push(`Git: ${commits} commit${commits === 1 ? '' : 's'} since last session`);
    let claudeGoal = null;
    try {
      const md = readFileSync(join(cwd, 'CLAUDE.md'), 'utf8');
      claudeGoal = md.match(/## Current Goal\n([\s\S]*?)(?=\n## |$)/)?.[1].trim().split('\n')[0].trim() || null;
    } catch { /* no CLAUDE.md */ }
    if (claudeGoal && ctx.goal && claudeGoal.toLowerCase() !== ctx.goal.toLowerCase()) {
      lines.push(`WARNING Goal mismatch — ck: "${ctx.goal.slice(0, 40)}" · CLAUDE.md: "${claudeGoal.slice(0, 40)}"`);
      lines.push('   Run /ck:save with updated goal to sync');
    }
    parts.push(`---\n## ck: ${displayName(ctx)}\n\n${lines.join('\n')}`);
    parts.push(['---', '## ck: SESSION START', '',
      'IMPORTANT: Display the following as your FIRST message, verbatim:', '',
      '```', lines.join('\n'), '```', '',
      'After the block, add one line: "Ready — what are we working on?"',
      'If you see WARNING lines above, mention them briefly after the block.'].join('\n'));
  } else {
    const recent = entries().map((e) => {
      const c = loadContext(e.contextDir);
      const last = c ? lastSession(c) || {} : {};
      return { name: e.name, lastDate: last.date || '', summary: last.summary || '—' };
    }).sort((a, b) => (b.lastDate > a.lastDate ? 1 : -1)).slice(0, 3);
    if (recent.length) {
      const rows = recent.map((r) => `  ${r.name.padEnd(16).slice(0, 16)}  ${staleness(r.lastDate)[0]}  ${daysAgoLabel(r.lastDate).padEnd(12).slice(0, 12)}  ${r.summary.slice(0, 32)}`);
      const mini = ['ck — recent projects:',
        `  ${'PROJECT'.padEnd(16)}  S  ${'LAST SEEN'.padEnd(12)}  LAST SESSION`,
        `  ${'─'.repeat(68)}`, ...rows, '',
        'Run /ck:list · /ck:resume <name> · /ck:init to register this folder'].join('\n');
      parts.push(['---', '## ck: SESSION START', '',
        'IMPORTANT: Display the following as your FIRST message, verbatim:', '',
        '```', mini, '```'].join('\n'));
    }
  }
  if (parts.length) console.log(JSON.stringify({ additionalContext: parts.join('\n\n---\n\n') }));
}

// --- dispatch ---------------------------------------------------------------
const [command, arg] = process.argv.slice(2);
switch ((command || '').toLowerCase()) {
  case 'init': console.log(JSON.stringify(detect(), null, 2)); break;
  case 'save': process.argv.includes('--init') ? saveInit(readStdinJson()) : saveSession(readStdinJson()); break;
  case 'resume': { const { entry, ctx } = requireProject(arg);
    if (!samePath(entry.path, cwd)) console.log(existsSync(entry.path) ? `→ cd ${entry.path}` : `WARNING Path not found: ${entry.path}`);
    console.log(''); console.log(briefing(ctx)); break; }
  case 'info': { const { ctx } = requireProject(arg); console.log(''); console.log(infoBlock(ctx)); break; }
  case 'list': {
    const all = entries();
    if (!all.length) fail('No projects registered. Run init in a project directory.');
    console.log(''); console.log(listTable(all)); console.log(''); console.log('Resume which? (number or name)');
    break; }
  case 'forget': {
    const found = resolveProject(arg);
    if (!found) fail(arg ? `No project matching "${arg}".` : 'This directory is not registered.');
    const target = resolve(CONTEXTS, found.contextDir);
    const rel = relative(CONTEXTS, target);
    if (!rel || rel.startsWith(`..${sep}`) || isAbsolute(rel)) fail('ck: refusing to delete outside the contexts directory.');
    rmSync(target, { recursive: true, force: true });
    const reg = registry(); delete reg[found.path]; writeJson(REGISTRY, reg);
    console.log(`Context for "${found.name}" removed.`);
    break; }
  case 'migrate': migrate(process.argv.includes('--dry-run')); break;
  case 'hook': hook(); break;
  default:
    fail('Usage: node ck.mjs <init|save [--init]|resume [name|n]|info [name|n]|list|forget [name|n]|migrate [--dry-run]|hook>');
}
