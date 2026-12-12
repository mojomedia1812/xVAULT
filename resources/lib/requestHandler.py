
"""
HTTP request and cache handling.
"""

import time
import ast
import xbmcgui
import re
import os
import hashlib
import json
import traceback
import ssl
import certifi
import ipaddress
import socket
import zlib
import http.client
import threading
import tempfile
from contextlib import contextmanager
from functools import lru_cache

_request_budget = threading.local()


@contextmanager
def bounded_requests(deadline):
    previous = getattr(_request_budget, 'deadline', None)
    _request_budget.deadline = deadline
    try:
        yield
    finally:
        _request_budget.deadline = previous

from resources.lib.control import dataPath, getSetting, quote_plus

try:
    import xbmcgui, xbmc, xbmcaddon
    profilePath = dataPath
except ImportError:
    profilePath = ''
    def getSetting(Name, default=''):
        result = xbmcaddon.Addon().getSetting(Name)
        if result:
            return result
        else:
            return default

from resources.lib.tools import logger
from urllib.parse import parse_qsl, quote, urlencode, urlparse
from urllib.error import HTTPError, URLError
from urllib.request import HTTPHandler, HTTPSHandler, Request, HTTPCookieProcessor, build_opener, urlopen, HTTPRedirectHandler
from http.cookiejar import LWPCookieJar, Cookie
from http.client import HTTPException
from random import choice

def _doh_enabled():
    value = getSetting('bypassDNSlock.enabled', '')
    if value in ['true', 'false']:
        return value == 'true'
    return True


class IPHTTPConnection(http.client.HTTPConnection):
    def __init__(self, host, ip=None, port=None, timeout=socket._GLOBAL_DEFAULT_TIMEOUT):
        self.ip = ip
        super().__init__(host, port, timeout=timeout)

    def connect(self):
        if self.ip:
            self.sock = self._create_connection((self.ip, self.port), self.timeout)
        else:
            super().connect()


class IPHTTPSConnection(http.client.HTTPSConnection):
    def __init__(self, host, ip=None, port=None, timeout=socket._GLOBAL_DEFAULT_TIMEOUT, context=None):
        self.context = context
        self.ip = ip
        self.actual_host = host
        super().__init__(host, port, timeout=timeout, context=context)

    def connect(self):
        # Create a socket connection to the provided IP (if any)
        if self.ip:
            self.sock = self._create_connection((self.ip, self.port), self.timeout)
            #if self._tunnel_host:
            #    self._tunnel()
            # Wrap the socket with our SSL context using the actual host for SNI.
            self.sock = self.context.wrap_socket(self.sock, server_hostname=self.actual_host)
        else:
            super().connect()

@lru_cache(maxsize=2)
def _tls_context(verify):
    if verify:
        return ssl.create_default_context(cafile=certifi.where())
    # Compatibility mode for existing providers. Keep verified and legacy
    # contexts separate, and never modify a context after it is shared.
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context


class CustomSecureHTTPSHandler(HTTPSHandler):
    def __init__(self, ip_map=None, verify=True):
        self.ip_map = ip_map or {}
        self.context = _tls_context(verify)
        super().__init__(context=self.context)

    def https_open(self, req):
        parsed = urlparse(req.full_url)
        host = (parsed.hostname or '').lower()
        ip = self.ip_map.get(host)
        def connection_factory(*args, **kwargs):
            return IPHTTPSConnection(host, ip=ip, timeout=req.timeout, context=self.context)
        return self.do_open(connection_factory, req)


class CustomHTTPHandler(HTTPHandler):
    def __init__(self, ip_map=None):
        self.ip_map = ip_map or {}
        super().__init__()

    def http_open(self, req):
        parsed = urlparse(req.full_url)
        host = (parsed.hostname or '').lower()
        ip = self.ip_map.get(host)
        def connection_factory(*args, **kwargs):
            return IPHTTPConnection(host, ip=ip, timeout=req.timeout)
        return self.do_open(connection_factory, req)


class RedirectFilter(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, hdrs, newurl):
        if not _doh_enabled():
            if 'notice.cuii' in newurl:
                xbmcgui.Dialog().ok("xVAULT Support Information", "Ihr Internetanbieter zensiert ihren Internetzugang!" + '\n' + "Um sich vor der Zensur zu schÃ¼tzen, empfehlen wir euren DNS Server im Router bzw. auf Euren GerÃ¤ten auf Google oder Cloudflare umzustellen - fÃ¼r die Protokolle IPv4 UND IPv6! Anleitungen findet Ihr per Googlesuche z.B. 'Fritzbox DNS Server Ã¤ndern'")  # die neue Funktion 'DNS Sperre umgehen' in xVAULT zu aktivieren oder
                return None
        return HTTPRedirectHandler.redirect_request(self, req, fp, code, msg, hdrs, newurl)

class NoRedirectFilter(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, hdrs, newurl):
        return None

class cRequestHandler:
    doh_cache = {}
    DOH_SERVER = "https://cloudflare-dns.com/dns-query"
    SERIENSTREAM_FALLBACK_IPS = {
        'serienstream.to': '186.2.163.190',
        'www.serienstream.to': '186.2.163.190',
    }

    @staticmethod
    def RandomUA():
        #Random User Agents aktualisiert 08.06.2025
        FF_USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:139.0) Gecko/20100101 Firefox/139.0'
        OPERA_USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36 OPR/119.0.0.0'
        EDGE_USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0'
        CHROME_USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36'
        SAFARI_USER_AGENT = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_7_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.4 Safari/605.1.15'

        _User_Agents = [FF_USER_AGENT, OPERA_USER_AGENT, EDGE_USER_AGENT, CHROME_USER_AGENT, SAFARI_USER_AGENT]
        return choice(_User_Agents)

    def __init__(self, sUrl, caching=True, ignoreErrors=True, compression=True, jspost=False, ssl_verify=False, bypass_dns=False, preserve_url=False, follow_redirects=True):
        self._sUrl = sUrl if preserve_url else self.__cleanupUrl(sUrl)
        self._sRealUrl = ''
        # self._USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:99.0) Gecko/20100101 Firefox/99.0'
        self._USER_AGENT = self.RandomUA()
        self._aParameters = {}
        self._headerEntries = {}
        self._profilePath = profilePath
        self._cachePath = ''
        self._cookiePath = ''
        self._Status = ''
        self._sResponseHeader = ''
        self._ssl_verify = ssl_verify
        self._bypass_dns = bypass_dns
        self.ignoreDiscard(False)
        self.ignoreExpired(False)
        self.caching = caching
        self.ignoreErrors = ignoreErrors
        self.compression = compression
        self.jspost = jspost
        self._follow_redirects = follow_redirects
        self.cacheTime = int(getSetting('cacheTime', 600))
        self.requestTimeout = int(getSetting('requestTimeout', 10))
        self.bypassDNSlock = _doh_enabled()
        self.removeBreakLines(True)
        self.removeNewLines(True)
        self.__setDefaultHeader()
        self.__setCachePath()
        self.__setCookiePath()
        self.isMemoryCacheActive = (getSetting('volatileHtmlCache', 'false') == 'true')
        if self.isMemoryCacheActive:
            self._memCache = cCache()


    def getStatus(self):
        return self._Status

    def removeNewLines(self, bRemoveNewLines):
        self.__bRemoveNewLines = bRemoveNewLines

    def removeBreakLines(self, bRemoveBreakLines):
        self.__bRemoveBreakLines = bRemoveBreakLines

    def addHeaderEntry(self, sHeaderKey, sHeaderValue):
        self._headerEntries[sHeaderKey] = sHeaderValue

    def getHeaderEntry(self, sHeaderKey):
        if sHeaderKey in self._headerEntries:
            return self._headerEntries[sHeaderKey]

    def addParameters(self, key, value, Quote=False):
        self._aParameters[key] = value if not Quote else quote(str(value))

    def getResponseHeader(self):
        return self._sResponseHeader

    def getRealUrl(self):
        return self._sRealUrl

    def getRequestUri(self):
        return self._sUrl + '?' + urlencode(self._aParameters)

    def __setDefaultHeader(self):
        self.addHeaderEntry('User-Agent', self._USER_AGENT)
        self.addHeaderEntry('Accept-Language', 'de,en-US;q=0.7,en;q=0.3')
        self.addHeaderEntry('Accept', 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8')
        if self.compression:
            self.addHeaderEntry('Accept-Encoding', 'gzip, deflate')
        self.addHeaderEntry('Connection', 'keep-alive')
        self.addHeaderEntry('Keep-Alive', 'timeout=5')

    @staticmethod
    def __getDefaultHandler(ssl_verify, ip_map=None):
        if ip_map:
            return [CustomHTTPHandler(ip_map=ip_map), CustomSecureHTTPSHandler(ip_map=ip_map, verify=ssl_verify)]
        return [HTTPSHandler(context=_tls_context(ssl_verify))]

    @staticmethod
    def __cleanupUrl(url):
        p = urlparse(url)
        if p.query:
            query = urlencode(parse_qsl(p.query, keep_blank_values=True), doseq=True)
            p = p._replace(query=query)
        else:
            path = quote_plus(p.path).replace('%2F', '/').replace('%26', '&').replace('%3D', '=')
            p = p._replace(path=p.path.replace(p.path, path))
        return p.geturl()

    
    def request_bounded(self, timeout=5, budget=12, limit=1024 * 1024, cancelled=lambda: False):
        """Small API replies only: preserve DoH/cookies, never challenge-loop or cache."""
        deadline = time.monotonic() + budget
        def check():
            if cancelled() or time.monotonic() >= deadline:
                raise TimeoutError('bounded request cancelled or expired')
        check()
        ip_override = self.__getDnsOverride()
        check()
        jar = LWPCookieJar(filename=self._cookiePath)
        try:
            jar.load(ignore_discard=False, ignore_expires=False)
        except (OSError, ValueError):
            pass
        opener = self.__getOpener(ip_override, jar)
        req = Request(self._sUrl)
        for key, value in self._headerEntries.items():
            req.add_header(key, value)
        req.add_header('Accept-Encoding', 'identity')
        try:
            response = opener.open(req, timeout=min(timeout, max(0.1, deadline - time.monotonic())))
        except HTTPError as exc:
            exc.close()
            raise
        with response:
            check()
            chunks, size = [], 0
            while True:
                check()
                # read1 returns available data rather than waiting to fill a large buffer.
                block = response.read1(16384) if hasattr(response, 'read1') else response.read(1)
                if not block:
                    break
                size += len(block)
                if size > limit:
                    raise ValueError('bounded response too large')
                chunks.append(block)
            check()
            self._Status, self._sRealUrl = response.getcode(), response.geturl()
            self._sResponseHeader = response.info()
            return b''.join(chunks).decode('utf-8', 'replace')

    def request(self):
        deadline = getattr(_request_budget, 'deadline', None)
        if deadline is not None:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError('Background request budget exhausted')
            return self.request_bounded(timeout=min(3, remaining), budget=remaining)
        if self.caching and self.cacheTime > 0:
            if self.isMemoryCacheActive:
                sContent = self.__readVolatileCache(self.getRequestUri(), self.cacheTime)
            else:
                sContent = self.__readPersistentCache(self.getRequestUri())
            if sContent:
                self._Status = '200'
                return sContent
            #-------- kasi ------------
            else:
                if self.isMemoryCacheActive:
                    sContent = self.__readPersistentCache(self.getRequestUri())
                    if sContent:
                        self._Status = '200'
                        self.__writeVolatileCache(self.getRequestUri(), sContent)
                        return sContent

        ip_override = self.__getDnsOverride()

        cookieJar = LWPCookieJar(filename=self._cookiePath)
        try:
            cookieJar.load(ignore_discard=self.__bIgnoreDiscard, ignore_expires=self.__bIgnoreExpired)
        except Exception as e:
            logger.debug(e)
        cookie_state = cookieJar.as_lwp_str(self.__bIgnoreDiscard, self.__bIgnoreExpired)
        opener = self.__getOpener(ip_override, cookieJar)

        sParameters = json.dumps(self._aParameters).encode() if self.jspost else urlencode(self._aParameters, True).encode()
        oRequest = Request(self._sUrl, sParameters if len(sParameters) > 0 else None)

        for key, value in self._headerEntries.items():
            oRequest.add_header(key, value)
        if self.jspost:
            oRequest.add_header('Content-Type', 'application/json')
        
        try:
            try:
                oResponse = opener.open(oRequest, timeout=self.requestTimeout)
            except (HTTPError, URLError, HTTPException) as e:
                fallback_ip = self.__getSerienstreamFallbackIp(ip_override)
                if fallback_ip:
                    if isinstance(e, HTTPError):
                        e.close()
                    logger.info(' -> [requestHandler]: DoH request failed for %s, retry with SerienStream fallback IP %s: %s' % (self._sUrl, fallback_ip, str(e)))
                    opener = self.__getOpener(fallback_ip, cookieJar)
                    oResponse = opener.open(oRequest, timeout=self.requestTimeout)
                else:
                    raise
        except HTTPError as e:
            with e:
                if 300 <= int(getattr(e, 'code', 0) or 0) < 400 and not self._follow_redirects:
                    self._Status = str(e.code)
                    self._sResponseHeader = e.headers
                    self._sRealUrl = self._sUrl
                    try:
                        data = e.fp.read() if e.fp else b''
                        sContent = data.decode('utf-8', 'replace') if isinstance(data, bytes) else str(data or '')
                    except Exception:
                        sContent = ''
                    try:
                        if cookieJar.as_lwp_str(self.__bIgnoreDiscard, self.__bIgnoreExpired) != cookie_state:
                            self.__saveCookieJar(cookieJar)
                    except Exception as save_error:
                        logger.error(' -> [requestHandler]: Failed save cookie: %s' % save_error)
                    return sContent
                if e.code >= 400:
                    self._Status = str(e.code)
                    data = e.fp.read()
                    if 'DDOS-GUARD' in str(data):
                        opener = build_opener(HTTPCookieProcessor(cookieJar))
                        opener.addheaders = [('User-agent', self._USER_AGENT), ('Referer', self._sUrl)]
                        with opener.open('https://check.ddos-guard.net/check.js', timeout=self.requestTimeout) as response:
                            content = response.read().decode('utf-8', 'replace')
                        url2 = re.findall("Image.*?'([^']+)'; new", content)
                        url3 = urlparse(self._sUrl)
                        url3 = '%s://%s/%s' % (url3.scheme, url3.netloc, url2[0])
                        opener = build_opener(HTTPCookieProcessor(cookieJar))
                        opener.addheaders = [('User-agent', self._USER_AGENT), ('Referer', self._sUrl)]
                        with opener.open(url3, timeout=self.requestTimeout) as response:
                            response.read()
                        opener = build_opener(HTTPCookieProcessor(cookieJar))
                        opener.addheaders = [('User-agent', self._USER_AGENT), ('Referer', self._sUrl)]
                        oResponse = opener.open(self._sUrl, sParameters or None, timeout=self.requestTimeout)
                        if not oResponse:
                            if not self.ignoreErrors:
                                logger.error(' -> [requestHandler]: Failed DDOS-GUARD active: ' + self._sUrl)
                            return 'DDOS GUARD SCHUTZ'
                    elif 'cloudflare' in str(e.headers):
                        if not self.ignoreErrors:
                            value = ('!!! CLOUDFLARE-SCHUTZ AKTIV !!! Weitere Informationen: ' + str(e.__class__.__name__) + ' : ' + str(e), str(traceback.format_exc().splitlines()[-3].split('addons')[-1]))
                            xbmcgui.Dialog().ok('xVAULT', str(value))  # Error
                            logger.error(' -> [requestHandler]: Failed Cloudflare active: ' + self._sUrl)
                        return 'CLOUDFLARE-SCHUTZ AKTIV' # Meldung geht als "e.doc" in die exception nach default.py
                    else:
                        if not self.ignoreErrors:
                            xbmcgui.Dialog().ok('xVAULT', "Fehler beim Abrufen der Url:" + ' {0} {1}'.format(self._sUrl, str(e)))
                            logger.error(' -> [requestHandler]: HTTPError ' + str(e) + ' Url: ' + self._sUrl)
                        return 'SEITE NICHT ERREICHBAR'
                else:
                    if not self.ignoreErrors:
                        xbmcgui.Dialog().ok('xVAULT', "Fehler beim Abrufen der Url:" + ' {0} {1}'.format(self._sUrl, str(e)))
                        logger.error(' -> [requestHandler]: HTTPError ' + str(e) + ' Url: ' + self._sUrl)
                    return 'SEITE NICHT ERREICHBAR'
        except URLError as e:
            if not self.ignoreErrors:
                xbmcgui.Dialog().ok('xVAULT', str(e.reason))
                logger.error(' -> [requestHandler]: URLError ' + str(e.reason) + ' Url: ' + self._sUrl)
            return 'URL FEHLER'
        except HTTPException as e:
            if not self.ignoreErrors:
                xbmcgui.Dialog().ok('xVAULT', str(e))
                logger.error(' -> [requestHandler]: HTTPException ' + str(e) + ' Url: ' + self._sUrl)
            return 'TIMEOUT'

        with oResponse:
            self._sResponseHeader = oResponse.info()

            content_encoding = self._sResponseHeader.get('Content-Encoding', '').lower()
            if content_encoding:
                raw_content = oResponse.read()
                if content_encoding == 'gzip':
                    decompressed = zlib.decompress(raw_content, wbits=zlib.MAX_WBITS | 16)
                elif content_encoding == 'deflate':
                    decompressed = zlib.decompress(raw_content, wbits=-zlib.MAX_WBITS)
                else:
                    decompressed = raw_content
                sContent = decompressed.decode('utf-8', 'replace')
            else:
                sContent = oResponse.read().decode('utf-8', 'replace')

            self._sRealUrl = oResponse.geturl()
            self._Status = oResponse.getcode() if self._sUrl == self._sRealUrl else '301'

        if 'lazingfast' in sContent:
            bf = cBF().resolve(self._sUrl, sContent, cookieJar, self._USER_AGENT, sParameters, self.requestTimeout)
            if bf:
                sContent = bf
            else:
                logger.error(' -> [requestHandler]: Failed Blazingfast active: ' + self._sUrl)

        try:
            if cookieJar.as_lwp_str(self.__bIgnoreDiscard, self.__bIgnoreExpired) != cookie_state:
                self.__saveCookieJar(cookieJar)
        except Exception as e:
            logger.error(' -> [requestHandler]: Failed save cookie: %s' % e)

        if self.__bRemoveNewLines:
            sContent = sContent.replace('\n', '').replace('\r\t', '')
        if self.__bRemoveBreakLines:
            sContent = sContent.replace('&nbsp;', '')

        if self.caching and self.cacheTime > 0:
            if self.isMemoryCacheActive:
                self.__writeVolatileCache(self.getRequestUri(), sContent)
                self.__writePersistentCache(self.getRequestUri(), sContent) # kasi
            else:
                self.__writePersistentCache(self.getRequestUri(), sContent)

        return sContent

    def __setCookiePath(self):
        cookieFile = os.path.join(self._profilePath, 'cookies')
        if 'dummy' not in self._sUrl:
            host = urlparse(self._sUrl).netloc.rsplit('@', 1)[-1]
            filename = re.sub(r'[^A-Za-z0-9_-]', '_', host) + '.txt'
            self._cookiePath = os.path.join(cookieFile, filename)

    def __saveCookieJar(self, cookie_jar):
        if not self._cookiePath:
            return
        folder = os.path.dirname(self._cookiePath)
        os.makedirs(folder, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as handle:
            temporary = handle.name
        try:
            cookie_jar.save(temporary, self.__bIgnoreDiscard, self.__bIgnoreExpired)
            os.replace(temporary, self._cookiePath)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    def getCookie(self, sCookieName, sDomain=''):
        cookieJar = LWPCookieJar()
        try:
            cookieJar.load(self._cookiePath, self.__bIgnoreDiscard, self.__bIgnoreExpired)
        except Exception as e:
            logger.error(e)
        for entry in cookieJar:
            if entry.name == sCookieName:
                if sDomain == '':
                    return entry
                elif entry.domain == sDomain:
                    return entry
        return False

    def setCookie(self, oCookie):
        cookieJar = LWPCookieJar()
        try:
            cookieJar.load(self._cookiePath, self.__bIgnoreDiscard, self.__bIgnoreExpired)
        except OSError:
            pass
        try:
            cookieJar.set_cookie(oCookie)
            self.__saveCookieJar(cookieJar)
        except OSError as e:
            logger.error(e)

    def ignoreDiscard(self, bIgnoreDiscard):
        self.__bIgnoreDiscard = bIgnoreDiscard

    def ignoreExpired(self, bIgnoreExpired):
        self.__bIgnoreExpired = bIgnoreExpired

    def __getDnsOverride(self):
        if not (self.bypassDNSlock or self._bypass_dns):
            return None

        parsed_url = urlparse(self._sUrl)
        hostname = (parsed_url.hostname or '').lower()
        if not self.__isDohCandidate(hostname):
            return None

        ip_address = self.__doh_request(self._sUrl)
        if ip_address:
            return ip_address

        fallback_ip = self.SERIENSTREAM_FALLBACK_IPS.get(hostname)
        if fallback_ip:
            logger.info(' -> [requestHandler]: Cloudflare DoH ohne verwertbare Antwort fuer %s, nutze SerienStream-Fallback-IP %s' % (hostname, fallback_ip))
            return fallback_ip

        return None

    def __getOpener(self, ip_override, cookieJar):
        # urllib closes each HTTP connection after the request. Reusing the
        # opener would retain another request's CookieJar without pooling sockets.
        handlers = self.__getDefaultHandler(self._ssl_verify, self.__buildIpMap(ip_override))
        handlers.extend((HTTPCookieProcessor(cookieJar),
                         RedirectFilter() if self._follow_redirects else NoRedirectFilter()))
        return build_opener(*handlers)

    def __buildIpMap(self, ip_override):
        hostname = (urlparse(self._sUrl).hostname or '').lower()
        return {hostname: ip_override} if hostname and ip_override else None

    def __getSerienstreamFallbackIp(self, current_ip):
        if not (self.bypassDNSlock or self._bypass_dns):
            return None
        hostname = (urlparse(self._sUrl).hostname or '').lower()
        fallback_ip = self.SERIENSTREAM_FALLBACK_IPS.get(hostname)
        if fallback_ip and current_ip and current_ip != fallback_ip:
            return fallback_ip
        return None

    @staticmethod
    def __isDohCandidate(hostname):
        if not hostname or hostname in ('localhost',):
            return False
        try:
            ipaddress.ip_address(hostname)
            return False
        except ValueError:
            return True

    def __doh_request(self, url, doh_server=None):
        parsed_url = urlparse(url)
        hostname = (parsed_url.hostname or '').lower()
        doh_server = doh_server or self.DOH_SERVER
        key = hostname

        cached = self.doh_cache.get(key)
        if cached and cached[1] > time.time():
            return cached[0]

        if self.isMemoryCacheActive and self.cacheTime > 0:
            ip_address = self.__readVolatileCache('doh_request_' + hostname, self.cacheTime)
            if ip_address:
                return ip_address

        params = urlencode({"name": hostname, "type": "A"})
        doh_url = f"{doh_server}?{params}"
        req = Request(doh_url)
        req.add_header("Accept", "application/dns-json")

        try:
            with urlopen(req, timeout=5, context=_tls_context(True)) as response:
                response_text = response.read().decode("utf-8", "replace")
            dns_response = json.loads(response_text)
            if "Answer" not in dns_response:
                raise Exception("Invalid DNS response")
            answers = dns_response.get("Answer") or []
            ip_address = None
            ttl = self.cacheTime if self.cacheTime > 0 else 600
            for answer in answers:
                if answer.get("type") != 1:
                    continue
                candidate = answer.get("data")
                try:
                    ipaddress.ip_address(candidate)
                except Exception:
                    continue
                ip_address = candidate
                ttl = int(answer.get("TTL") or ttl)
                break
            if not ip_address:
                raise Exception("No A record in DNS response")
            ttl = max(60, min(ttl, 3600))
            self.doh_cache[key] = (ip_address, time.time() + ttl)
            if self.isMemoryCacheActive and self.cacheTime > 0:
                self.__writeVolatileCache('doh_request_' + hostname, ip_address)

            logger.info(' -> [requestHandler]: Cloudflare DoH %s -> %s' % (hostname, ip_address))

            return ip_address
        except Exception as e:
            logger.error(' -> [requestHandler]: Cloudflare DoH failed for %s: %s' % (hostname, e))
            return None

    def __setCachePath(self):
        cache = os.path.join(self._profilePath, 'htmlcache')
        self._cachePath = cache

    def __readPersistentCache(self, url):
        h = hashlib.md5(url.encode('utf8')).hexdigest()
        cacheFile = os.path.join(self._cachePath, h)
        fileAge = self.getFileAge(cacheFile)
        if 0 < fileAge < self.cacheTime:
            try:
                with open(cacheFile, 'rb') as f:
                    content = f.read().decode('utf-8')
            except (OSError, UnicodeError):
                logger.warning(' -> [requestHandler]: Could not read Cache')
                return None
            if content:
                logger.info(' -> [requestHandler]: read html for %s from cache' % url)
                return content
        return None

    def __writePersistentCache(self, url, content):
        temporary = None
        try:
            h = hashlib.md5(url.encode('utf8')).hexdigest()
            os.makedirs(self._cachePath, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=self._cachePath, delete=False) as f:
                temporary = f.name
                f.write(content.encode('utf-8'))
            os.replace(temporary, os.path.join(self._cachePath, h))
            temporary = None
        except OSError:
            logger.warning(' -> [requestHandler]: Could not write Cache')
        finally:
            if temporary:
                try:
                    os.unlink(temporary)
                except OSError:
                    pass

    def __writeVolatileCache(self, url, content):
        self._memCache.set(hashlib.md5(url.encode('utf8')).hexdigest(), content)

    def __readVolatileCache(self, url, cache_time):
        entry = self._memCache.get(hashlib.md5(url.encode('utf8')).hexdigest(), cache_time)
        if entry:
            logger.info(' -> [requestHandler]: read html for %s from cache' % url)
        return entry

    @staticmethod
    def getFileAge(cacheFile):
        try:
            return time.time() - os.stat(cacheFile).st_mtime
        except Exception:
            return 0

    def clearCache(self):
        # clear volatile cache
        if self.isMemoryCacheActive:
            self._memCache.clear()

        # clear persistent cache
        if os.path.isdir(self._cachePath):
            for filename in os.listdir(self._cachePath):
                if re.fullmatch(r'[0-9a-f]{32}', filename):
                    try:
                        os.remove(os.path.join(self._cachePath, filename))
                    except FileNotFoundError:
                        pass
            xbmcgui.Dialog().notification('xVAULT', "HTML Cache Ordner wurde bereinigt", xbmcgui.NOTIFICATION_INFO, 100, False)


class cBF:
    def resolve(self, url, html, cookie_jar, user_agent, sParameters, timeout):
        page = urlparse(url).scheme + '://' + urlparse(url).netloc
        j = re.compile(r'<script[^>]src="([^"]+)').findall(html)
        if j:
            opener = build_opener(HTTPCookieProcessor(cookie_jar))
            opener.addheaders = [('User-agent', user_agent), ('Referer', url)]
            with opener.open(page + j[0], timeout=timeout):
                pass
        a = re.compile(r'xhr\.open\("GET","([^,]+)",').findall(html)
        if a:
            import random
            aespage = page + a[0].replace('" + ww +"', str(random.randint(700, 1500)))
            opener = build_opener(HTTPCookieProcessor(cookie_jar))
            opener.addheaders = [('User-agent', user_agent), ('Referer', url)]
            with opener.open(aespage, timeout=timeout) as response:
                html = response.read().decode('utf-8', 'replace')
            cval = self.aes_decode(html)
            cdata = re.compile(r'cookie="([^="]+).*?domain[^>]=([^;]+)').findall(html)
            if cval and cdata:
                c = Cookie(version=0, name=cdata[0][0], value=cval, port=None, port_specified=False, domain=cdata[0][1], domain_specified=True, domain_initial_dot=False, path="/", path_specified=True, secure=False, expires=time.time() + 21600, discard=False, comment=None, comment_url=None, rest={})
                cookie_jar.set_cookie(c)
                opener = build_opener(HTTPCookieProcessor(cookie_jar))
                opener.addheaders = [('User-agent', user_agent), ('Referer', url)]
                with opener.open(url, sParameters or None, timeout=timeout) as response:
                    return response.read().decode('utf-8', 'replace')

    @staticmethod
    def aes_decode(html):
        try:
            import pyaes
            keys = re.compile(r'toNumbers\("([^"]+)"').findall(html)
            if keys:
                from binascii import hexlify, unhexlify
                msg = unhexlify(keys[2])
                key = unhexlify(keys[0])
                iv = unhexlify(keys[1])
                decrypter = pyaes.Decrypter(pyaes.AESModeOfOperationCBC(key, iv))
                plain_text = decrypter.feed(msg)
                plain_text += decrypter.feed()
                return hexlify(plain_text).decode()
        except Exception as e:
            logger.error(e)


class cCache(object):
    _win = None
    def __init__(self):
        # see https://kodi.wiki/view/Window_IDs
        # use WINDOW_SCREEN_CALIBRATION to store all data
        self._win = xbmcgui.Window(10011)

    def __del__(self):
        del self._win

    def get(self, key, cache_time):
        cachedata = self._win.getProperty(key)

        if cachedata:
            try:
                cachedata = ast.literal_eval(cachedata)
            except (ValueError, SyntaxError):
                self._win.clearProperty(key)
                return None
            if time.time() - cachedata[0] < cache_time:
                return cachedata[1]
            else:
                self._win.clearProperty(key)

        return None

    def set(self, key, data):
        self._win.setProperty(key, repr((time.time(), data)))

    def clear(self):
        self._win.clearProperties()
