"""Exercise provider health decisions without starting the Kodi background service."""
import ast
from pathlib import Path
import sys
import threading
import types
import unittest
from unittest.mock import patch


def service_functions(settings, doh_result=(False, 'example.test', None)):
    source = Path(__file__).resolve().parents[2] / 'service.py'
    tree = ast.parse(source.read_text(encoding='utf-8-sig'))
    functions = [n for n in tree.body if isinstance(n, ast.FunctionDef)
                 and n.name in ('_doh_enabled', '_checkdomain')]
    writes = {}
    calls = []

    def doh(domain):
        calls.append(domain)
        return doh_result

    scope = {'getSetting': lambda name, default='': settings.get(name, default),
             'setSetting': writes.__setitem__, 'PROVIDER_DOMAIN_REPLACEMENTS': {},
             '_settingsLock': threading.Lock(), 'isLogger': False,
             '_stopping': lambda: False, 'RandomUA': lambda: 'test', '_checkdomain_with_doh': doh}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(source), 'exec'), scope)
    return scope, writes, calls


class ProviderHealthTests(unittest.TestCase):
    def test_current_setting_controls_doh_including_disabled_value(self):
        for value, expected in [('true', True), ('false', False), ('', True)]:
            with self.subTest(value=value):
                scope, _, _ = service_functions({'bypassDNSlock.enabled': value,
                                                  'bypassDNSlock': 'true'})
                self.assertEqual(scope['_doh_enabled'](), expected)

    def request_failure(self, enabled, doh_result):
        scope, writes, calls = service_functions({'bypassDNSlock.enabled': enabled}, doh_result)
        requests = types.ModuleType('requests')
        requests.packages = types.SimpleNamespace(urllib3=types.SimpleNamespace(disable_warnings=lambda: None))

        def head(*args, **kwargs):
            raise TimeoutError('temporary network outage')

        requests.head = head
        with patch.dict(sys.modules, {'requests': requests}):
            scope['_checkdomain']('example.test', 'example')
        return writes, calls

    def test_temporary_failure_keeps_provider_eligible_when_doh_disabled(self):
        writes, calls = self.request_failure('false', (False, 'example.test', None))
        self.assertEqual(writes['provider.example.check'], 'true')
        self.assertEqual(writes['provider.example.domain'], 'example.test')
        self.assertEqual(calls, [])

    def test_enabled_doh_recovers_a_failed_direct_check(self):
        writes, calls = self.request_failure('true', (True, 'mirror.test', '200'))
        self.assertEqual(writes['provider.example.check'], 'true')
        self.assertEqual(writes['provider.example.domain'], 'mirror.test')
        self.assertEqual(calls, ['example.test'])

    def test_abort_during_request_skips_doh_and_setting_writes(self):
        scope, writes, calls = service_functions({'bypassDNSlock.enabled': 'true'})
        stopped = [False]
        scope['_stopping'] = lambda: stopped[0]
        requests = types.ModuleType('requests')
        requests.packages = types.SimpleNamespace(urllib3=types.SimpleNamespace(disable_warnings=lambda: None))
        def head(*args, **kwargs):
            stopped[0] = True
            raise TimeoutError('stopped')
        requests.head = head
        with patch.dict(sys.modules, {'requests': requests}):
            scope['_checkdomain']('example.test', 'example')
        self.assertEqual(writes, {})
        self.assertEqual(calls, [])

    def test_pending_stop_does_not_start_network_request(self):
        scope, writes, calls = service_functions({})
        scope['_stopping'] = lambda: True
        scope['_checkdomain']('example.test', 'example')
        self.assertEqual(writes, {})
        self.assertEqual(calls, [])

    def test_repair_only_invalid_provider_check_bools(self):
        import tempfile
        from resources.lib import settings_repair
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            (base / 'resources').mkdir()
            (base / 'resources/settings.xml').write_text(
                '<settings><setting id="provider.one.check" type="bool"/>'
                '<setting id="provider.two.check" type="bool"/></settings>')
            profile = base / 'settings.xml'
            profile.write_text('<settings><setting id="provider.one.check"></setting>'
                '<setting id="provider.two.check">false</setting>'
                '<setting id="sync.password"></setting></settings>')
            writes = {}
            addon = types.SimpleNamespace(getAddonInfo=lambda _: str(base), setSetting=writes.__setitem__)
            with patch.object(settings_repair, 'settings_path', return_value=str(profile)), \
                    patch.dict(sys.modules, {'xbmcaddon': types.SimpleNamespace(Addon=lambda _: addon)}):
                self.assertEqual(settings_repair.normalize_provider_checks(), 1)
            self.assertEqual(writes, {'provider.one.check': 'true'})

    def test_service_waits_for_registry_and_cancels_wait_on_stop(self):
        import json
        source = Path(__file__).resolve().parents[2] / 'service.py'
        function = next(n for n in ast.parse(source.read_text()).body
                        if isinstance(n, ast.FunctionDef) and n.name == '_wait_for_registration')
        calls, waits = [], []
        def rpc(raw):
            calls.append(json.loads(raw))
            return json.dumps({'error': 'not registered'} if len(calls) == 1
                              else {'result': {'addon': {'addonid': 'plugin.video.xvault', 'enabled': True}}})
        scope = dict(_ADDON_INFO={'id': 'plugin.video.xvault'}, _stopping=lambda: False,
            xbmc=types.SimpleNamespace(executeJSONRPC=rpc),
            _monitor=types.SimpleNamespace(waitForAbort=lambda delay: waits.append(delay) or False))
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), 'exec'), scope)
        self.assertTrue(scope['_wait_for_registration']())
        self.assertEqual(len(calls), 2)
        self.assertEqual(waits, [.2])
        scope['_stopping'] = lambda: True
        self.assertFalse(scope['_wait_for_registration']())
        self.assertEqual(len(calls), 2)

    def test_update_clears_stop_request_before_restarting_new_or_restored_service(self):
        import json
        import tempfile
        from resources.lib import update_install_helper as helper, update_maintenance as maintenance
        from resources.lib import release_security
        for rollback in (False, True):
            with self.subTest(rollback=rollback), tempfile.TemporaryDirectory() as folder:
                base = Path(folder)
                target, stage, backup = [base / n for n in ('plugin.video.xvault', '.xvault-stage-test', '.xvault-backup-test')]
                for path in (target, stage):
                    path.mkdir()
                    (path / 'addon.xml').write_text('<addon/>')
                job = dict(target=str(target), stage=str(stage), backup=str(backup),
                    build_id='test', version='test', result=str(base/'result.json'), lockfile=str(base/'lock'))
                job_file = base / 'job.json'
                job_file.write_text(json.dumps(job))
                props = {maintenance.RUNNING: '1'}
                restarted = []
                def set_property(key, value):
                    props[key] = value
                    if key == maintenance.REQUEST:
                        props[maintenance.STOPPED] = value
                window = types.SimpleNamespace(getProperty=lambda k: props.get(k, ''),
                    setProperty=set_property, clearProperty=lambda k: props.pop(k, None))
                def rpc(raw):
                    request = json.loads(raw)
                    method, params = request['method'], request['params']
                    if method == 'Player.GetActivePlayers':
                        result = []
                    elif method == 'Addons.GetAddonDetails':
                        if rollback:
                            return json.dumps({'error': {'message': 'controlled registration failure'}})
                        result = {'addon': {'version': 'test'}}
                    else:
                        if params['enabled']:
                            self.assertNotIn(maintenance.REQUEST, props)
                            self.assertNotIn(maintenance.STOPPED, props)
                            restarted.append(True)
                        result = 'OK'
                    return json.dumps({'result': result})
                kodi = types.SimpleNamespace(executeJSONRPC=rpc, sleep=lambda _: None, executebuiltin=lambda _: None)
                gui = types.SimpleNamespace(Dialog=lambda: types.SimpleNamespace(notification=lambda *a, **k: None))
                with patch.object(maintenance, 'window', return_value=window), \
                        patch.object(release_security, 'inspect_tree', return_value={'state': 'original', 'build_id': 'test'}), \
                        patch.object(sys, 'path', list(sys.path)), \
                        patch.dict(sys.modules, {'xbmc': kodi, 'xbmcvfs': types.SimpleNamespace(translatePath=lambda _: str(base)), 'xbmcgui': gui}):
                    helper.main(str(job_file))
                self.assertEqual(restarted, [True])
                self.assertEqual(json.loads((base/'result.json').read_text())['state'], 'failed' if rollback else 'installed')


if __name__ == '__main__':
    unittest.main()
