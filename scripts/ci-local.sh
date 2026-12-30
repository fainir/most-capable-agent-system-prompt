#!/usr/bin/env bash
# Documentation and self-contained examples; no hosted CI. The browser test runs where Playwright is installed.
set -euo pipefail
cd "$(dirname "$0")/.."
git diff --check
python3 - <<'PY'
from pathlib import Path
from urllib.parse import unquote
import re
templates = sorted(str(p) for p in Path('templates').glob('*.md'))
pages = sorted(p for p in Path('.').rglob('*.md') if not {'.git', 'node_modules'} & set(p.parts))
for source in pages:
    text = source.read_text()
    assert text.count('```') % 2 == 0, f'{source}: unclosed code fence'
    prose = re.sub(r'```.*?```', '', text, flags=re.S)
    for bracketed, plain in re.findall(r'\]\((?:<([^>]+)>|([^)\s]+))', prose):
        target = bracketed or plain
        if '://' in target or target.startswith(('#', 'mailto:')):
            continue
        assert (source.parent / unquote(target.split('#')[0])).exists(), f'{source}: missing {target}'
print(f'Code fences and local links passed in {len(pages)} pages')
# The short version has to fit where people put it: Claude Code asks for under 200 lines and warns
# above 40,000 characters, Codex reads the first 32 KiB of all instruction files together.
short = Path('short/AGENTS.md').read_text()
lines = len(short.splitlines())
assert lines < 120 and len(short.encode()) < 8 * 1024, f'short/AGENTS.md: {lines} lines, {len(short.encode())} bytes'
assert f'It has {lines} lines' in Path('README.md').read_text(), f'README.md: the short version has {lines} lines now'
print('Short version fits its limits')
# Every template is one block to copy, short enough to be read, and listed on the first page of the set.
index = Path('templates/claude-md-template.md').read_text()
assert len(templates) >= 7, f'only {len(templates)} templates found'
for name in templates:
    text = Path(name).read_text()
    block = re.search(r'```markdown\n(.*?)\n```', text, re.S).group(1)
    assert '\n## Commands\n' in block and '\n## Careful\n' in block, f'{name}: a part is missing'
    assert len(block.splitlines()) <= 60, f'{name}: {len(block.splitlines())} lines to copy'
    assert name.endswith('claude-md-template.md') or f']({Path(name).name})' in index, f'{name}: not in the list'
print(f'{len(templates)} templates are complete and listed')
PY
# These do not depend on each other, so they run at the same time as the tests below.
python3 -I examples/test_check_preview_head.py & preview=$!
python3 -I examples/referral-intake-check.py & referral=$!
node --check examples/hit-test.js
tests=()
for file in examples/*.test.mjs; do
  if grep -q 'from "playwright"' "$file" && [ ! -e node_modules/playwright ]; then
    echo "SKIPPED $file: it needs Playwright (npm install --no-save playwright)"
  else
    tests+=("$file")
  fi
done
node --test "${tests[@]}"
wait "$preview"
wait "$referral"
