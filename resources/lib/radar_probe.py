"""Bounded, non-playing source observation. Store counts, never stream links."""
import os
import sys
import time

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    from resources.lib import dependencies
    dependencies._refresh_python_module_paths(list(dependencies.REQUIRED_EXTERNAL_ADDONS))

PROBE_BUSY = 'Quellenprüfung noch beschäftigt'
PROBE_UNAVAILABLE = 'Quellenprüfung vorübergehend nicht möglich'
_outstanding = []


def is_incomplete(status):
    return status in (PROBE_BUSY, PROBE_UNAVAILABLE)


def probe(meta, budget=12):
    import threading
    from resources.lib import sources
    from resources.lib.requestHandler import bounded_requests
    global _outstanding
    if any(t.is_alive() for t in _outstanding):
        return PROBE_BUSY
    deadline = time.monotonic() + budget
    collector = sources.sources()
    collector.mediatype = 'episode'
    collector.hostDict = collector._getHostDict()
    providers = [(name, call) for name, call in collector.sourceDict
                 if name in ('serienstream', 'aniworld', 'huhu', 'vixstream')]
    results = {}

    def run(name, call):
        try:
            call.mediatype = 'episode'
            call.episode_title = meta.get('episode_title')
            call.episode_premiered = meta.get('episode_premiered')
            titles = list(dict.fromkeys(t for t in [meta.get('title'), meta.get('originaltitle')] if t))
            with bounded_requests(deadline):
                items, incomplete, failure = collector._getSource(
                    titles, meta.get('year'), meta.get('season'), meta.get('episode'),
                    meta.get('imdb_id') or meta.get('imdbnumber'), name, call,
                    meta.get('episode_title'), meta.get('episode_premiered'))
            results[name] = (items, incomplete or failure is not None)
        except Exception:
            return

    _outstanding = [threading.Thread(target=run, args=p, daemon=True) for p in providers]
    for thread in _outstanding:
        thread.start()
    for thread in _outstanding:
        thread.join(max(0, deadline - time.monotonic()))
    finished = [results[name] for (name, _), thread in zip(providers, _outstanding)
                if not thread.is_alive() and name in results]
    found = sum(collector._normalizeStreamLanguage(item) in ('de', 'multi')
                for items, _ in finished for item in items)
    collector._shutdownExecutor()
    if found:
        return '%d deutsche Quellen gemeldet' % found
    if not providers:
        return 'Keine Prüfanbieter aktiv'
    if len(finished) != len(providers) or any(incomplete for _, incomplete in finished):
        return PROBE_UNAVAILABLE
    return 'keine deutschen Quellen bestätigt (begrenzte Prüfung)'


def main(identifier):
    import xbmcgui
    from resources.lib import control, personal
    try:
        value = personal.cached().get(str(identifier))
        if value and value.get('episode'):
            status = probe(value['meta'], 20)
            if personal.save_source_status(identifier, value, status):
                control.infoDialog(status)
    finally:
        xbmcgui.Window(10000).clearProperty('xvault.radar.sources')


if __name__ == '__main__':
    main(sys.argv[1])
