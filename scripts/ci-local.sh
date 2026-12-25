#!/usr/bin/env bash
# Documentation and self-contained examples; no hosted CI or build dependencies.
set -euo pipefail
cd "$(dirname "$0")/.."
git diff --check
python3 - <<'PY'
from pathlib import Path
import re
for name in ('README.md', 'short/AGENTS.md', 'examples/README.md', 'examples/enquiry-retry.md', 'examples/plainer-docker-handoff.md'):
    source = Path(name)
    text = source.read_text()
    assert text.count('```') % 2 == 0, f'{name}: unclosed code fence'
    for target in re.findall(r'\]\(([^)]+)\)', text):
        if '://' in target or target.startswith(('#', 'mailto:')):
            continue
        assert (source.parent / target.split('#')[0]).exists(), f'{name}: missing {target}'
print('Documentation fences and local links passed')
# The short version has to fit where people put it: Claude Code asks for under 200 lines and warns
# above 40,000 characters, Codex reads the first 32 KiB of all instruction files together.
short = Path('short/AGENTS.md').read_text()
lines = len(short.splitlines())
assert lines < 120 and len(short.encode()) < 8 * 1024, f'short/AGENTS.md: {lines} lines, {len(short.encode())} bytes'
assert f'It has {lines} lines' in Path('README.md').read_text(), f'README.md: the short version has {lines} lines now'
print('Short version fits its limits')
PY
python3 -I examples/test_check_preview_head.py
python3 -I examples/referral-intake-check.py
