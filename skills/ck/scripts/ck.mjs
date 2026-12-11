#!/usr/bin/env node
// ck — per-project context keeper. Single-file implementation, Node stdlib only.
// Usage: node ck.mjs <init|save|resume|info|list|forget|migrate|hook> [arg]
// Data root: $CK_HOME or ~/.claude/ck
import { existsSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { basename, isAbsolute, join, relative, resolve, sep } from 'node:path';

const HOME = process.env.CK_HOME ? resolve(process.env.CK_HOME) : join(homedir(), '.claude', 'ck');
const CONTEXTS = join(HOME, 'contexts');
const REGISTRY = join(HOME, 'projects.json');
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
    .sort((a, b) => a.name.localeCompare(b.name));
}
function contextFile(dir) { return join(CONTEXTS, dir, 'context.json'); }
function loadContext(dir) { return readJson(contextFile(dir), null); }

function resolveProject(arg) {
  const all = entries();
  if (arg) {
    if (/^\d+$/.test(arg)) return all[Number(arg) - 1] || null;
    return all.find((e) => e.name.toLowerCase() === arg.toLowerCase() || e.contextDir === arg) || null;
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

function renderMd(ctx) {
  const lines = [`# ${ctx.name}`, ''];
  if (ctx.description) lines.push(ctx.description, '');
  lines.push(`- Path: ${ctx.path}`, `- Goal: ${ctx.goal || '(unset)'}`);
  if (ctx.stack?.length) lines.push(`- Stack: ${ctx.stack.join(', ')}`);
  if (ctx.repo) lines.push(`- Repo: ${ctx.repo}`);
  if (ctx.constraints?.length) lines.push('', '## Constraints', ...ctx.constraints.map((c) => `- ${c}`));
  for (const s of ctx.sessions || []) {
    lines.push('', `## Session ${s.date} — ${s.summary}`);
    if (s.leftOff) lines.push(`Left off: ${s.leftOff}`);
    if (s.nextSteps?.length) lines.push('Next steps:', ...s.nextSteps.map((n) => `- ${n}`));
    if (s.decisions?.length) lines.push('Decisions:', ...s.decisions.map((d) => `- ${d.what} — ${d.why}`));
    if (s.blockers?.length) lines.push('Blockers:', ...s.blockers.map((b) => `- ${b}`));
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
  const last = (ctx.sessions || []).at(-1);
  const out = [`${ctx.name} — ${ctx.description || 'no description'}`, `Goal: ${ctx.goal || '(unset)'}`];
  if (ctx.stack?.length) out.push(`Stack: ${ctx.stack.join(', ')}`);
  if (ctx.constraints?.length) out.push(`Constraints: ${ctx.constraints.join('; ')}`);
  if (last) {
    out.push(`Last session (${last.date}): ${last.summary}`);
    if (last.leftOff) out.push(`Left off: ${last.leftOff}`);
    if (last.nextSteps?.length) out.push('Next steps:', ...last.nextSteps.map((n, i) => `  ${i + 1}. ${n}`));
    if (last.blockers?.length) out.push(`Blockers: ${last.blockers.join('; ')}`);
    if (last.decisions?.length) out.push('Recent decisions:', ...last.decisions.map((d) => `  - ${d.what} — ${d.why}`));
  } else out.push('No sessions saved yet.');
  return out.join('\n');
}

// --- init: detect, print JSON draft for confirmation -----------------------
function detect() {
  const draft = { name: basename(cwd), path: cwd, description: null, stack: [], goal: null,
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
        express: 'Express', fastify: 'Fastify', hono: 'Hono', typescript: 'TypeScript',
        prisma: 'Prisma', drizzle: 'Drizzle ORM', tailwindcss: 'Tailwind CSS' };
      for (const [dep, label] of Object.entries(known)) if (deps[dep]) draft.stack.push(label);
      if (!draft.stack.includes('Node.js')) draft.stack.unshift('Node.js');
    } catch { /* malformed package.json: keep defaults */ }
  }
  for (const [file, label] of [['pyproject.toml', 'Python'], ['requirements.txt', 'Python'],
      ['go.mod', 'Go'], ['Cargo.toml', 'Rust'], ['pubspec.yaml', 'Flutter/Dart'], ['Gemfile', 'Ruby']]) {
    if (existsSync(join(cwd, file)) && !draft.stack.includes(label)) draft.stack.push(label);
  }
  if (!draft.description) {
    const readme = read('README.md');
    const para = readme?.split(/\n\s*\n/).map((p) => p.trim())
      .find((p) => p && !p.startsWith('#') && !p.startsWith('!') && !p.startsWith('['));
    if (para) draft.description = para.replace(/\s+/g, ' ').slice(0, 200);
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
  try { return JSON.parse(raw); } catch (e) { fail(`ck save: invalid JSON on stdin (${e.message}).`); }
}
const strList = (v) => Array.isArray(v) ? v.filter((x) => typeof x === 'string' && x.trim()).map((x) => x.trim()) : [];

function saveInit(input) {
  if (!input.name || !input.path) fail('ck save --init: "name" and "path" are required.');
  const projectPath = resolve(input.path);
  const reg = registry();
  const existingKey = Object.keys(reg).find((p) => samePath(p, projectPath));
  let contextDir = existingKey ? reg[existingKey].contextDir : slugify(input.name);
  if (!existingKey) {
    const taken = new Set(Object.values(reg).map((r) => r.contextDir));
    let n = 2; const base = contextDir;
    while (taken.has(contextDir)) contextDir = `${base}-${n++}`;
  }
  const previous = loadContext(contextDir);
  const ctx = { version: 2, name: String(input.name), path: projectPath,
    description: input.description || null, stack: strList(input.stack),
    goal: input.goal || null, constraints: strList(input.constraints),
    repo: input.repo || null, sessions: previous?.sessions || [] };
  reg[projectPath] = { name: ctx.name, contextDir, lastUpdated: today() };
  writeJson(REGISTRY, reg);
  persist({ path: projectPath, contextDir }, ctx);
  console.log(`Registered "${ctx.name}" (${projectPath}). Context stored in ${join(CONTEXTS, contextDir)}.`);
}
function saveSession(input) {
  if (!input.summary) fail('ck save: "summary" is required.');
  const { entry, ctx } = requireProject();
  ctx.sessions = ctx.sessions || [];
  ctx.sessions.push({ date: today(), summary: String(input.summary),
    leftOff: input.leftOff || null, nextSteps: strList(input.nextSteps),
    decisions: (Array.isArray(input.decisions) ? input.decisions : [])
      .filter((d) => d && d.what).map((d) => ({ what: String(d.what), why: String(d.why || '') })),
    blockers: strList(input.blockers) });
  if (typeof input.goal === 'string' && input.goal.trim()) ctx.goal = input.goal.trim();
  persist(entry, ctx);
  console.log(`Saved session for "${ctx.name}": ${input.summary}`);
}

// --- migrate: v1 (meta.json + CONTEXT.md) -> v2 context.json ---------------
function migrate(dryRun) {
  if (!existsSync(CONTEXTS)) { console.log('Nothing to migrate.'); return; }
  let count = 0;
  for (const dir of readdirSync(CONTEXTS)) {
    const metaPath = join(CONTEXTS, dir, 'meta.json');
    if (!existsSync(metaPath) || existsSync(contextFile(dir))) continue;
    const meta = readJson(metaPath, {});
    const md = existsSync(join(CONTEXTS, dir, 'CONTEXT.md'))
      ? readFileSync(join(CONTEXTS, dir, 'CONTEXT.md'), 'utf8') : '';
    const section = (title) => md.match(new RegExp(`## ${title}\\s*\\n([\\s\\S]*?)(?=\\n## |$)`))?.[1]?.trim() || '';
    const bullets = (text) => text.split('\n').map((l) => l.replace(/^\s*(?:[-*]|\d+\.)\s+/, '').trim()).filter(Boolean);
    const ctx = { version: 2, name: meta.name || dir, path: meta.path || '',
      description: meta.description || null, stack: strList(meta.stack),
      goal: meta.goal || section('Goal') || null, constraints: strList(meta.constraints),
      repo: meta.repo || null,
      sessions: [{ date: meta.lastUpdated || today(), summary: 'Migrated from v1 context',
        leftOff: section('Where I Left Off') || null, nextSteps: bullets(section('Next Steps')),
        decisions: [], blockers: bullets(section('Blockers')) }] };
    console.log(`${dryRun ? '[dry-run] would migrate' : 'Migrating'} ${dir} -> context.json`);
    if (!dryRun) {
      writeJson(contextFile(dir), ctx);
      renameSync(metaPath, `${metaPath}.v1-backup`);
      writeAtomic(join(CONTEXTS, dir, 'CONTEXT.md'), renderMd(ctx));
    }
    count++;
  }
  console.log(count ? `${count} project(s) ${dryRun ? 'ready to migrate' : 'migrated'}; v1 meta kept as meta.json.v1-backup.`
                    : 'No v1 projects found.');
}

// --- dispatch ---------------------------------------------------------------
const [command, arg] = process.argv.slice(2);
switch ((command || '').toLowerCase()) {
  case 'init': console.log(JSON.stringify(detect(), null, 2)); break;
  case 'save': process.argv.includes('--init') ? saveInit(readStdinJson()) : saveSession(readStdinJson()); break;
  case 'resume': { const { ctx } = requireProject(arg); console.log(briefing(ctx)); break; }
  case 'info': {
    const { ctx } = requireProject(arg);
    const last = (ctx.sessions || []).at(-1);
    console.log(`${ctx.name} · updated ${ctx.updatedAt || 'unknown'} · ${(ctx.sessions || []).length} session(s)` +
      (last ? `\nLast: ${last.summary}` : '') + (last?.nextSteps?.[0] ? `\nNext: ${last.nextSteps[0]}` : ''));
    break; }
  case 'list': {
    const all = entries();
    if (!all.length) fail('No projects registered. Run init in a project directory.');
    all.forEach((e, i) => console.log(`${i + 1}. ${e.name} — ${e.path} (updated ${e.lastUpdated || '?'})`));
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
  case 'hook': { // SessionStart: compact brief, silent when unregistered
    const found = resolveProject();
    const ctx = found && loadContext(found.contextDir);
    if (ctx) console.log(`[ck] ${briefing(ctx).split('\n').slice(0, 6).join('\n')}`);
    break; }
  default:
    fail('Usage: node ck.mjs <init|save [--init]|resume [name|n]|info [name|n]|list|forget [name|n]|migrate [--dry-run]|hook>');
}
