"""Send the selected link to pyLoad's legacy API."""

import json
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from xbmc import LOGINFO, log
from resources.lib import control


TIMEOUT = 10


class cPyLoadHandler:
    def sendToPyLoad(self, sPackage, sUrl):
        if self.__sendLinkToCore(sPackage, sUrl):
            control.infoDialog('Link gesendet', heading='PyLoad', icon='INFO')
        else:
            control.infoDialog('Senden fehlgeschlagen', heading='PyLoad', icon='ERROR')

    def __sendLinkToCore(self, package, url):
        host = control.getSetting('pyload_host').strip().rstrip('/')
        port = control.getSetting('pyload_port').strip()
        if not host or not port:
            return False
        if not host.startswith(('http://', 'https://')):
            host = 'http://' + host
        base = '%s:%s/api/' % (host, port)
        credentials = urlencode({'username': control.getSetting('pyload_user'),
                                 'password': control.getSetting('pyload_passwd')}).encode('utf-8')
        login = Request(base + 'login', data=credentials,
                        headers={'Content-Type': 'application/x-www-form-urlencoded'})
        try:
            with urlopen(login, timeout=TIMEOUT) as response:
                session = json.load(response)
            if not isinstance(session, str) or not session or any(c in session for c in '\r\n;'):
                return False
            package = package.translate(str.maketrans('\\/:*?"<>|', '_________'))
            params = urlencode({'name': json.dumps(package, ensure_ascii=False),
                                'links': json.dumps([url], ensure_ascii=False)})
            request = Request(base + 'addPackage?' + params,
                              headers={'Cookie': 'beaker.session.id=' + session})
            with urlopen(request, timeout=TIMEOUT) as response:
                result = json.load(response)
            return type(result) is int and result >= 0
        except HTTPError as exc:
            exc.close()
            error = 'HTTP %d' % exc.code
        except (OSError, ValueError, TypeError) as exc:
            error = type(exc).__name__
        log('xVAULT -> [pyLoadHandler]: Senden fehlgeschlagen (%s)' % error, LOGINFO)
        return False
