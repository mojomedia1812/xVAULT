"""Play Signature once per Kodi session when xVAULT is first visibly opened."""
import os
import time
import uuid
from urllib.parse import parse_qs, urlsplit

import xbmc
from resources.lib import control, log_utils

SESSION = 'plugin.video.xvault.signature.session'
RUNNING = 'plugin.video.xvault.signature.running'
REQUEST = 'plugin.video.xvault.signature.request'


def _root_target(path):
    parsed = urlsplit(str(path or ''))
    if parsed.scheme != 'plugin' or parsed.netloc.lower() != 'plugin.video.xvault':
        return False
    query = parse_qs(parsed.query, keep_blank_values=True)
    # Kodi adds this parameter to the standard Video add-ons launcher.
    content = query.pop('content_type', None)
    if content is not None and content not in (['video'], ['audio']):
        return False
    return parsed.path in ('', '/') and not parsed.fragment and (
        not query or query == {'action': ['root']})


def capture_start():
    """Reserve a root request without depending on skin-specific launcher labels.

    Whether this is a visible opening is checked after Kodi builds the root.
    The session marker lives only in Kodi's window memory and survives add-on
    invocations, but disappears when Kodi exits.
    """
    if control.window.getProperty(SESSION) or control.window.getProperty(RUNNING):
        return ''
    token = uuid.uuid4().hex
    control.window.setProperty(REQUEST, token)
    return token


class SignaturePlayer(xbmc.Player):
    def __init__(self):
        super(SignaturePlayer, self).__init__()
        self.finished = False

    def onPlayBackStopped(self): self.finished = True
    def onPlayBackEnded(self): self.finished = True
    def onPlayBackError(self): self.finished = True


def play_on_start(request=''):
    if not request or control.window.getProperty(REQUEST) != request:
        return False
    control.window.clearProperty(REQUEST)
    if control.window.getProperty(SESSION) or control.window.getProperty(RUNNING):
        return False
    # Do not start for a background directory query or replace another video/radio.
    if not (control.condVisibility('Window.IsActive(videos)') or control.condVisibility('Window.IsActive(music)')):
        return False
    if not _root_target(control.infoLabel('Container.FolderPath')):
        return False
    if control.getSetting('signature.enabled', 'true') == 'false' or xbmc.Player().isPlaying():
        return False
    path = os.path.join(control.addonPath, 'resources', 'media', 'signature.mp4')
    if not os.path.isfile(path):
        log_utils.log('Signature: lokales Startvideo fehlt', log_utils.LOGWARNING)
        return False
    control.window.setProperty(SESSION, request)
    control.window.setProperty(RUNNING, 'true')
    try:
        item = control.item(label='xVAULT Signature', path=path, offscreen=True)
        item.setInfo('video', {'title': 'xVAULT Signature', 'mediatype': 'video'})
        item.setContentLookup(False)
        item.setProperty('IsPlayable', 'true')
        player = SignaturePlayer()
        player.play(path, item)
        monitor = xbmc.Monitor()
        deadline = time.monotonic() + 25
        while not player.finished and not monitor.abortRequested() and time.monotonic() < deadline:
            if player.isPlaying() and player.getPlayingFile() != path:
                break  # User started another item; leave that playback alone.
            monitor.waitForAbort(.1)
        return True
    except Exception as exc:
        if control.window.getProperty(SESSION) == request:
            control.window.clearProperty(SESSION)
        log_utils.log('Signature: Startvideo konnte nicht abgespielt werden (%s)' % type(exc).__name__, log_utils.LOGWARNING)
        return False
    finally:
        control.window.clearProperty(RUNNING)
