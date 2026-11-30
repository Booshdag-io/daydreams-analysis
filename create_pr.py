import subprocess

body = """Implements the destructive command blocker hook as requested in issue #3.

## Changes
- hooks/pre-tool-use-destructive-blocker.py: Main hook (Python)
- hooks/install.py: 2-command installer script
- hooks/test_pre_tool_use.py: Comprehensive test suite
- hooks/README.md: Documentation

## Acceptance Criteria Met
- [x] Hook follows Claude Code hooks format (~/.claude/hooks/)
- [x] Blocks: rm -rf, DROP TABLE, git push --force, TRUNCATE, DELETE FROM without WHERE
- [x] Logs every blocked attempt to ~/.claude/hooks/blocked.log with timestamp, command, project path
- [x] Displays a clear message to Claude explaining why the command was blocked
- [x] Does not interfere with normal bash commands
- [x] README with installation in 2 commands or fewer

## Testing
All tests pass:
- Block tests: rm -rf, git push --force/-f, DROP TABLE, TRUNCATE, DELETE FROM
- Allow tests: rm -f, git push, SELECT, UPDATE with WHERE, normal commands
- Non-Bash tools all pass through correctly
- Log file properly records blocked attempts

/opire try"""

result = subprocess.run(['gh', 'pr', 'create', '--repo', 'claude-builders-bounty/claude-builders-bounty', '--head', 'Booshdag-io:pre-tool-hook', '--base', 'main', '--title', 'feat: add pre-tool-use destructive command blocker hook (issue #3)', '--body', body], capture_output=True, text=True)
print('stdout:', result.stdout)
print('stderr:', result.stderr)