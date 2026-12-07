"""Render structured implementation statements from authored Markdown fields."""
import html
import re

import yaml

from cg_presentation import disclosure, mathematics
from rendering import inline_title


BLOCK = re.compile(r'^::: implementation-theorem[ \t]*\n(.*?)^::: end-implementation-theorem[ \t]*$', re.M | re.S)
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


def model_available(model, declarations):
    program = model.get('requires_program')
    if program is None or program not in declarations:
        return program is None
    if declarations[program]['kind'] not in {'def', 'abbrev', 'opaque'}:
        raise ValueError(f'requires_program must name a program definition: {program}')
    return True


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

    return resolve(yaml.safe_load(body))


def source_refs(text, declarations=(), models=()):
    """Formal sources visible in viewer evidence, including scoped model variants."""
    unavailable = {model['id'] for model in models if not model_available(model, declarations)}
    for block in BLOCK.finditer(text):
        data = theorem_data(block[1], declarations)
        sections = [variant for key, variant in data.get('models', {}).items() if key not in unavailable]
        for section in [data, *sections]:
            for field in ('algorithm_sources', 'sources'):
                for ref in section.get(field, []):
                    kind, name = ref.split(':', 1)
                    yield kind, name
            for entry in finite_entries(section, declarations):
                yield 'decl', entry['source'][5:]


def render(body, page, markdown, evidence, declarations=(), *, primary=False):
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

    def table(label, columns, rows, footer='', *, nested=False):
        headers = '<thead class="visually-hidden">' if nested else '<thead>'
        return ('<div class="theorem-table"><table aria-label="' + label + '">' + headers + '<tr>' +
                ''.join('<th scope="col">' + column + '</th>' for column in columns) +
                '</tr></thead><tbody>' + ''.join(rows) + '</tbody>' + footer + '</table></div>')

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
        return table(label, ('Name', 'Description'), items)

    def breakdown(rows, columns, *, children_key, notes_key, peak='', depth=0):
        require(isinstance(rows, list) and rows, f'{children_key} must be a nonempty list')
        items = []
        for entry in rows:
            keys = {'name', 'count', notes_key, children_key}
            if children_key == 'operations' and depth == 0 and len(rows) == 1:
                keys.add('total')
            require(isinstance(entry, dict) and entry.keys() <= keys
                    and string(entry.get('name')), 'each cost entry needs a name')
            total = 'total' in entry
            require(not total or (entry['total'] is True and children_key in entry),
                    'a total must contain its component operations')
            if notes_key == 'guarantee':
                require(string(entry.get(notes_key)), 'each operation needs a guarantee')
            for key in ('count', notes_key):
                require(key not in entry or string(entry[key]), f'{key} must be text')
            name = inline(entry['name'])
            count = inline(entry['count']) if 'count' in entry else ''
            notes = '<div class="theorem-cost-notes">' + markdown(entry[notes_key]) + '</div>' if notes_key in entry else ''
            indent = ' style="--cost-depth:' + str(depth) + '"' if depth else ''
            children = breakdown(entry[children_key], columns, children_key=children_key, notes_key=notes_key,
                                 depth=depth + 1) if children_key in entry else ''
            if children or notes:
                tag = 'em' if children else 'span'
                body = (children + disclosure(notes, 'Derivation of total work')) if total else notes + children
                items.append('<tr><td class="theorem-cost-disclosure-cell" colspan="2"><details class="theorem-cost-disclosure"' + indent +
                             (' open' if total else '') +
                             '><summary><' + tag + ' class="theorem-cost-name">' + name + '</' + tag + '>' +
                             '<span class="theorem-cost-amount">' + count + '</span></summary>' + body + '</details></td></tr>')
            else:
                items.append(row('<div class="theorem-cost-entry"' + indent + '>' + name + '</div>', count))
        footer = '<tfoot>' + row('Peak memory', peak) + '</tfoot>' if peak else ''
        return table(columns[0] + ' costs', columns, items, footer, nested=depth > 0)

    def buffers(rows, peak):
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
        footer = ('<tfoot><tr><th scope="row">Peak memory</th><td colspan="' + str(len(columns) - 1) + '">' +
                  peak + '</td></tr></tfoot>') if peak else ''
        return table('Memory buffers', columns, items, footer)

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

    def sections(data):
        content = {}
        for key in ('input', 'output'):
            if key in data:
                content[key] = interface(key.title(), data[key])
        for key in ('assumptions', 'accuracy', 'cost', 'algorithm', 'memory_notes', 'model_note'):
            if key in data:
                require(string(data[key]), f'{key} must be Markdown text')
                content[key] = markdown(data[key])
        if 'parameter_definitions' in data:
            require(string(data['parameter_definitions']), 'parameter_definitions must be Markdown text')
            content['parameter_definitions'] = disclosure(markdown(data['parameter_definitions']), 'Parameter definitions')
        peak = ''
        if 'peak_memory' in data:
            require(string(data['peak_memory']), 'peak_memory must be inline Markdown text')
            peak = inline(data['peak_memory'])
        if 'operation_measure' in data:
            require(data['operation_measure'] == 'work' and 'operations' in data,
                    'operation_measure must be work and accompany an operations table')
        if 'operations' in data:
            amount = 'Total work' if data.get('operation_measure') == 'work' else 'Count'
            content['cost'] = content.get('cost', '') + '<div class="theorem-cost-breakdown">' + breakdown(
                data['operations'], ('Operation', amount), children_key='operations', notes_key='guarantee') + '</div>'
        if 'storage' in data:
            content['memory'] = '<div class="theorem-cost-breakdown">' + breakdown(
                data['storage'], ('Storage format', 'Storage bound'), children_key='parts', notes_key='details', peak=peak) + '</div>'
            peak = ''
        if 'memory' in data:
            content['memory'] = content.get('memory', '') + buffers(data['memory'], peak)
        elif peak:
            content['peak_memory'] = '<p><strong>Peak memory</strong> ' + peak + '</p>'
        if 'peak_by_format' in data:
            formats = data['peak_by_format']
            require(isinstance(formats, list) and formats and not {'storage', 'memory', 'peak_memory'} & data.keys(),
                    'peak_by_format requires one table of peak bounds')
            items = []
            seen = set()
            for entry in formats:
                require(isinstance(entry, dict) and entry.keys() == {'name', 'holds', 'peak'}
                        and all(string(value) for value in entry.values()) and entry['name'] not in seen,
                        'each peak memory row needs a distinct format, contents and bound')
                seen.add(entry['name'])
                items.append(row(inline(entry['name']), inline(entry['holds']), inline(entry['peak'])))
            content['memory'] = table('Peak live storage by type', ('Storage type', 'Stored data', 'Peak live storage'), items)
        listed = set()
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
    require(string(id_) and re.fullmatch(r'[a-z0-9][a-z0-9-]*', id_) and string(title), 'needs a valid id and title')
    statement_kind = data.get('label', 'Theorem')
    require(string(statement_kind), 'label must be text')
    statement_kind = statement_kind.strip()
    primary = primary or statement_kind == 'Main theorem'
    fields = {*FIELDS, 'parameter_definitions', 'algorithm', 'algorithm_sources', 'operations', 'operation_measure', 'storage', 'memory', 'peak_memory', 'peak_by_format', 'memory_notes', 'sources', 'finite_execution', 'model_note'}
    require(set(data) <= fields | {'id', 'title', 'label', 'models'}, 'contains an unknown field')
    common = sections(data)
    variants = data.get('models', {})
    models = {model['id']: model for model in page.meta.get('arithmetic_models', [])}
    require(isinstance(variants, dict) and variants.keys() <= models.keys(), 'uses an unknown arithmetic model')
    if not variants and len(models) == 1:
        variants = {next(iter(models)): {}}
    require(all(isinstance(variant, dict) and variant.keys() <= fields for variant in variants.values()),
            'contains an unknown model field')
    unavailable = [key for key in variants if not model_available(models[key], declarations)]
    variants = {key: variant for key, variant in variants.items() if key not in unavailable}
    if primary:
        for variant in variants.values() or ([] if unavailable else [{}]):
            effective = data | variant
            require(string(effective.get('algorithm')) and effective.get('algorithm_sources'),
                    'main theorem requires pseudocode and its Lean implementation for each model')
            require(any(effective.get(field) for field in ('storage', 'memory', 'peak_memory', 'peak_by_format', 'memory_notes')),
                    'main theorem requires a memory statement for each model')
    panels = {key: sections(variant) for key, variant in variants.items()}
    for model in panels.values() or ([] if unavailable else [{}]):
        require(set(FIELDS + ('sources',)) <= common.keys() | model.keys(),
                'requires input, output, assumptions, accuracy, cost and Lean sources for each model')

    control = ''
    if variants:
        model_names = ' / '.join(html.escape(models[key]['title']) for key in variants)
        if len(variants) > 1:
            choices = ''.join('<li><label><input class="visually-hidden" type="radio" name="model-' + id_ + '" value="' + key + '"' +
                              (' data-aliases="' + ' '.join(models[key]['aliases']) + '"' if models[key].get('aliases') else '') +
                              (' checked' if index == 0 else '') + '><span>' + html.escape(models[key]['title']) +
                              '</span></label></li>' for index, key in enumerate(variants))
            label = ('<fieldset hidden id="model-' + id_ + '" data-theorem-picker>'
                     '<legend class="visually-hidden">Operation model</legend><ul>' + choices + '</ul></fieldset>'
                     '<span data-theorem-fallback>' + model_names + '</span>')
        else:
            label = '<span>' + model_names + '</span>'
        control = ('<div class="theorem-model-control">' + label +
                   '<a href="/explore/arithmetic-models/">Model definitions</a></div>')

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

    def field(key, title, content, *, nested=False, opened=False):
        if not content:
            return ''
        heading = 'h5' if nested else 'h4'
        label = '<' + heading + '>' + title + '</' + heading + '>'
        return ('<details class="theorem-field theorem-' + key + '" id="' + id_ + '-' + key + '"' + (' open' if opened else '') + '>'
                '<summary>' + label + '</summary><div class="theorem-field-body">' + content + '</div></details>')

    algorithm = ''.join('<section class="theorem-' + key + '" id="' + id_ + '-' + key + '">'
                        '<h5>' + key.title() + '</h5>' + field_content(key) + '</section>' for key in ('input', 'output'))
    pseudocode = field_content('algorithm')
    if pseudocode:
        algorithm += '<section class="theorem-pseudocode"><h5>Pseudocode</h5>' + pseudocode + '</section>'
    work_table = any(section.get('operation_measure') == 'work' for section in (data, *variants.values()))
    operations = field('operation-counts', 'Operation costs' if work_table else 'Operation counts', field_content('cost'), nested=True, opened=True)
    memory = field('memory', 'Memory', field_content('peak_memory', 'memory', 'memory_notes'), nested=True, opened=True)
    costs = field('cost', 'Costs', operations + memory, opened=True)
    hypotheses = '<div id="' + id_ + '-assumptions">' + field_content('assumptions') + '</div>'
    guarantee = field('accuracy', 'Guarantee', hypotheses + field_content('accuracy') +
                      field_content('parameter_definitions', 'finite_execution'), opened=True)
    accessible_label = html.escape(statement_kind + ' (' + title + ')', quote=True)
    heading = ('<article class="explorer-card cg-result theorem-viewer" id="' + id_ + '" aria-labelledby="' + id_ + '-title ' + id_ + '-subtitle"'
            ' aria-label="' + accessible_label + '"><header><h3 id="' + id_ + '-title">' + html.escape(statement_kind) + '</h3>' +
            '<p class="theorem-subtitle explorer-statement-label" id="' + id_ + '-subtitle">' + inline_title(mathematics(title)) + '</p></header>')
    if unavailable and not panels:
        return heading + control + '</article>', id_, sources
    return (heading + control + field_content('model_note') + field('algorithm', 'Algorithm', algorithm) + guarantee + costs +
            field('sources', 'Lean statements and details', field_content('sources')) + '</article>',
            id_, sources)
