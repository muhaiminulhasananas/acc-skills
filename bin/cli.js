#!/usr/bin/env node
// SkillForge (ACC Skills) installer
// Copies 512 skills to ~/.claude/skills and 163 agents to ~/.claude/agents.
// If ~/workspace/custom-agents exists (Muse), also copies muse-agents there.
const fs = require('fs');
const path = require('path');
const os = require('os');

const root = path.join(__dirname, '..');
const home = os.homedir();

function copyDir(src, dest) {
  fs.mkdirSync(dest, { recursive: true });
  let count = 0;
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    const s = path.join(src, entry.name);
    const d = path.join(dest, entry.name);
    if (entry.isDirectory()) {
      count += copyDir(s, d);
    } else if (entry.isFile()) {
      fs.copyFileSync(s, d);
      count++;
    }
  }
  return count;
}

function countDirs(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).filter(e => e.isDirectory()).length;
}
function countMd(dir) {
  return fs.readdirSync(dir).filter(f => f.endsWith('.md') && f !== 'INDEX.md').length;
}

const skillsSrc = path.join(root, 'skills');
const agentsSrc = path.join(root, 'agents');
const museSrc = path.join(root, 'muse-agents');

const skillsDest = process.env.CLAUDE_SKILLS_DIR || path.join(home, '.claude', 'skills');
const agentsDest = process.env.CLAUDE_AGENTS_DIR || path.join(home, '.claude', 'agents');

console.log('🔨 SkillForge — installing skills & agents...\n');

copyDir(skillsSrc, skillsDest);
console.log(`✅ Installed ${countDirs(skillsSrc)} skills  → ${skillsDest}`);

copyDir(agentsSrc, agentsDest);
console.log(`✅ Installed ${countMd(agentsSrc)} agents  → ${agentsDest}`);

const museDest = path.join(home, 'workspace', 'custom-agents');
if (fs.existsSync(museDest) && fs.existsSync(museSrc)) {
  copyDir(museSrc, museDest);
  console.log(`✅ Installed ${countMd(museSrc)} Muse agents → ${museDest}`);
}

console.log('\n🎉 Done! Restart your AI agent to pick up the new skills.');
