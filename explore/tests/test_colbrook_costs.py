"""Recompute all displayed scalar costs from the compiled program, over symbolic dimensions."""
import ast
from collections import Counter
import os
from pathlib import Path
import re
import subprocess
import unittest

from theorem_viewer import BLOCK, theorem_data


HERE = Path(__file__).resolve().parent
PAGE = HERE.parent / 'content/algorithms/complex-schur-spectral-subdivision/implementations/colbrook-schur.md'
SOURCE = Path(os.environ.get('NLA_DENSE_SOURCE', '.'))
MODULE = 'NLAlib/Eigensolvers/SpectralSubdivision/Scalar.olean'


def collapse(outside, visit):
    # Bound each coefficient of 1, L and Lc as a polynomial in n.
    setup, level, step = (Counter() for _ in range(3))
    for indices, coeff in outside.items():
        (level if 1 in indices else setup)[indices.count(0)] += coeff
    for indices, coeff in visit.items():
        power = indices.count(3)
        # Sum k_j^power over block ranks using n, n², 2n², 2n³, respectively.
        n_degree = indices.count(0) + (1, 2, 2, 3)[power]
        (step if 2 in indices else level)[n_degree] += coeff * (2 if power >= 2 else 1)
    # At n >= 1 a polynomial is at most its coefficient sum times its leading power.
    bound = Counter()
    if setup:
        bound[False, max(setup)] = sum(setup.values())
    if level or step:
        bound[True, max([*level, *step])] = max(sum(level.values()), sum(step.values()))
    return +bound


def formula(coefficients):
    pieces = []
    for has_t in (False, True):
        terms = []
        for (uses_t, degree), coeff in sorted(coefficients.items(), reverse=True):
            if has_t == uses_t and coeff:
                terms.append((str(coeff) if degree == 0 or coeff != 1 else '') +
                             ('n' if degree else '') + (f'^{degree}' if degree > 1 else ''))
        if terms:
            term = '+'.join(terms)
            if has_t:
                term = 't(' + term + ')' if len(terms) > 1 else ('' if term == '1' else term) + 't'
            pieces.append(term)
    return '+'.join(pieces) or '0'


def scheduled_degrees(outside, visit):
    # A size-ranked visit is repeated across L levels. Its Newton cap adds another
    # factor of b. Each entry gives the powers of n and of the request-bit bound b.
    terms = [(indices.count(0), indices.count(1))
             for indices, coeff in outside.items() if coeff]
    terms.extend((indices.count(0) + (1, 2, 2, 3)[indices.count(3)], 1 + indices.count(2))
                 for indices, coeff in visit.items() if coeff)
    return tuple(map(max, zip(*terms))) if terms else ()


def order_label(degrees):
    if not degrees:
        return '$0$'
    factors = [name if power == 1 else f'{name}^{power}'
               for name, power in zip(('n', 'b'), degrees) if power]
    return '$O(' + (' '.join(factors) or '1') + ')$'


@unittest.skipUnless((SOURCE / '.lake/build/lib/lean' / MODULE).is_file(),
                     'requires a built NLAlib snapshot containing the scalar Colbrook program')
class ColbrookCostTests(unittest.TestCase):
    def test_scalar_polynomials(self):
        replay = subprocess.run(['lake', 'env', 'lean', str(HERE / 'colbrook_cost_polynomials.lean')],
                                cwd=SOURCE, capture_output=True, text=True, check=True)
        rows = {}
        for line in replay.stdout.splitlines():
            if '|' in line:
                name, *parts = line.split('|')
                rows[name] = [Counter({tuple(v): c for c, v in ast.literal_eval(part)}) for part in parts]
        matrix_catalog = (SOURCE / 'NLAlib/Ops/Catalog/Matrix.lean').read_text()
        markers = {'NLAlib.Ops.matrixTrsmFn'} if 'def matrixTrsmFn ' in matrix_catalog else set()
        models = theorem_data(BLOCK.search(PAGE.read_text())['body'], markers)['models']
        dense_total, = models['dense-ops']['operations']
        arithmetic = next(row for row in dense_total['operations'] if row['name'] == 'Direct scalar arithmetic')
        for leaf in arithmetic['operations']:
            degrees = scheduled_degrees(*rows.pop('dense ' + leaf['name']))
            self.assertEqual(leaf['count'], order_label(degrees), leaf['name'])
        full, = rows.pop('FULL')
        outside, visit = rows.pop('ALL')
        for i, expected in enumerate([outside, visit]):
            self.assertEqual(sum((p[i] for p in rows.values()), Counter()), expected)
        # The placeholder skip used to isolate a visit is not part of the real program.
        rows['Bookkeeping.skip'][0][0, 1] -= 1
        outside[0, 1] -= 1
        # Restore the generic analyzer's uniform n cap to cross-check the decomposition.
        for indices, coeff in visit.items():
            dims = tuple(sorted([0, 1] + [0 if i == 3 else i for i in indices]))
            outside[dims] += coeff
        self.assertEqual(outside, full)

        scalar = models['scalar-linked']
        root, = scalar['operations']
        total = Counter()
        family_degrees = []
        for family in root['operations']:
            leaf_degrees = []
            for leaf in family['operations']:
                key = {'Gaussian draws': 'gauss', 'Uniform draws': 'unif'}.get(leaf['name'])
                if key is None:
                    key = re.search(r'See `([\w.]+)`', leaf['guarantee'])[1]
                outside, visit = rows.pop(key)
                degrees = scheduled_degrees(outside, visit)
                self.assertEqual(leaf['count'], order_label(degrees), key)
                if degrees:
                    leaf_degrees.append(degrees)
                total += collapse(outside, visit)
            degrees = tuple(map(max, zip(*leaf_degrees)))
            self.assertEqual(family['count'], order_label(degrees), family['name'])
            family_degrees.append(degrees)
        self.assertFalse(rows)
        self.assertEqual(root['count'], '$O(n^2+n^3L(c+1))$')
        self.assertIn(order_label(tuple(map(max, zip(*family_degrees)))), scalar['cost'])
        self.assertIn(r'W_{\rm scalar}\le ' + formula(total) + '.', root['guarantee'])
