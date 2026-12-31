

#2021-11-22
#edit 2025-03-02

import sys, re, json, time, threading
import hashlib,os,codecs,uuid
import xbmc, xbmcplugin
from resources.lib.control import py2_encode, translatePath, executebuiltin
from resources.lib import log_utils, control, playcountDB, playback_settings, provider_logins, watch_progress

try:
    import xmlrpclib as _xmlrpclib
    from StringIO import StringIO as _io
except:
    import xmlrpc.client as _xmlrpclib
    from io import BytesIO as _io

# eventuell zur spÃ¤teren verwendung als meta
#_params = dict(parse_qsl(sys.argv[2].replace('?',''))) if len(sys.argv) > 1 else dict()

PLAYBACK_START_TIMEOUT = 45
PLAYBACK_STALL_TIMEOUT = 90
ANDROID_NAVIGATION_RESTORE_DELAY = 8
CONTAINER_IDLE_TIMEOUT = 18
PLAYBACK_OWNER = 'plugin.video.xvault.playback.owner'
PLAYBACK_INTENT = 'plugin.video.xvault.playback.intent'


def _addon_enabled(addon_id):
    try:
        payload = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "Addons.GetAddonDetails",
            "params": {"addonid": addon_id, "properties": ["enabled"]},
        })
        response = json.loads(xbmc.executeJSONRPC(payload) or "{}")
        if response.get("error"):
            return bool(control.condVisibility('System.HasAddon(%s)' % addon_id))
        return bool(response.get("result", {}).get("addon", {}).get("enabled"))
    except Exception:
        try:
            return bool(control.condVisibility('System.HasAddon(%s)' % addon_id))
        except Exception:
            return False


class player(xbmc.Player):
    def __init__(self, *args, **kwargs):
        xbmc.Player.__init__(self, *args, **kwargs)
        self.streamFinished = False
        self.totalTime = 0
        self.currentTime = 0
        self.playcount = 0
        self.watcher_control = False
        self.playback_started = False
        self.list_position = 0
        self.list_content = ''
        self.queue_playback = False
        self.queue_last = False
        self.playback_failed = False
        self.restore_navigation_pending = False
        self.restore_position_pending = False
        self._last_container_restore_updated = False
        self._playback_token = None
        self._intent_token = None
        self._superseded = False
        self.isdebug = True if control.getSetting('status.debug') == 'true' else False


    def run(self, title, url, meta, refresh_source=None):
        from resources.lib import distribution
        distribution.checkpoint('player-start')
        import xbmc
        try:
            self._intent_token = uuid.uuid4().hex
            control.window.setProperty(PLAYBACK_INTENT, self._intent_token)
            from resources.lib.playback_recovery import RecoveryState
            self._recovery = RecoveryState()
            self._refresh_source = refresh_source
            self._recovery_pending = None
            self._recovery_internal_stop = False
            self._recovering = False
            self._recovery_open_failed = False
            self._recovery_open_requested = False
            self._user_stopped = False
            self._active_stream_url = ''
            self.meta = control.sanitizeMetaArtwork(meta)
            meta = self.meta
            self.mediatype = meta['mediatype']
            self.title = meta['title']
            self.year = str(meta['year']) if 'year' in meta else ''
            if meta['mediatype'] == 'movie':
                self.name = title + ' (%s)' % meta['year'] if meta.get('year', False) else title
            else:
                self.name = title + ' S%02dE%02d' % (int(meta['season']), int(meta['episode']))
            self.playback_name = self._playbackLabel(self.name, meta)

            if control.is_python2 and type(self.name) != unicode:
                self.name = self.name.decode('utf-8')
            if control.is_python2 and type(self.playback_name) != unicode:
                self.playback_name = self.playback_name.decode('utf-8')
            self.imdb = meta.get('imdb_id') or meta.get('imdbnumber') or meta.get('imdb')
            self.number_of_seasons = meta['number_of_seasons'] if 'number_of_seasons' in meta else None
            self.season = meta['season'] if 'season' in meta else None
            self.number_of_episodes = meta['number_of_episodes'] if 'number_of_episodes' in meta else None
            self.episode = meta['episode'] if 'episode' in meta else None

            self.playcount = meta['playcount'] if 'playcount' in meta else 0
            self.list_position = int(meta.get('_xvault_list_position', 0) or 0)
            self.list_content = meta.get('_xvault_list_content', '')
            self.container_path = meta.get('_xvault_container_path', '')
            self.queue_playback = bool(meta.get('_xvault_queue_playback', False))
            self.queue_last = bool(meta.get('_xvault_queue_last', False))
            self._sync_session = None
            self._sync_sequence = 0
            self._sync_base = -1
            self._sync_watch_base = -1
            self._sync_watch_recorded = False
            self._sync_checkpoint_at = time.monotonic()
            try:
                from resources.lib.sync import engine, binge_sync, storage
                if storage.is_enabled() and storage.is_logged_in():
                    self._sync_session = str(uuid.uuid4())
                    key = binge_sync.item_key(meta, self.name, self.year)
                    self._sync_base = engine.playback_base(key)
                    self._sync_watch_base = engine.playback_base(key, 'watch')
                    engine.synchronize(active=True)
                    from resources.lib.sync import account
                    if not account.choose_resume(key):
                        return False
                    self._sync_base = engine.playback_base(key)
                    self._sync_watch_base = engine.playback_base(key, 'watch')
            except Exception as exc:
                log_utils.log('xVAULT sync: pre-playback sync pending: %s' % exc, log_utils.LOGWARNING)
            from resources.lib.sync import binge_sync
            binge_sync.prepare_resume(meta, self.name, self.year)
            self.offset = bookmarks().get(self.name, self.year)

            plot = control.unquote(meta['plot']) if 'plot' in meta else ''

            Info = {'plot': plot}
            Info.setdefault('Title', self.playback_name)
            if self.imdb:
                Info.setdefault('IMDBNumber', self.imdb)
            if meta['mediatype'] == 'movie':
                if meta.get('title'):
                    Info.setdefault('OriginalTitle', meta['title'])
                if meta.get('year'):
                    Info.setdefault('year', meta['year'])
            else:
                if meta.get('title'):
                    Info.setdefault('TVshowtitle', meta['title'])
                if self.season != None:
                    Info.setdefault('Season', self.season)
                if self.episode != None:
                    Info.setdefault('Episode', self.episode)

            self._stream_info = Info
            if self._openStream(url, initial=True) is False:
                return True  # A newer playback request superseded this one.
            return self.keepPlaybackAlive()
        except Exception as e:
            log_utils.log('Playback start failed: %s' % str(e), log_utils.LOGERROR)
            return False

    def _openStream(self, url, initial=False):
        if initial or not getattr(self, '_playback_token', None):
            if not self._claimPlaybackOwnership():
                return False
        elif not self._hasPlaybackOwnership():
            self._retirePlayback()
            return False
        meta, Info = self.meta, self._stream_info
        item = control.item(label=self.playback_name)

        # TS: video/mp2t
        # HLS: application/x-mpegURL or application/vnd.apple.mpegurl
        # Dash: application/dash+xml
        kodiver = int(xbmc.getInfoLabel("System.BuildVersion").split(".")[0])
        stream_probe_url = url.split('|', 1)[0].split('?', 1)[0].lower()
        is_hls_manifest = ".m3u" in stream_probe_url or re.search(r'/playlist/\d+(?:/|$)', stream_probe_url) != None
        is_dash_manifest = '.mpd' in stream_probe_url
        if is_hls_manifest or is_dash_manifest:
            adaptive_enabled = _addon_enabled("inputstream.adaptive")
            if not adaptive_enabled and is_dash_manifest:
                log_utils.log('DASH playback requested without enabled InputStream Adaptive', log_utils.LOGWARNING)
            if adaptive_enabled:
                item.setProperty("inputstream", "inputstream.adaptive")
                if is_dash_manifest:
                    if kodiver < 21: item.setProperty('inputstream.adaptive.manifest_type', 'mpd')
                    item.setMimeType('application/dash+xml')
                else:
                    if kodiver < 21: item.setProperty('inputstream.adaptive.manifest_type', 'hls')
                    # item.setMimeType("application/vnd.apple.mpegurl")
                    item.setMimeType('application/x-mpegURL')
            else:
                item.setMimeType('application/dash+xml' if is_dash_manifest else 'application/x-mpegURL')
            item.setContentLookup(False)
            if adaptive_enabled and '|' in url:
                original_url = url
                stream_url, strhdr = url.split('|', 1)
                item.setProperty('inputstream.adaptive.common_headers', strhdr)
                item.setProperty('inputstream.adaptive.stream_headers', strhdr)
                if kodiver > 19: item.setProperty('inputstream.adaptive.manifest_headers', strhdr)
                if is_hls_manifest and self._needsManifestHeadersInPath(stream_url):
                    self._setHlsKeyHeaders(item, strhdr, kodiver)
                # Vixcloud lehnt Kodis ersten Manifest-Zugriff ohne die Pipe-Header ab.
                url = original_url if self._needsManifestHeadersInPath(stream_url) else stream_url

        item.setPath(url)
        try:
            item.setArt({'poster': control.posterArtwork(meta.get('poster'), meta.get('cover_url'))})
            item.setInfo(type='Video', infoLabels=Info)
        except:
            pass
        item.setProperty('IsPlayable', 'true')
        # Kodi applies the offset before decoding. This also works on Kodi 21
        # when a replacement stream's AV callback is delayed or missing.
        self._resume_via_item = getattr(self, '_recovering', False)
        if self._resume_via_item:
            item.setProperty('StartOffset', str(self.offset))

        if not self._hasPlaybackOwnership():
            self._retirePlayback()
            return False
        self._active_stream_url = url
        if initial and int(sys.argv[1]) > 0:
            xbmcplugin.setResolvedUrl(int(sys.argv[1]), True, item)
        else:
            xbmc.Player().play(url, item)

    def _claimPlaybackOwnership(self):
        token = getattr(self, '_intent_token', None)
        if token and control.window.getProperty(PLAYBACK_INTENT) != token:
            self._retirePlayback()
            return False
        if not token:
            token = uuid.uuid4().hex
            self._intent_token = token
            control.window.setProperty(PLAYBACK_INTENT, token)
        self._playback_token = token
        control.window.setProperty(PLAYBACK_OWNER, token)
        return True

    def _hasPlaybackOwnership(self):
        token = getattr(self, '_playback_token', None)
        return (not getattr(self, '_superseded', False) and bool(token)
                and control.window.getProperty(PLAYBACK_OWNER) == token)

    def _retirePlayback(self):
        # Keep A's last sampled progress. Never read B's time, stop B, or
        # schedule A's navigation/recovery after ownership has moved on.
        self._superseded = True
        self._user_stopped = True
        self._recovery_pending = None
        self.restore_navigation_pending = False
        self.restore_position_pending = False
        if not self.streamFinished:
            self._finishPlayback(False, playback_ended=False)
        self.streamFinished = True

    def _acceptPlaybackCallback(self):
        if not getattr(self, '_playback_token', None):
            return False  # This player is still preparing its own stream.
        if not self._hasPlaybackOwnership():
            self._retirePlayback()
            return False
        if not self.playback_started:
            # Kodi still exposes A while the asynchronous open of B is pending.
            # Its final callbacks must neither finish B nor make B adopt A.
            if not self.isPlaying() or not self._ownsRecoveryPlayback():
                return False
        if (getattr(self, '_owned_playing_file', None) and self.isPlaying()
                and not self._ownsRecoveryPlayback()):
            self._retirePlayback()
            return False
        return not self.streamFinished

    def _playbackLabel(self, name, meta):
        try:
            hoster = self._cleanStreamDisplay(meta.get('_xvault_stream_hoster'))
            provider = self._cleanStreamDisplay(meta.get('_xvault_stream_provider'))
            if hoster and provider and hoster.lower() != provider.lower():
                return '%s | %s @ %s' % (name, hoster, provider)
            if hoster:
                return '%s | %s' % (name, hoster)
            if provider:
                return '%s | %s' % (name, provider)
        except:
            pass
        return name

    def _cleanStreamDisplay(self, value):
        if value == None:
            return ''
        value = re.sub(r'\[[^\]]+\]', '', str(value))
        return re.sub(r'\s+', ' ', value).strip()


    @staticmethod
    def _setHlsKeyHeaders(item, headers, kodi_version):
        # AES key requests use a separate header channel on ISA <= 21.
        # Keep the key URI from EXT-X-KEY; never replace it with the manifest URL.
        if kodi_version >= 22:
            item.setProperty('inputstream.adaptive.drm', json.dumps({
                'none': {'license': {'req_headers': headers}},
            }))
        else:
            item.setProperty('inputstream.adaptive.license_key', '|' + headers)

    def _needsManifestHeadersInPath(self, stream_url):
        try:
            # VIXSTREAM also serves manifests on vixsrc.to and configurable
            # replacement domains. Kodi's initial URL access needs the same
            # headers as InputStream Adaptive, regardless of that hostname.
            return re.search(r'^https?://[^/]+/playlist/\d+(?:[/?#]|$)', str(stream_url).lower()) != None
        except:
            return False


    def _telemetryPayload(self, error_group=None):
        payload = {
            'media_type': getattr(self, 'mediatype', 'unknown'),
            'playback_mode': playback_settings.get_mode(),
        }
        if error_group:
            payload['error_group'] = error_group
        return payload


    def _telemetryEvent(self, event_name, error_group=None):
        try:
            from resources.lib import telemetry
            telemetry.event(event_name, 'playback', self._telemetryPayload(error_group))
        except:
            pass


    def keepPlaybackAlive(self):
        if self.isdebug: log_utils.log('Start - keepPlaybackAlive', log_utils.LOGINFO)
        started = False
        for i in range(0, PLAYBACK_START_TIMEOUT):
            if not self._hasPlaybackOwnership():
                self._retirePlayback()
                return True
            if self.streamFinished:
                break
            if self.isPlayingVideo() and self._ownsRecoveryPlayback():
                started = True
                self.playback_started = True
                break
            control.sleep(1)

        if not started:
            self.playback_failed = True
            self._closePlaybackBusyDialogs()
            self._stopFailedPlayback()
            log_utils.log(
                'Playback start timeout nach %s Sekunden: %s' %
                (PLAYBACK_START_TIMEOUT, getattr(self, 'playback_name', getattr(self, 'name', 'unbekannt'))),
                log_utils.LOGWARNING
            )
            self._telemetryEvent('playback_failed', 'player_timeout')
            return False

        try:
            playcountDB.createEntry(self.mediatype, self.title, self.name, self.imdb, self.number_of_seasons, self.season, self.number_of_episodes, self.episode)
        except:
            pass

        monitor = xbmc.Monitor()
        self.watcher_control = False
        stopped_without_callback = 0
        last_position = -1.0
        last_progress_at = time.time()
        while (not monitor.abortRequested()) & (not self.streamFinished):
            if not self._ownsRecoveryPlayback():
                self._retirePlayback()
                break
            if getattr(self, '_recovery_pending', None):
                if self._tryRecovery(monitor):
                    stopped_without_callback = 0
                    last_position = self.currentTime
                    last_progress_at = time.time()
                    continue
                self.playback_failed = not self._user_stopped
                self.currentTime, self.totalTime = self._recovery.position, self._recovery.duration
                self._finishPlayback(True, playback_ended=False)
                if self.playback_failed:
                    control.infoDialog('Stream konnte nicht fortgesetzt werden. Wiedergabeposition gespeichert.',
                                       icon='WARNING', time=5000)
                break
            if self.isPlayingVideo():
                stopped_without_callback = 0
                self._safePlayerTotal()
                self._safePlayerTime()
                self._recovery.observe(self.currentTime, self.totalTime)
                if time.monotonic() - getattr(self, '_sync_checkpoint_at', 0) >= 30:
                    self._syncCheckpoint()
                if self._isPlaybackPaused():
                    last_progress_at = time.time()
                # A backward seek establishes a new progress baseline. Keeping
                # the old high-water mark would falsely report a 90s stall
                # while the user is watching an earlier part of the video.
                elif abs(self.currentTime - last_position) > 0.25:
                    last_position = self.currentTime
                    last_progress_at = time.time()
                elif time.time() - last_progress_at >= PLAYBACK_STALL_TIMEOUT:
                    if self._requestRecovery('stall'):
                        continue
                    self.playback_failed = True
                    self.streamFinished = True
                    log_utils.log(
                        'Playback ohne Fortschritt abgebrochen nach %s Sekunden: %s' %
                        (PLAYBACK_STALL_TIMEOUT, getattr(self, 'playback_name', '')),
                        log_utils.LOGWARNING
                    )
                    self._telemetryEvent('playback_failed', 'player_stall')
                    self._closePlaybackBusyDialogs()
                    self._stopFailedPlayback()
                    break
                watcher = watch_progress.is_completed_position(self.currentTime, self.totalTime)
                if watcher and not self.watcher_control:
                    playcountDB.updatePlaycount(self.mediatype, self.title, self.name, self.imdb, self.number_of_seasons, self.season, self.number_of_episodes, self.episode, 1)
                    #control.setSetting(id='watcher.control', value='true')
                    self.watcher_control = True
            else:
                stopped_without_callback += 1
                if stopped_without_callback >= 5:
                    log_utils.log('Playback ohne Stop-Callback beendet: %s' % getattr(self, 'playback_name', ''), log_utils.LOGWARNING)
                    self._finishPlayback(True, playback_ended=False)
                    break
            monitor.waitForAbort(1)

        self._runDeferredNavigationRestore()
        if self.isdebug: log_utils.log('Ende - keepPlaybackAlive', log_utils.LOGINFO)
        # Once playback has started, never switch to a different upload after
        # a mid-stream failure. Recovery owns the error and saved position.
        return self.playback_started or not self.playback_failed

    def _requestRecovery(self, reason):
        if not self._hasPlaybackOwnership():
            return False
        state = getattr(self, '_recovery', None)
        if (not state or not callable(getattr(self, '_refresh_source', None))
                or control.getSetting('playback.recovery.enabled') == 'false'
                or not state.interrupted(reason, getattr(self, 'mediatype', None),
                                         getattr(self, '_user_stopped', False))):
            return False
        self._recovery_pending = reason
        return True

    def _ownsRecoveryPlayback(self):
        if not self._hasPlaybackOwnership():
            return False
        try:
            if not self.isPlaying():
                return True
            actual = self.getPlayingFile().split('|', 1)[0]
            return actual in (self._active_stream_url.split('|', 1)[0],
                              getattr(self, '_owned_playing_file', '').split('|', 1)[0])
        except RuntimeError:
            # Kodi can close the file between isPlaying() and getPlayingFile().
            return self._hasPlaybackOwnership() and not self.isPlaying()
        except Exception:
            return False

    def _tryRecovery(self, monitor):
        state = self._recovery
        target = state.position
        reason = self._recovery_pending
        self._recovery_pending = None
        self._recovering = True
        recovered = False
        dialog = control.progressDialog
        try:
            dialog.create(control.addonName, 'Stream unterbrochen – Quelle wird neu aufgelöst …')
            while state.begin():
                def cancelled():
                    if monitor.abortRequested() or self._user_stopped or dialog.iscanceled():
                        self._user_stopped = True
                        return True
                    if not self._ownsRecoveryPlayback():
                        self._user_stopped = True
                        return True
                    return False
                if cancelled():
                    return False
                self._recovery_open_requested = False
                log_utils.log('Stream-Wiederaufnahme: Versuch %s / %s, Grund %s, Position %.1fs' %
                              (state.attempts, state.MAX_ATTEMPTS, reason, target), log_utils.LOGINFO)
                self._syncCheckpoint(completed=False)
                self._recovery_internal_stop = True
                if self.isPlaying():
                    self.stop()
                    monitor.waitForAbort(.25)
                self._recovery_internal_stop = False
                result = []
                def refresh():
                    try:
                        result.append(self._refresh_source())
                    except Exception:
                        result.append(None)
                worker = threading.Thread(target=refresh, name='xvault-stream-recovery', daemon=True)
                worker.start()
                deadline = time.monotonic() + state.RESOLVE_TIMEOUT
                while worker.is_alive() and time.monotonic() < deadline:
                    if cancelled():
                        return False
                    monitor.waitForAbort(.1)
                if cancelled():
                    return False
                # A timed-out worker may finish later, but never gets to start
                # playback or mutate this attempt's result/state.
                if worker.is_alive():
                    return False
                url = result[0] if result else None
                if not url or url in ('close://', 'abort://'):
                    continue
                self.offset = str(target)
                self._recovery_av_started = False
                self._recovery_open_failed = False
                self._recovery_open_requested = True
                self._openStream(url, initial=False)
                deadline = time.monotonic() + PLAYBACK_START_TIMEOUT
                while time.monotonic() < deadline and not self._recovery_open_failed:
                    if cancelled():
                        return False
                    if self.isPlayingVideo():
                        try:
                            position = self.getTime()
                            if target - .5 <= position <= target + 5:
                                self.currentTime = position
                                self.playback_failed = False
                                log_utils.log('Stream-Wiederaufnahme erfolgreich bei %.1fs' % position,
                                              log_utils.LOGINFO)
                                recovered = True
                                return True
                        except Exception:
                            pass
                    monitor.waitForAbort(.1)
                self._recovery_open_requested = False
            return False
        finally:
            self._recovery_internal_stop = False
            self._recovery_open_requested = False
            # Stop only our failed replacement, never a newly selected video.
            if not recovered and self._ownsRecoveryPlayback():
                self._recovery_internal_stop = True
                self._stopFailedPlayback()
                self._recovery_internal_stop = False
            self._recovering = False
            dialog.close()

    def _closePlaybackBusyDialogs(self):
        try:
            control.execute('Dialog.Close(busydialog,true)')
            control.execute('Dialog.Close(busydialognocancel,true)')
            control.idle()
        except:
            pass

    def _stopFailedPlayback(self):
        if not self._ownsRecoveryPlayback():
            return
        try:
            if self.isPlaying():
                self.stop()
        except:
            try:
                xbmc.Player().stop()
            except:
                pass

    def _isPlaybackPaused(self):
        try:
            return bool(control.condVisibility('Player.Paused'))
        except:
            return False


    def idleForPlayback(self):
        for i in range(0, 200):
            if control.condVisibility('Window.IsActive(busydialog)') == 1: control.idle()
            else: break
            control.sleep(1)


    def onAVStarted(self):
        if not self._acceptPlaybackCallback():
            return
        if getattr(self, '_recovering', False):
            try:
                if (not self._recovery_open_requested or
                        self.getPlayingFile().split('|', 1)[0] != self._active_stream_url.split('|', 1)[0]):
                    self._user_stopped = True
                    return
            except Exception:
                self._user_stopped = True
                return
        if self.isdebug: log_utils.log('Start - onAVStarted', log_utils.LOGINFO)
        self.playback_started = True
        if not getattr(self, '_recovering', False):
            try:
                from resources.lib import playback_state
                playback_state.started(self.meta)
            except Exception as exc:
                log_utils.log('xVAULT playback visibility: ' + type(exc).__name__, log_utils.LOGWARNING)
        self._telemetryEvent('playback_started')
        control.execute('Dialog.Close(all,true)')
        try:
            self._owned_playing_file = self.getPlayingFile()
        except Exception:
            pass
        if not self.offset == '0' and not getattr(self, '_resume_via_item', False):
            self.seekTime(float(self.offset))
        self._recovery_av_started = True
        self.idleForPlayback()
        if control.getSetting('subtitles') == 'true':
            subtitles().get(self.name, self.imdb, self.season, self.episode)
            # Subtitles in Player MenÃ¼ ausschalten - wird dann bei Bedarf per "Hand" eingeschaltet
            # xbmc.executeJSONRPC('{"jsonrpc": "2.0", "method": "Player.SetSubtitle", "params": {"playerid": 1, "subtitle" : "on"}, "id": "1"}')
            xbmc.executeJSONRPC('{"jsonrpc": "2.0", "method": "Player.SetSubtitle", "params": {"playerid": 1, "subtitle" : "off"}, "id": "1"}')
        self._traktStart()
        if self.isdebug: log_utils.log('Ende - onAVStarted', log_utils.LOGINFO)

    def onPlayBackPaused(self):
        if not self._acceptPlaybackCallback():
            return
        self._traktPause()
        self._syncCheckpoint()

    def _syncCheckpoint(self, completed=None):
        self._safePlayerTime()
        self._safePlayerTotal()
        self._sync_sequence += 1
        self._sync_checkpoint_at = time.monotonic()
        try:
            from resources.lib.sync import binge_sync
            binge_sync.record_playback(
                self.meta, self.name, self.year, self.currentTime, self.totalTime,
                completed=completed, push=bool(self._sync_session), session_id=self._sync_session,
                base_revision=self._sync_base, sequence=self._sync_sequence,
                watch_base_revision=self._sync_watch_base,
                record_completion=not self._sync_watch_recorded)
            from resources.lib import library_state
            library_state.write(self.meta, completed=True if completed else None,
                                position=0 if completed else self.currentTime, total=self.totalTime)
            if completed or (completed is None and watch_progress.is_completed_position(self.currentTime, self.totalTime)):
                self._sync_watch_recorded = True
        except Exception as exc:
            log_utils.log('xVAULT sync: playback checkpoint pending: %s' % exc, log_utils.LOGWARNING)

    def onPlayBackResumed(self):
        if not self._acceptPlaybackCallback():
            return
        self._traktStart()

    def onPlayBackStopped(self):
        if not self._acceptPlaybackCallback():
            return
        if getattr(self, '_recovery_internal_stop', False):
            return
        self._user_stopped = True
        self._recovery_pending = None
        self._finishPlayback(True, playback_ended=False)

    def onPlayBackEnded(self):
        if not self._acceptPlaybackCallback():
            return
        if getattr(self, '_recovering', False):
            if self._recovery_open_requested:
                self._recovery_open_failed = True
            return
        if self._requestRecovery('eof'):
            return
        self._finishPlayback(not self.queue_playback or self.queue_last, playback_ended=True)
        if self.isdebug: log_utils.log('Ende - onPlayBackEnded', log_utils.LOGINFO)

    def onPlayBackError(self):
        if not self._acceptPlaybackCallback():
            return
        if getattr(self, '_recovering', False):
            self._recovery_open_failed = True
            return
        if self._requestRecovery('error'):
            return
        log_utils.log('Playback-Fehler vor oder waehrend der Wiedergabe: %s' % getattr(self, 'playback_name', ''), log_utils.LOGWARNING)
        self.playback_failed = True
        self._telemetryEvent('playback_failed', 'player_error')
        self._closePlaybackBusyDialogs()
        self.streamFinished = True

    def _finishPlayback(self, restore_navigation, playback_ended=False):
        if self.streamFinished:
            return
        if not self.playback_started:
            self.streamFinished = True
            return
        if self.isdebug: log_utils.log('Start - onPlayBackStopped', log_utils.LOGINFO)
        self.streamFinished = True
        completed = False if self.playback_failed else self._completed(playback_ended)
        if completed:
            self.currentTime = self.totalTime if self.totalTime else self.currentTime
            if not self.watcher_control:
                self._markWatched()
            self.watcher_control = True
        self._telemetryEvent('playback_completed' if completed else 'playback_stopped')
        bookmarks().reset(self.currentTime, self.totalTime, self.name, self.year)
        try:
            from resources.lib.sync import binge_sync
            if getattr(self, '_sync_session', None):
                self._syncCheckpoint(completed=completed)
            else:
                binge_sync.record_playback(self.meta, self.name, self.year, self.currentTime, self.totalTime, completed=completed, push=True)
        except:
            pass
        try:
            from resources.lib import trakt
            trakt.record_playback(self.meta, self.currentTime, self.totalTime, completed=completed)
        except:
            pass
        if completed and self.meta.get('_xvault_personal_section'):
            try:
                from resources.lib import personal
                personal.episode_completed(self.meta)
            except Exception as exc:
                log_utils.log('xVAULT: Folgeprüfung nach der Wiedergabe: %s' % type(exc).__name__, log_utils.LOGWARNING)
        if restore_navigation and self._hasPlaybackOwnership():
            if self.isdebug: log_utils.log('vor parentDir - onPlayBackStopped', log_utils.LOGINFO)
            self.restore_navigation_pending = True
            self.restore_position_pending = self._shouldRestoreListPosition()
        self.watcher_control = False
        if self.isdebug: log_utils.log('Ende - onPlayBackStopped', log_utils.LOGINFO)

    def _shouldRestoreListPosition(self):
        if self.list_position <= 0:
            return False
        if self.mediatype != 'movie' and control.getSetting('status.position') == 'true':
            return False
        return True


    def _restoreSourceContainer(self):
        if not self._hasPlaybackOwnership():
            return False
        self._last_container_restore_updated = False
        path = str(getattr(self, 'container_path', '') or '').strip()
        if not self._isSafeXvaultContainerPath(path):
            if self.isdebug:
                log_utils.log(__name__ + ' - sichere Container-Rueckkehr ohne gueltigen xVAULT-Pfad uebersprungen', log_utils.LOGINFO)
            return False

        try:
            if self._isAndroidPlatform() and not self._waitForContainerNavigationIdle(0.5, 10):
                if self.isdebug:
                    log_utils.log(__name__ + ' - Android Container-Rueckkehr uebersprungen: Kodi noch nicht idle', log_utils.LOGWARNING)
                return False

            current_path = control.getInfoLabel('Container.FolderPath') or ''
            if not self._hasPlaybackOwnership():
                return False
            if current_path == path:
                return True

            control.execute('Container.Update(%s,replace)' % path)
            self._last_container_restore_updated = True
            expected_content = self.list_content or ('movies' if self.mediatype == 'movie' else 'episodes')
            for count in range(1, 25 + 1):
                control.sleep(0.5)
                current_path = control.getInfoLabel('Container.FolderPath') or ''
                current_content = control.getInfoLabel('Container.Content') or ''
                if current_path == path:
                    return True
                if expected_content and current_content == expected_content:
                    return True

            if self.isdebug:
                log_utils.log(__name__ + ' - Container-Rueckkehr nicht bestaetigt: %s' % path, log_utils.LOGWARNING)
        except Exception as exc:
            if self.isdebug:
                log_utils.log(__name__ + ' - Container-Rueckkehr fehlgeschlagen: %s' % str(exc), log_utils.LOGWARNING)
        return False


    def _isSafeXvaultContainerPath(self, path):
        if not path:
            return False
        lowered = path.lower()
        return lowered.startswith('plugin://plugin.video.xvault/') or lowered.startswith('plugin://plugin.video.xvault?')

    def _isAndroidPlatform(self):
        try:
            return bool(control.condVisibility('System.Platform.Android'))
        except:
            return False

    def _waitForContainerNavigationIdle(self, initial_delay=0, timeout=CONTAINER_IDLE_TIMEOUT):
        try:
            monitor = xbmc.Monitor()
            if initial_delay:
                if monitor.waitForAbort(initial_delay):
                    return False

            deadline = time.time() + timeout
            stable_checks = 0
            while time.time() < deadline and not monitor.abortRequested():
                if not self._hasPlaybackOwnership():
                    return False
                busy = False
                try:
                    busy = self.isPlaying() or \
                        bool(control.condVisibility('Window.IsActive(fullscreenvideo)')) or \
                        bool(control.condVisibility('Window.IsActive(busydialog)')) or \
                        bool(control.condVisibility('Window.IsActive(busydialognocancel)')) or \
                        bool(control.condVisibility('Container.IsUpdating'))
                except:
                    busy = True

                if busy:
                    stable_checks = 0
                else:
                    stable_checks += 1
                    if stable_checks >= 3:
                        return True
                monitor.waitForAbort(0.5)
        except:
            pass
        return False


    def _runDeferredNavigationRestore(self):
        if not self._hasPlaybackOwnership():
            self.restore_navigation_pending = self.restore_position_pending = False
            return
        if not getattr(self, 'restore_navigation_pending', False):
            return
        self.restore_navigation_pending = False
        section = getattr(self, 'meta', {}).get('_xvault_personal_section')
        delay = ANDROID_NAVIGATION_RESTORE_DELAY if not section and self._isAndroidPlatform() else 1
        if not self._waitForContainerNavigationIdle(delay, CONTAINER_IDLE_TIMEOUT):
            if self.isdebug:
                log_utils.log(__name__ + ' - Navigation nach Playback-Ende uebersprungen: Kodi noch nicht idle', log_utils.LOGWARNING)
            self.restore_position_pending = False
            return
        try:
            if not self._hasPlaybackOwnership():
                return
            if section:
                self.restore_position_pending = False
                self._restorePersonalSeriesContainer(section)
                return
            self.parentDir()
        finally:
            if self._hasPlaybackOwnership() and getattr(self, 'restore_position_pending', False):
                try:
                    from resources.lib.utils import restoreListPosition
                    restoreListPosition(self.list_position, self.list_content, __name__)
                except:
                    pass
            self.restore_position_pending = False

    def _restorePersonalSeriesContainer(self, section):
        from resources.lib import personal
        path = control.getInfoLabel('Container.FolderPath') or ''
        if not self._hasPlaybackOwnership():
            return
        if personal.series_section(path, 'personalPlay') == section or personal.series_section(path, 'addItem') == section:
            control.execute('Action(ParentDir)')
        elif personal.series_section(path) == section:
            control.execute('Container.Refresh')


    def _completed(self, playback_ended=False):
        if playback_ended:
            return True
        if self.watcher_control:
            return True
        try:
            return watch_progress.is_completed_position(self.currentTime, self.totalTime)
        except:
            return False


    def _markWatched(self):
        try:
            playcountDB.createEntry(self.mediatype, self.title, self.name, self.imdb, self.number_of_seasons, self.season, self.number_of_episodes, self.episode)
            playcountDB.updatePlaycount(self.mediatype, self.title, self.name, self.imdb, self.number_of_seasons, self.season, self.number_of_episodes, self.episode, 1)
        except:
            pass


    def _traktStart(self):
        if not self._hasPlaybackOwnership():
            return
        try:
            from resources.lib import trakt
            trakt.scrobble_start(self.meta, self._safePlayerTime(), self._safePlayerTotal())
        except:
            pass


    def _traktPause(self):
        if not self._hasPlaybackOwnership():
            return
        try:
            from resources.lib import trakt
            trakt.scrobble_pause(self.meta, self._safePlayerTime(), self._safePlayerTotal())
        except:
            pass


    def _safePlayerTime(self):
        if not self._ownsRecoveryPlayback() or not self.isPlayingVideo():
            return self.currentTime
        try:
            self.currentTime = self.getTime()
        except:
            pass
        return self.currentTime


    def _safePlayerTotal(self):
        if not self._ownsRecoveryPlayback() or not self.isPlayingVideo():
            return self.totalTime
        try:
            self.totalTime = self.getTotalTime()
        except:
            pass
        return self.totalTime


    def parentDir(self):
        refreshtime = 2
        restored_container_update = False
        control.sleep(refreshtime)
        if not self._hasPlaybackOwnership():
            return
        ccont = ''
        if playback_settings.get_mode() == '1': # Liste der Streams (Hosterliste) als Verzeichnis
            count = 0
            # prÃ¼fen ob Hosterliste aktiv ist - content ist da 'videos'
            for count in range(1, 25+1):
                control.sleep(2)
                if not self._hasPlaybackOwnership():
                    return
                ccont = control.getInfoLabel("Container.Content")
                if ccont == 'videos': break

            if self.isdebug: log_utils.log(__name__ + ' - count: %s - Container.Content (1):  %s' % (count, control.getInfoLabel("Container.Content")), log_utils.LOGINFO)
            if count == 25: return

            # zur Film- bzw. Episodenliste wechseln  - von content 'videos' dann zu content 'videos'
            if control.getInfoLabel("Container.Content") != 'movies' and ccont == 'videos':
                if self._restoreSourceContainer():
                    refreshtime = 0
                    restored_container_update = bool(getattr(self, '_last_container_restore_updated', False))
                elif self.isdebug:
                    log_utils.log(__name__ + ' - unsichere ParentDir-Navigation nach Playback-Ende uebersprungen', log_utils.LOGWARNING)

        if self.playcount == 0:
            ## auch abhÃ¤ngig von control.content()
            refresh = False
            if control.getSetting('status.refresh.movies') == 'true' and self.mediatype == 'movie': # immer!
                refresh = True
            elif control.getSetting('status.refresh.episodes') == 'true' and self.mediatype != 'movie':
                refresh = True

            if refresh:
                if restored_container_update:
                    if self.isdebug:
                        log_utils.log(__name__ + ' - zusaetzlicher Container.Refresh nach Container.Update uebersprungen', log_utils.LOGINFO)
                    return
                if refreshtime != 0: control.sleep(refreshtime)
                self.refreshContainer()


    def refreshContainer(self):
        if not self._hasPlaybackOwnership():
            return
        if self._isAndroidPlatform() and not self._waitForContainerNavigationIdle(0, 12):
            if self.isdebug:
                log_utils.log(__name__ + ' - Container.Refresh uebersprungen: Kodi noch nicht idle', log_utils.LOGWARNING)
            return
        if not self._hasPlaybackOwnership():
            return
        if self.mediatype != 'movie':
            if not self._isSafeXvaultContainerPath(self.container_path):
                if self.isdebug:
                    log_utils.log(__name__ + ' - Container.Refresh fuer ungueltigen Serienpfad uebersprungen', log_utils.LOGINFO)
                return
            control.execute('Container.Update(%s,replace)' % self.container_path)
            return
        control.execute('Container.Refresh')



class subtitles:
    def __init__(self, *args, **kwargs):
        __scriptname__ = "XBMC Subtitles Login"
        __version__ = control.addonVersion  # Module version
        BASE_URL_XMLRPC = u"http://api.opensubtitles.org/xml-rpc"

        self.server = _xmlrpclib.ServerProxy(BASE_URL_XMLRPC, verbose=0)
        os_user, os_pass = provider_logins.get_credentials('opensubtitles')
        login = self.server.LogIn(os_user, os_pass, "en", "%s_v%s" % (__scriptname__.replace(" ", "_"), __version__))
        if login["status"] == "200 OK":
            self.osdb_token = login["token"]

    def get(self, name, imdb, season, episode):
        season = str(season)
        episode = str(episode)
        try:
            langDict = {'Afrikaans': 'afr', 'Albanian': 'alb', 'Arabic': 'ara', 'Armenian': 'arm', 'Basque': 'baq', 'Bengali': 'ben', 'Bosnian': 'bos', 'Breton': 'bre', 'Bulgarian': 'bul', 'Burmese': 'bur', 'Catalan': 'cat', 'Chinese': 'chi', 'Croatian': 'hrv', 'Czech': 'cze', 'Danish': 'dan', 'Dutch': 'dut', 'English': 'eng', 'Esperanto': 'epo', 'Estonian': 'est', 'Finnish': 'fin', 'French': 'fre', 'Galician': 'glg', 'Georgian': 'geo', 'German': 'ger', 'Greek': 'ell', 'Hebrew': 'heb', 'Hindi': 'hin', 'Hungarian': 'hun', 'Icelandic': 'ice', 'Indonesian': 'ind', 'Italian': 'ita', 'Japanese': 'jpn', 'Kazakh': 'kaz', 'Khmer': 'khm', 'Korean': 'kor', 'Latvian': 'lav', 'Lithuanian': 'lit', 'Luxembourgish': 'ltz', 'Macedonian': 'mac', 'Malay': 'may', 'Malayalam': 'mal', 'Manipuri': 'mni', 'Mongolian': 'mon', 'Montenegrin': 'mne', 'Norwegian': 'nor', 'Occitan': 'oci', 'Persian': 'per', 'Polish': 'pol', 'Portuguese': 'por,pob', 'Portuguese(Brazil)': 'pob,por', 'Romanian': 'rum', 'Russian': 'rus', 'Serbian': 'scc', 'Sinhalese': 'sin', 'Slovak': 'slo', 'Slovenian': 'slv', 'Spanish': 'spa', 'Swahili': 'swa', 'Swedish': 'swe', 'Syriac': 'syr', 'Tagalog': 'tgl', 'Tamil': 'tam', 'Telugu': 'tel', 'Thai': 'tha', 'Turkish': 'tur', 'Ukrainian': 'ukr', 'Urdu': 'urd'}
            codePageDict = {'ara': 'cp1256', 'ar': 'cp1256', 'ell': 'cp1253', 'el': 'cp1253', 'heb': 'cp1255', 'he': 'cp1255', 'tur': 'cp1254', 'tr': 'cp1254', 'rus': 'cp1251', 'ru': 'cp1251'}

            # opensubtitles.org
            os_user, os_pass = provider_logins.get_credentials('opensubtitles')
            os_useragent = 'TemporaryUserAgent'

            langs = []
            try:
                try: langs = langDict[control.getSetting('subtitles.lang.1')].split(',')
                except: langs.append(langDict[control.getSetting('subtitles.lang.1')])
            except: pass

            try:
                try: langs = langs + langDict[control.getSetting('subtitles.lang.2')].split(',')
                except: langs.append(langDict[control.getSetting('subtitles.lang.2')])
            except: pass

            try: subLang = xbmc.Player().getSubtitles()
            except: subLang = ''
            if subLang == langs[0]: raise Exception()

            imdbid = re.sub(r'[^0-9]', '', imdb)
            if season == 'None' or episode == 'None':
                result = self.server.SearchSubtitles(self.osdb_token, [{'sublanguageid': langs[0], 'imdbid': imdbid}])['data']
                if result == []: result = self.server.SearchSubtitles(self.osdb_token, [{'sublanguageid': langs[1], 'imdbid': imdbid}])['data']
            else:
                result = self.server.SearchSubtitles(self.osdb_token, [{'sublanguageid': langs[0], 'imdbid': imdbid, 'season': season, 'episode': episode}])['data']
                if result == []: result = self.server.SearchSubtitles(self.osdb_token, [{'sublanguageid': langs[1], 'imdbid': imdbid, 'season': season, 'episode': episode}])['data']
                # fmt = ['hdtv']

            filter = []
            result = [i for i in result if i['SubSumCD'] == '1']

            for userrank in ['OS Legend','Administrator','Translator','Platinum member','Gold member','Silver member', 'Bronze member','trusted','']:
                for i in result:
                    if i['UserRank'] == userrank.lower():
                        filter.append(i)

            try: lang = xbmc.convertLanguage(filter[0]['SubLanguageID'], xbmc.ISO_639_1)
            except: lang = filter[0]['SubLanguageID']

            subtitle = control.translatePath('special://temp/')
            subtitle = os.path.join(subtitle, 'TemporarySubs.%s.srt' % lang)

            ZipDownloadID = filter[0]['ZipDownloadLink'].split('/')[-1]
            ZipDownloadLink = 'https://dl.opensubtitles.org/en/download/sub/%s' % ZipDownloadID

            import requests, zipfile

            r = requests.get(ZipDownloadLink)
            zf = zipfile.ZipFile(_io(r.content))
            content = ''
            for name in zf.namelist():
                if not name.endswith('.srt'): continue
                content = zf.read(name)

            codepage = codePageDict.get(lang, '')
            if codepage and control.getSetting('subtitles.utf') == 'true':
                try:
                    content_encoded = codecs.decode(content, codepage)
                    content = codecs.encode(content_encoded, 'utf-8')
                except:
                    pass

            output = open(subtitle, 'wb')
            output.write(content)
            output.close()

            control.sleep(1)
            xbmc.Player().setSubtitles(subtitle)
        except:
            pass


class bookmarks:
    def get(self, name, year='0'):
        from resources.lib import bookmarkDB
        offset = '0'
        try:
            if not control.getSetting('bookmarks') == 'true': raise Exception()

            idFile = hashlib.md5()
            for i in name:
                try:
                    idFile.update(str(i).encode('utf-8'))
                except:
                    idFile.update(str(i))
            for i in year:
                try:
                    idFile.update(str(i).encode('utf-8'))
                except:
                    idFile.update(str(i))
            idFile = str(idFile.hexdigest())

            match = bookmarkDB.get_query(idFile, 'bookmarks.pcl')

            # dbcon = database.connect(control.bookmarksFile)
            # dbcur = dbcon.cursor()
            # dbcur.execute("CREATE TABLE IF NOT EXISTS bookmark (""idFile TEXT, ""timeInSeconds TEXT, ""UNIQUE(idFile)"");")
            # dbcur.execute("SELECT * FROM bookmark WHERE idFile = '%s'" % idFile)
            # match = dbcur.fetchone()
            # dbcon.commit()
            # dbcon.close()

            if match: self.offset = str(match[1])
            if self.offset == '0': raise Exception()
            minutes, seconds = divmod(float(self.offset), 60)
            hours, minutes = divmod(minutes, 60)
            label = '%02d:%02d:%02d' % (hours, minutes, seconds)
            label = py2_encode("Fortsetzen ab : %s" % label)

            if control.getSetting('bookmarks.auto') == 'false':
                try:
                    yes = control.dialog.contextmenu([label, "Vom Anfang abspielen", ])
                except:
                    yes = control.yesnoDialog(label, '', '', str(name), "Fortsetzen",
                                              "Vom Anfang abspielen")
                if yes:
                    bookmarkDB.remove_query(idFile, 'bookmarks')
                    self.offset = '0'

            return self.offset
        except:
            return offset


    def reset(self, currentTime, totalTime, name, year='0'):
        from resources.lib import bookmarkDB
        try:
            #if not control.getSetting('bookmarks') == 'true': raise Exception()
            if control.getSetting('bookmarks') == 'true' and int(currentTime) > 180:
                timeInSeconds = str(currentTime)
                idFile = hashlib.md5()
                for i in name:
                    try:
                        idFile.update(str(i).encode('utf-8'))
                    except:
                        idFile.update(str(i))
                for i in year:
                    try:
                        idFile.update(str(i).encode('utf-8'))
                    except:
                        idFile.update(str(i))
                idFile = str(idFile.hexdigest())

                if watch_progress.is_completed_position(currentTime, totalTime):
                    bookmarkDB.remove_query(idFile, 'bookmarks')
                elif watch_progress.should_store_resume(currentTime, totalTime):
                    bookmarkDB.save_query(idFile, timeInSeconds, 'bookmarks')

                # dbcon = database.connect(control.bookmarksFile)
                # dbcur = dbcon.cursor()
                # dbcur.execute("CREATE TABLE IF NOT EXISTS bookmark (""idFile TEXT, ""timeInSeconds TEXT, ""UNIQUE(idFile)"");")
                # if (currentTime / totalTime) <= .92:
                #     dbcur.execute("DELETE FROM bookmark WHERE idFile = '%s'" % idFile)
                #     dbcur.execute("INSERT INTO bookmark Values (?, ?)", (idFile, timeInSeconds))
                # else:
                #     dbcur.execute("DELETE FROM bookmark WHERE idFile = '%s'" % idFile)
                # dbcon.commit()
                # dbcon.close()

        except:
            pass

