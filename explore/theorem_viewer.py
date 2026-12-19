"""Render structured implementation statements from authored Markdown fields."""
import html
import re
import tomllib
from pathlib import Path

import yaml

import implementation_schema as schema

from cg_presentation import disclosure, mathematics
from rendering import inline_title


with Path(__file__).with_name('primitive-costs.toml').open('rb') as catalog:
    PRIMITIVES = tomllib.load(catalog)


# Primitive families of the instrumented Ops machine. SampleOp.draw is indexed by
# stream, so the final entry covers all streams other than the two named ones.
OP_SIGNATURES = {
    'ScalarOp': ('scalar-literal', 'addition', 'subtraction', 'multiplication', 'division',
                 'negation', 'square-root', 'scalar-copy'),
    'IndexOp': ('index-literal', 'index-copy', 'index-to-scalar'),
    'CmpTst': ('less-than', 'less-than-or-equal', 'equality', 'zero-test', 'positive-test'),
    'IdxTst': ('read-unsigned-index', 'floor-scalar-to-index'),
    'SampleOp': ('uniform-draws', 'gaussian-draws', 'tape-draw'),
    'MatrixOp': ('matrix-multiply', 'hermitian-square', 'full-qr', 'right-upper-triangular-solve'),
    'Bookkeeping': ('read-index-variable', 'read-index-constant', 'index-addition',
                    'index-multiplication', 'index-subtraction', 'index-division',
                    'resolve-operand-address', 'skip', 'sequence', 'choose-branch',
                    'loop-control', 'loop-iteration', 'early-loop-exit', 'bind-index',
                    'allocate-buffer', 'release-buffer', 'enter-procedure-frame'),
}


def validate_inventory(rows, signature):
    if not isinstance(signature, list) or not signature or any(
            not isinstance(key, str) or key not in OP_SIGNATURES for key in signature):
        raise ValueError('operation signature must list known primitive families')
    expected = {primitive for family in signature for primitive in OP_SIGNATURES[family]}
    seen = set()

    def visit(entries):
        for entry in entries:
            if 'operations' in entry:
                visit(entry['operations'])
            else:
                primitive = entry.get('primitive')
                if (primitive not in expected or primitive in seen or not entry.get('contract')
                        or not entry.get('count')):
                    raise ValueError(f'invalid, repeated or incomplete primitive in operation inventory: {primitive}')
                seen.add(primitive)
    visit(rows)
    if missing := expected - seen:
        raise ValueError('operation inventory is missing ' + ', '.join(sorted(missing)))


BLOCK = re.compile(r'^::: (?P<kind>implementation(?:-theorem)?)[ \t]*\n(?P<body>.*?)^::: end-(?P=kind)[ \t]*$', re.M | re.S)
FIELDS = ('input', 'output', 'assumptions', 'accuracy', 'cost')


def finite_entries(section, declarations):
    if 'finite_execution' not in section:
        return
    entries = section['finite_execution']
    if not isinstance(entries, list):
        entries = [entries]
    if not entries:
        raise ValueError('finite_execution needs at least one theorem')
    for entry in entries:
        if (not isinstance(entry, dict) or entry.keys() != {'source', 'statement'}
                or not isinstance(entry['source'], str)
                or not re.fullmatch(r'decl:[^\s:]+', entry['source'])
                or not isinstance(entry['statement'], str) or not entry['statement'].strip()):
            raise ValueError('finite_execution needs a Lean declaration and a statement')
        name = entry['source'][5:]
        if name in declarations:
            if declarations[name]['kind'] != 'theorem':
                raise ValueError('finite_execution must cite a theorem')
            yield entry


def ops_program_kind(declaration):
    signature = declaration.get('signature', '')
    depth = 0
    result_type = ''
    for index, char in enumerate(signature):
        if char in '([{⦃':
            depth += 1
        elif char in ')]}⦄':
            depth -= 1
        elif char == ':' and depth == 0:
            result_type = signature[index + 1:].lstrip()
            break
    head = re.match(r'(?:NLAlib\.)?Ops\.(Program|AdaptiveProgram)\b', result_type)
    if declaration.get('kind') in {'def', 'abbrev', 'opaque'} and head:
        return head.group(1)
    return None


def model_available(model, declarations):
    program = model.get('requires_program')
    if program is None or program not in declarations:
        return program is None
    if not ops_program_kind(declarations[program]):
        raise ValueError(f'requires_program must name an Ops.Program or Ops.AdaptiveProgram definition: {program}')
    return True


def fixed_profile(signature, record, declarations, profile):
    """Match the model argument of Ops.Algorithm, including Lean's field notation."""
    result = re.search(r': Ops\.Algorithm (\(.+)', signature)
    if not result:
        return None
    depth = 0
    for end, char in enumerate(result[1]):
        depth += (char == '(') - (char == ')')
        if depth == 0:
            break
    else:
        return None
    term = result[1][:end + 1]
    deps = set(record.get('statement_dependencies', []))
    head = re.match(r'\(([\w.]+)', term)
    if head:
        # A named specialization can close over the input layout and prices.
        alias = 'NLAlib.' + head[1]
        model = declarations.get(alias, {})
        if alias in deps and model.get('kind') == 'def' and not model.get('admission_reported'):
            if 'Ops.AccessModel ' in model.get('signature', '') and not model.get('certificate_profiles'):
                deps = set(model.get('proof_or_value_dependencies', []))
                term = None
    for name in deps:
        entry = declarations.get(name, {}).get('certificate_profiles', {}).get(profile)
        if not entry:
            continue
        summary, constructors = entry
        if not set(constructors) <= deps:
            continue
        if any(declarations.get(c, {}).get('admission_reported') for c in constructors):
            continue
        if term is None:
            # A composed access model must use exactly the registered constructors.
            actual = {c for c in deps if declarations.get(c, {}).get('certificate_profiles')}
            if actual == set(constructors):
                return profile, summary
            continue
        base = constructors[-1].removeprefix('NLAlib.')
        # Lean prints either the qualified model or a prices argument followed by .model.
        base_pattern = re.escape(base)
        if base.endswith('.model'):
            base_pattern += r'|\w+\.model'
        pattern = r'\((?:' + base_pattern + r') [^()]+\)'
        if len(constructors) == 2:
            extension = re.escape(constructors[0].split('.')[-1])
            pattern = r'\(' + pattern + r'\.' + extension + r' \w+\)'
        if re.fullmatch(pattern, term):
            return profile, summary
    return None


def certified_profile(binding, declarations, algorithm_sources, legacy_profiles=None):
    """Resolve the result type of a compiled Ops.Algorithm, following a direct model alias."""
    profile, certificate = binding['profile'], binding['algorithm']
    if legacy_profiles is not None and profile not in legacy_profiles:
        return None
    record = declarations.get(certificate)
    if not record:
        return None
    signature = ' '.join(record.get('signature', '').split()).replace('NLAlib.', '')
    match = re.search(r': Ops\.Algorithm \(+([\w.]+)', signature)
    if not match or record.get('admission_reported') or record.get('kind') != 'def':
        raise ValueError(f'{certificate} must be a compiled Ops.Algorithm')
    routines = {ref.removeprefix('decl:') for ref in algorithm_sources if ref.startswith('decl:')}
    fixed = fixed_profile(signature, record, declarations, profile)
    if fixed:
        if not algorithm_sources or algorithm_sources[0].removeprefix('decl:') not in record.get('statement_dependencies', []):
            raise ValueError(f'{certificate} must certify the first cited implementation')
        return fixed
    if not routines.intersection(record.get('proof_or_value_dependencies', [])):
        raise ValueError(f'{certificate} must use a cited implementation of this result')
    name = 'NLAlib.' + match[1]
    model = declarations.get(name, {})
    if profile not in model.get('catalog_profiles', {}):
        dependencies = model.get('proof_or_value_dependencies', [])
        if len(dependencies) == 1:
            model = declarations.get(dependencies[0], {})
    guarantee = model.get('catalog_profiles', {}).get(profile)
    if not guarantee:
        raise ValueError(f'{certificate} does not certify the registered model {profile}')
    summary, required = guarantee
    if required not in record.get('statement_dependencies', []):
        raise ValueError(f'{certificate} must assume {required} for {profile}')
    return profile, summary


def spectral_oracle_signature(routine, declarations):
    """Check the compiled operation type, independently of any whole-run certificate."""
    core = 'NLAlib.Ops.RealKernels.DenseSpectralOracleOp'
    access = 'NLAlib.Ops.RealKernels.denseSpectralOracle'
    sampled = 'NLAlib.LowRank.Gaussian.Operation'
    def signature(name):
        record = declarations.get(name, {})
        if record.get('admission_reported'):
            raise ValueError(f'uncertified operation signature for {name}')
        return ' '.join(record.get('signature', '').replace('NLAlib.', '').split())

    def uses(name, dependencies):
        return dependencies <= set(declarations.get(name, {}).get('proof_or_value_dependencies', []))

    sig = signature(routine)
    op = sampled if sig.endswith('Ops.Routine LowRank.Gaussian.Operation Ops.CmpTst') else core
    if (declarations.get(routine, {}).get('kind') != 'def'
            or not sig.endswith('Ops.Routine ' + op.removeprefix('NLAlib.') + ' Ops.CmpTst')
            or 'Ops.AccessModel Ops.RealKernels.DenseSpectralOracleOp Ops.CmpTst ' not in signature(access)
            or not uses(core, {'NLAlib.Ops.BatchedOperatorOp', 'NLAlib.Ops.RealKernels.DenseSpectralOp'})
            or (op == sampled and not uses(sampled, {core, 'NLAlib.Ops.SampleOp'}))):
        raise ValueError(f'{routine} must use the compiled dense spectral oracle signature')
    return op, access


def selector_model_label(model, declarations):
    label = html.escape(model['title'])
    if model.get('custom_model'):
        return (label + ' <span class="theorem-model-origin" role="img" '
                'title="Custom model" aria-label="Custom model">⚠</span>')
    library_model = model.get('library_model')
    if not library_model or any(name not in declarations for name in library_model.values()):
        return label
    if 'run' in library_model:
        # A closed library runner uses the named program, interpreter and resource
        # model directly. Verify those references against the compiled definitions.
        model_name = library_model['declaration']
        family = model_name.removesuffix('.model')
        runner = declarations[library_model['run']]
        profile = declarations[model_name]
        interpreter = family + '.interp'
        resources = family + '.resources'
        program = declarations[library_model['program']]
        def signature_args(record, head, tail):
            signature = ' '.join(record.get('signature', '').split()).replace('NLAlib.', '')
            match = re.search(r': Ops\.' + head + r' (.+) ' + tail + r'$', signature)
            return match[1] if match else None

        program_ops = signature_args(program, 'Program', r'\d+ \d+')
        profile_ops = signature_args(profile, 'AccessModel', r'\w+')
        if (not model_name.endswith('.model') or not profile.get('registered_operation_model')
                or not program_ops or program_ops != profile_ops
                or model.get('requires_program') != library_model['program']
                or any(d.get('admission_reported') for d in (runner, profile, declarations[library_model['program']]))
                or not {library_model['program'], interpreter, resources, 'NLAlib.Ops.exec'} <=
                    set(runner.get('proof_or_value_dependencies', []))
                or not {interpreter, resources} <= set(profile.get('proof_or_value_dependencies', []))):
            raise ValueError(f'library_model run must use the selected program and library model: {model_name}')
    else:
        check = declarations[library_model['check']]
        check_name = re.escape(library_model['check'].removeprefix('NLAlib.'))
        program = re.escape(library_model['program'].removeprefix('NLAlib.'))
        signature = ' '.join(check.get('signature', '').split())
        program_kind = ops_program_kind(declarations[library_model['program']])
        checker = 'checkAdaptiveCalls' if program_kind == 'AdaptiveProgram' else 'checkCalls'
        certified = (r'(?:NLAlib\.)?' + check_name + r'\s*:\s*(?:(?:NLAlib\.)?Ops\.)?'
                     r'StdModel\.' + checker + r'\s+(?:NLAlib\.)?' + program + r'\s+[^=]+=\s*true')
        if (not program_kind or library_model['declaration'] != 'NLAlib.Ops.StdModel'
                or check.get('kind') != 'theorem' or check.get('admission_reported')
                or not re.fullmatch(certified, signature)):
            raise ValueError(f'library_model check must certify standard scalar calls for {library_model["program"]}')
    origin = html.escape(library_model['declaration'], quote=True)
    return label + ' <span class="theorem-model-origin" title="' + origin + '">Library</span>'


def theorem_data(body, declarations=()):
    """Resolve authored differences in the algorithm between library snapshots."""
    missing = object()

    def resolve(node):
        if isinstance(node, list):
            return [item for child in node if (item := resolve(child)) is not missing]
        if isinstance(node, dict):
            if 'if_declaration' in node:
                name = node['if_declaration']
                if (not isinstance(name, str) or not re.fullmatch(r"NLAlib(?:\.[\w']+)+", name)
                        or 'present' not in node or node.keys() - {'if_declaration', 'present', 'absent'}):
                    raise ValueError('invalid declaration-dependent theorem entry')
                return resolve(node.get('present' if name in declarations else 'absent', missing))
            return {key: item for key, child in node.items() if (item := resolve(child)) is not missing}
        return node

    def apply_group_bounds(rows, parent=None):
        if not isinstance(rows, list):
            return
        for entry in rows:
            if not isinstance(entry, dict):
                continue
            if 'primitive_family' in entry:
                family = entry.pop('primitive_family')
                unused = set(entry.pop('unused_primitives', []))
                phase_counts = entry.pop('phase_counts', {})
                if not isinstance(family, str) or family not in OP_SIGNATURES or not unused <= set(OP_SIGNATURES[family]):
                    raise ValueError(f'invalid primitive family or exclusions: {family}')
                if 'operations' in entry or 'count' not in entry:
                    raise ValueError('a primitive family requires one shared bound')
                if not isinstance(phase_counts, dict) or not phase_counts.keys() <= set(OP_SIGNATURES[family]) - unused:
                    raise ValueError('phase counts must identify used operations in the family')
                entry['operations'] = [
                    {'name': key.replace('-', ' ').capitalize(), 'primitive': key,
                     'count': '$0$' if key in unused else entry['count'],
                     'unit': 'ops', 'work_per_call': '1 op', 'contract': True,
                     'guarantee': PRIMITIVES[key]['definition'],
                     **({'phase_count': phase_counts[key]} if key in phase_counts else {}),
                     **({'unused': True} if key in unused else {})}
                    for key in OP_SIGNATURES[family]]
            if 'use_group_bound' in entry:
                if entry.pop('use_group_bound') is not True or not parent or 'count' in entry:
                    raise ValueError('use_group_bound requires a parent bound and no individual count')
                entry['count'] = parent
            apply_group_bounds(entry.get('operations', []), entry.get('count'))

    data = resolve(schema.load(body))
    if isinstance(data, dict) and isinstance(data.get('models', {}), dict):
        for variant in [data, *data.get('models', {}).values()]:
            if isinstance(variant, dict) and isinstance(variant.get('operations'), list):
                apply_group_bounds(variant['operations'])
    return data


def certified_bounds(algorithm, declarations):
    """Find additional bounds from theorem statements in this library snapshot."""
    if not isinstance(declarations, dict):
        return []
    bounds = []
    for name in declarations.get(algorithm, {}).get('statement_callers', []):
        record = declarations.get(name, {})
        deps = record.get('statement_dependencies', [])
        if (record.get('kind') == 'theorem' and algorithm in deps
                and 'NLAlib.Ops.Algorithm.BoundedBy' in deps):
            bounds.append(name)
    return bounds


def model_evidence(data, model, declarations, legacy_profiles=None):
    """Describe only the evidence attached to this model in the primary record."""
    variant = data.get('models', {}).get(model['id'], {})
    effective = data | variant
    binding = effective.get('certified_model')
    notes = []
    if binding and certified_profile(binding, declarations, effective.get('algorithm_sources', []),
                                     legacy_profiles):
        notes.append(binding['profile'])
        if certified_bounds(binding['algorithm'], declarations):
            notes.append('additive bound')
    elif model.get('custom_model'):
        notes.append('custom contract')
    elif model.get('library_model'):
        notes.append('library primitives')
    if any(list(finite_entries(part, declarations)) for part in (data, variant)):
        notes.append('finite execution')
    return ' · '.join(notes)


def source_refs(text, declarations=(), models=(), legacy_profiles=None):
    """Formal sources visible in viewer evidence, including scoped model variants."""
    unavailable = {model['id'] for model in models if not model_available(model, declarations)}
    for block in BLOCK.finditer(text):
        data = theorem_data(block['body'], declarations)
        sections = [variant for key, variant in data.get('models', {}).items() if key not in unavailable]
        for section in [data, *sections]:
            binding = section.get('certified_model')
            if binding and binding['algorithm'] in declarations and (legacy_profiles is None or binding['profile'] in legacy_profiles):
                yield 'decl', binding['algorithm']
                for bound in certified_bounds(binding['algorithm'], declarations):
                    yield 'decl', bound
            for field in ('algorithm_sources', 'cost_sources', 'sources'):
                for ref in section.get(field, []):
                    kind, name = ref.split(':', 1)
                    yield kind, name
            corollary = section.get('corollary')
            if isinstance(corollary, dict) and 'source' in corollary:
                yield tuple(corollary['source'].split(':', 1))
            for entry in finite_entries(section, declarations):
                yield 'decl', entry['source'][5:]


def operation_contracts(rows, markdown, inline, *, prices=False, show_usage=True):
    items = []
    for entry in rows:
        children = operation_contracts(entry.get('operations', []), markdown, inline, prices=prices,
                                       show_usage=show_usage)
        contract = entry.get('contract')
        if contract is True:
            contract = entry['guarantee']
        if contract is not None and (not isinstance(contract, str) or not contract.strip()):
            raise ValueError('operation contract must contain an assumption or guarantee')
        if entry.get('total'):
            items.append(children)
        elif contract or children or prices:
            detail = markdown(contract) if contract and not prices else ''
            count_label = ''
            if prices and children and entry.get('count'):
                count_label = ' <span class="theorem-breakdown-count">' + inline(entry['count']) + '</span>'
            if prices and not children:
                call = entry.get('calls', {})
                price = entry.get('work_per_call') or call.get(
                    'price', '1 op')
                count = call.get('multiplicity', entry.get('count', 'Covered by the joint work bound.'))
                if call.get('multiplicity') or entry.get('count'):
                    count_label = ' <span class="theorem-breakdown-count">' + inline(entry.get('count') or count) + '</span>'
                if entry.get('count', '').endswith(' · shared'):
                    count_label = ' <span class="theorem-breakdown-count">Included in group bound</span>'
                if entry.get('unused'):
                    count_label = ' <span class="theorem-breakdown-count">0 calls</span>'
                detail = '<p><strong>Work per call</strong> ' + inline(price) + '</p>'
                if entry.get('phase_count'):
                    detail += markdown(entry['phase_count'])
                if call.get('shape'):
                    detail += '<p><strong>Call dimensions</strong> ' + inline(call['shape']) + '</p>'
                if call.get('multiplicity'):
                    detail += '<p><strong>Calls</strong> ' + inline(call['multiplicity']) + '</p>'
                if not count_label:
                    detail += '<p><strong>Count</strong> ' + inline(count) + '</p>'
                if call.get('aggregate_work'):
                    detail += '<p><strong>Work across calls</strong> ' + inline(call['aggregate_work']) + '</p>'
            name = inline(entry['name'])
            if show_usage and entry.get('unused'):
                name += ' <small class="theorem-unit-price">(unused)</small>'
            if count_label:
                name = '<span>' + name + '</span>'
            items.append('<details class="theorem-op-contract"><summary>' + name +
                         count_label + '</summary><div>' + detail + children + '</div></details>')
    return ''.join(items)


def render(body, page, markdown, evidence, declarations=(), *, primary=False, optional_result=False, legacy_profiles=None, secondary=False, shared_analysis=None):
    def require(condition, message):
        if not condition:
            raise ValueError(f'{page.source}: implementation theorem {message}')

    def string(value):
        return isinstance(value, str) and bool(value.strip())

    def inline(value):
        # Compact labels use the same inline Markdown and math as the body.
        require('\n' not in value.strip(), 'compact labels must be single lines')
        rendered = markdown(value.strip()).strip()
        require(rendered.startswith('<p>') and rendered.endswith('</p>'), 'compact labels must be inline Markdown')
        return rendered[3:-4]

    def table(label, columns, rows, *, nested=False):
        headers = '<thead class="visually-hidden">' if nested else '<thead>'
        return ('<div class="theorem-table"><table aria-label="' + label + '">' + headers + '<tr>' +
                ''.join('<th scope="col">' + column + '</th>' for column in columns) +
                '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')

    def row(label, *cells):
        return '<tr><th scope="row">' + label + '</th>' + ''.join('<td>' + cell + '</td>' for cell in cells) + '</tr>'

    def interface(label, value):
        if string(value):
            require(not primary, f'main theorem {label.lower()} requires a table of named entries')
            return markdown(value)
        require(isinstance(value, list) and value, 'input and output need Markdown or a list of entries')
        items = []
        for entry in value:
            require(isinstance(entry, dict) and entry.keys() <= {'name', 'type', 'details'}
                    and all(string(entry.get(key)) for key in ('name', 'type')),
                    'each input or output entry needs a name and type')
            description = inline(entry['type'])
            if 'details' in entry:
                require(string(entry['details']), 'input or output details must be Markdown text')
                description = ('<details><summary><span>' + description + '</span></summary>' +
                               markdown(entry['details']) + '</details>')
            items.append(row(inline(entry['name']), description))
        return table(label, ('Name', 'Description'), items, nested=True)

    def disclosure_row(name, count, body, indent='', *, group=False):
        tag = 'em' if group else 'span'
        return ('<tr><td class="theorem-cost-disclosure-cell" colspan="2"><details class="theorem-cost-disclosure"' + indent +
                '><summary><' + tag + ' class="theorem-cost-name">' + name + '</' + tag + '>' +
                '<span class="theorem-cost-amount">' + count + '</span></summary>' + body + '</details></td></tr>')

    def count_only(entry):
        primitive = PRIMITIVES.get(entry.get('primitive'), {})
        return primitive.get('count_only') and entry.get('count') and 'calls' not in entry

    def breakdown(rows, columns, *, children_key, notes_key, depth=0, introduction=''):
        require(isinstance(rows, list) and rows, f'{children_key} must be a nonempty list')
        weighted = children_key == 'operations' and columns[1] == 'Total work'
        if weighted and depth == 0:
            require(len(rows) == 1 and isinstance(rows[0], dict) and rows[0].get('total') is True and rows[0].get('name') == 'Total work',
                    'weighted operations require one total work row')
            require(string(rows[0].get('count')) and rows[0].get('unit') == 'ops',
                    'summed work requires a single total in ops')
        items = []
        saw_instructions = False
        for entry in rows:
            keys = {'name', 'count', notes_key, children_key}
            if children_key == 'operations':
                keys.update(('calls', 'primitive', 'contract', 'unit', 'amounts', 'unused', 'work_per_call', 'phase_count'))
            if weighted and depth == 1:
                keys.add('charge')
            if children_key == 'operations' and depth == 0 and len(rows) == 1:
                keys.add('total')
            require(isinstance(entry, dict) and entry.keys() <= keys
                    and string(entry.get('name')), 'each cost entry needs a name')
            total = 'total' in entry
            require(not total or (entry['total'] is True and children_key in entry),
                    'a total must contain its component operations')
            if notes_key == 'guarantee':
                require(entry.get('name') not in schema.MEMORY_ROWS, 'memory counts belong in storage')
                require(string(entry.get(notes_key)), 'each operation needs a guarantee')
            for key in ('count', notes_key):
                require(key not in entry or string(entry[key]), f'{key} must be text')
            amounts = entry.get('amounts', {})
            if 'amounts' in entry:
                require(isinstance(amounts, dict) and len(amounts) >= 2 and
                        not {'count', 'unit'}.intersection(entry) and
                        all(string(unit) and string(value) for unit, value in amounts.items()),
                        'mixed costs need distinct units and amounts in place of count and unit')
            calls = entry.get('calls')
            if 'work_per_call' in entry:
                require(string(entry['work_per_call']) and not calls and children_key not in entry,
                        'work_per_call needs a standalone operation price')
            if weighted and depth <= 1:
                require(amounts or string(entry.get('count')), 'total work and its contributions need amounts')
            if weighted and depth == 1:
                charge = entry.get('charge')
                require(charge in ('kernel', 'instructions'), 'each work contribution needs a kernel or instructions charge')
                require(('calls' in entry) == (charge == 'kernel'), 'only kernel charges require a call profile')
                require(charge != 'kernel' or not saw_instructions, 'put kernel charges before instruction charges')
                saw_instructions = charge == 'instructions'
            primitive = entry.get('primitive')
            if 'phase_count' in entry:
                require(primitive and children_key not in entry and string(entry['phase_count']),
                        'phase counts need a primitive and a description of the counted phase')
            if 'primitive' in entry or calls is not None:
                require(isinstance(primitive, str) and primitive in PRIMITIVES and children_key not in entry,
                        'a primitive leaf needs a registered primitive identifier')
            if 'calls' in entry:
                require(isinstance(calls, dict) and calls.keys() <= {'shape', 'multiplicity', 'price', 'aggregate_work'}
                        and string(calls.get('shape')) and all(string(val) for val in calls.values())
                        and children_key not in entry, 'a primitive call profile needs an operand shape and text fields')
                if weighted:
                    require(depth == 1 and string(calls.get('price')) and string(calls.get('multiplicity')),
                            'a weighted kernel needs its call multiplicity and work per call')
                else:
                    require(string(entry.get('count')), 'a counted kernel needs its call count')
            if 'unused' in entry:
                require(entry['unused'] is True and primitive and entry.get('count') in ('$0$', '0')
                        and entry.get('contract'), 'an unused primitive needs a zero count and a contract')
            unused_label = ' <small class="theorem-unit-price">(unused)</small>' if entry.get('unused') else ''
            name = inline(entry['name']) + unused_label
            count = inline(entry['count']) if 'count' in entry else ''
            if amounts:
                count = '<span class="theorem-resource-profile">' + ''.join(
                    '<span>' + inline(value) + ' ' + inline(unit) + '</span>'
                    for unit, value in amounts.items()) + '</span>'
            unit = entry.get('unit')
            if 'unit' in entry:
                require(string(unit) and count, 'an operation unit needs a label and an amount')
            numeric = bool(re.fullmatch(r'\$[^$]+\$|[0-9]+', entry.get('count', '')))
            if not unit and primitive and numeric and not (weighted and calls):
                unit = PRIMITIVES[primitive]['count_unit']
            if weighted and numeric:
                require(unit, 'a weighted cost amount must give its unit')
            if unit:
                if entry['count'] in ('$1$', '1'):
                    unit = unit[:-3] + 'y' if unit.endswith('ies') else unit.removesuffix('s')
                count += ' ' + inline(unit)
                if entry.get('unit') == 'flops' and primitive in ('addition', 'subtraction', 'multiplication', 'division'):
                    name += ' <small class="theorem-unit-price">(one flop)</small>'
            indent = ' style="--cost-depth:' + str(depth) + '"' if depth else ''
            children = breakdown(entry[children_key], columns, children_key=children_key, notes_key=notes_key,
                                 depth=depth + 1) if children_key in entry else ''
            notes = ''
            scalar_group = children and children_key == 'operations' and not total and all(count_only(op) for op in entry[children_key])
            if notes_key in entry and not count_only(entry) and not scalar_group and not (children and entry.get('charge') == 'instructions'):
                notes = '<div class="theorem-cost-notes">' + markdown(entry[notes_key]) + '</div>'
            if children or notes or entry.get('work_per_call'):
                if primitive:
                    contract = PRIMITIVES[primitive]
                    price = entry.get('work_per_call') or (calls or {}).get('price')
                    definition = inline(price) if price else inline(contract['definition'] + ' ' + contract['per_call'])
                    detail = '<div class="theorem-primitive"><p>' + definition + '</p></div>'
                elif total:
                    detail = ''
                else:
                    detail = notes
                body = ('<div class="theorem-cost-detail">' + detail + '</div>' if detail else '') + children
                if total:
                    derivation = introduction + notes
                    if weighted:
                        for component in entry[children_key]:
                            if component.get('charge') == 'kernel':
                                call = component['calls']
                                derivation += ('<p><strong>' + inline(component['name']) + '</strong></p><p>' +
                                               inline(call['shape']) + ' · ' + inline(call['multiplicity']) +
                                               '</p>' + markdown(component[notes_key]))
                    if derivation:
                        body += '<details class="theorem-total-derivation"><summary>Derivation</summary>' + derivation + '</details>'

                items.append(disclosure_row(name, count, body, indent, group=bool(children)))
            else:
                items.append(row('<div class="theorem-cost-entry"' + indent + '>' + name + '</div>', count))
        return table(columns[0] + ' costs', columns, items, nested=depth > 0 or (len(rows) == 1 and rows[0].get('total') is True))

    def section_breakdown(body):
        return ('<details class="theorem-section-breakdown"><summary>Breakdown</summary><div>' +
                body + '</div></details>')

    def buffers(rows):
        require(isinstance(rows, list) and rows, 'memory must be a nonempty list of buffers')
        items = []
        for entry in rows:
            require(isinstance(entry, dict) and entry.keys() <= {'buffer', 'access', 'type', 'capacity'}
                    and all(string(entry.get(key)) for key in ('buffer', 'type', 'capacity')),
                    'each memory buffer needs a name, storage format and capacity')
            require('access' not in entry or string(entry['access']), 'buffer access must be text')
        has_access = any('access' in entry for entry in rows)
        columns = ('Buffer', 'Access', 'Storage format', 'Elements') if has_access else ('Buffer', 'Storage format', 'Elements')
        for entry in rows:
            access = [inline(entry['access']) if 'access' in entry else ''] if has_access else []
            items.append(row(inline(entry['buffer']), *access, inline(entry['type']), inline(entry['capacity'])))
        return table('Memory buffers', columns, items)

    sources = set()

    def render_sources(refs, already_listed=None):
        require(isinstance(refs, list) and refs and all(string(ref) for ref in refs), 'needs a list of Lean sources')
        parts = []
        for ref in refs:
            declaration, contents = evidence(ref)
            sources.add(declaration['id'])
            if already_listed is not None:
                if declaration['id'] in already_listed:
                    continue
                already_listed.add(declaration['id'])
            parts.append(disclosure(contents, declaration['id'].removeprefix('NLAlib.')))
        return ''.join(parts)

    def priced_total(ops):
        return len(ops) == 1 and ops[0].get('total') and 'unit' in ops[0]

    def single_work_bound(data):
        ops = data.get('operations', [])
        return (data.get('operation_measure') == 'instructions' and isinstance(ops, list)
                and len(ops) == 1 and isinstance(ops[0], dict) and ops[0].get('unit') == 'instructions'
                and set(ops[0]) == {'name', 'count', 'unit', 'guarantee'})

    def sections(data):
        content = {}
        for key in ('input', 'output', 'computed_parameters'):
            if key in data:
                content[key] = interface(key.replace('_', ' ').title(), data[key])
        for key in ('assumptions', 'accuracy', 'cost', 'initialization', 'algorithm', 'memory_notes', 'model_note'):
            if key in data:
                require(string(data[key]), f'{key} must be Markdown text')
                content[key] = markdown(data[key])
        if 'model_definition' in data:
            definition = data['model_definition']
            if isinstance(definition, dict):
                require(string(definition.get('description')) and isinstance(definition.get('operations'), list),
                        'a structured model definition needs a description and operations')
                body = markdown(definition['description'])
                for operation in definition['operations']:
                    require(isinstance(operation, dict) and all(string(operation.get(key)) for key in ('name', 'price', 'guarantee')),
                            'a model operation needs its name, price and guarantee')
                    body += ('<section class="explorer-card model-operation"><h3 class="explorer-card-title">' +
                             inline(operation['name']) + '</h3><p class="model-call-price">Work per call · ' +
                             inline(operation['price']) + '</p>' + markdown(operation['guarantee']) + '</section>')
            else:
                require(string(definition), 'model definition must be Markdown or a structured definition')
                body = markdown(definition)
            content['model_note'] = content.get('model_note', '') + disclosure(body, 'Model definition')
        if 'precision_bound' in data:
            require(string(data['precision_bound']), 'precision bound must be Markdown text')
            content['precision_bound'] = markdown(data['precision_bound'])
        if 'precision_conditions' in data:
            require(string(data['precision_conditions']), 'precision conditions must be Markdown text')
            content['precision_conditions'] = markdown(data['precision_conditions'])
        if 'parameter_definitions' in data:
            require(string(data['parameter_definitions']), 'parameter_definitions must be Markdown text')
            content['parameter_definitions'] = markdown(data['parameter_definitions'])
        peak = ''
        peak_title = 'Peak memory'
        if 'peak_memory' in data:
            bound = data['peak_memory']
            if isinstance(bound, dict):
                require(set(bound) == {'during', 'bound'} and string(bound.get('during')),
                        'a scoped peak needs a stage and bound')
                peak_title += ' during ' + html.escape(bound['during'])
                bound = bound['bound']
            require(string(bound), 'peak_memory must give an inline bound')
            peak = inline(bound)
        if 'resource_bounds' in data:
            require('other_work' in data and data.get('cost_sources'),
                    'resource bounds need oracle work and cost evidence')
        if 'other_work' in data:
            require('operations' in data, 'other work needs an operations table')
        if 'operation_measure' in data:
            require(('operations' in data and data['operation_measure'] == 'work') or single_work_bound(data),
                    'operation_measure needs a work table or a single instruction bound')
        if 'operations' in data:
            ops = data['operations']
            amount = 'Total work' if data.get('operation_measure') == 'work' else 'Count'
            if 'other_work' in data:
                other = data['other_work']
                require(isinstance(other, dict) and set(other) == {'count', 'guarantee'}
                        and all(string(value) for value in other.values()) and string(data.get('cost'))
                        and 'operation_measure' not in data, 'oracle costs need other work and its pricing assumptions')
                queries, rest, terms = [], [], []
                for entry in ops:
                    if 'oracle' in entry or 'call_unit' in entry:
                        unit = entry.get('oracle', entry.get('call_unit'))
                        if 'call_unit' in entry:
                            require('oracle' not in entry and entry.get('operations'), 'a call group needs component operations')
                        else:
                            require(entry.get('primitive') in PRIMITIVES, 'an oracle needs a registered primitive')
                        require(string(unit) and string(entry.get('count')),
                                'oracle rows need a primitive, call label and count')
                        terms.append(entry['count'] + ' ' + unit)
                        queries.append({**{key: value for key, value in entry.items() if key not in ('oracle', 'call_unit')}, 'unit': unit})
                    else:
                        rest.append(entry)
                require(any('oracle' in entry for entry in ops), 'other work requires an oracle call count')
                remaining = {'name': 'Other work', **other}
                if rest:
                    remaining['operations'] = rest
                ops = [*queries, remaining]
            content['operation_contracts'] = operation_contracts(ops, markdown, inline)
            introduction = content.pop('cost', '') if len(ops) == 1 and ops[0].get('total') else ''
            costs = breakdown(ops, ('Operation', amount), children_key='operations', notes_key='guarantee',
                              introduction=introduction)
            if 'other_work' in data:
                # The components have distinct units. Show each count once above its derivation.
                if 'resource_bounds' in data:
                    bounds = data['resource_bounds']
                    require(isinstance(bounds, list) and bounds and all(
                        isinstance(item, dict) and set(item) == {'name', 'count', 'guarantee'}
                        and all(string(value) for value in item.values()) for item in bounds)
                        and len({item['name'] for item in bounds}) == len(bounds),
                        'resource bounds need unique names, counts and explanations')
                    headline = table('Resource bounds', ('Resource', 'Upper bound'), [
                        row(inline(item['name']), inline(item['count'])) for item in bounds])
                    costs = ''.join('<p><strong>' + inline(item['name']) + '</strong> ' +
                                    inline(item['guarantee']) + '</p>' for item in bounds) + costs
                else:
                    headline = '<p>' + ' · '.join(inline(term) for term in [*terms, other['count']]) + '</p>'
                content['cost'] = ('<div class="theorem-total-work">' + headline +
                                   markdown(data['cost']) + '</div>' + section_breakdown(costs))
            elif single_work_bound(data):
                entry = ops[0]
                content['cost'] = ('<div class="theorem-total-work"><p>' + inline(entry['count']) + ' ' +
                                   inline(entry['unit']) + '</p>' + content.get('cost', '') + '</div>' +
                                   section_breakdown(markdown(entry['guarantee'])))
            elif priced_total(ops):
                total = ops[0]
                flop_bound = data.get('flop_bound')
                if flop_bound is not None:
                    require(string(flop_bound), 'flop_bound must be inline text')
                flop_row = '<p><strong>Real flops</strong> ' + inline(flop_bound) + '</p>' if flop_bound else ''
                breakdown_note = data.get('work_breakdown_note', total.get('guarantee'))
                if breakdown_note is not None:
                    require(string(breakdown_note), 'work_breakdown_note must be Markdown text')
                content['cost'] = ('<div class="theorem-total-work"><p>' +
                                   inline(total['count']) + ' ' + inline(total['unit']) + '</p>' +
                                   introduction + '</div>' +
                                   section_breakdown(operation_contracts(total['operations'], markdown, inline, prices=True) + flop_row +
                                                     (disclosure(markdown(breakdown_note), 'Bound and derivation') if breakdown_note else '')))
            else:
                content['cost'] = content.get('cost', '') + '<div class="theorem-cost-breakdown">' + costs + '</div>'
        if 'operation_guarantees' in data:
            description = data['operation_guarantees']
            require(string(description), 'operation_guarantees must be Markdown text')
            content['operation_contracts'] = markdown(description) + content.get('operation_contracts', '')
        storage = data.get('storage')
        if 'peak_by_format' in data:
            formats = data['peak_by_format']
            require(isinstance(formats, list) and formats and not {'storage', 'memory'} & data.keys(),
                    'peak_by_format requires one table of peak bounds')
            storage = []
            seen = set()
            for entry in formats:
                require(isinstance(entry, dict) and entry.keys() == {'name', 'holds', 'peak'}
                        and all(string(value) for value in entry.values()) and entry['name'] not in seen,
                        'each peak memory row needs a distinct format, contents and bound')
                seen.add(entry['name'])
                storage.append({'name': entry['name'], 'count': entry['peak'], 'details': entry['holds']})
        if storage is not None or 'memory' in data or peak:
            columns = ('Storage format', 'Storage bound')
            contents = breakdown(storage, columns, children_key='parts', notes_key='details',
                                 depth=1 if peak else 0) if storage is not None else ''
            if 'memory' in data:
                contents += buffers(data['memory'])
            if peak:
                notes = content.pop('memory_notes', '')
                if contents:
                    contents = section_breakdown(contents)
                contents = '<p>' + (peak_title + ' ' if isinstance(data.get('peak_memory'), dict) else '') + peak + '</p>' + notes + contents
            content['memory'] = '<div class="theorem-cost-breakdown">' + contents + '</div>'
        listed = set()
        if 'cost_sources' in data:
            content['cost_sources'] = render_sources(data['cost_sources'])
        if 'sources' in data:
            content['sources'] = render_sources(data['sources'], listed)
        finite = list(finite_entries(data, declarations))
        if finite:
            content['finite_execution'] = disclosure(''.join(markdown(entry['statement']) for entry in finite),
                                                     'Finite execution')
            content['sources'] = content.get('sources', '') + render_sources(
                [entry['source'] for entry in finite], listed)
        if 'algorithm_sources' in data:
            content['algorithm'] = content.get('algorithm', '') + disclosure(
                render_sources(data['algorithm_sources']), 'Lean implementation')
        return content

    try:
        data = theorem_data(body, declarations)
    except yaml.YAMLError as exc:
        raise ValueError(f'{page.source}: invalid implementation theorem YAML') from exc
    require(isinstance(data, dict), 'needs a mapping')
    id_, title = data.get('id'), data.get('title')
    require(string(id_) and re.fullmatch(r'[a-z0-9][a-z0-9-]*', id_), 'needs a valid id')
    variants = data.get('models', {})
    require(isinstance(variants, dict) and all(isinstance(v, dict) for v in variants.values()), 'models must be mappings')
    has_result = (not optional_result or primary or 'label' in data or
                  any('accuracy' in section for section in [data, *variants.values()]))
    if has_result:
        require(string(title), 'a result needs a title')
    else:
        result_fields = {'assumptions', 'parameter_definitions', 'sources', 'corollary', 'finite_execution'}
        require(not any(result_fields.intersection(section) for section in [data, *variants.values()]),
                'put program evidence in algorithm_sources or cost_sources and theorem conditions with a result')
    statement_kind = data.get('label', 'Theorem')
    require(string(statement_kind), 'label must be text')
    statement_kind = statement_kind.strip()
    primary = primary or statement_kind == 'Main theorem'
    fields = {*FIELDS, 'initialization', 'computed_parameters', 'cost_sources', 'parameter_definitions', 'algorithm', 'algorithm_sources', 'operations', 'resource_bounds', 'operation_guarantees', 'operation_measure', 'flop_bound', 'work_breakdown_note', 'other_work', 'storage', 'memory', 'peak_memory', 'peak_by_format', 'memory_notes', 'sources', 'finite_execution', 'model_note', 'model_definition', 'certified_model', 'precision_bound', 'precision_conditions', 'corollary'}
    require(set(data) <= fields | {'id', 'title', 'label', 'models'}, 'contains an unknown field')
    common = sections(data)
    models = {model['id']: model for model in page.meta.get('arithmetic_models', [])}
    if schema.structured(body):
        schema.validate_models(data, set(models), secondary=secondary)
    require(isinstance(variants, dict) and variants.keys() <= models.keys(), 'uses an unknown arithmetic model')
    if not variants and len(models) == 1:
        variants = {next(iter(models)): {}}
    require(all(isinstance(variant, dict) and variant.keys() <= fields for variant in variants.values()),
            'contains an unknown model field')
    unavailable = [key for key in variants if not model_available(models[key], declarations)]
    variants = {key: variant for key, variant in variants.items() if key not in unavailable}
    if primary or not has_result:
        for variant in variants.values() or ([] if unavailable else [{}]):
            effective = data | variant
            require(string(effective.get('algorithm')) and effective.get('algorithm_sources'),
                    'main theorem requires pseudocode and its Lean implementation for each model' if primary else 'program needs sourced pseudocode')
            require(not primary or any(effective.get(field) for field in ('storage', 'memory', 'peak_memory', 'peak_by_format', 'memory_notes')),
                    'main theorem requires a memory statement for each model')
    panels = {key: sections(variant) for key, variant in variants.items()}
    for model in panels.values() or ([] if unavailable else [{}]):
        required = set(FIELDS + ('sources',)) if has_result else {'input', 'output'}
        require(required <= common.keys() | model.keys(), 'requires input, output, assumptions, accuracy, cost and Lean sources for each model'
                if has_result else 'requires input and output for each model')

    # The selected operation model owns its guarantees even when the program has no result.
    certified = {}
    for key, parts in panels.items():
        original_note = parts.get('model_note', '')
        if routine := models[key].get('signature_routine'):
            op, access = spectral_oracle_signature(routine, declarations)
            name = 'Dense spectral operations and batched matrix access'
            if op == 'NLAlib.LowRank.Gaussian.Operation':
                name += ' with a sampling tape'
            base = declarations[access].get('operation_model_profile')
            base_url = (f'/explore/operation-models/{base[0]}/' if base
                        else f'/explore/library/declarations/{access}/')
            parts['model_note'] = (f'<p><a href="/explore/library/declarations/{op}/">{name}</a>'
                                   f' · <a href="{html.escape(base_url, quote=True)}">Base access model</a></p>'
                                   '<p>Each batch counts as one pass, even at width zero. Each column counts '
                                   'as one product in its direction. A joint batch fixes both inputs before '
                                   'either answer is available.</p>' + parts.get('model_note', ''))
        if 'operation_signature' in models[key]:
            validate_inventory(variants[key].get('operations', data.get('operations', [])),
                               models[key]['operation_signature'])
        declaration = models[key].get('library_model', {}).get('declaration')
        profile = declarations[declaration].get('operation_model_profile') if isinstance(declarations, dict) and declaration in declarations else None
        binding = variants[key].get('certified_model', data.get('certified_model'))
        if binding is not None:
            require(isinstance(binding, dict) and set(binding) == {'profile', 'algorithm'} and
                    all(string(value) for value in binding.values()), 'invalid certified model')
            implementations = variants[key].get('algorithm_sources', data.get('algorithm_sources', []))
            verified = (certified_profile(binding, declarations, implementations, legacy_profiles)
                        if isinstance(declarations, dict) else None)
            if verified:
                profile = verified
                if models[key].get('signature_routine'):
                    require(implementations[0] == 'decl:' + routine, 'signature and certificate must use the same routine')
                    parts['model_note'] = original_note
                certified[key] = binding['algorithm']
                sources.add(binding['algorithm'])
                listed = set(data.get('cost_sources', [])) | set(variants[key].get('cost_sources', []))
                bounds = ['decl:' + name for name in certified_bounds(certified[key], declarations)
                          if 'decl:' + name not in listed]
                if bounds:
                    parts['cost_sources'] = parts.get('cost_sources', '') + render_sources(bounds)
        if profile and profile[1]:
            note = parts.get('model_note', '')
            if note and parts.get('algorithm'):
                parts['algorithm'] += note
                note = ''
            parts['model_note'] = ('<p>' + html.escape(profile[1]) + ' <a href="/explore/operation-models/' +
                                   html.escape(profile[0], quote=True) + '/">Model details</a></p>' + note)
            if variants[key].get('operation_guarantees'):
                parts['model_note'] += markdown(variants[key]['operation_guarantees'])
        if key in certified:
            parts['model_note'] += '<p><a href="/explore/library/declarations/' + html.escape(certified[key], quote=True) + '/">Lean algorithm certificate</a></p>'
        if 'model_definition' in variants[key]:
            require(models[key].get('custom_model'), 'a local model definition requires a custom model')
        description = models[key].get('guarantees')
        if description:
            require(string(description), 'model guarantees must be Markdown text')
            parts['operation_contracts'] = markdown(description) + parts.get('operation_contracts', '')
        elif not (parts.get('operation_contracts') or common.get('operation_contracts')):
            arithmetic = models[key].get('arithmetic')
            core = {
                'exact': 'The scalar machine returns exact decoded results for its arithmetic operations.',
                'standard': r'For each scalar operation covered by the standard model, an exact result $t$ and its rounded value $z$ satisfy $|z-t|\le u|t|$, where $u$ is unit roundoff.',
                'relative-error': 'Each level-one vector primitive meets its declared relative-error bound at admitted vector lengths.',
            }.get(arithmetic)
            require(core, f'specify operation contracts for model {key}')
            parts['operation_contracts'] = markdown(core)
        if profile or 'model_definition' in variants[key]:
            parts.pop('operation_contracts', None)
    control = ''
    if variants:
        labels = {key: selector_model_label(models[key], declarations) for key in variants}
        for key in certified:
            labels[key] += ' <span class="theorem-model-origin" title="Certified library model">Library</span>'
        model_names = ' / '.join(labels.values())
        if len(variants) > 1:
            choices = ''.join('<li><label><input class="visually-hidden" type="radio" name="model-' + id_ + '" value="' + key + '"' +
                              (' data-aliases="' + ' '.join(models[key]['aliases']) + '"' if models[key].get('aliases') else '') +
                              (' checked' if index == 0 else '') + '><span>' + labels[key] +
                              '</span></label></li>' for index, key in enumerate(variants))
            label = ('<fieldset hidden id="model-' + id_ + '" data-theorem-picker>'
                     '<legend class="visually-hidden">Operation model</legend><ul>' + choices + '</ul></fieldset>'
                     '<span data-theorem-fallback>' + model_names + '</span>')
        else:
            label = '<span data-single-model="' + next(iter(variants)) + '">' + model_names + '</span>'
        control = ('<div class="theorem-model-control">' + label +
                   '<a href="/explore/operation-models/">Operation models</a></div>')

    for key in unavailable:
        control += '<p class="source-label">' + html.escape(models[key]['title']) + ' is unavailable in this library snapshot.</p>'

    def field_content(*keys):
        content = ''.join(common.get(key, '') for key in keys)
        for model, parts in panels.items():
            variant = ''.join(parts.get(key, '') for key in keys)
            if variant:
                label = '<p class="theorem-model-name">' + html.escape(models[model]['title']) + '</p>' if len(panels) > 1 else ''
                content += '<div data-theorem-model="' + model + '">' + label + variant + '</div>'
        return content

    fixed_fields = {'operation-model', 'operation-guarantees', 'algorithm', 'cost', 'operation-counts', 'memory'}

    def field(key, title, content, *, level=3, opened=False, model=None):
        if not content:
            return ''
        heading = 'h' + str(level + int(secondary))
        label = '<' + heading + '>' + title + '</' + heading + '>'
        anchor = id_ + '-' + key + ('-' + model if model else '')
        attributes = ' class="theorem-field theorem-' + key + '" id="' + anchor + '"'
        body = '<div class="theorem-field-body">' + content + '</div>'
        if key in fixed_fields:
            return '<section' + attributes + '>' + label + body + '</section>'
        return ('<details' + attributes + (' open' if opened else '') + '>'
                '<summary>' + label + '</summary>' + body + '</details>')

    def algorithm_part(key, title, content):
        if not content:
            return ''
        anchor = id_ + '-' + key
        return ('<section class="theorem-' + key + '" id="' + anchor + '" aria-labelledby="' + anchor + '-heading">'
                '<h3 id="' + anchor + '-heading">' + title + '</h3><div>' + content + '</div></section>')

    interface_parts = (algorithm_part('input', 'Input', field_content('input')) +
                       algorithm_part('output', 'Output', field_content('output')))
    algorithm = '<div class="theorem-interface">' + interface_parts + '</div>'
    algorithm += algorithm_part('computed-parameters', 'Computed internally', field_content('computed_parameters'))
    algorithm += algorithm_part('initialization', 'Initialization', field_content('initialization'))
    algorithm += algorithm_part('pseudocode', 'Pseudocode', field_content('algorithm'))
    contract_body = field_content('operation_contracts')
    # Keep a custom contract inside its model's panel so the library selection
    # cannot display an empty contracts heading.
    if panels and any('operation_contracts' not in parts for parts in panels.values()):
        for model, parts in panels.items():
            if contracts := parts.pop('operation_contracts', ''):
                parts['model_note'] = parts.get('model_note', '') + field(
                    'operation-guarantees', 'Operation contracts', contracts, model=model)
        contract_body = common.get('operation_contracts', '')
    guarantees = field('operation-guarantees', 'Operation contracts', contract_body)
    operation_model = field('operation-model', 'Operation model', control + field_content('model_note') + guarantees,
                            level=2, opened=True)
    work = field_content('cost')
    memory_body = field_content('memory', 'memory_notes')
    priced = [part for part in [data, *variants.values()] if part.get('operations')]
    total = priced and all(priced_total(part['operations']) or single_work_bound(part) or
                           'other_work' in part for part in priced)
    memory_records = [part for part in [data, *variants.values()] if {'storage', 'memory', 'peak_memory', 'peak_by_format'} & part.keys()]
    peak = memory_records and all('peak_memory' in part or 'peak_by_format' in part for part in memory_records)
    operations = field('operation-counts', 'Total work' if total else 'Operations', work)
    memory = field('memory', 'Peak memory' if peak else 'Memory', memory_body)
    cost_evidence = field('cost-sources', 'Cost evidence', field_content('cost_sources'))
    costs = field('cost', 'Costs', operations + memory + cost_evidence, level=2, opened=True)
    hypotheses = '<div id="' + id_ + '-assumptions">' + field_content('assumptions') + '</div>'
    bound = field_content('precision_bound')
    if bound:
        bound = disclosure(bound, 'Explicit precision bound')
    conditions = field_content('precision_conditions')
    definitions = field_content('parameter_definitions')
    if conditions:
        conditions = disclosure(conditions + definitions, 'Arithmetic, kernel and sampling conditions')
        definitions = ''
    guarantee = ('<div class="theorem-field-body theorem-accuracy" id="' + id_ + '-accuracy">' + hypotheses +
                 definitions + field_content('accuracy', 'finite_execution') + bound + conditions + '</div>')
    def result_header(identifier, kind, title, attributes=''):
        label = html.escape(kind + ' (' + title + ')', quote=True)
        return ('<article class="explorer-card cg-result theorem-result" id="' + identifier + '"' + attributes +
                ' aria-labelledby="' + identifier + '-title ' + identifier + '-subtitle" aria-label="' + label +
                '"><header><p class="result-kind" id="' + identifier + '-title">' + html.escape(kind) +
                '</p><h3 class="result-title" id="' + identifier + '-subtitle">' +
                inline_title(mathematics(title)) + '</h3></header>')

    scope = '<div class="theorem-viewer" data-result-id="' + id_ + '"' + ('' if has_result else ' id="' + id_ + '"') + '>'
    if unavailable and not panels:
        return '<div class="theorem-viewer" id="' + id_ + '">' + control + '</div>', id_, sources
    result = scope + operation_model + field('algorithm', 'Algorithm', algorithm, level=2, opened=True) + costs
    if not has_result:
        return result + '</div>', id_, sources
    heading = 'h3' if secondary else 'h2'
    result += ('<section class="implementation-results" aria-labelledby="' + id_ + '-results"><' + heading + ' id="' +
               id_ + '-results">Results</' + heading + '>' + result_header(id_, statement_kind, title) + guarantee +
               field('sources', 'Lean statements and details', field_content('sources'), level=4) + '</article>')

    corollaries = [(model, section['corollary']) for model, section in [(None, data), *variants.items()]
                   if 'corollary' in section]
    for index, (model, item) in enumerate(corollaries):
        identifier = id_ + '-corollary' + (('-' + model) if index else '')
        attrs = ' data-corollary-for="' + id_ + '"'
        if model:
            attrs += ' data-corollary-model="' + model + '"'
        if isinstance(item, str):
            result += result_header(identifier, 'Corollary', title, attrs) + markdown(item) + '</article>'
            continue
        require(isinstance(item, dict) and item.keys() == {'title', 'statement', 'source'}
                and all(string(value) for value in item.values()), 'a corollary needs a title, statement and source')
        result += result_header(identifier, 'Corollary', item['title'], attrs)
        if model and len(variants) > 1:
            result += '<p class="theorem-model-context">' + html.escape(models[model]['title']) + '</p>'
        result += markdown(item['statement']) + render_sources([item['source']]) + '</article>'
    if shared_analysis and not secondary:
        for key, parts in panels.items():
            model = models[key]
            sections_html = []
            for ref in model.get('analyses', []):
                link, body = shared_analysis(ref)
                binding = model.get('analysis_bindings', {}).get(ref)
                if binding:
                    source = binding['source']
                    name = source.removeprefix('decl:')
                    evidence_refs = {r for section in (data, variants[key]) for r in section.get('sources', [])}
                    evidence_refs.update(entry['source'] for section in (data, variants[key])
                                         for entry in finite_entries(section, declarations))
                    record = declarations.get(name, {})
                    require(source in evidence_refs and record.get('kind') == 'theorem'
                            and not record.get('admission_reported'),
                            f'{key}: {ref} needs a checked theorem cited by this model’s result')
                    note = markdown(binding['application']) + (
                        '<p><a href="/explore/library/declarations/' + html.escape(name, quote=True) +
                        '/">Implementation theorem</a></p>')
                else:
                    note = '<p>Related theory. Check each result’s assumptions against this implementation.</p>'
                sections_html.append('<div class="analysis-application"><h4>' + link + '</h4>' +
                                     note + disclosure(body, 'Statements and hypotheses') + '</div>')
            parts['analyses'] = ''.join(sections_html)
        if analyses := field_content('analyses'):
            result += '<section class="implementation-analyses"><h3>Mathematical analyses</h3>' + analyses + '</section>'
    return result + '</section></div>', id_, sources
