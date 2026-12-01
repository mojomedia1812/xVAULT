"""Play Signature only for an identified launch, never for a rebuilt root."""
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
    """Inspect the launcher BEFORE endOfDirectory replaces it with our root.

    A root request alone conveys no user intent. Only the focused xVAULT
    launcher in Kodi's home/add-on browser can authorize the intro. Unknown
    origins, favourites, widgets fetching directories, and Back are silent.
    """
    if control.window.getProperty(RUNNING):
        return ''
    if any(control.condVisibility('Window.IsActive(%s)' % window) for window in (
            'favourites', 'favouritesbrowser', 'fullscreenvideo', 'visualisation')):
        return ''
    folder = str(control.infoLabel('Container.FolderPath') or '').lower()
    if folder.startswith('plugin://'):
        return ''
    home = control.condVisibility('Window.IsActive(home)')
    browser = (control.condVisibility('Window.IsActive(addonbrowser)') or
               ((control.condVisibility('Window.IsActive(videos)') or
                 control.condVisibility('Window.IsActive(music)')) and folder.startswith('addons://')))
    if not home and not browser:
        return ''
    targets = [control.infoLabel(label) for label in (
        'ListItem.FileNameAndPath', 'ListItem.FolderPath')]
    selected = any(_root_target(path) for path in targets)
    if browser:
        # Kodi's add-on browser may expose an addons:// path rather than the
        # plugin URL. Require the exact add-on, not its title or an image.
        selected = selected or any(
            urlsplit(str(path or '')).scheme == 'addons' and
            urlsplit(str(path or '')).path.rstrip('/').split('/')[-1] == 'plugin.video.xvault'
            for path in targets)
    if not selected:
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
    if control.window.getProperty(RUNNING):
        return False
    # Do not start for a background directory query or replace another video/radio.
    if not (control.condVisibility('Window.IsActive(videos)') or control.condVisibility('Window.IsActive(music)')):
        return False
    control.window.setProperty(SESSION, request)
    if control.getSetting('signature.enabled', 'true') == 'false' or xbmc.Player().isPlaying():
        return False
    path = os.path.join(control.addonPath, 'resources', 'media', 'signature.mp4')
    if not os.path.isfile(path):
        log_utils.log('Signature: lokales Startvideo fehlt', log_utils.LOGWARNING)
        return False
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
        log_utils.log('Signature: Startvideo konnte nicht abgespielt werden (%s)' % type(exc).__name__, log_utils.LOGWARNING)
        return False
    finally:
        control.window.clearProperty(RUNNING)
