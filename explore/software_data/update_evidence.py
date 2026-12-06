"""Refresh the Explorer's checked LAPACK theorem signatures from committed NLAlib sources.

python3 explore/software_data/update_evidence.py /path/to/nlalib-lapack [--revision COMMIT] [--implementation-revision COMMIT] [--check]
The library's proof/build and round-trip checks are documented in tools/fortran/README.md.
This command verifies the fixture fingerprints and extracts declarations; it does not run Lean.
"""

import argparse
import hashlib
from functools import cache, partial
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
        ('Rounded guarantee', 'Residual of xGETF2 followed by xGETRS',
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
    'DTRTRS': {'DTRSM': 'The singular-exit theorem shows that this call is skipped'},
}

# A caller theorem may assume a contract on an external routine. Cite that
# assumption independently of the caller’s theorem and of the upstream source.
CALLER_CONTRACTS = {
    'DGETF2': ('dgetf2_backward_error', {
        'DGER': [('Rank-one update', 'LuRoundedBlas', '  update (')],
        'DSCAL': [('Column scaling', 'LuRoundedBlas', '  scale (')],
        'DSWAP': [('Row exchange', 'LuRoundedBlas', '  exchange (')],
        'IDAMAX': [('Pivot query', 'LuRoundedSelection', 'def PivotQuery (')],
    }),
    'DGETRS': ('linked_solve_residual', {
        'DTRSM': [('Triangular residual', 'SolveAccuracy', 'def TriangularContract ('),
                  ('External call and memory', 'SolveLink', 'def TriCalls (')],
    }),
}

EXPLORER_LINKS = {
    'DGETF2': [dict(title='PLU factorization', url='/explore/algorithms/plu/')],
}

# Ordered summaries of the pinned program bodies shown alongside their Lean declarations.
PROGRAMS = {
    'gemm': ('schur-update', 'Shared-storage Schur update', [
        'Return immediately if the output has no rows or columns, or the inner dimension is zero.',
        'Copy both input views to scratch storage. For each column and row of the product, start at zero and accumulate the products in order, with a separate scalar multiplication and addition for each term.',
        'Subtract the completed product from the original destination, entry by entry, and write the result into the same strided view.']),
    'trsm': ('scalar', 'Scalar triangular substitution', [
        'Visit each right-hand side in turn. After accounting for transposition, traverse a lower triangle from top to bottom and an upper triangle from bottom to top.',
        'Start with the stored right-hand-side entry. For each already solved row, subtract its value times the corresponding triangular coefficient.',
        'Divide by the diagonal for a non-unit triangle. Write the solved entry back to the right-hand side.']),
    'dot': ('products-and-sum', 'Products followed by summation', [
        'Allocate a scratch vector and write one scalar product for each pair of corresponding input entries.',
        'Call the summation routine on the scratch vector. Store the sum in the output cell and release the scratch vector.']),
    'axpy': ('scalar-loop', 'Scalar AXPY loop', [
        'Visit corresponding entries of the input and output vectors.',
        'Multiply the input entry by α, add the original output entry and store the result in its place.']),
    'DGETF2': ('xgetf2', 'xGETF2 · Unblocked LU with partial pivoting', [
        'Process the columns from left to right. Select the first maximum-magnitude entry in the active column and record its row.',
        'For a nonzero pivot, exchange rows as needed and form the multipliers below the pivot. Record the first zero pivot in INFO.',
        'Apply a rank-one update to the trailing submatrix and continue. The factors share the original matrix storage.']),
    'DGETRS': ('xgetrs', 'xGETRS · Solve with packed LU factors', [
        'Read the packed lower and upper triangular factors and the pivot indices from the completed factorization.',
        'For a normal solve, apply the recorded row exchanges and solve first with the unit lower and then with the upper triangle.',
        'For a transpose solve, use the transposed triangular systems in reverse order, then undo the row exchanges.']),
    'DLASWP': ('xlaswp', 'xLASWP · Pivot-directed row exchanges', [
        'Select the pivot range and traversal direction from the pivot increment. Return immediately when the increment is zero.',
        'Across the specified columns, exchange each selected row with the row named in the pivot vector.']),
    'DTRTRS': ('xtrtrs', 'xTRTRS · Triangular solve with a singularity check', [
        'Check the input flags, dimensions and leading dimensions.',
        'For a non-unit triangle, scan the diagonal. Return the first zero diagonal index in INFO if one is encountered.',
        'After a successful check, call the triangular solve on the supplied right-hand sides.']),
}


def program(key):
    slug, title, algorithm = PROGRAMS[key]
    return dict(slug=slug, title=title, algorithm=algorithm)

# These are separately authored implementations of a BLAS operation. The variant
# list records specific source pages where a proved caller actually uses the provider.
IMPLEMENTATIONS = {
    'gemm': ('Matrix-product update', ['DGEMM'],
             'This real xGEMM specialization computes C ← C − AB with untransposed factors (N,N), α = −1 and β = 1. Each column-major view has its own base address and leading dimension. The views may share a buffer or overlap. Packing the inputs preserves their original values for the product. Only active destination cells may change.',
             'For inner dimension k the componentwise error is bounded by u |C| + ((1 + u)^(2k + 1) − 1) |A| |B|. Each multiplication, addition and final subtraction actually executed must satisfy the relative error bound.',
             'With exact scalar operations on the visited words, the returned view decodes to C − AB.',
             [('Executable Lean implementation', 'NLAlibTools/Blas/GemmExecution', 'NLAlib.Blas.Gemm.run', 'program'),
              ('Scalar update routine', 'NLAlib/Ops/Blas/MatrixUpdate', 'NLAlib.Ops.ScalarMatrix.update', 'storage'),
              ('Input and layout contract', 'NLAlibTools/Blas/GemmBound', 'NLAlib.Blas.Gemm.Inputs', 'storage'),
              ('Exact computed Schur update', 'NLAlibTools/Blas/GemmBound', 'NLAlib.Blas.Gemm.run_exact', 'exact'),
              ('Componentwise Schur-update bound', 'NLAlibTools/Blas/GemmBound', 'NLAlib.Blas.Gemm.run_roundoff', 'accuracy'),
              ('DGETRF2 triangular solve and Schur update', 'NLAlibTools/Fortran/Dgetrf2Panel', 'NLAlib.Fortran.Dgetrf2Panel.run_standard', 'caller')]),
    'trsm': ('Triangular solve', ['DTRSM'],
             'This left-sided solve with α = 1 uses a unit lower or non-unit upper triangle, with or without transpose. Let T be the resulting triangular matrix of order n. The column-major views may have independent offsets and leading dimensions of at least n. Active RHS words and the required coefficients must be initialized and correctly decoded. Coefficient reads must be disjoint from RHS writes. The kernel overwrites only the active RHS cells. With any RHS present, every non-unit pivot must be nonzero.',
             'For each right-hand side b and its returned column x, the componentwise bound is |b − Tx| ≤ ((1 − u)⁻ⁿ − 1) |T| |x|. It requires 0 ≤ u < 1 and the standard-model relative error bound for each multiplication, subtraction and division actually executed.',
             'With exact scalar multiplication, subtraction and division, the returned RHS words represent X satisfying TX = B for every column of B.',
             [('Executable Lean implementation', 'NLAlibTools/Blas/Trsm', 'NLAlib.Blas.Trsm.solveColumns', 'program'),
              ('Input and layout contract', 'NLAlibTools/Blas/TrsmView', 'NLAlib.Blas.Trsm.Inputs', 'storage'),
              ('Memory proof', 'NLAlibTools/Blas/TrsmExecution', 'NLAlib.Blas.Trsm.solveColumns_run', 'storage'),
              ('Standard-model proof for solveColumns', 'NLAlibTools/Blas/TrsmCertificate', 'NLAlib.Blas.Trsm.solveColumns_standard', 'accuracy'),
              ('Exact-arithmetic proof for solveColumns', 'NLAlibTools/Blas/TrsmCertificate', 'NLAlib.Blas.Trsm.solveColumns_exact', 'exact'),
              ('DGETRS · call and accuracy contracts', 'NLAlibTools/Fortran/TrsmMemory', 'NLAlib.Fortran.Lu.Solve.trsm_standard_contract', 'caller'),
              ('DGETF2 and DGETRS · end-to-end residual proof', 'NLAlibTools/Fortran/TrsmFactorSolve', 'NLAlib.Fortran.Lu.Solve.reference_solve_residual', 'caller')]),
    'dot': ('Real dot product', [],
            'The NLAlib routine multiplies corresponding entries of two contiguous real vectors and sums the products. With sequential summation, it writes the resulting machine word to the output cell.',
            'If multiplication has unit roundoff u and summation has error coefficient e, the absolute dot-product error is at most ((1 + u)(1 + e) − 1) times the sum of the absolute products.',
            'With exact scalar operations and sequential summation, the decoded output equals the mathematical dot product.',
            [('Executable Lean implementation', 'NLAlib/Ops/Blas/Dot', 'NLAlib.Ops.dotSumRoutine', 'program'),
             ('Sequential DOT operation counts', 'NLAlib/Ops/Profiles/BlasCert', 'NLAlib.Ops.Blas.seq_cost_dot', 'cost'),
             ('Scalar loop workspace', 'NLAlib/Ops/Profiles/Blas', 'NLAlib.Ops.Blas.level1_accounts', 'memory'),
             ('Sequential summation workspace', 'NLAlib/Ops/Profiles/Blas', 'NLAlib.Ops.Blas.sumSeq_accounts', 'memory'),
             ('Sequential execution proof', 'NLAlib/Ops/Blas/DotExecution', 'NLAlib.Ops.dotSum_wp_seq', 'storage'),
             ('Rounding-error proof', 'NLAlib/Ops/Blas/Dot', 'NLAlib.Ops.dotSumRoutine_meets', 'accuracy'),
             ('Callable dot-product contract', 'NLAlib/Ops/Blas/Dot', 'NLAlib.Ops.dotSum_satisfies', 'accuracy'),
             ('Sequential standard-model profile', 'NLAlib/Ops/Profiles/BlasCert', 'NLAlib.Ops.Blas.seq_certifies', 'accuracy'),
             ('Exact sequential profile', 'NLAlib/Ops/Profiles/BlasCert', 'NLAlib.Ops.Blas.seq_certifies_exact', 'exact'),
             ('Ordinary CG with sequential BLAS', 'NLAlib/Krylov/CG/HSCG/Carried/Rounded/Linked', 'NLAlib.Krylov.CG.HSCG.Carried.Rounded.runs_solve_seq', 'caller')]),
    'axpy': ('Real scaled vector addition', [],
             'The NLAlib routine updates a contiguous vector in place, computing y ← αx + y with one scalar multiply and one addition per element.',
             'With nonnegative unit roundoff u, each output error is at most ((1 + u)² − 1) times the sum of the magnitudes of the original entry and the scaled input.',
             'With exact scalar operations, the linked BLAS profile returns the decoded vector αx + y.',
             [('Executable Lean implementation', 'NLAlib/Ops/Blas/Level1', 'NLAlib.Ops.axpyLoopRoutine', 'program'),
              ('Sequential AXPY operation counts', 'NLAlib/Ops/Profiles/BlasCert', 'NLAlib.Ops.Blas.seq_cost_axpy', 'cost'),
              ('Scalar loop workspace', 'NLAlib/Ops/Profiles/Blas', 'NLAlib.Ops.Blas.level1_accounts', 'memory'),
              ('Store update proof', 'NLAlib/Ops/Blas/Level1', 'NLAlib.Ops.axpyLoopRoutine_meets_exact', 'storage'),
              ('Rounding-error proof', 'NLAlib/Ops/Blas/Level1', 'NLAlib.Ops.axpyLoopRoutine_meets', 'accuracy'),
              ('Callable in-place contract', 'NLAlib/Ops/Blas/Level1', 'NLAlib.Ops.axpyLoop_satisfies', 'accuracy'),
              ('Sequential standard-model profile', 'NLAlib/Ops/Profiles/BlasCert', 'NLAlib.Ops.Blas.seq_certifies', 'accuracy'),
             ('Exact BLAS profile', 'NLAlib/Ops/Profiles/BlasCert', 'NLAlib.Ops.Blas.seq_certifies_exact', 'exact'),
              ('Ordinary CG with sequential BLAS', 'NLAlib/Krylov/CG/HSCG/Carried/Rounded/Linked', 'NLAlib.Krylov.CG.HSCG.Carried.Rounded.runs_solve_seq', 'caller')]),
}


def location(read, path, *starts):
    lines = [i for i, line in enumerate(read(path).decode().splitlines(), 1) if line.startswith(starts)]
    if len(lines) != 1:
        raise ValueError(f'Expected one declaration beginning with {starts} in {path}')
    return dict(file=str(path), line=lines[0])


def implementations(read_at, default_revision, family_revisions):
    result = {}
    ordinary_cg = dict(title='Ordinary CG', url='/explore/algorithms/conjugate-gradient/implementations/ordinary/?model=standard')
    callers = {'trsm': dict(title='xGETRS · Solve with packed LU factors', url='/explore/software/lapack/getrs/implementations/xgetrs/'),
               'dot': ordinary_cg, 'axpy': ordinary_cg,
               'gemm': dict(title='DGETRF2 · triangular solve and trailing update in the Fortran source',
                            url=f'https://github.com/Reference-LAPACK/lapack/blob/{COMMIT}/SRC/dgetrf2.f#L239-L245')}
    for family, (title, variants, scope, guarantees, exact, sources) in IMPLEMENTATIONS.items():
        revision = family_revisions.get(family, default_revision)
        read = partial(read_at, revision)
        references = []
        for label, module, name, role in sources:
            starts = [f"{kind} {name.split('.')[-1]} " for kind in ('def', 'theorem', '@[countNF] theorem', 'structure')]
            source = location(read, Path(module + '.lean'), *starts)
            path = Path(source['file'])
            text = read(path).decode()
            lines = text.splitlines(keepends=True)
            beginning = ''.join(lines[source['line'] - 1:]).removeprefix('@[countNF] ')
            if beginning.startswith('theorem '):
                # The proof separator ends a line; intermediate type arguments and
                # let-bindings may also contain := within the declaration.
                match = re.match(r'(theorem [\s\S]*?) :=(?: by)?$', beginning, re.MULTILINE)
                if not match:
                    raise ValueError(f'Unable to locate the end of the signature for {name} in {path}')
                source.update(signature=match[1], file_sha256=hashlib.sha256(read(path)).hexdigest())
            references.append(dict(label=label, name=name, role=role, **source))
        result[family] = dict(title=title, program=program(family), variants=variants, caller=callers[family],
                              scope=scope, guarantees=guarantees, exact=exact,
                              sources=references)
        if revision != default_revision:
            result[family]['commit'] = revision
    return result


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
    claims = [theorem(read, spec) for spec in CLAIMS[name]]
    links = {symbol: dict(variant=symbol, role=role) for symbol, role in related.items()}
    if name in CALLER_CONTRACTS:
        caller, uses = CALLER_CONTRACTS[name]
        claim, = (c for c in claims if c['theorem'].endswith('.' + caller))
        for symbol, contracts in uses.items():
            links[symbol]['caller_theorem'] = claim['theorem']
            links[symbol]['contracts'] = [
                dict(title=title, **location(read, generated.with_name(module + '.lean'), start))
                for title, module, start in contracts]
    return {
        'declaration': manifest['generated_declaration'], 'program': program(name), 'parser': manifest['parser'],
        'lean_source': location(read, generated, f'def {name.lower()} :', f'def «{name.lower()}» :'),
        'importer_version': manifest['importer_version'], 'source_sha256': manifest['source_sha256'],
        'generated_sha256': manifest['generated_sha256'],
        'source_url': f'https://github.com/{manifest["upstream"]}/blob/{COMMIT}/{manifest["upstream_path"]}',
        'links': list(links.values()),
        'explorer_links': EXPLORER_LINKS.get(name, []),
        'claims': claims,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library', type=Path, help='local NLAlib trial checkout')
    parser.add_argument('--revision', help='full published NLAlib commit, defaults to the current evidence pin')
    parser.add_argument('--implementation-revision', help='full published commit for the authored BLAS implementations')
    parser.add_argument('--family-revision', metavar='FAMILY=COMMIT', action='append', default=[],
                        help='pin an independently released BLAS provider (repeatable)')
    parser.add_argument('--check', action='store_true', help='compare without changing the stored evidence')
    args = parser.parse_args()
    current = json.loads(OUTPUT.read_text())
    revision = args.revision or current['snapshot']['commit']
    impl_revision = args.implementation_revision or current['implementations']['commit']
    family_revisions = {family: record['commit'] for family, record in current['implementations']['families'].items()
                        if 'commit' in record}
    for override in args.family_revision:
        family, equals, commit = override.partition('=')
        if not equals or family not in IMPLEMENTATIONS:
            parser.error(f'Unknown BLAS family in revision override: {override}')
        family_revisions[family] = commit
    for commit in (revision, impl_revision, *family_revisions.values()):
        if not re.fullmatch(r'[0-9a-f]{40}', commit):
            parser.error('Supply a full 40-character published NLAlib commit.')

    @cache
    def read(commit, path):
        return subprocess.check_output(['git', '-C', str(args.library), 'show', f'{commit}:{path}'])

    data = dict(snapshot={'repository': 'https://github.com/NLA-lib/NLAlib', 'commit': revision, **SNAPSHOT},
                variants={name: variant(lambda path: read(revision, path), name) for name in CLAIMS},
                implementations=dict(commit=impl_revision, families=implementations(read, impl_revision, family_revisions)))
    result = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    if args.check:
        if OUTPUT.read_text(encoding='utf-8') != result:
            parser.exit(1, 'The evidence snapshot differs from the supplied library tree.\n')
    else:
        OUTPUT.write_text(result, encoding='utf-8')


if __name__ == '__main__':
    main()
