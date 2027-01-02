#!/usr/bin/env node
/**
 * scripts/update-claude-md.js
 * 
 * Utility implementing Anthropic's Workflow 5:
 * Analyzes git diffs, extracts learned rules/commands, and safely appends them
 * to the project's CLAUDE.md file.
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

function getGitSummary() {
  try {
    const status = execSync('git status --short', { encoding: 'utf8' }).trim();
    const lastCommit = execSync('git log -1 --pretty=format:"%h - %s (%an)"', { encoding: 'utf8' }).trim();
    const diffStat = execSync('git diff --stat HEAD~1 2>/dev/null || git diff --stat', { encoding: 'utf8' }).trim();
    return { status, lastCommit, diffStat };
  } catch (err) {
    return { status: 'Not inside a git repository or no commits yet', lastCommit: '', diffStat: '' };
  }
}

function updateClaudeMd(newRuleSection) {
  const claudeMdPath = path.resolve(process.cwd(), 'CLAUDE.md');
  const timestamp = new Date().toISOString().split('T')[0];

  const header = `\n## Session Learnings & Guidelines (${timestamp})\n\n`;
  const contentToAppend = header + newRuleSection.trim() + '\n';

  if (!fs.existsSync(claudeMdPath)) {
    fs.writeFileSync(claudeMdPath, '# Project Guidelines (CLAUDE.md)\n' + contentToAppend, 'utf8');
    console.log(`[+] Created new CLAUDE.md at ${claudeMdPath}`);
  } else {
    fs.appendFileSync(claudeMdPath, contentToAppend, 'utf8');
    console.log(`[+] Appended session learnings to ${claudeMdPath}`);
  }
}

const args = process.argv.slice(2);
if (args.length === 0 || args[0] === '--help') {
  console.log('Usage: node update-claude-md.js "<rule or learning description>"');
  console.log('\nGit Context:');
  const summary = getGitSummary();
  console.log('Status:\n' + (summary.status || 'Clean'));
  console.log('Last Commit: ' + summary.lastCommit);
  console.log('Diff Stat:\n' + summary.diffStat);
  process.exit(0);
}

const ruleText = args.join(' ');
updateClaudeMd(ruleText);
