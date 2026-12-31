"""Exercise provider health decisions without starting the Kodi background service."""
import ast
from pathlib import Path
import sys
import threading
import types
import unittest
from unittest.mock import Mock, patch
from urllib.parse import urlparse


class ProbeReadTimeout(TimeoutError):
    pass


def mocked_requests(head):
    return types.SimpleNamespace(
        head=head, exceptions=types.SimpleNamespace(ReadTimeout=ProbeReadTimeout),
        packages=types.SimpleNamespace(urllib3=types.SimpleNamespace(disable_warnings=lambda: None)))


class ProbeResponse:
    def __init__(self, status, headers=None):
        self.status_code = status
        self.headers = headers or {}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        pass


def service_functions(settings, doh_result=(False, 'example.test', None), logger=None):
    source = Path(__file__).resolve().parents[2] / 'service.py'
    tree = ast.parse(source.read_text(encoding='utf-8-sig'))
    constants = {'SERIENSTREAM_OLD_DOMAIN', 'PROVIDER_DOMAIN_REPLACEMENTS', 'PROVIDER_BLOCK_DOMAINS'}
    functions = {'_doh_enabled', '_checkdomain', '_transient_probe_status'}
    nodes = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in functions)
             or (isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in constants)]
    writes = {}
    calls = []

    def doh(domain):
        calls.append(domain)
        return doh_result

    scope = {'getSetting': lambda name, default='': settings.get(name, default),
             'setSetting': writes.__setitem__, 'urlparse': urlparse, '_settingsLock': threading.Lock(),
             'isLogger': logger is not None, 'logger': logger, '_stopping': lambda: False,
             'RandomUA': lambda: 'test', '_checkdomain_with_doh': doh}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(source), 'exec'), scope)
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
        with patch.dict(sys.modules, {'requests': mocked_requests(Mock(side_effect=TimeoutError))}):
            scope['_checkdomain']('example.test', 'example')
        return writes, calls

    def test_temporary_failure_keeps_provider_eligible_when_doh_disabled(self):
        writes, calls = self.request_failure('false', (False, 'example.test', None))
        self.assertEqual(writes['provider.example.check'], 'true')
        self.assertEqual(writes['provider.example.domain'], 'example.test')
        self.assertEqual(calls, [])

    def test_temporary_http_status_preserves_provider_without_doh_and_closes_response(self):
        for status in (405, 429, 503):
            with self.subTest(status=status):
                scope, writes, _ = service_functions({'bypassDNSlock.enabled': 'false'})
                closing = []
                class Response:
                    status_code = status
                    def __enter__(self):
                        return self
                    def __exit__(self, *exc):
                        closing.append(True)
                with patch.dict(sys.modules, {'requests': mocked_requests(lambda *a, **k: Response())}):
                    scope['_checkdomain']('example.test', 'demo')
                self.assertEqual(writes, {'provider.demo.check': 'true', 'provider.demo.domain': 'example.test'})
                self.assertEqual(closing, [True])

    def test_denied_head_requests_leave_provider_eligible_without_doh(self):
        for status in (401, 403):
            with self.subTest(status=status):
                logger = Mock()
                scope, writes, calls = service_functions({'bypassDNSlock.enabled': 'true'}, logger=logger)
                requests = mocked_requests(Mock(return_value=ProbeResponse(status)))
                with patch.dict(sys.modules, {'requests': requests}):
                    scope['_checkdomain']('example.test', 'demo')
                self.assertEqual(writes, {'provider.demo.check': 'true', 'provider.demo.domain': 'example.test'})
                self.assertEqual(calls, [])
                self.assertIn('Prüfung: offen / Direkt: %s' % status, logger.info.call_args.args[0])
                logger.warning.assert_not_called()

    def test_read_timeout_does_not_repeat_the_request_through_doh(self):
        scope, writes, calls = service_functions({'bypassDNSlock.enabled': 'true'})
        requests = mocked_requests(Mock(side_effect=ProbeReadTimeout))
        with patch.dict(sys.modules, {'requests': requests}):
            scope['_checkdomain']('example.test', 'demo')
        self.assertEqual(writes['provider.demo.check'], 'true')
        self.assertEqual(calls, [])

    def test_streamcloud_migrates_old_domains_and_preserves_a_custom_override(self):
        for stored, effective in (('streamcloud.my', 'streamcloud.date'),
                                  ('www.streamcloud.my', 'streamcloud.date'),
                                  ('custom.test', 'custom.test')):
            with self.subTest(stored=stored):
                scope, writes, _ = service_functions({'provider.streamcloud.domain': stored})
                head = Mock(return_value=ProbeResponse(200))
                with patch.dict(sys.modules, {'requests': mocked_requests(head)}):
                    scope['_checkdomain']('streamcloud.date', 'streamcloud')
                self.assertEqual(head.call_args.args[0], 'https://' + effective)
                self.assertEqual(writes['provider.streamcloud.domain'], effective)

    def test_configured_provider_origin_never_gets_a_second_https_prefix(self):
        scope, writes, _ = service_functions({'provider.huhu.domain': 'https://www.oha.to/'})
        head = Mock(return_value=ProbeResponse(200))
        with patch.dict(sys.modules, {'requests': mocked_requests(head)}):
            scope['_checkdomain']('oha.to', 'huhu')
        self.assertEqual(head.call_args.args[0], 'https://oha.to')
        self.assertEqual(writes['provider.huhu.domain'], 'oha.to')

    def test_invalid_provider_origin_does_not_issue_requests_or_overwrite_settings(self):
        scope, writes, calls = service_functions({'provider.huhu.domain': 'https://https//oha.to'})
        head = Mock()
        with patch.dict(sys.modules, {'requests': mocked_requests(head)}):
            scope['_checkdomain']('oha.to', 'huhu')
        head.assert_not_called()
        self.assertEqual(calls, [])
        self.assertEqual(writes, {})

    def test_provider_redirect_updates_domain_but_a_block_redirect_does_not(self):
        for redirect, expected, doh_calls in (
                ('https://mirror.test/catalog', 'mirror.test', []),
                ('https://notice.cuii.info./blocked', 'example.test', ['example.test'])):
            with self.subTest(redirect=redirect):
                scope, writes, calls = service_functions({'bypassDNSlock.enabled': 'true'})
                head = Mock(return_value=ProbeResponse(302, {'Location': redirect}))
                with patch.dict(sys.modules, {'requests': mocked_requests(head)}):
                    scope['_checkdomain']('example.test', 'demo')
                self.assertEqual(writes['provider.demo.domain'], expected)
                self.assertEqual(writes['provider.demo.check'], 'true')
                self.assertEqual(calls, doh_calls)

    def test_service_settings_follow_external_profile_update(self):
        from functools import lru_cache
        import os
        import tempfile
        import xml.etree.ElementTree as ET
        source = Path(__file__).resolve().parents[2] / 'service.py'
        functions = [n for n in ast.parse(source.read_text(encoding='utf-8-sig')).body
                     if isinstance(n, ast.FunctionDef) and n.name in ('_settings_xml_values', '_parse_settings_xml')]
        scope = dict(lru_cache=lru_cache, ET=ET, os=os)
        exec(compile(ast.Module(body=functions, type_ignores=[]), str(source), 'exec'), scope)
        with tempfile.TemporaryDirectory() as folder:
            profile = Path(folder) / 'settings.xml'
            update = Path(folder) / 'settings-new.xml'
            profile.write_text('<settings><setting id="provider.one">true</setting></settings>')
            update.write_text('<settings><setting id="provider.one">false</setting></settings>')
            read = scope['_settings_xml_values']
            self.assertEqual(read(str(profile)), {'provider.one': 'true'})
            os.replace(update, profile)
            self.assertEqual(read(str(profile)), {'provider.one': 'false'})

    def test_domain_checks_complete_with_at_most_six_workers(self):
        from queue import Empty, Queue
        import time
        source = Path(__file__).resolve().parents[2] / 'service.py'
        function = next(n for n in ast.parse(source.read_text()).body
                        if isinstance(n, ast.FunctionDef) and n.name == 'check_domains')
        active, peak, checked = 0, 0, []
        lock = threading.Lock()
        def verify(domain, provider):
            nonlocal active, peak
            with lock:
                active += 1
                peak = max(peak, active)
            time.sleep(.015)
            with lock:
                active -= 1
                checked.append(provider)
        domains = [{'domain': 'example.test', 'provider': 'provider-%02d' % n} for n in range(24)]
        monitor = types.SimpleNamespace(waitForAbort=lambda delay: time.sleep(delay))
        scope = dict(_stopping=lambda: False, _getPluginData=lambda: domains,
                     _checkdomain=verify, _monitor=monitor, threading=threading, Empty=Empty,
                     Queue=Queue, DOMAIN_CHECK_WORKERS=6)
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), 'exec'), scope)
        scope['check_domains']()
        self.assertEqual(sorted(checked), [item['provider'] for item in domains])
        self.assertLessEqual(peak, 6)

    def test_enabled_doh_recovers_a_failed_direct_check(self):
        writes, calls = self.request_failure('true', (True, 'mirror.test', '200'))
        self.assertEqual(writes['provider.example.check'], 'true')
        self.assertEqual(writes['provider.example.domain'], 'mirror.test')
        self.assertEqual(calls, ['example.test'])

    def test_abort_during_request_skips_doh_and_setting_writes(self):
        scope, writes, calls = service_functions({'bypassDNSlock.enabled': 'true'})
        stopped = [False]
        scope['_stopping'] = lambda: stopped[0]
        def head(*args, **kwargs):
            stopped[0] = True
            raise TimeoutError('stopped')
        with patch.dict(sys.modules, {'requests': mocked_requests(head)}):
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
                monitor = types.SimpleNamespace(abortRequested=lambda: False, waitForAbort=lambda _: False)
                kodi = types.SimpleNamespace(executeJSONRPC=rpc, Monitor=lambda: monitor, executebuiltin=lambda _: None)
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
