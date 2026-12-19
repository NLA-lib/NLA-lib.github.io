"""Reconstruct structured implementation records. Print a diff unless --write is given."""
import argparse
import difflib
from pathlib import Path

import yaml

from implementation_schema import VERSION, dump, load, structured, validate_models, validate_layout
from theorem_viewer import BLOCK


def refresh(text):
    parts = text.split('---\n', 2)
    if len(parts) != 3 or parts[0]:
        raise ValueError('expected front matter')
    metadata = yaml.safe_load(parts[1])
    if metadata.get('kind') != 'implementation' or metadata.get('status') != 'ready':
        raise ValueError('expected a ready implementation')
    validate_layout(parts[2], BLOCK)
    identifiers = set()
    expected = {model['id'] for model in metadata.get('arithmetic_models', [])}

    def record(match):
        if not structured(match['body']):
            raise ValueError('expected ' + VERSION)
        data = load(match['body'])
        if data['id'] in identifiers:
            raise ValueError('duplicate record id ' + data['id'])
        validate_models(data, expected, secondary=bool(identifiers))
        identifiers.add(data['id'])
        return '::: implementation\n' + dump(data) + '::: end-implementation'

    rebuilt = BLOCK.sub(record, text)
    if not identifiers:
        raise ValueError('missing implementation record')
    return rebuilt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', type=Path, nargs='+')
    parser.add_argument('--write', action='store_true', help='Apply the reviewed formatting changes')
    args = parser.parse_args()
    for path in args.files:
        before = path.read_text()
        try:
            after = refresh(before)
        except (ValueError, yaml.YAMLError) as error:
            parser.error(f'{path}: {error}')
        if before == after:
            continue
        print(''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                           fromfile=str(path), tofile=str(path))), end='')
        if args.write:
            if path.read_text() != before:
                raise RuntimeError(f'{path} changed during refresh')
            path.write_text(after)


if __name__ == '__main__':
    main()
