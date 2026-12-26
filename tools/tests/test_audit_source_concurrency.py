"""Search results belong to the invocation that accepted the completed worker."""

import ast
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path
import random
import threading
import time
import types
import unittest
from unittest.mock import Mock

from resources.lib import source_quality

ROOT = Path(__file__).resolve().parents[2]


def make_search(clock=time, wait_for_workers=wait):
    scope = dict(
        time=clock, random=random, wait=wait_for_workers, FIRST_COMPLETED=FIRST_COMPLETED,
        SOURCE_RESOLVE_TIMEOUT=30, HOSTER_ERROR_TTL=300, HOSTER_TIMEOUT_TTL=600,
        PROVIDER_TIMEOUT_TTL=600,
        provider_scope=types.SimpleNamespace(allowed=lambda *_args, **_kw: True),
        xbmc=types.SimpleNamespace(Monitor=lambda: types.SimpleNamespace(abortRequested=lambda: False)),
        control=types.SimpleNamespace(getSetting=lambda _key: '', abortRequested=False,
                                      condVisibility=lambda _cond: False),
        utils=types.SimpleNamespace(getAliases=lambda *_: ([], None), get_titles_for_search=lambda *_: ['Test']),
        log_utils=Mock(), source_quality=source_quality,
    )
    tree = ast.parse((ROOT / 'resources/lib/sources.py').read_text(encoding='utf-8'))
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'sources')
    methods = ('getSources', '_getSource', '_filterSourceResults', '_resolveSourceWithTimeout')
    cls.body = [node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name in methods]
    exec(compile(ast.Module(body=[cls], type_ignores=[]), 'sources.py', 'exec'), scope)
    search = scope['sources']()
    search.mediatype = 'episode'
    search.aliases = []
    search.executor = ThreadPoolExecutor(max_workers=2)
    for stub in ('_getHostDict', '_sourceCacheKey', '_seriesCacheKey', '_writeSourceCache', '_updateSeriesCache',
                 '_ensureExecutor', '_shutdownExecutor', '_markHosterTemporarilyBlocked',
                 '_markProviderTemporarilyBlocked', 'sourcesFilter'):
        setattr(search, stub, Mock())
    search._cancelFutures = lambda futures: [future.cancel() for future in futures]
    search._readSourceCache = lambda *a, **kw: ([], False)
    search._filterTemporarilyBlockedProviders = lambda providers: providers
    search._promoteSeriesProviders = lambda providers, _key: providers
    search._acceptsHostDict = lambda call: False
    search._stableUniqueSources = lambda result: result
    search._providerDisplayName = lambda provider, call: provider
    return search


class SourceConcurrencyTests(unittest.TestCase):
    def test_worker_finished_after_deadline_cannot_change_results_or_cache(self):
        search = make_search()
        unblock = threading.Event()
        self.addCleanup(search.executor.shutdown)
        self.addCleanup(unblock.set)

        def run_late(*_args):
            unblock.wait(5)
            return [{'quality': '720p', 'source': 'late'}]

        search.sourceDict = [
            ('fast', types.SimpleNamespace(priority=1, run=lambda *_: [{'quality': '720p', 'source': 'fast'}])),
            ('late', types.SimpleNamespace(priority=2, run=run_late)),
        ]
        result = search.getSources('Test', 2025, 'tt123', 1, 2, '', '', timeout=1, quiet=True)
        self.assertEqual([item['provider'] for item in result], ['fast'])
        unblock.set()
        search.executor.shutdown()
        self.assertEqual([item['provider'] for item in result], ['fast'])
        self.assertEqual(search._missing_providers, {'late'})
        search._markProviderTemporarilyBlocked.assert_called_once_with('late', 'timeout', 600)
        self.assertEqual(search._writeSourceCache.call_args.args[1], result)

    def test_completed_result_at_deadline_is_not_marked_as_timeout(self):
        elapsed = [0]

        def simulate_wait(_pending, **_kwargs):
            # Worker results exist by the deadline, but the coordinator has
            # not yet observed whether their futures are complete.
            for future in _pending:
                future.result()
            elapsed[0] = 2
            return set(), _pending

        search = make_search(types.SimpleNamespace(monotonic=lambda: elapsed[0]), simulate_wait)
        self.addCleanup(search.executor.shutdown)
        search.sourceDict = [('fast', types.SimpleNamespace(priority=1, run=lambda *_: [{'quality': '720p'}]))]
        results = search.getSources('Test', 2025, 'tt123', 1, 2, '', '', timeout=1, quiet=True)
        self.assertEqual([item['provider'] for item in results], ['fast'])
        search._markProviderTemporarilyBlocked.assert_not_called()

    def test_accepted_resolve_result_alone_can_set_playback_url(self):
        search = make_search()
        self.addCleanup(search.executor.shutdown)

        def resolve(item, _info, _check, set_url=True):
            if set_url:
                search.url = 'unexpected mutable side effect'
            return item['url']

        search.sourcesResolve = resolve
        selected = 'https://fixture.invalid/content.mp4'
        self.assertEqual(search._resolveSourceWithTimeout({'url': selected}), selected)
        self.assertEqual(search.url, selected)
        search.url = 'prior result'
        self.assertEqual(search._resolveSourceWithTimeout({'url': selected}, set_url=False), selected)
        self.assertEqual(search.url, 'prior result')
