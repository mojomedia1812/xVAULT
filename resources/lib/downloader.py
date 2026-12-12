"""Direct downloads through Kodi's filesystem layer."""

import json
import os
import re
import sys
import uuid
from http.client import IncompleteRead
from urllib.error import HTTPError
from urllib.parse import parse_qsl, quote_plus, unquote_plus, urlsplit
from urllib.request import Request, urlopen

import xbmc
import xbmcgui
import xbmcvfs


CHUNK_SIZE = 1024 * 1024
MAX_RETRIES = 5
TIMEOUT = 30
_FILENAME_TABLE = str.maketrans('', '', '\\/:*?"<>|')
_MEDIA_EXTENSIONS = {'mp4', 'mkv', 'flv', 'avi', 'mpg'}


def _join_path(folder, name):
    if '://' in folder:
        return folder.rstrip('/') + '/' + name
    return os.path.join(folder, name)


def download(name, image, url, subfolder=None):
    if not url:
        return

    from resources.lib import control

    raw_url, _, encoded_headers = url.partition('|')
    headers = dict(parse_qsl(encoded_headers))
    episode = re.fullmatch(r'(.+?)\sS(\d+)E\d+', name)
    setting = 'download.tv.path' if episode else 'download.movie.path'
    folder = control.translatePath(control.getSetting(setting, False))
    if folder and episode:
        folder = _join_path(folder, episode[1].translate(_FILENAME_TABLE).strip('.'))
        folder = _join_path(folder, 'Season %d' % int(episode[2]))
    elif folder and subfolder:
        folder = _join_path(folder, subfolder)

    if not folder or not (xbmcvfs.exists(folder) or xbmcvfs.mkdirs(folder)):
        xbmcgui.Dialog().ok(name, folder + '[CR]Download-Ordner konnte nicht erstellt werden.')
        return

    extension = os.path.splitext(urlsplit(raw_url).path)[1][1:].lower()
    basename = name.translate(_FILENAME_TABLE).strip('.').replace(' ', '_')
    destination = _join_path(folder, basename + '.' + (extension if extension in _MEDIA_EXTENSIONS else 'mp4'))
    args = (raw_url, destination, name, image, json.dumps(headers))
    xbmc.executebuiltin('RunScript(%s, %s)' % (__file__, ', '.join(quote_plus(arg) for arg in args)))


def getResponse(url, headers, size, validator=None):
    request_headers = {key: value for key, value in headers.items()
                       if key.lower() not in ('range', 'if-range', 'accept-encoding')}
    request_headers['Accept-Encoding'] = 'identity'
    if size:
        request_headers['Range'] = 'bytes=%d-' % size
        if validator:
            request_headers['If-Range'] = validator
    try:
        return urlopen(Request(url, headers=request_headers), timeout=TIMEOUT)
    except HTTPError as error:
        error.close()
        return None
    except (OSError, ValueError):
        return None


def done(title, dest, downloaded):
    playing = xbmc.Player().isPlaying()

    text = xbmcgui.Window(10000).getProperty('GEN-DOWNLOADED')

    if len(text) > 0:
        text += '[CR]'

    if downloaded:
        text += '%s : %s' % (dest.rsplit(os.sep)[-1], '[COLOR forestgreen]Download erfolgreich[/COLOR]')
    else:
        text += '%s : %s' % (dest.rsplit(os.sep)[-1], '[COLOR red]Download fehlgeschlagen[/COLOR]')

    xbmcgui.Window(10000).setProperty('GEN-DOWNLOADED', text)

    if (not downloaded) or (not playing): 
        xbmcgui.Dialog().ok(title, text)
        xbmcgui.Window(10000).clearProperty('GEN-DOWNLOADED')


def _valid_resume(response, offset, total):
    if response.getcode() != 206:
        return False
    match = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', response.headers.get('Content-Range', ''))
    return bool(match and tuple(map(int, match.groups())) == (offset, total - 1, total))


def _copy_direct(url, headers, response, destination, total, monitor, notify):
    """Append only a verified range of the same transfer after an interruption."""
    resumable = 'bytes' in response.headers.get('Accept-Ranges', '').lower()
    etag = response.headers.get('ETag', '')
    validator_header = 'ETag' if etag and not etag.startswith('W/') else 'Last-Modified'
    validator = response.headers.get(validator_header)
    offset = 0
    next_notice = 0
    output = None
    try:
        output = xbmcvfs.File(destination, 'w')
        for attempt in range(MAX_RETRIES + 1):
            if attempt:
                if monitor.waitForAbort(min(attempt, 3)):
                    return False
                if offset and resumable and validator:
                    response = getResponse(url, headers, offset, validator)
                    if response is not None and _valid_resume(response, offset, total):
                        if response.headers.get(validator_header, validator) != validator:
                            response.close()
                            response = None
                    elif response is not None and response.getcode() != 200:
                        response.close()
                        response = None
                if response is None:
                    response = getResponse(url, headers, 0)
                if response is None:
                    continue
                if response.getcode() == 200 and response.headers.get('Content-Length') == str(total):
                    # No trustworthy range, so overwrite only our temporary file.
                    if offset:
                        output.close()
                        output = xbmcvfs.File(destination, 'w')
                        offset = 0
                        next_notice = 0
                    resumable = 'bytes' in response.headers.get('Accept-Ranges', '').lower()
                    etag = response.headers.get('ETag', '')
                    validator_header = 'ETag' if etag and not etag.startswith('W/') else 'Last-Modified'
                    validator = response.headers.get(validator_header)
                elif not offset or not _valid_resume(response, offset, total):
                    return False

            while offset < total:
                if monitor.abortRequested():
                    return False
                try:
                    chunk = response.read(min(CHUNK_SIZE, total - offset))
                except (OSError, IncompleteRead):
                    break
                if not chunk:
                    break
                if not output.write(chunk):
                    raise OSError('Kodi konnte die Zieldatei nicht schreiben')
                offset += len(chunk)
                percent = int(100 * offset / total)
                if percent >= next_notice:
                    notify(percent)
                    next_notice = (percent // 20 + 1) * 20
                del chunk
            if offset == total:
                return True
            response.close()
            response = None
        return False
    finally:
        if output is not None:
            output.close()
        if response is not None:
            response.close()


def _download_hls(url, destination, title, filename, dialog):
    if not dialog.yesno('Download - ' + title, filename + '[CR]Weiter mit Download?',
                        nolabel='Abbrechen', yeslabel='Weiter'):
        return
    try:
        import m3u8_To_MP4
        m3u8_To_MP4.multithread_download(url, file_path=destination.replace('smb:', ''),
                                        max_retry_times=5, max_num_workers=20)
    except Exception:
        dialog.ok('Download fehlgeschlagen', 'Problem mit "script.module.download-m3u8"')
    else:
        dialog.ok('INFO', 'Download beendet')


def doDownload(url, dest, title, image, headers):
    headers = json.loads(unquote_plus(headers))
    url, dest, title, image = map(unquote_plus, (url, dest, title, image))
    filename = os.path.basename(dest)
    dialog = xbmcgui.Dialog()
    if '.m3u' in url.lower():
        _download_hls(url, dest, title, filename, dialog)
        return

    response = getResponse(url, headers, 0)
    if response is None:
        dialog.ok(title, dest + '[CR]Download fehlgeschlagen[CR]Keine Antwort vom Server')
        return
    temporary = dest + '.%s.part' % uuid.uuid4().hex
    monitor = xbmc.Monitor()
    success = False
    try:
        try:
            total = int(response.headers.get('Content-Length', 0))
        except (TypeError, ValueError):
            total = 0
        if response.getcode() != 200 or total <= 0:
            dialog.ok(title, filename + '[CR]Unbekannte Dateigröße. Download nicht möglich.')
            return
        if not dialog.yesno('Download - ' + title, '%s[CR]Dateigröße %d MB[CR]Weiter mit Download?' %
                            (filename, total // CHUNK_SIZE), nolabel='Abbrechen', yeslabel='Weiter'):
            return

        def notify(percent):
            dialog.notification('%d%% - %s' % (percent, title), dest, image, 5000, False)

        # _copy_direct owns the HTTP response, including all retries.
        stream, response = response, None
        if _copy_direct(url, headers, stream, temporary, total, monitor, notify):
            if '://' in dest:
                success = xbmcvfs.rename(temporary, dest)
            else:
                os.replace(temporary, dest)
                success = True
    except (OSError, RuntimeError):
        success = False
    finally:
        if response is not None:
            response.close()
        if not success and xbmcvfs.exists(temporary):
            xbmcvfs.delete(temporary)
    if not monitor.abortRequested():
        done(title, dest, success)


if __name__ == '__main__' and 'downloader.py' in sys.argv[0]:
    doDownload(*sys.argv[1:6])
