"""Maintain release/nightly documentation without rewriting historical content.

No package signing or publication takes place here. Semantic review is explicit:
prepare -> edit/review documentation -> review --content-reviewed -> build.
"""
import argparse
from collections import Counter
import datetime
import hashlib
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DOCS = ('README.md', 'docs/index.html', 'docs/handbuch/index.html')
INVENTORY = 'tools/release_docs_history.json'
REVIEW = 'tools/release_docs_review.json'
VERSION = r'\d{4}\.\d{2}\.\d{2}\.\d+'
MANAGED = {
    'README.md': ('stable-current', 'nightly-current'),
    'docs/index.html': ('nightly-summary', 'nightly-package', 'release-notes',
                        'previous-downloads', 'kodi-listing', 'kodi-listing-style'),
    'docs/handbuch/index.html': ('stable-manual-download', 'stable-manual-scope',
        'nightly-manual-scope', 'stable-manual-filename', 'stable-manual-footer'),
}
REQUIRED = {
    'README.md': ('## Inhalt','## Aktuelle Versionen', '## Installation', '## Kompatibilität',
        '## Nutzung', '## Funktionen', '## Originalstatus und Updatekanäle',
        '## Versionshistorie','## Fehler und Vorschläge melden','## Datenschutz und Statistik',
        '## Mitwirken','## Sicherheit','## Verhaltenskodex','## Lizenz','## Changelog'),
    'docs/index.html': ('versionen', 'installation', 'kompatibilitaet', 'nutzung',
                        'funktionen', 'versionshinweise', 'hilfe'),
    'docs/handbuch/index.html': ('versionen', 'installation', 'kompatibilitaet',
        'ueberblick', 'hauptmenue', 'mein-xvault', 'suche', 'quellen', 'wiedergabe',
        'favoriten-sync', 'trakt', 'radio', 'livetv', 'downloads', 'updates',
        'einstellungen', 'werkzeuge', 'fehlerhilfe', 'datenschutz', 'historische-hinweise'),
}


class DocumentationError(ValueError):
    pass


def key(version):
    return tuple(map(int, version.split('.')))


def channel(version):
    if not re.fullmatch(VERSION, version) or key(version)[-1] < 1:
        raise DocumentationError('Ungültige Release-/Nightly-Version: '+str(version))
    try:
        datetime.date(*key(version)[:3])
    except ValueError as exc:
        raise DocumentationError('Ungültiges Versionsdatum') from exc
    return 'release' if key(version)[-1] == 1 else 'nightly'


def read(root, name):
    return (Path(root) / name).read_text(encoding='utf-8')


def write(root, name, value):
    path = Path(root) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding='utf-8', newline='\n')


def marked(text, name):
    for boundary in ('start', 'end'):
        if text.count('<!-- '+name+':'+boundary+' -->') != 1:
            raise DocumentationError('Dokumentationsmarker fehlt oder ist doppelt: '+name)
    pattern = r'<!-- ' + re.escape(name) + r':start -->(.*?)<!-- ' + re.escape(name) + r':end -->'
    match = re.search(pattern, text, re.S)
    if not match:
        raise DocumentationError('Dokumentationsmarker fehlt: ' + name)
    return match


def set_marked(text, name, value):
    match = marked(text, name)
    return text[:match.start(1)] + '\n' + value.strip() + '\n' + text[match.end(1):]


def check_markers(documents):
    for name, markers in MANAGED.items():
        for marker in markers:
            marked(documents[name], marker)


def section(text, identifier):
    match = re.search(r'<section\b(?=[^>]*\bid="' + re.escape(identifier) + r'")[^>]*>.*?</section>', text, re.S)
    if not match:
        raise DocumentationError('Kapitel fehlt: ' + identifier)
    return match


def one_sub(text, pattern, replacement):
    text, count = re.subn(pattern, replacement, text, count=1, flags=re.S)
    if count != 1:
        raise DocumentationError('Erwartetes Versionsfeld fehlt: ' + pattern)
    return text


def feed_version(root, channel):
    data = json.loads(read(root, 'docs/updates/' + channel + '.json'))
    return (data.get('payload', {}).get('release') or {}).get('version', '')


def source_version(root):
    return ET.parse(Path(root) / 'addon.xml').getroot().get('version')


def notes(root, version):
    chunks = re.split(r'^xVAULT\s+(' + VERSION + r')(?:\s*\([^\n]*\))?\s*$', read(root, 'CHANGELOG.txt'), flags=re.M)
    for index in range(1, len(chunks), 2):
        if chunks[index] == version:
            result = [line[2:].strip() for line in chunks[index + 1].splitlines() if line.startswith('- ')]
            if result:
                return result
    raise DocumentationError('Changelog-Eintrag fehlt: ' + version)


def _readme_entries(text):
    result = {}
    for match in re.finditer(r'^#### (Release|Nightly) (' + VERSION + r')\s*\n(.*?)(?=^#{1,4} |\Z)', text, re.M | re.S):
        result[match[1] + ' ' + match[2]] = match[3].strip()
    return result


def _cards(text):
    return list(re.finditer(r'<section\b(?=[^>]*\bid="version-(' + VERSION.replace(r'\.', '-') + r')")[^>]*>.*?</section>', text, re.S))


class Content(HTMLParser):
    def __init__(self):
        super().__init__()
        self.chunks, self.links, self.ids, self.events = [], [], [], []

    def handle_data(self, data):
        value = ' '.join(data.split())
        if value:
            self.chunks.append(value)
            self.events.append(('text',value))

    def handle_starttag(self, tag, attrs):
        self.events.append(('tag',tag,sorted(attrs)))
        attrs = dict(attrs)
        if attrs.get('href'):
            self.links.append(attrs['href'])
        if attrs.get('id'):
            self.ids.append(attrs['id'])

    def handle_endtag(self,tag):
        self.events.append(('end',tag))


def snapshot(block, markdown=False):
    if markdown:
        chunks = [' '.join(p.split()) for p in block.split('\n\n') if p.strip()]
        links = re.findall(r'\]\(([^)]+)\)', block)
    else:
        parsed = Content(); parsed.feed(block)
        chunks, links = parsed.chunks, parsed.links
    return {'text': dict(Counter(hashlib.sha256(c.encode()).hexdigest() for c in chunks)),
            'links': dict(Counter(links))}


def histories(documents):
    result = {}
    for name, block in _readme_entries(documents['README.md']).items():
        result['readme:' + name] = snapshot(block, markdown=True)
    for match in _cards(documents['docs/index.html']):
        result['page:' + match[1]] = snapshot(match[0])
    manual = documents['docs/handbuch/index.html']
    for match in re.finditer(r'<details\b(?=[^>]*class="legacy-note")[^>]*>.*?</details>', manual, re.S):
        title = re.search(r'<summary>(.*?)</summary>', match[0], re.S)
        if not title:
            raise DocumentationError('Historischer Hinweis ohne Titel')
        name = hashlib.sha256(title[1].encode()).hexdigest()
        result['manual:' + name] = snapshot(match[0])
    return result


def assert_history(root, documents):
    path = Path(root) / INVENTORY
    if not path.exists():
        raise DocumentationError('Historieninventar fehlt')
    current = histories(documents)
    for name, old in json.loads(path.read_text(encoding='utf-8'))['entries'].items():
        if name not in current:
            raise DocumentationError('Historischer Inhalt fehlt: ' + name)
        for field in ('text', 'links'):
            if Counter(old[field]) - Counter(current[name][field]):
                raise DocumentationError('Historischer Inhalt verändert/gekürzt: ' + name)


def record_history(root, initialize=False):
    documents = {p: read(root, p) for p in DOCS}
    if not initialize:
        assert_history(root, documents)
    write(root, INVENTORY, json.dumps({'schema': 1, 'entries': histories(documents)}, indent=2, ensure_ascii=False) + '\n')


def _insert_readme(text, version, bullets):
    label = 'Release' if channel(version)=='release' else 'Nightly'
    if label+' '+version in _readme_entries(text):
        return text  # Existing prose/test evidence is immutable; never regenerate it.
    block = '#### '+label+' '+version+'\n\n'+'\n\n'.join('- '+b for b in bullets)+'\n\n'
    history = re.search(r'^## Versionshistorie\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    if not history:
        raise DocumentationError('README-Versionshistorie fehlt')
    body = history[1]
    headings = list(re.finditer(r'^#### (?:Release|Nightly) (' + VERSION + r')', body, re.M))
    months = {'01':'Januar','02':'Februar','03':'März','04':'April','05':'Mai','06':'Juni',
              '07':'Juli','08':'August','09':'September','10':'Oktober','11':'November','12':'Dezember'}
    month = '### ' + months[version[5:7]] + ' ' + version[:4]
    target = next((h for h in headings if key(h[1]) < key(version)), None)
    if month not in body:
        if target:
            offset = body.rfind('### ', 0, target.start())
        else:
            offset = len(body)
        body = body[:offset] + month + '\n\n' + block + body[offset:]
    else:
        # Insert within this month, including releases older than a newer nightly.
        start = body.index(month) + len(month)
        end = body.find('\n### ', start)
        end = len(body) if end < 0 else end
        target = next((h for h in headings if start <= h.start() < end and key(h[1]) < key(version)), None)
        offset = target.start() if target else end
        body = body[:offset].rstrip() + '\n\n' + block + body[offset:].lstrip('\n')
    return text[:history.start(1)] + body + text[history.end(1):]


def _public_bullets(bullets):
    return [b.replace('KodiBox-, Versions- und Supportstatus sichtbar.', 'Versions- und Supportstatus sichtbar.') for b in bullets]


def update_history(text, version, bullets):
    cards = _cards(text)
    if not cards:
        raise DocumentationError('Strukturierte Page-Versionshistorie fehlt')
    if any(m[1].replace('-', '.') == version for m in cards):
        return text
    selected=channel(version)
    label='Release' if selected=='release' else 'Nightly'
    kicker='Neu in '+version if selected=='release' else 'Nightly '+version
    date = version[:10].replace('.', '-')
    block = ('    <section id="version-%s" class="panel update-panel">\n'
        '      <div class="version-meta"><span class="channel-badge %s">%s</span><time datetime="%s">%s</time></div>\n'
        '      <p class="section-kicker">%s</p>\n'
        '      <h3>Änderungen im Überblick</h3>\n      <ul class="update-list">\n%s\n      </ul>\n%s    </section>' %
        (version.replace('.', '-'), selected, label, date, '.'.join(reversed(version[:10].split('.'))), kicker,
         '\n'.join('        <li>' + html.escape(b) + '</li>' for b in _public_bullets(bullets)),
         ('      <p><a class="plain-link" href="downloads/plugin.video.xvault-%s.zip" download data-umami-event="Nightly ZIP heruntergeladen">Nightly %s herunterladen</a> · <a class="plain-link" href="downloads/plugin.video.xvault-%s.zip.sha256">SHA-256</a></p>\n' % (version,version,version)) if selected=='nightly' else ''))
    blocks = [(m[1].replace('-', '.'), m[0]) for m in cards] + [(version, block)]
    blocks.sort(key=lambda item:key(item[0]), reverse=True)
    # Keep the header/navigation outside the managed cards; retain every old card.
    clean = re.sub(r'\s*<!-- release-notes:(?:start|end) -->', '', text)
    cards = _cards(clean)
    return (clean[:cards[0].start()] + '<!-- release-notes:start -->\n' +
            '\n\n'.join(b for _, b in blocks) + '\n    <!-- release-notes:end -->' + clean[cards[-1].end():])


def prepare(root=ROOT, version=None, package=None):
    """Idempotent channel update. Validate in memory before any document writes."""
    root = Path(root); version = version or source_version(root)
    selected=channel(version)
    if version != source_version(root):
        raise DocumentationError('Zielversion widerspricht addon.xml')
    documents = {p: read(root, p) for p in DOCS}
    check_markers(documents)
    assert_history(root, documents)
    bullets = notes(root, version)
    if selected=='nightly':
        return prepare_nightly(root,version,bullets,documents,package)
    readme = documents['README.md']
    readme = set_marked(readme, 'stable-current', 'Aktueller Release-Stand: `%s` (`plugin.video.xvault-%s.zip`)' % (version, version))
    readme = one_sub(readme, r'\[Release herunterladen\]\(https://xvault\.repowork\.de/downloads/plugin\.video\.xvault-[^)]+\)',
                     '[Release herunterladen](https://xvault.repowork.de/downloads/plugin.video.xvault-%s.zip)' % version)
    documents['README.md'] = _insert_readme(readme, version, bullets)
    page = update_history(documents['docs/index.html'], version, bullets)
    hero = section(page, 'versionen')
    value = one_sub(hero[0], r'(<div class="release">\s*<span>Aktuelle Version</span>\s*<strong>).*?(</strong>)', lambda m:m[1]+version+m[2])
    value = one_sub(value, r'(<a class="download" href=")downloads/[^"\n]+', lambda m:m[1]+'downloads/plugin.video.xvault-%s.zip' % version)
    if package:
        package = Path(package)
        size = '%.1f MB' % (package.stat().st_size / 1024**2)
        value = one_sub(value, r'(ZIP-Datei · ).*?(</p>)', lambda m:m[1]+size.replace('.', ',')+m[2])
    page = page[:hero.start()] + value + page[hero.end():]
    footer = re.search(r'<footer>.*?</footer>', page, re.S)
    if not footer:
        raise DocumentationError('Page-Footer fehlt')
    value = one_sub(footer[0], r'(<span>Version ).*?(</span>)', lambda m:m[1]+version+m[2])
    page = page[:footer.start()] + value + page[footer.end():]
    checksum = re.search(r'<section class="panel checksum">.*?</section>', page, re.S)
    if not checksum:
        raise DocumentationError('Prüfsummenbereich fehlt')
    value = re.sub(r'(Für die Installations-ZIP des stabilen Releases )'+VERSION, lambda m:m[1]+version, checksum[0])
    if package:
        digest = hashlib.sha256(package.read_bytes()).hexdigest().upper()
        value = one_sub(value, r'<code>[A-F0-9]{64}</code>', '<code>'+digest+'</code>')
    page = page[:checksum.start()] + value + page[checksum.end():]
    documents['docs/index.html'] = page
    manual = documents['docs/handbuch/index.html']
    # These three fields are outside all historical notes and channel explanations.
    manual = set_marked(manual, 'stable-manual-download',
        '<a class="download" href="../downloads/plugin.video.xvault-%s.zip" download data-umami-event="Handbuch Add-on ZIP heruntergeladen">Add-on herunterladen</a>' % version)
    manual = set_marked(manual, 'stable-manual-filename',
        '<li>Die Datei <strong>plugin.video.xvault-%s.zip</strong> auswählen.</li>' % version)
    manual = set_marked(manual, 'stable-manual-footer', '<span>Handbuch zu xVAULT %s</span>' % version)
    scope = marked(manual, 'stable-manual-scope')
    if ('data-release-version="'+version+'"') not in scope[1]:
        previous = scope[1].strip()
        previous_version = re.search(r'data-release-version="(' + VERSION + r')"', previous)
        label = 'Dokumentationsstand ' + (previous_version[1] if previous_version else 'vor ' + version)
        archive = '<details class="legacy-note"><summary>%s</summary><div class="legacy-content">%s</div></details>' % (label, previous)
        history = section(manual, 'historische-hinweise')
        manual = manual[:history.end()-len('</section>')] + archive + '\n    ' + manual[history.end()-len('</section>'):]
        nightly = feed_version(root, 'nightly')
        summary = '<p data-release-version="%s">Dokumentationsstand: <strong>Release %s</strong>. Der unabhängige Nightly-Kanal steht auf <strong>%s</strong>. Diese Anleitung beschreibt den stabilen Release; zusätzliche Nightly-Funktionen sind ausdrücklich gekennzeichnet. Frühere Nightly-Versionsangaben können die Einführung einer Funktion nennen. Die Änderungen dieses Releases stehen in README und Versionshistorie.</p>' % (version, version, nightly or 'noch kein Paket')
        manual = set_marked(manual, 'stable-manual-scope', summary)
    documents['docs/handbuch/index.html'] = manual
    assert_history(root, documents)
    for name, value in documents.items():
        if value != read(root, name):
            write(root, name, value)
    return documents


def prepare_nightly(root, version, bullets, documents, package=None):
    """Update only Nightly fields. Stable downloads, checksums and scope stay intact."""
    readme=documents['README.md']
    current=marked(readme,'nightly-current')[1].strip()
    current=one_sub(current,r'(Aktueller Nightly-Stand: `)'+VERSION+r'(` \(`plugin\.video\.xvault-)'+VERSION+r'(\.zip`\))',
                    lambda m:m[1]+version+m[2]+version+m[3])
    readme=set_marked(readme,'nightly-current',current)
    readme=one_sub(readme,r'\[Nightly herunterladen\]\(https://xvault\.repowork\.de/downloads/plugin\.video\.xvault-[^)]+\)',
                   '[Nightly herunterladen](https://xvault.repowork.de/downloads/plugin.video.xvault-%s.zip)'%version)
    documents['README.md']=_insert_readme(readme,version,bullets)
    page=update_history(documents['docs/index.html'],version,bullets)
    hero=section(page,'versionen')
    box=re.search(r'<div class="nightly-download">.*?</div>',hero[0],re.S)
    if not box:raise DocumentationError('Nightly-Downloadbereich fehlt')
    value=box[0]
    summary=marked(value,'nightly-summary')[1]
    changed=('data-nightly-version="'+version+'"') not in summary
    if changed:
        # A custom channel teaser can contain information absent from the notes.
        # Preserve it (and its published package data) on the old version's card.
        previous=re.search(r'data-nightly-version="('+VERSION+')"',summary)
        if not previous:raise DocumentationError('Nightly-Zusammenfassung ohne Versionskennung')
        old_card=next((m for m in _cards(page) if m[1].replace('-','.')==previous[1]),None)
        if not old_card:raise DocumentationError('Versionshinweis zur bisherigen Nightly fehlt')
        package_info=marked(value,'nightly-package')[1].strip()
        archive='<div class="historical-summary"><p>Frühere Kanalübersicht:</p>'+summary.strip()+package_info+'</div>'
        old_value=old_card[0][:-len('</section>')]+archive+'\n    </section>'
        page=page[:old_card.start()]+old_value+page[old_card.end():]
        value=set_marked(value,'nightly-summary','<p data-nightly-version="%s"><strong>%s</strong> · Aktuelle Änderungen und Testnachweise in der Versionshistorie.</p>'%(version,version))
        value=set_marked(value,'nightly-package','')
    value=one_sub(value,r'href="downloads/plugin\.video\.xvault-'+VERSION+r'\.zip"',
                   'href="downloads/plugin.video.xvault-%s.zip"'%version)
    if package:
        package=Path(package)
        if package.name!='plugin.video.xvault-'+version+'.zip':
            raise DocumentationError('Nightly-Paketname widerspricht der Zielversion')
        size=('%.1f MB'%(package.stat().st_size/1024**2)).replace('.',',')
        metadata='<p class="fileinfo">Nightly-ZIP · %s · <a class="plain-link" href="downloads/%s.sha256">SHA-256</a></p>'%(size,package.name)
        value=set_marked(value,'nightly-package',metadata)
    hero_value=hero[0][:box.start()]+value+hero[0][box.end():]
    documents['docs/index.html']=page[:hero.start()]+hero_value+page[hero.end():]
    manual=documents['docs/handbuch/index.html']
    scope=marked(manual,'nightly-manual-scope')[1]
    if ('data-nightly-version="'+version+'"') not in scope:
        previous=re.search(r'data-nightly-version="('+VERSION+')"',scope)
        if not previous:raise DocumentationError('Nightly-Handbuchstand ohne Versionskennung')
        archive='<details class="legacy-note"><summary>Nightly-Dokumentationsstand %s</summary><div class="legacy-content">%s</div></details>'%(previous[1],scope.strip())
        history=section(manual,'historische-hinweise')
        manual=manual[:history.end()-len('</section>')]+archive+'\n    '+manual[history.end()-len('</section>'):]
        summary='<p data-nightly-version="%s">Ergänzender Handbuchstand: <strong>Nightly %s</strong>. Nightly-spezifische Funktionen sind im jeweiligen Kapitel gekennzeichnet; der stabile Download bleibt unverändert.</p>'%(version,version)
        manual=set_marked(manual,'nightly-manual-scope',summary)
    documents['docs/handbuch/index.html']=manual
    assert_history(root,documents)
    for name,value in documents.items():
        if value!=read(root,name):write(root,name,value)
    return documents


def fingerprints(root):
    root = Path(root); source = hashlib.sha256()
    paths = [root/n for n in ('addon.xml','default.py','service.py','CHANGELOG.md','CHANGELOG.txt')]
    for directory in ('resources','sites'):
        paths.extend(p for p in (root/directory).rglob('*') if p.is_file()
            and '__pycache__' not in p.parts and p.suffix not in ('.pyc','.pyo') and p.name != 'release-integrity.json')
    for path in sorted(set(paths)):
        if not path.is_file():
            raise DocumentationError('Quelldatei fehlt: '+str(path))
        source.update(path.relative_to(root).as_posix().encode()+b'\0'+path.read_bytes())
    docs = hashlib.sha256()
    for name in DOCS:
        text = read(root, name)
        # Package-derived checksum/size change after signing, not semantic prose.
        if name == 'docs/index.html':
            text = re.sub(r'<code>[A-F0-9]{64}</code>', '<code>PACKAGE_SHA256</code>', text)
            text = re.sub(r'ZIP-Datei · [^<]+', 'ZIP-Datei · PACKAGE_SIZE', text)
            text = re.sub(r'<!-- kodi-listing:start -->.*?<!-- kodi-listing:end -->', '', text, flags=re.S)
            text = re.sub(r'<!-- kodi-listing-style:start -->.*?<!-- kodi-listing-style:end -->', '', text, flags=re.S)
            text = re.sub(r'<!-- previous-downloads:start -->.*?<!-- previous-downloads:end -->', '', text, flags=re.S)
            text = re.sub(r'<!-- nightly-package:start -->.*?<!-- nightly-package:end -->', '', text, flags=re.S)
        if name.endswith('.html'):
            parsed=Content(); parsed.feed(text)
            text=json.dumps(parsed.events,ensure_ascii=False,sort_keys=True)
        docs.update(name.encode()+b'\0'+text.replace('\r\n','\n').encode())
    return {'source_sha256':source.hexdigest(), 'documentation_sha256':docs.hexdigest()}


def check(root=ROOT, require_review=False):
    root = Path(root); documents={p:read(root,p) for p in DOCS}
    check_markers(documents)
    assert_history(root, documents)
    for name, required in REQUIRED.items():
        if name.endswith('.md'):
            if any(heading not in documents[name] for heading in required):
                raise DocumentationError('README-Struktur wurde verändert')
            positions=[documents[name].find(heading) for heading in required]
            if positions!=sorted(positions):
                raise DocumentationError('README-Kapitelreihenfolge wurde verändert')
        else:
            parsed=Content(); parsed.feed(documents[name])
            if not set(required)<=set(parsed.ids) or len(parsed.ids)!=len(set(parsed.ids)):
                raise DocumentationError('Kapitel/Sprungmarken fehlen oder sind doppelt: '+name)
            positions=[documents[name].find('id="'+identifier+'"') for identifier in required]
            if positions!=sorted(positions):
                raise DocumentationError('Kapitelreihenfolge wurde verändert: '+name)
    try:
        categories=[c.get('label') for c in ET.parse(root/'resources/settings.xml').getroot()]
    except ET.ParseError as exc:
        raise DocumentationError('Einstellungsvorlage ist kein gültiges XML') from exc
    setting_section=section(documents['docs/handbuch/index.html'],'einstellungen')[0]
    documented=[html.unescape(label) for label in re.findall(r'<div class="setting-group">\s*<h3>(.*?)</h3>',setting_section,re.S)]
    if categories!=documented:
        raise DocumentationError('Handbuch-Einstellungskategorien stimmen nicht mit resources/settings.xml überein')
    current = source_version(root)
    selected = channel(current)
    label = 'Release' if selected == 'release' else 'Nightly'
    if not _readme_entries(documents['README.md']).get(label+' '+current):
        raise DocumentationError('Aktueller README-Versionshinweis fehlt: '+current)
    current_card = next((m[0] for m in _cards(documents['docs/index.html'])
                         if m[1].replace('-', '.') == current), '')
    if 'channel-badge '+selected not in current_card:
        raise DocumentationError('Aktueller Page-Versionshinweis fehlt oder hat falschen Kanal: '+current)
    notes(root, current)
    stable = current if current.endswith('.1') else feed_version(root,'release')
    if not stable:
        raise DocumentationError('Stabile Referenzversion fehlt')
    if stable not in marked(documents['README.md'],'stable-current')[1]:
        raise DocumentationError('README-Releaseversion veraltet')
    if '[Release herunterladen](https://xvault.repowork.de/downloads/plugin.video.xvault-'+stable+'.zip)' not in documents['README.md']:
        raise DocumentationError('README-Release-Download veraltet')
    hero=section(documents['docs/index.html'],'versionen')[0]
    if not re.search(r'<div class="release">\s*<span>Aktuelle Version</span>\s*<strong>'+re.escape(stable)+r'</strong>',hero):
        raise DocumentationError('Page-Releaseversion veraltet')
    if not re.search(r'<a class="download" href="downloads/plugin\.video\.xvault-'+re.escape(stable)+r'\.zip"',hero):
        raise DocumentationError('Page-Downloadversion veraltet')
    nightly=current if channel(current)=='nightly' else feed_version(root,'nightly')
    if nightly:
        if 'Aktueller Nightly-Stand: `'+nightly+'`' not in marked(documents['README.md'],'nightly-current')[1]:
            raise DocumentationError('README-Nightly-Verweis widerspricht dem unabhängigen Kanal')
        nightly_box=re.search(r'<div class="nightly-download">.*?</div>',hero,re.S)
        if not nightly_box or 'downloads/plugin.video.xvault-'+nightly+'.zip' not in nightly_box[0]:
            raise DocumentationError('Page-Nightly-Verweis widerspricht dem unabhängigen Kanal')
        if 'data-nightly-version="'+nightly+'"' not in marked(nightly_box[0],'nightly-summary')[1]:
            raise DocumentationError('Page-Nightly-Zusammenfassung veraltet')
        if 'data-nightly-version="'+nightly+'"' not in marked(documents['docs/handbuch/index.html'],'nightly-manual-scope')[1]:
            raise DocumentationError('Handbuch-Nightly-Stand veraltet')
    for marker in ('stable-manual-download','stable-manual-filename','stable-manual-footer','stable-manual-scope'):
        if stable not in marked(documents['docs/handbuch/index.html'],marker)[1]:
            raise DocumentationError('Handbuch-Version veraltet: '+marker)
    readme_versions=[m[2] for m in re.finditer(r'^#### (Release|Nightly) ('+VERSION+')',documents['README.md'],re.M)]
    page_versions=[m[1].replace('-','.') for m in _cards(documents['docs/index.html'])]
    for versions in (readme_versions,page_versions):
        if versions != sorted(versions,key=key,reverse=True) or len(versions)!=len(set(versions)):
            raise DocumentationError('Versionshistorie ist nicht chronologisch')
    if require_review:
        review=json.loads(read(root,REVIEW)) if (root/REVIEW).exists() else {}
        if review.get('version')!=current or review.get('channel')!=channel(current) or review.get('fingerprints')!=fingerprints(root) or not review.get('note'):
            raise DocumentationError('Fachliche Dokumentationsprüfung fehlt/veraltet. prepare, Inhalte prüfen, dann review --content-reviewed --note ... ausführen.')
    return {'version':current,'channel':channel(current),'stable':stable,'nightly':nightly,'historical_blocks':len(histories(documents)),'review_required':require_review}


def review(root=ROOT, note=''):
    if not note.strip():
        raise DocumentationError('Konkreter Vermerk zur fachlichen Prüfung erforderlich')
    check(root)
    record_history(root)
    write(root,REVIEW,json.dumps({'schema':1,'version':source_version(root),'channel':channel(source_version(root)),
        'reviewed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'note':note.strip(),'fingerprints':fingerprints(root)},indent=2,ensure_ascii=False)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['prepare','check','review'])
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('--content-reviewed',action='store_true')
    parser.add_argument('--note',default='')
    parser.add_argument('--require-review',action='store_true')
    args=parser.parse_args()
    try:
        if args.action=='prepare':prepare(args.root)
        elif args.action=='review':
            if not args.content_reviewed:raise DocumentationError('Inhalte zuerst gegen Code/Einstellungen prüfen; anschließend --content-reviewed verwenden.')
            review(args.root,args.note)
        print(json.dumps(check(args.root,require_review=args.require_review or args.action=='review'),ensure_ascii=False))
    except (ValueError,OSError) as exc:
        parser.exit(1,'Release-Dokumentation: '+str(exc)+'\n')


if __name__=='__main__':main()
