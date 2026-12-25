#!/usr/bin/env bash
# Documentation and self-contained examples; no hosted CI or build dependencies.
set -euo pipefail
cd "$(dirname "$0")/.."
git diff --check
python3 - <<'PY'
from pathlib import Path
import re
for name in ('README.md', 'examples/README.md', 'examples/enquiry-retry.md', 'examples/plainer-docker-handoff.md'):
    source = Path(name)
    text = source.read_text()
    assert text.count('```') % 2 == 0, f'{name}: unclosed code fence'
    for target in re.findall(r'\]\(([^)]+)\)', text):
        if '://' in target or target.startswith(('#', 'mailto:')):
            continue
        assert (source.parent / target.split('#')[0]).exists(), f'{name}: missing {target}'
print('Documentation fences and local links passed')
PY
python3 -I examples/test_check_preview_head.py
python3 -I examples/referral-intake-check.py
