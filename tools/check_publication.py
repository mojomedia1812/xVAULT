"""Read-only public delivery checks; DEB content is reviewed in the internal browser.

--public-only diagnoses an existing deployment and never declares a publication
complete. Full completion additionally requires the build's documentation review
and an explicit record of re-opening the saved DEB contribution.
"""
import argparse
import datetime
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools import release_documentation as documentation
from resources.lib import release_security as security

BASE = security.BASE_URL
DEB = 'https://www.digital-eliteboard.com/resources/xvault.8856/'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fetch(url):
    request = Request(url+('&' if '?' in url else '?')+
                      'publication-check='+str(time.time_ns()),
                      headers={'User-Agent': 'xVAULT-publication-check/1', 'Cache-Control': 'no-cache'})
    with urlopen(request, timeout=30) as response:
        require(response.status == 200, 'HTTP-Fehler: '+url)
        expected, actual = urlsplit(url), urlsplit(response.geturl())
        require((actual.scheme, actual.netloc, actual.path) == (expected.scheme, expected.netloc, expected.path),
                'Unerwartete Weiterleitung: '+url)
        data = response.read(64*1024*1024+1)
        require(len(data) <= 64*1024*1024, 'Antwort zu groß: '+url)
        return data


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()


def verify_package(data, release, envelope):
    require(len(data) == release['size'] and hashlib.sha256(data).hexdigest() == release['sha256'],
            'Paketgröße/SHA-256 stimmt nicht: '+release['version'])
    payload = security.verify_envelope(envelope)
    files = security.validate_integrity_payload(payload)
    for field in ('addon_id', 'version', 'channel', 'build_id', 'tree_sha256'):
        require(payload[field] == release[field], 'Paket und Feed widersprechen sich: '+field)
    with ZipFile(BytesIO(data)) as archive:
        prefix = security.ADDON_ID+'/'
        expected = {prefix+name for name in (*files, security.INTEGRITY_FILE)}
        require(set(archive.namelist()) == expected and len(archive.namelist()) == len(expected),
                'Paketdateimenge stimmt nicht')
        require(json.loads(archive.read(prefix+security.INTEGRITY_FILE)) == envelope,
                'Eingebettete Signatur weicht vom Katalog ab')
        for name, digest in files.items():
            require(hashlib.sha256(archive.read(prefix+name)).hexdigest() == digest,
                    'Dateihash stimmt nicht: '+name)
        addon = ET.fromstring(archive.read(prefix+'addon.xml'))
        require(addon.get('version') == release['version'] and addon.get('id') == security.ADDON_ID,
                'Falsche Paketidentität')


def check(root=ROOT, version=None, public_only=False, deb_url='', deb_reviewed=False, deb_note='', published_commit=None):
    root = Path(root)
    version = version or documentation.source_version(root)
    selected = documentation.channel(version)
    if not public_only:
        require(deb_reviewed and deb_note.strip(), 'DEB-Abschlussprüfung im internen Browser fehlt')
        require(re.fullmatch(re.escape(DEB)+r'(?:updates/?#resource-update-\d+|update/\d+/?(?:#resource-update-\d+)?)', deb_url),
                'DEB-Direktlink zum gespeicherten Ressourcenupdate fehlt/ist ungültig')
        require(version == documentation.source_version(root), 'Prüfvermerk gehört zu einer anderen Quellversion')
        documentation.check(root, require_review=True)
        require(not git(root, 'status', '--porcelain', '--untracked-files=no'), 'Nicht committete Veröffentlichungsänderungen')
    else:
        documentation.check(root)
    review_commit = git(root, 'rev-parse', 'HEAD')
    commit = published_commit or review_commit
    require(re.fullmatch('[0-9a-f]{40}', commit), 'Ungültiger Git-Commit')
    checked = []
    reference_url = 'https://api.github.com/repos/mojomedia1812/xVAULT/git/ref/heads/main'
    reference = fetch(reference_url)
    require(json.loads(reference)['object']['sha'] == commit, 'GitHub main entspricht nicht dem geprüften Commit')
    checked.append({'url': reference_url, 'sha256': hashlib.sha256(reference).hexdigest()})
    deployments_url = 'https://api.github.com/repos/mojomedia1812/xVAULT/deployments?environment=github-pages&sha='+commit+'&per_page=5'
    deployments = fetch(deployments_url)
    deployment = next((item for item in json.loads(deployments)
                       if item['sha'] == commit and item['environment'] == 'github-pages'), None)
    require(deployment is not None, 'GitHub-Pages-Deployment für diesen Commit fehlt')
    status_url = 'https://api.github.com/repos/mojomedia1812/xVAULT/deployments/'+str(deployment['id'])+'/statuses'
    statuses = fetch(status_url)
    states = json.loads(statuses)
    require(states and states[0]['state'] == 'success', 'GitHub-Pages-Deployment ist noch nicht erfolgreich abgeschlossen')
    checked.extend({'url': url, 'sha256': hashlib.sha256(data).hexdigest()}
                   for url, data in ((deployments_url, deployments), (status_url, statuses)))

    def equal(name, url=None, text=False):
        url = url or BASE+name.removeprefix('docs/')
        remote = fetch(url)
        local = (root/name).read_bytes()
        normalize = lambda value: value.replace(b'\r\n', b'\n') if text else value
        require(normalize(remote) == normalize(local), 'Öffentlicher Stand weicht ab: '+url)
        checked.append({'url': url, 'sha256': hashlib.sha256(remote).hexdigest()})
        return remote

    readme = equal('README.md', 'https://raw.githubusercontent.com/mojomedia1812/xVAULT/'+commit+'/README.md', text=True)
    page = equal('docs/index.html', BASE, text=True)
    equal('docs/handbuch/index.html', BASE+'handbuch/', text=True)
    releases = {}
    for channel in ('release', 'nightly'):
        feed = security.verify_envelope(json.loads(equal('docs/updates/'+channel+'.json', text=True)))
        require(feed['channel'] == channel, 'Falscher Feed-Kanal')
        release = feed['release']
        require(release is not None, 'Kanal ohne Paket: '+channel)
        require(documentation.channel(release['version']) == channel and release['channel'] == channel,
                'Version und Feed-Kanal widersprechen sich')
        if channel == selected:
            require(release['version'] == version, 'Zielversion ist nicht im öffentlichen Kanal freigegeben')
        releases[channel] = release
        package = 'docs/downloads/plugin.video.xvault-'+release['version']+'.zip'
        integrity = 'docs/updates/versions/'+release['version']+'.json'
        require(release['download_url'] == BASE+package.removeprefix('docs/') and
                release['integrity_url'] == BASE+integrity.removeprefix('docs/'), 'Falsche offizielle Paketadresse')
        data = equal(package)
        checksum = equal(package+'.sha256', text=True).decode('ascii').strip().lower()
        require(checksum == release['sha256'], 'Download-Prüfsumme widerspricht dem Feed')
        verify_package(data, release, json.loads(equal(integrity, text=True)))
        require(('plugin.video.xvault-'+release['version']+'.zip').encode() in readme,
                'README enthält den Kanaldownload nicht')
    require(releases['release']['sha256'].upper().encode() in page, 'Page-Prüfsumme ist veraltet')
    for folder, expected in (('', releases['release']['version']),
                             ('updates/release/', releases['release']['version']),
                             ('updates/nightly/', releases['nightly']['version'])):
        raw = equal('docs/'+folder+'addons.xml', text=True)
        md5 = equal('docs/'+folder+'addons.xml.md5', text=True).decode('ascii').strip().lower()
        require(hashlib.md5(raw).hexdigest() == md5, 'Kodi-XML-Prüfsumme stimmt nicht: '+folder)
        addons = ET.fromstring(raw)
        addon = addons.find("addon[@id='plugin.video.xvault']")
        require(addon is not None and addon.get('version') == expected, 'Falsche Kodi-Kanalversion: '+folder)
    repository = equal('docs/repository.xvault.zip')
    with ZipFile(BytesIO(repository)) as archive:
        require(archive.testzip() is None, 'Repository-ZIP ist beschädigt')
        require(ET.fromstring(archive.read('repository.xvault/addon.xml')).get('id') == 'repository.xvault',
                'Falsches Repository-Paket')
    return {'schema': 1, 'complete': not public_only, 'version': version, 'channel': selected,
            'commit': commit, 'review_commit': review_commit,
            'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'public_checks': checked,
            'deb': None if public_only else {'url': deb_url, 'method': 'internal-browser-attestation',
                                            'note': deb_note.strip()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--version')
    parser.add_argument('--published-commit', help='GitHub-main-Commit; bei Promotion abweichend vom geprüften Release-Worktree')
    parser.add_argument('--public-only', action='store_true')
    parser.add_argument('--deb-url', default='')
    parser.add_argument('--deb-reviewed', action='store_true')
    parser.add_argument('--deb-note', default='')
    args = parser.parse_args()
    try:
        report = check(**vars(args))
        suffix = 'public-check' if args.public_only else 'publication-complete'
        stamp = datetime.datetime.fromisoformat(report['checked_at']).strftime('%Y%m%dT%H%M%S%fZ')
        filename = report['version']+'-'+report['commit'][:12]+'-'+stamp+'-'+suffix+'.json'
        path = args.root/'tools/diagnostics/private'/report['checked_at'][:10]/filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        print(json.dumps({'complete': report['complete'], 'version': report['version'],
                          'public_checks': len(report['public_checks']), 'report': str(path)}, ensure_ascii=False))
    except (ValueError, OSError, KeyError, BadZipFile, ET.ParseError, subprocess.CalledProcessError) as exc:
        parser.exit(1, 'Veröffentlichungsprüfung: '+str(exc)+'\n')


if __name__ == '__main__':
    main()
