"""Rebuild the selected Lean theorems at their pins and audit their transitive axioms.

Run only when refreshing or independently verifying Software evidence. The offline
site build reads the resulting report and does not require Lean or a library checkout.
"""

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z_0-9']*(?:\.[A-Za-z_][A-Za-z_0-9']*)*")
RESULT = re.compile(r"^'([^']+)' (?:depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)\s*$", re.M)
FOUNDATIONS = {'propext', 'Classical.choice', 'Quot.sound'}


def run(repo, *args):
    return subprocess.check_output(args, cwd=repo, text=True).strip()


def check_revision(repo, revision):
    if run(repo, 'git', 'rev-parse', 'HEAD') != revision:
        raise ValueError(f'{repo}: expected Git revision {revision}')
    dirty = run(repo, 'git', 'status', '--porcelain', '--untracked-files=all', '--',
                '*.lean', 'lean-toolchain', 'lake-manifest.json', 'lakefile.toml')
    if dirty:
        raise ValueError(f'{repo}: Lean sources or build configuration differ from the pin:\n{dirty}')


def audit(repo, revision, records):
    check_revision(repo, revision)
    manifest = json.loads((repo / 'lake-manifest.json').read_text())
    for package in manifest['packages']:
        check_revision(repo / manifest['packagesDir'] / package['name'], package['rev'])

    modules, names = set(), set()
    for name, evidence in records:
        path = Path(evidence['file'])
        module = '.'.join(path.with_suffix('').parts)
        if path.suffix != '.lean' or not IDENTIFIER.fullmatch(module) or not IDENTIFIER.fullmatch(name):
            raise ValueError(f'Invalid module or declaration in {evidence}')
        if hashlib.sha256((repo / path).read_bytes()).hexdigest() != evidence['file_sha256']:
            raise ValueError(f'{repo / path}: theorem source hash differs from evidence')
        modules.add(module)
        names.add(name)
    subprocess.run(['lake', 'build', '--wfail', *sorted(modules)], cwd=repo, check=True)
    commands = [f'import {module}' for module in sorted(modules)]
    commands.extend(f'#print axioms {name}' for name in sorted(names))
    with tempfile.TemporaryDirectory() as scratch:
        probe = Path(scratch) / 'SoftwareAxioms.lean'
        probe.write_text('\n'.join(commands) + '\n')
        output = run(repo, 'lake', 'env', 'lean', str(probe))
    result = {}
    for name, axioms in RESULT.findall(output):
        dependencies = sorted(a.strip() for a in axioms.split(',') if a.strip())
        if name in result or set(dependencies) - FOUNDATIONS:
            raise ValueError(f'Duplicate result or unexpected axiom for {name}: {dependencies}')
        result[name] = dependencies
    if result.keys() != names:
        raise ValueError(f'Unexpected or missing Lean audit results: {result.keys() ^ names}')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lapack_checkout', type=Path)
    parser.add_argument('implementation_checkouts', type=Path, nargs='+',
                        help='clean library checkouts covering all authored BLAS provider revisions')
    parser.add_argument('--evidence', type=Path, default=HERE / 'evidence.json')
    parser.add_argument('--output', type=Path, default=HERE / 'software_axioms.json')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    evidence = json.loads(args.evidence.read_text())
    lapack = [(c['theorem'], c) for record in evidence['variants'].values() for c in record['claims']]
    records_by_revision = {evidence['snapshot']['commit']: lapack}
    providers = evidence['implementations']
    for family in providers['families'].values():
        revision = family.get('commit', providers['commit'])
        records_by_revision.setdefault(revision, []).extend(
            (s['name'], s) for s in family['sources'] if 'signature' in s)
    try:
        checkouts = {run(repo, 'git', 'rev-parse', 'HEAD'): repo
                     for repo in (args.lapack_checkout, *args.implementation_checkouts)}
        missing = records_by_revision.keys() - checkouts.keys()
        if missing:
            raise ValueError(f'Missing source checkout for revision(s): {sorted(missing)}')
        report = {revision: audit(checkouts[revision], revision, records)
                  for revision, records in records_by_revision.items()}
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')
    encoded = json.dumps(report, indent=2, sort_keys=True) + '\n'
    if args.check:
        if args.output.read_text() != encoded:
            parser.exit(1, 'The checked axioms differ from the published report.\n')
    else:
        args.output.write_text(encoded)


if __name__ == '__main__':
    main()
