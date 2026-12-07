#!/usr/bin/env python3
"""Offline validation of the native catalog. No clones, installs, or account access."""
import argparse
from pathlib import Path, PurePosixPath
import json
import re
from urllib.parse import urlparse

CATALOG = Path(__file__).resolve().parents[1] / '.grok-plugin/marketplace.json'
PLACEHOLDER = '0' * 40


def validate(catalog, *, draft=False):
    if not isinstance(catalog, dict) or not re.fullmatch(r'[a-z0-9-]+', catalog.get('name', '')):
        raise ValueError('invalid marketplace name')
    entries = catalog.get('plugins')
    if not isinstance(entries, list) or not entries:
        raise ValueError('marketplace has no entries')
    seen, repo_pins = set(), {}
    for entry in entries:
        name = entry['name']
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) or len(name) > 64 or name in seen:
            raise ValueError(f'duplicate or invalid plugin name: {name}')
        seen.add(name)
        source = entry['source']
        required = {'source', 'url', 'sha'}
        if set(source) not in (required, required | {'path'}) or source['source'] != 'url':
            raise ValueError(f'{name}: expected remote source, URL and pin with optional subpath')
        url = urlparse(source['url'])
        if (url.scheme != 'https' or url.netloc != 'github.com' or url.query or url.fragment or
                not re.fullmatch(r'/percyhendrux123-prog/[a-z0-9-]+\.git', url.path)):
            raise ValueError(f'{name}: expected canonical public GitHub URL')
        if 'path' in source:
            path = PurePosixPath(source['path'])
            if path.is_absolute() or '..' in path.parts or not path.parts or str(path) != source['path']:
                raise ValueError(f'{name}: expected canonical plugin-relative path (omit for repo root)')
        sha = source['sha']
        if not re.fullmatch(r'[0-9a-f]{40}', sha) or (sha == PLACEHOLDER and not draft):
            raise ValueError(f'{name}: fill the full public commit pin before release')
        if repo_pins.setdefault(source['url'], sha) != sha:
            raise ValueError(f'{name}: same repository has conflicting pins')
    return len(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draft', action='store_true', help='allow explicit all-zero placeholders before export')
    args = parser.parse_args()
    try:
        count = validate(json.loads(CATALOG.read_text()), draft=args.draft)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f'Invalid catalog: {exc}\n')
    print(f'Validated {count} catalog entries ({"draft" if args.draft else "release pin format"}).')


if __name__ == '__main__':
    main()
