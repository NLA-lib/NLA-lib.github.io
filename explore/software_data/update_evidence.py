"""Refresh the Explorer's checked LAPACK theorem signatures from committed NLAlib sources.

python3 explore/software_data/update_evidence.py /path/to/nlalib-lapack [--revision COMMIT] [--check]
The library's proof/build and round-trip checks are documented in tools/fortran/README.md.
This command verifies the fixture fingerprints and extracts declarations; it does not run Lean.
"""

import argparse
import hashlib
from functools import cache
import json
import re
import subprocess
from pathlib import Path


RELEASE = 'v3.12.1'
COMMIT = '6ec7f2bc4ecf4c4a93496aa2fa519575bc0e39ca'
OUTPUT = Path(__file__).with_name('evidence.json')
SNAPSHOT = {
    'translation': 'Lean checked that exporting this generated routine to Fortran and re-importing it reproduces its Ops routine. The fixed-form parser and the Python mapping from its syntax tree are trusted.',
    'binary': 'The theorems concern the generated NLAlib routine. Applying them to a compiled binary requires compiler and backend correspondence.',
}

# Each citation selects a named theorem only. Signatures and line numbers come from
# the checked library files, keeping these mathematical summaries independently editable.
CLAIMS = {
    'DGETF2': [
        ('Rounded guarantee', 'Backward error of the returned LU factors',
         'For the returned packed factors L and U, Lean bounds every entry of QA − LU, where Q applies the recorded row exchanges. IPIV identifies the first maximum at each step, INFO reports the first computed zero pivot, and padding is preserved. The result includes empty, rectangular, and singular inputs.',
         'The active rectangle contains finite represented real values. Dimensions and addresses fit the storage model. Pivot search, safe minimum, and the individual BLAS calls meet their contracts. The theorem takes the real arithmetic model’s unit roundoff u as a parameter and requires its bound on the operands actually reached.',
         'LuRoundedCertificate', 'NLAlib.Fortran.Lu.RoundedRun', 'dgetf2_backward_error'),
        ('Exact result', 'First LU step in exact arithmetic',
         'The first iteration of the generated loop chooses the earliest maximum pivot. It writes the row exchange, multipliers, and trailing update into the packed matrix. A zero pivot leaves the matrix unchanged and sets INFO to 1.',
         'The nonempty rectangle contains exact rational data. The theorem starts after valid argument checks and the safe-minimum query, with INFO initially zero. Pivot search and the three updating BLAS operations satisfy their individual contracts.',
         'LuFirstStep', 'NLAlib.Fortran.Lu', 'first_iteration_of_blas'),
    ],
    'DGETRS': [
        ('Rounded guarantee', 'Residual of DGETF2 followed by DGETRS',
         'For each right-hand side, Lean bounds every entry of B − AX for the returned X, or B − AᵀX in either real transpose mode. The driver forwards the returned LU factors and pivot log to DGETRS and executes the imported DLASWP. The bound combines the LU error and the two triangular-solve errors.',
         'DGETF2 completes a valid square factorization with INFO = 0 under its arithmetic and storage contracts. The factorization roundoff and the two triangular error allowances are parameters. Each executed DTRSM call meets its memory and triangular residual contracts. Standalone DGETRS assumes usable factors and does not test the factorization status.',
         'SolveCertificate', 'NLAlib.Fortran.Lu.Solve', 'linked_solve_residual'),
        ('Exact result', 'Exact solution at zero roundoff',
         'At zero factorization and triangular-solve error the returned X solves AX = B, or AᵀX = B for the real transpose modes.',
         'The same successful DGETF2 and DGETRS composition satisfies its output guarantees with both triangular error allowances and the factorization roundoff set to zero.',
         'SolvePipeline', 'NLAlib.Fortran.Lu.Solve', 'SolveOutput.exact_solution'),
    ],
    'DLASWP': [
        ('Exact result', 'Row exchanges in the order stored by the caller',
         'Every active column undergoes the same permutation. Positive pivot increments traverse the selected rows in forward order and negative increments in reverse order, including nonunit increments. The implementation preserves padding, the pivot vector, and the caller’s scalar arguments.',
         'The active matrix is initialized and uses a valid offset and leading dimension. The pivot subrange is nonempty and the required pivot indices, strided accesses, and loop counters are valid in the signed integer model.',
         'SwapExecution', 'NLAlib.Fortran.RowSwaps', 'dlaswp_run'),
        ('Exact result', 'Immediate return for zero increment',
         'When INCX is zero, the routine returns with the original caller memory.',
         'The matrix has the specified physical layout. This case requires no pivot values.',
         'SwapExecution', 'NLAlib.Fortran.RowSwaps', 'dlaswp_zero_image'),
    ],
    'DTRTRS': [
        ('Exact result', 'First zero on a non-unit diagonal',
         'If the first zero on the diagonal is at position k, the whole routine sets INFO to k. The right-hand sides and every other caller cell are preserved. No call to DTRSM or XERBLA occurs, even with zero right-hand sides.',
         'UPLO and TRANS are valid ASCII flags and DIAG selects a non-unit diagonal. The leading dimensions and signed loop bound are valid. The diagonal prefix through k is initialized and its preceding entries are nonzero.',
         'Singular', 'NLAlib.Fortran', 'dtrtrs_singular'),
    ],
}

RELATED = {
    'DGETF2': {'DGETRS': 'Uses the packed LU factors in the proved factor-and-solve path'},
    'DGETRS': {'DGETF2': 'Produces the packed LU factors in the proved composition'},
    'DLASWP': {'DGETRS': 'Executes this imported helper'},
    'DTRTRS': {},
}

EXPLORER_LINKS = {
    'DGETF2': [dict(title='PLU factorization', url='/explore/algorithms/plu/')],
}


def theorem(read, spec):
    kind, title, statement, assumptions, module, namespace, name = spec
    path = Path('NLAlibTools', 'Fortran', f'{module}.lean')
    source = read(path).decode('utf-8')
    # Find the declaration's proof separator at the end of a line, including
    # declarations that use a term proof on the next line rather than `by`.
    match = re.search(r'^theorem ' + re.escape(name) + r'(?=\s)([\s\S]*?) :=(?: by)?$',
                      source, re.MULTILINE)
    if not match or f'namespace {namespace}\n' not in source[:match.start()]:
        raise ValueError(f'Missing declaration {namespace}.{name} in {path}')
    signature = source[match.start():match.end(1)]
    return dict(kind=kind, title=title, statement=statement, assumptions=assumptions,
                theorem=f'{namespace}.{name}', file=str(path),
                line=source.count('\n', 0, match.start()) + 1,
                file_sha256=hashlib.sha256(read(path)).hexdigest(), signature=signature)


def variant(read, name):
    fixtures = Path('tools/fortran/fixtures')
    manifest = json.loads(read(fixtures / f'{name.lower()}.json'))
    generated = Path('NLAlibTools/Fortran') / f'{name.capitalize()}.lean'
    expected = {
        'upstream': 'Reference-LAPACK/lapack', 'release': RELEASE, 'commit': COMMIT,
        'source': f'{name.lower()}.f', 'upstream_path': f'SRC/{name.lower()}.f',
        'source_sha256': hashlib.sha256(read(fixtures / f'{name.lower()}.f')).hexdigest(),
        'generated_sha256': hashlib.sha256(read(generated)).hexdigest(), 'generated_declaration': f'NLAlib.Fortran.{name.lower()}',
    }
    for field, value in expected.items():
        if manifest.get(field) != value:
            raise ValueError(f'{name} fixture or generated declaration disagrees with manifest field {field}')
    related = {symbol: role for symbol, role in manifest['dependencies'].items()
               if role in {'BLAS', 'LAPACK helper'}}
    related.update(RELATED[name])
    return {
        'declaration': manifest['generated_declaration'], 'parser': manifest['parser'],
        'importer_version': manifest['importer_version'], 'source_sha256': manifest['source_sha256'],
        'generated_sha256': manifest['generated_sha256'],
        'source_url': f'https://github.com/{manifest["upstream"]}/blob/{COMMIT}/{manifest["upstream_path"]}',
        'links': [dict(variant=symbol, role=role) for symbol, role in related.items()],
        'explorer_links': EXPLORER_LINKS.get(name, []),
        'claims': [theorem(read, spec) for spec in CLAIMS[name]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library', type=Path, help='local NLAlib trial checkout')
    parser.add_argument('--revision', help='full published NLAlib commit, defaults to the current evidence pin')
    parser.add_argument('--check', action='store_true', help='compare without changing the stored evidence')
    args = parser.parse_args()
    revision = args.revision or json.loads(OUTPUT.read_text())['snapshot']['commit']
    if not re.fullmatch(r'[0-9a-f]{40}', revision):
        parser.error('Supply a full 40-character published NLAlib commit.')

    @cache
    def read(path):
        return subprocess.check_output(['git', '-C', str(args.library), 'show', f'{revision}:{path}'])

    data = dict(snapshot={'repository': 'https://github.com/NLA-lib/NLAlib', 'commit': revision, **SNAPSHOT},
                variants={name: variant(read, name) for name in CLAIMS})
    result = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    if args.check:
        if OUTPUT.read_text(encoding='utf-8') != result:
            parser.exit(1, 'The evidence snapshot differs from the supplied library tree.\n')
    else:
        OUTPUT.write_text(result, encoding='utf-8')


if __name__ == '__main__':
    main()
