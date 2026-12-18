"""Authoring contract for one implementation record, shared by editor and build."""

import yaml

VERSION = 'implementation/v1'
GROUPS = {
    'contract': ('model_note', 'model_definition', 'certified_model', 'operation_guarantees'),
    'procedure': ('input', 'output', 'computed_parameters', 'algorithm', 'algorithm_sources'),
    'work': ('cost', 'operation_measure', 'operations', 'other_work', 'flop_bound', 'work_breakdown_note'),
    'space': ('peak_memory', 'peak_by_format', 'storage', 'memory', 'memory_notes'),
    'evidence': ('cost_sources',),
    'result': ('assumptions', 'parameter_definitions', 'accuracy', 'finite_execution',
               'precision_bound', 'precision_conditions', 'sources', 'corollary'),
}
HEADER = ('id', 'label', 'title')
MEMORY_ROWS = {'Peak scratch entries', 'Output entries'}


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise ValueError(f'duplicate implementation field near line {node.start_mark.line + 1}')
        return result


def load(body):
    """Validate field ownership before resolving declaration-dependent values."""
    raw = yaml.load(body, Loader=UniqueLoader)
    if not isinstance(raw, dict) or 'schema' not in raw:
        return raw  # Unversioned input for the editor and import tool.
    if raw['schema'] != VERSION:
        raise ValueError(f"unsupported implementation schema {raw['schema']}")

    def fields(record, location):
        if not isinstance(record, dict):
            raise ValueError(f'{location} needs a mapping')
        result = {}
        for group, contents in record.items():
            if group not in GROUPS or not isinstance(contents, dict) or not contents:
                raise ValueError(f'{location}: invalid or empty group {group}')
            for key, value in contents.items():
                if key not in GROUPS[group]:
                    raise ValueError(f'{location}.{group}: misplaced field {key}')
                result[key] = value
        return result

    data = {key: raw[key] for key in HEADER if key in raw}
    data.update(fields({k: v for k, v in raw.items() if k not in (*HEADER, 'schema', 'models')}, 'shared'))
    if 'models' in raw:
        if not isinstance(raw['models'], dict):
            raise ValueError('models must be a mapping')
        data['models'] = {key: fields(value, f'models.{key}') for key, value in raw['models'].items()}
    return data


class Writer(yaml.SafeDumper):
    pass


def string(dumper, value):
    return dumper.represent_scalar('tag:yaml.org,2002:str', value, style='|' if '\n' in value else None)


Writer.add_representer(str, string)


def dump(data):
    """Build fresh records from flat fields and check that every value survives."""
    def group(section):
        output = {}
        for role, keys in GROUPS.items():
            selected = {k: section[k] for k in keys if k in section}
            if selected:
                output[role] = selected
        return output

    raw = {'schema': VERSION, **{key: data[key] for key in HEADER if key in data}, **group(data)}
    if 'models' in data:
        raw['models'] = {key: group(value) for key, value in data['models'].items()}
    body = yaml.dump(raw, Dumper=Writer, sort_keys=False, width=115, allow_unicode=True)
    if load(body) != data:
        raise ValueError('cannot serialize implementation without losing fields')
    return body


def validate_models(data, expected, *, secondary):
    presented = set(data.get('models', {}))
    if len(expected) == 1 and not presented:
        return
    if secondary and presented and presented <= expected:
        return
    if presented != expected:
        raise ValueError('record must cover the declared models')


def structured(body):
    return body.startswith('schema: ' + VERSION + '\n')
