"""Exercise future stable and Nightly releases against real documentation copies."""
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from tools import release_documentation as docs
from tools import build_kodi_zip as build


class DocumentationFixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in (*docs.DOCS, docs.INVENTORY, 'resources/settings.xml',
                     'docs/updates/release.json', 'docs/updates/nightly.json',
                     'CHANGELOG.md', 'CHANGELOG.txt'):
            target=self.root/name;target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes((docs.ROOT/name).read_bytes())
        for name in ('default.py','service.py'):
            (self.root/name).write_text('# test fixture\n')
        self.original={name:docs.read(self.root,name) for name in docs.DOCS}
        self.baseline_source=docs.source_version(docs.ROOT)
        self.baseline_nightly=re.search(docs.VERSION,docs.marked(self.original['README.md'],'nightly-current')[1])[0]
        self.baseline_stable=re.search(docs.VERSION,docs.marked(self.original['README.md'],'stable-current')[1])[0]
        # Documentation may already describe an unbuilt candidate. These are
        # unsigned synthetic references, not modified production signatures.
        for selected,version in [('release',self.baseline_stable),('nightly',self.baseline_nightly)]:
            (self.root/'docs/updates'/(selected+'.json')).write_text(json.dumps({'payload':{'release':{'version':version}}}),encoding='utf-8')
        self.nightly=(self.root/'docs/updates/nightly.json').read_bytes()
        self.select_version('2026.12.08.1')

    def select_version(self,version):
        self.version=version
        (self.root/'addon.xml').write_text('<addon id="plugin.video.xvault" version="'+version+'"/>')
        changelog=self.root/'CHANGELOG.txt'
        label='Release' if version.endswith('.1') else 'Nightly'
        changelog.write_text('xVAULT %s (%s)\n\n- Neue Funktion mit geprüfter Anleitung.\n- Zweite Änderung vollständig erhalten.\n\n%s' % (version,label,changelog.read_text(encoding='utf-8')),encoding='utf-8')

    def prepare(self):
        return docs.prepare(self.root)

    def approve(self):
        docs.review(self.root,note='Menüs, Einstellungen, Plattformgrenzen und übernommene Nightly-Funktionen gegen den Kandidaten geprüft.')


class ReleaseDocumentationTests(DocumentationFixture):
    def test_existing_tree_check_does_not_create_a_fake_review(self):
        self.select_version(self.baseline_source)
        self.assertEqual(docs.check(self.root)['stable'],self.baseline_stable)
        self.assertFalse((self.root/docs.REVIEW).exists())
        with self.assertRaises(docs.DocumentationError):docs.check(self.root,require_review=True)

    def test_prepare_preserves_all_histories_and_nightly_links(self):
        self.prepare()
        current={name:docs.read(self.root,name) for name in docs.DOCS}
        docs.assert_history(self.root,current)
        old_history=docs.histories(self.original);new_history=docs.histories(current)
        self.assertTrue(set(old_history)<=set(new_history))
        self.assertEqual(len(new_history),len(old_history)+3)
        self.assertEqual((self.root/'docs/updates/nightly.json').read_bytes(),self.nightly)
        for name in ('README.md','docs/index.html'):
            self.assertIn('plugin.video.xvault-'+self.baseline_nightly+'.zip',current[name])
        self.assertIn('2026.10.28.1',current['README.md'])
        self.assertIn('Die zusätzlichen GER-SUB-/ENG-SUB-Filter stehen derzeit',current['docs/handbuch/index.html'])
        # The old scope remains only as an explicitly historical original.
        scope=docs.marked(current['docs/handbuch/index.html'],'stable-manual-scope')[1]
        self.assertNotIn('stehen derzeit in der Nightly',scope)
        self.assertEqual(docs.check(self.root)['stable'],self.version)

    def test_prepare_is_idempotent(self):
        self.prepare();first={name:(self.root/name).read_bytes() for name in docs.DOCS}
        self.prepare();self.assertEqual(first,{name:(self.root/name).read_bytes() for name in docs.DOCS})

    def test_uninventoried_current_notes_cannot_be_omitted_from_review(self):
        for version in ('2026.12.08.1','2026.12.08.2'):
            self.select_version(version);self.prepare()
            before={p:docs.read(self.root,p) for p in docs.DOCS}
            for name in ('README.md','docs/index.html'):
                text=before[name]
                if name.endswith('.md'):
                    text=re.sub(r'^#### (?:Release|Nightly) '+re.escape(version)+r'\n.*?(?=^#{1,4} |\Z)','',text,flags=re.M|re.S)
                else:
                    card=next(m for m in docs._cards(text) if m[1].replace('-','.')==version)
                    text=text[:card.start()]+text[card.end():]
                docs.write(self.root,name,text)
                with self.subTest(version=version,name=name),self.assertRaises(docs.DocumentationError):self.approve()
                docs.write(self.root,name,before[name])

    def test_duplicate_managed_markers_block_prepare_without_writes(self):
        for version,name,marker in (('2026.12.08.1','README.md','stable-current'),
                                    ('2026.12.08.2','docs/index.html','nightly-package')):
            self.select_version(version)
            path=self.root/name;original=path.read_bytes()
            path.write_text(docs.read(self.root,name)+'\n<!-- '+marker+':start -->\n<!-- '+marker+':end -->',encoding='utf-8')
            before={p:(self.root/p).read_bytes() for p in docs.DOCS}
            with self.subTest(version=version),self.assertRaises(docs.DocumentationError):self.prepare()
            self.assertEqual(before,{p:(self.root/p).read_bytes() for p in docs.DOCS})
            path.write_bytes(original)

    def test_release_older_than_nightly_keeps_numerical_order(self):
        self.select_version('2026.12.07.1');self.prepare()
        versions=[m[1].replace('-','.') for m in docs._cards(docs.read(self.root,'docs/index.html'))]
        self.assertLess(versions.index('2026.12.07.2'),versions.index('2026.12.07.1'))
        self.assertIn('151 automatische Tests bestanden',docs.read(self.root,'docs/index.html'))

    def test_month_and_year_rollover_adds_sections_without_loss(self):
        for version in ('2026.12.08.1','2027.01.01.1'):
            self.select_version(version);self.prepare();self.approve()
        readme=docs.read(self.root,'README.md')
        self.assertIn('### Januar 2027',readme)
        self.assertLess(readme.index('#### Release 2027.01.01.1'),readme.index('#### Release 2026.12.08.1'))
        docs.check(self.root,require_review=True)

    def test_new_same_day_release_does_not_replace_nightly_card(self):
        self.select_version('2026.12.07.1');self.prepare()
        self.assertEqual(len(docs._cards(docs.read(self.root,'docs/index.html'))),len(docs._cards(self.original['docs/index.html'])))
        self.assertEqual(docs.notes(self.root,'2026.12.07.2')[0][:7],'GER-SUB')

    def test_missing_review_blocks_before_package_signing(self):
        self.prepare()
        with self.assertRaisesRegex(docs.DocumentationError,'prüfung fehlt/veraltet'):
            docs.check(self.root,require_review=True)
        with patch.object(build,'PROJECT_DIR',self.root),patch.object(build,'VERSION',self.version),\
             patch.object(build,'build') as sign,patch('tools.release_packaging.write_catalog') as catalog:
            with self.assertRaises(docs.DocumentationError):build.main()
            sign.assert_not_called();catalog.assert_not_called()

    def test_review_binds_source_changelog_and_all_three_documents(self):
        self.prepare();self.approve();docs.check(self.root,require_review=True)
        for name in ('default.py','resources/settings.xml','CHANGELOG.md',*docs.DOCS):
            old=(self.root/name).read_bytes()
            with self.subTest(name=name):
                with (self.root/name).open('ab') as stream:stream.write(b'\nchanged\n')
                with self.assertRaises(docs.DocumentationError):docs.check(self.root,require_review=True)
                (self.root/name).write_bytes(old)

    def test_each_history_layer_rejects_deletion_even_before_review(self):
        for name in docs.DOCS:
            text=docs.read(self.root,name)
            if name=='README.md':changed=text.replace('Nightly `2026.12.07.2`:','Removed `2026.12.07.2`:',1)
            elif name=='docs/index.html':changed=text.replace('151 automatische Tests bestanden.','Historischer Nachweis gelöscht.',1)
            else:changed=text.replace('Kodis native Enum-Speicherung','Historischer Text gelöscht',1)
            docs.write(self.root,name,changed)
            with self.subTest(name=name),self.assertRaises(docs.DocumentationError):self.prepare()
            docs.write(self.root,name,text)

    def test_review_cannot_reset_history_inventory(self):
        self.prepare();self.approve()
        text=docs.read(self.root,'docs/index.html')
        docs.write(self.root,'docs/index.html',text.replace('Zusaetzlichen Attestierungshinweis','Gelöschter Hinweis'))
        with self.assertRaises(docs.DocumentationError):self.approve()

    def test_missing_marker_or_chapter_blocks_without_partial_writes(self):
        for name,old,new in [('README.md','stable-current:start','missing:start'),
            ('docs/index.html','id="versionen"','id="missing"')]:
            original=docs.read(self.root,name);docs.write(self.root,name,original.replace(old,new,1))
            before={p:(self.root/p).read_bytes() for p in docs.DOCS}
            with self.assertRaises(docs.DocumentationError):self.prepare()
            self.assertEqual(before,{p:(self.root/p).read_bytes() for p in docs.DOCS})
            docs.write(self.root,name,original)

    def test_archive_merge_preserves_custom_old_entry_and_packages(self):
        downloads=self.root/'docs/downloads';downloads.mkdir()
        for version in ('2026.01.01.1','2026.12.07.1','2026.12.07.2',self.version):
            (downloads/('plugin.video.xvault-'+version+'.zip')).write_bytes(b'old package')
        before={p.name:p.read_bytes() for p in downloads.iterdir()}
        with patch.object(build,'PROJECT_DIR',self.root),patch.object(build,'VERSION',self.version):
            build.prune_download_archives()
            custom='<li><a href="downloads/plugin.video.xvault-2025.01.01.1.zip">Historischer Sondertext</a></li>'
            value=build._update_archive_links('<!-- previous-downloads:start -->'+custom+'<!-- previous-downloads:end -->')
        self.assertIn(custom,value)
        self.assertIn('2026.01.01.1.zip',value)
        self.assertEqual(before,{p.name:p.read_bytes() for p in downloads.iterdir()})

    def test_full_page_build_update_keeps_review_valid_and_nightly_untouched(self):
        self.prepare();self.approve()
        package=self.root/'docs/downloads'/('plugin.video.xvault-'+self.version+'.zip')
        package.parent.mkdir();package.write_bytes(b'new stable signed-package fixture')
        with patch.object(build,'PROJECT_DIR',self.root),patch.object(build,'VERSION',self.version),\
             patch.object(build,'sync_browsable_repository_layout'):
            build.update_download_page(package)
        docs.check(self.root,require_review=True)
        page=docs.read(self.root,'docs/index.html')
        self.assertIn(hashlib.sha256(package.read_bytes()).hexdigest().upper(),page)
        self.assertIn('plugin.video.xvault-'+self.baseline_nightly+'.zip',page)
        self.assertEqual((self.root/'docs/updates/nightly.json').read_bytes(),self.nightly)

    def test_legacy_changelog_parser_recognizes_release_channel_suffix(self):
        with patch.object(build,'CHANGELOG',self.root/'CHANGELOG.txt'):
            self.assertEqual(build._read_changelog_releases()[0][0],self.version)

    def test_invalid_revision_is_rejected_without_writes(self):
        self.select_version('2026.12.09.0')
        with self.assertRaises(docs.DocumentationError):self.prepare()
        self.assertEqual(self.original,{name:docs.read(self.root,name) for name in docs.DOCS})

    def test_existing_repository_zip_is_kept_or_rejected_without_overwrite(self):
        resources=self.root/'resources';(resources/'icon.png').write_bytes(b'icon')
        path=self.root/'repository.zip'
        with patch.object(build,'PROJECT_DIR',self.root),patch.object(build,'_repository_addon_xml',return_value='<addon/>'):
            build.build_repository_zip(path);before=path.read_bytes()
            build.build_repository_zip(path);self.assertEqual(path.read_bytes(),before)
            (resources/'icon.png').write_bytes(b'changed')
            with self.assertRaises(RuntimeError):build.build_repository_zip(path)
            self.assertEqual(path.read_bytes(),before)

    def test_addon_rebuild_cannot_destroy_a_published_package(self):
        fixture=self.root/'default.py';output=self.root/'historical.zip'
        with patch.object(build,'addon_files',return_value=[(fixture,Path('default.py'))]),\
             patch('tools.release_packaging.make_integrity',return_value={'fixture':True}),\
             patch.dict('os.environ',{'XVAULT_ALLOW_DRAFT_REBUILD':'0'}):
            build.build(output);before=output.read_bytes()
            build.build(output);self.assertEqual(output.read_bytes(),before)
            fixture.write_text('changed')
            with self.assertRaises(RuntimeError):build.build(output)
            self.assertEqual(output.read_bytes(),before)

    def test_project_instructions_are_not_addon_payload(self):
        self.assertIn('AGENTS.md',build.EXCLUDED_FILES)

    def test_missing_settings_category_requires_documentation_update(self):
        self.prepare()
        path=self.root/'resources/settings.xml'
        text=path.read_text(encoding='utf-8').replace('</settings>','<category label="Neue Funktion"/></settings>')
        path.write_text(text,encoding='utf-8')
        with self.assertRaisesRegex(docs.DocumentationError,'Einstellungskategorien'):docs.check(self.root)


class NightlyDocumentationTests(DocumentationFixture):
    def setUp(self):
        super().setUp()
        self.select_version('2026.12.07.3')

    def stable_state(self):
        readme=docs.read(self.root,'README.md');page=docs.read(self.root,'docs/index.html');manual=docs.read(self.root,'docs/handbuch/index.html')
        return {
            'readme':docs.marked(readme,'stable-current')[1],
            'link':re.search(r'\[Release herunterladen\]\([^)]+\)',readme)[0],
            'version':re.search(r'<div class="release">.*?</div>',page,re.S)[0],
            'download':re.search(r'<a class="download".*?</a>',page,re.S)[0],
            'size':re.search(r'<p class="fileinfo">ZIP-Datei.*?</p>',page,re.S)[0],
            'checksum':re.search(r'<section class="panel checksum">.*?</section>',page,re.S)[0],
            'archives':re.search(r'<section class="panel archive">.*?</section>',page,re.S)[0],
            'footer':re.search(r'<footer>.*?</footer>',page,re.S)[0],
            **{name:docs.marked(manual,name)[1] for name in ('stable-manual-download','stable-manual-filename','stable-manual-footer','stable-manual-scope')},
            'feed':(self.root/'docs/updates/release.json').read_bytes(),
        }

    def test_nightly_updates_all_three_documents_and_preserves_stable(self):
        stable=self.stable_state();self.prepare()
        self.assertEqual(stable,self.stable_state())
        self.assertEqual(docs.check(self.root)['nightly'],self.version)
        readme=docs.read(self.root,'README.md');page=docs.read(self.root,'docs/index.html');manual=docs.read(self.root,'docs/handbuch/index.html')
        self.assertIn('#### Nightly '+self.version,readme)
        self.assertIn('Endnummer `.1` gehört zum Release-Kanal',readme)
        card=next(m[0] for m in docs._cards(page) if m[1].replace('-','.')==self.version)
        self.assertIn('channel-badge nightly',card)
        self.assertIn('Nightly '+self.version,card)
        self.assertIn('Zweite Änderung vollständig erhalten.',card)
        self.assertIn(self.version+'.zip.sha256',card)
        self.assertIn('Nightly-Dokumentationsstand '+self.baseline_nightly,manual)
        docs.assert_history(self.root,{p:docs.read(self.root,p) for p in docs.DOCS})

    def test_nightly_prepare_idempotent_and_review_version_channel_bound(self):
        self.prepare();self.approve();before={p:(self.root/p).read_bytes() for p in docs.DOCS}
        self.prepare();self.assertEqual(before,{p:(self.root/p).read_bytes() for p in docs.DOCS})
        docs.check(self.root,require_review=True)
        path=self.root/docs.REVIEW;review=json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(review['channel'],'nightly')
        review['channel']='release';path.write_text(json.dumps(review),encoding='utf-8')
        with self.assertRaises(docs.DocumentationError):docs.check(self.root,require_review=True)

    def test_nightly_main_blocks_before_signing_without_review(self):
        with patch.object(build,'PROJECT_DIR',self.root),patch.object(build,'VERSION',self.version),\
             patch.object(build,'build') as sign,patch('tools.release_packaging.write_catalog') as catalog:
            with self.assertRaises(docs.DocumentationError):build.main()
            sign.assert_not_called();catalog.assert_not_called()

    def test_nightly_full_page_update_has_own_package_data(self):
        stable=self.stable_state();self.prepare();self.approve()
        package=self.root/'docs/downloads'/('plugin.video.xvault-'+self.version+'.zip')
        package.parent.mkdir();package.write_bytes(b'Nightly package fixture')
        with patch.object(build,'PROJECT_DIR',self.root),patch.object(build,'VERSION',self.version),\
             patch.object(build,'sync_browsable_repository_layout'):
            build.update_download_page(package)
        self.assertEqual(stable,self.stable_state())
        docs.check(self.root,require_review=True)
        metadata=docs.marked(docs.read(self.root,'docs/index.html'),'nightly-package')[1]
        self.assertIn('Nightly-ZIP',metadata)
        self.assertIn(package.name+'.sha256',metadata)

    def test_nightly_review_invalidated_by_source_or_prose_changes(self):
        self.prepare();self.approve()
        for name in ('default.py',*docs.DOCS):
            before=(self.root/name).read_bytes()
            with self.subTest(name=name):
                with (self.root/name).open('ab') as stream:stream.write(b'\nchanged\n')
                with self.assertRaises(docs.DocumentationError):docs.check(self.root,require_review=True)
                (self.root/name).write_bytes(before)

    def test_consecutive_nightlies_across_year_boundary(self):
        original=docs.histories(self.original)
        latest_version = max(re.findall(docs.VERSION, self.original['README.md']), key=docs.key)
        fixture_year = docs.key(latest_version)[0] + 1
        for version in (f'{fixture_year}.12.31.2', f'{fixture_year}.12.31.3', f'{fixture_year + 1}.01.01.2'):
            self.select_version(version);self.prepare();self.approve()
        self.assertIn(f'### Januar {fixture_year + 1}', docs.read(self.root, 'README.md'))
        self.assertEqual(len(docs.histories({p:docs.read(self.root,p) for p in docs.DOCS})),len(original)+9)
        docs.check(self.root,require_review=True)

    def test_alternating_channels_preserve_each_others_current_fields(self):
        for version in ('2026.12.07.3','2026.12.08.1','2026.12.08.2'):
            self.select_version(version);self.prepare();self.approve()
            selected=docs.channel(version);path=self.root/'docs/updates'/(selected+'.json')
            feed=json.loads(path.read_text(encoding='utf-8'));feed['payload']['release']['version']=version
            path.write_text(json.dumps(feed),encoding='utf-8')
        state=docs.check(self.root,require_review=True)
        self.assertEqual(state['stable'],'2026.12.08.1')
        self.assertEqual(state['nightly'],'2026.12.08.2')

    def test_nightly_metadata_cleared_on_version_change_until_package_built(self):
        self.prepare()
        package=self.root/('plugin.video.xvault-'+self.version+'.zip');package.write_bytes(b'fixture')
        docs.prepare(self.root,package=package)
        page_path=self.root/'docs/index.html'
        page=page_path.read_text(encoding='utf-8')
        summary=docs.marked(page,'nightly-summary')[1].strip()
        summary=summary.replace('</p>',' Zusätzliche redaktionelle Information.</p>')
        page_path.write_text(docs.set_marked(page,'nightly-summary',summary),encoding='utf-8')
        metadata=docs.marked(page,'nightly-package')[1].strip()
        self.select_version('2026.12.07.4');self.prepare()
        page=docs.read(self.root,'docs/index.html')
        self.assertFalse(docs.marked(page,'nightly-package')[1].strip())
        old_card=next(m[0] for m in docs._cards(page) if m[1].replace('-','.')=='2026.12.07.3')
        self.assertIn(summary,old_card)
        self.assertIn(metadata,old_card)
        before=page_path.read_bytes();self.prepare()
        self.assertEqual(before,page_path.read_bytes())


if __name__=='__main__':unittest.main()
