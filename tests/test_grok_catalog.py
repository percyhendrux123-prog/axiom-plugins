"""Draft/release pin checks and staged install-root parity (no network)."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from check_grok_catalog import PLACEHOLDER, validate

EXPECTED = {
    'axiom-shield': ('PreToolUse',), 'axiom-send-lock': ('PreToolUse',), 'axiom-wet-paint': (),
    'axiom-gatekeeper': ('PreToolUse', 'PostToolUse'), 'axiom-standing': (),
    'axiom-tripwire': ('PermissionDenied',), 'axiom-axioma': (), 'axiom-agent': (),
    'axiom-run-receipts': ('SessionStart', 'SessionEnd', 'PostToolUse', 'PostToolUseFailure', 'Stop', 'StopFailure'),
    'axiom-declines': (), 'axiom-chiron': (), 'axiom-coach': (), 'axiom-coach-full': (), 'axiom-coach-lite': (),
}
WAVE_TWO = {
    'axiom-safe-tools': 'axiom-safe-tools',
    'axiom-handydandy': 'hermes-handydandy',
    'escalation-desk': 'escalation-desk',
    'mcpc-inspect': 'mcpc',
}
EXPECT_PORT = 'axiom-expect'
CATALOG = json.loads((ROOT / '.grok-plugin/marketplace.json').read_text())


class Catalog(unittest.TestCase):
    def test_wave_one_inventory(self):
        self.assertEqual(validate(CATALOG, draft=True), len(CATALOG['plugins']))
        self.assertTrue(set(EXPECTED) <= {p['name'] for p in CATALOG['plugins']})

    def test_wave_two_inventory(self):
        entries = {p['name']: p['source'] for p in CATALOG['plugins']}
        self.assertEqual(entries.keys(), EXPECTED.keys() | WAVE_TWO.keys() | {EXPECT_PORT})
        for name, repo in WAVE_TWO.items():
            self.assertEqual(entries[name]['url'].rsplit('/', 1)[-1], repo + '.git')
            self.assertNotIn('path', entries[name], 'Wave 2 packages install from repo root')
        self.assertEqual(entries[EXPECT_PORT]['url'].rsplit('/', 1)[-1], 'hermes-expect.git')
        self.assertEqual(entries[EXPECT_PORT]['path'], 'claude-plugin/expect')

    def test_native_catalog_supports_omitted_path_for_repo_root(self):
        data = deepcopy(CATALOG)
        data['plugins'][0]['source'].pop('path')
        self.assertEqual(validate(data, draft=True), len(data['plugins']))

    def test_draft_placeholders_are_never_release_pins(self):
        data = deepcopy(CATALOG)
        data['plugins'][0]['source']['sha'] = PLACEHOLDER
        with self.assertRaisesRegex(ValueError, 'full public commit pin'):
            validate(data)

    def test_release_format_and_shared_repo_pin(self):
        data = deepcopy(CATALOG)
        for p in data['plugins']:
            p['source']['sha'] = 'a' * 40  # shape fixture only; not an actual released commit
        self.assertEqual(validate(data), len(data['plugins']))
        next(p for p in data['plugins'] if p['name'] == 'axiom-coach-lite')['source']['sha'] = 'b' * 40
        with self.assertRaisesRegex(ValueError, 'conflicting pins'):
            validate(data)

    def test_uncanonical_paths_duplicate_ids_and_short_pins_fail(self):
        for field, value in [('path', '../escape'), ('path', '/abs'), ('path', '.'), ('path', ''),
                             ('sha', 'a'*39), ('sha', 'A'*40)]:
            with self.subTest(field=field, value=value):
                data = deepcopy(CATALOG)
                data['plugins'][0]['source'][field] = value
                with self.assertRaises(ValueError):
                    validate(data, draft=True)
        data = deepcopy(CATALOG)
        data['plugins'].append(data['plugins'][0])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            validate(data, draft=True)


def test_install_roots(loader):
    for entry in CATALOG['plugins']:
        name = entry['name']
        if name not in (EXPECTED.keys() | WAVE_TWO.keys() | {EXPECT_PORT}):
            continue
        if loader is None:
            break
        source = entry['source']
        repo = source['url'].rsplit('/', 1)[-1].removesuffix('.git')
        if repo == 'axiom-shield' and (loader / 'axiom-shield-public').is_dir():
            repo = 'axiom-shield-public'  # appbuilder's authorized public baseline checkout
        plugin = loader / repo / source.get('path', '')

        def assert_port(self, p=plugin, n=name):
            info = json.loads((p / '.grok-plugin/plugin.json').read_text())
            self.assertEqual(info['name'], n)
            self.assertTrue(info['description'])
            if n in WAVE_TWO:
                self.assertNotIn('hooks', info)  # no represented interception or delivery coverage
                hooks = {}
            else:
                config = p / info['hooks']
                hooks = json.loads(config.read_text())['hooks']
                self.assertEqual(set(hooks), ({'PreToolUse', 'PostToolUse'} if n == EXPECT_PORT
                                              else set(EXPECTED[n])))
            for event, groups in hooks.items():
                [group] = groups
                if n == EXPECT_PORT:
                    self.assertEqual(group['matcher'], '^search_replace$')
                else:
                    self.assertNotIn('matcher', group)
                [handler] = group['hooks']
                self.assertEqual(handler['type'], 'command')
                self.assertIs(handler.get('failClosed', False), event == 'PreToolUse' and n != EXPECT_PORT)
                executable = config.parent / handler['command']
                self.assertTrue(executable.is_file())
                self.assertTrue(executable.stat().st_mode & 0o100)
            if not hooks or 'skills' in info:
                skills = list((p / info['skills']).glob('*/SKILL.md'))
                self.assertTrue(skills)
                for skill in skills:
                    self.assertTrue(skill.read_text().startswith('---\nname: '))
            if n in ('axiom-coach-lite', 'escalation-desk'):
                self.assertEqual(set(info['mcpServers']), {n})
            else:
                self.assertNotIn('mcpServers', info)

        setattr(Catalog, 'test_port_' + name.replace('-', '_'), assert_port)


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == '--checkouts':
        test_install_roots(Path(sys.argv[2]))
        del sys.argv[1:3]
    unittest.main()
