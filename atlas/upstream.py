"""Check patch applicability and inspect evidence in Ailoy's git history."""
import subprocess
import sys
from pathlib import Path

case = Path(__file__).resolve().parents[1] / 'cases/ailoy-575-577'
base = '42c2511edcfc869001480500c92a6592662aa931'
merged = ['483a574ece02d09736a1c9551b5289efb70a0fe4',
          'aa0f0be713107888d6622ad70144b24864a6db42',
          '4f1d3982b29c050fcfb6e2eb6d46141fc4b0be77']


def git(*args):
    return subprocess.check_output(['git', '-C', sys.argv[1], *args], text=True).strip()


if git('rev-parse', 'HEAD') != base or git('status', '--porcelain'):
    sys.exit('Use a clean Ailoy checkout at ' + base)
for issue, commit in enumerate(merged, 575):
    git('merge-base', '--is-ancestor', commit, 'origin/HEAD')
    for line in ('matt', 'addy', 'lauren'):
        git('apply', '--check', str(case / f'{issue}-{line}.patch'))
    print(issue, '3 applicable;', git('show', '-s', '--oneline', commit))

for label, patch in [('candidate', (case/'576-lauren.patch').read_text()),
                     ('merged', git('show', '--format=', merged[1]))]:
    additions = [line[1:] for line in patch.splitlines() if line.startswith('+')]
    for marker in ('error: RuntimeError: no data for Jeju', 'for tool in [sync, late]'):
        print(label, marker, any(marker in line for line in additions))
