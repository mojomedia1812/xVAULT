"""Cooperative service shutdown before replacing an installed addon."""
import threading

REQUEST = 'xvault.update.maintenance'
RUNNING = 'xvault.service.running'
STOPPED = 'xvault.service.stopped'
_stop_requested = threading.Event()


def window():
    import xbmcgui
    return xbmcgui.Window(10000)


def requested():
    # Keep this service's workers stopping even if the updater withdraws its request.
    if not _stop_requested.is_set() and window().getProperty(REQUEST):
        _stop_requested.set()
    return _stop_requested.is_set()


def started():
    _stop_requested.clear()
    win = window()
    win.clearProperty(STOPPED)
    win.setProperty(RUNNING, '1')


def finished(monitor):
    win = window()
    current = threading.current_thread()
    try:
        if monitor.abortRequested() or not requested():
            return False
        acknowledged = ''
        while not monitor.abortRequested():
            # Do not let the installer switch files while workers still use them.
            if not any(t is not current and t.name.startswith('xvault-') and t.is_alive()
                       for t in threading.enumerate()):
                token = win.getProperty(REQUEST)
                if not token:
                    return True  # Resume service after a withdrawn update request.
                if token != acknowledged:
                    win.setProperty(STOPPED, token)
                    acknowledged = token
                # The helper now disables this add-on. If that fails, it withdraws
                # the request and this service can resume while still enabled.
            if monitor.waitForAbort(.1):
                return False
        return False
    finally:
        win.clearProperty(RUNNING)
