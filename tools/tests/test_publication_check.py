"""Exercise completion gates against the existing signed delivery artifacts."""
import copy
import json
import unittest
from unittest.mock import patch

from tools import check_publication as publication
from tools import release_documentation as documentation


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.root = publication.ROOT
        self.version = documentation.source_version(self.root)
        self.commit = 'a'*40
        self.overrides = {}
        self.fetched = []
        self.deb = dict(deb_url=publication.DEB+'updates#resource-update-123456',
                        deb_reviewed=True,
                        deb_note='Gespeicherten Beitrag und Übersicht erneut geöffnet; Kanal, Version, Text und Paketlinks geprüft.')
        patcher = patch.object(publication, 'fetch', side_effect=self.fetch)
        patcher.start(); self.addCleanup(patcher.stop)
        patcher = patch.object(publication, 'git', side_effect=lambda root,*args: '' if args[0]=='status' else self.commit)
        patcher.start(); self.addCleanup(patcher.stop)

    def fetch(self, url):
        self.fetched.append(url)
        if url in self.overrides:
            return self.overrides[url]
        if url.startswith('https://api.github.com/'):
            if '/deployments?' in url:
                reference=self.overrides.get('https://api.github.com/repos/mojomedia1812/xVAULT/git/ref/heads/main')
                commit=json.loads(reference)['object']['sha'] if reference else self.commit
                return json.dumps([{'id':123,'sha':commit,'environment':'github-pages'}]).encode()
            if url.endswith('/deployments/123/statuses'):
                return b'[{"state":"success"}]'
            return json.dumps({'object':{'sha':self.commit}}).encode()
        if url.startswith('https://raw.githubusercontent.com/'):
            return (self.root/'README.md').read_bytes().replace(b'\r\n',b'\n')
        relative = url.removeprefix(publication.BASE)
        if not relative: relative='index.html'
        if relative=='handbuch/': relative='handbuch/index.html'
        data = (self.root/'docs'/relative).read_bytes()
        return data if relative.endswith('.zip') else data.replace(b'\r\n',b'\n')

    def test_existing_signed_artifacts_pass_without_claiming_deb_completion(self):
        result = publication.check(self.root, public_only=True)
        self.assertFalse(result['complete'])
        self.assertIsNone(result['deb'])
        self.assertEqual(len(result['public_checks']),21)

    def test_missing_or_invalid_deb_evidence_blocks_before_network(self):
        for kwargs in ({}, {'deb_reviewed': True},
                       {**self.deb,'deb_url':publication.DEB+'updates'},
                       {**self.deb,'deb_url':'https://example.com/updates#resource-update-123'}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                publication.check(self.root, **kwargs)
        self.assertFalse(self.fetched)

    def test_full_completion_requires_current_documentation_review(self):
        with patch.object(documentation,'check',side_effect=documentation.DocumentationError('review absent')) as check:
            with self.assertRaises(ValueError):publication.check(self.root,**self.deb)
            check.assert_called_once_with(self.root, require_review=True)
        self.assertFalse(self.fetched)

    def test_full_completion_records_browser_review_separately(self):
        with patch.object(documentation,'check'):
            result = publication.check(self.root,**self.deb)
        self.assertTrue(result['complete'])
        self.assertEqual(result['deb']['method'],'internal-browser-attestation')
        self.assertEqual(result['deb']['url'],self.deb['deb_url'])
        self.assertNotIn(self.deb['deb_url'],self.fetched)

    def test_dirty_publication_is_not_complete(self):
        with patch.object(documentation,'check'),patch.object(publication,'git',return_value=' M README.md'):
            with self.assertRaisesRegex(ValueError,'Nicht committete'):publication.check(self.root,**self.deb)
        self.assertFalse(self.fetched)

    def test_promotion_can_keep_reviewed_worktree_separate_from_published_main(self):
        published='c'*40
        self.overrides['https://api.github.com/repos/mojomedia1812/xVAULT/git/ref/heads/main']=json.dumps({'object':{'sha':published}}).encode()
        with patch.object(documentation,'check'):
            result=publication.check(self.root,published_commit=published,**{**self.deb,'deb_url':publication.DEB+'update/123456/'})
        self.assertEqual(result['commit'],published)
        self.assertEqual(result['review_commit'],self.commit)
        self.assertTrue(result['complete'])

    def test_stale_pages_or_readme_are_rejected(self):
        for url in (publication.BASE,publication.BASE+'handbuch/',
                    'https://raw.githubusercontent.com/mojomedia1812/xVAULT/'+self.commit+'/README.md'):
            with self.subTest(url=url):
                self.overrides={url:b'outdated document'}
                with self.assertRaisesRegex(ValueError,'Stand weicht ab'):
                    publication.check(self.root,public_only=True)

    def test_unpublished_target_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'Zielversion'):
            publication.check(self.root,version='2026.12.08.1',public_only=True)

    def test_bad_public_signature_is_rejected_even_when_local_bytes_match(self):
        from resources.lib import release_security
        with patch.object(release_security,'PUBLIC_N',release_security.PUBLIC_N+2):
            with self.assertRaisesRegex(ValueError,'Signatur'):
                publication.check(self.root,public_only=True)

    def test_different_github_main_commit_is_rejected(self):
        self.overrides['https://api.github.com/repos/mojomedia1812/xVAULT/git/ref/heads/main']=json.dumps({'object':{'sha':'b'*40}}).encode()
        with self.assertRaisesRegex(ValueError,'GitHub main'):
            publication.check(self.root,public_only=True)

    def test_pending_pages_deployment_cannot_be_accepted_as_published(self):
        self.overrides['https://api.github.com/repos/mojomedia1812/xVAULT/deployments/123/statuses']=b'[{"state":"in_progress"}]'
        with self.assertRaisesRegex(ValueError,'Deployment ist noch nicht'):
            publication.check(self.root,public_only=True)
        self.assertNotIn(publication.BASE,self.fetched)

    def test_corrupted_download_or_metadata_is_rejected(self):
        release=json.loads((self.root/'docs/updates/release.json').read_text(encoding='utf-8'))['payload']['release']
        for relative in ('downloads/plugin.video.xvault-'+release['version']+'.zip',
                         'downloads/plugin.video.xvault-'+release['version']+'.zip.sha256',
                         'updates/nightly/addons.xml.md5'):
            with self.subTest(relative=relative):
                self.overrides={publication.BASE+relative:b'corrupt'}
                with self.assertRaises(ValueError):publication.check(self.root,public_only=True)

    def test_package_hash_and_signed_identity_are_both_checked(self):
        release=json.loads((self.root/'docs/updates/release.json').read_text(encoding='utf-8'))['payload']['release']
        package=(self.root/'docs/downloads'/('plugin.video.xvault-'+release['version']+'.zip')).read_bytes()
        envelope=json.loads((self.root/'docs/updates/versions'/(release['version']+'.json')).read_text(encoding='utf-8'))
        broken=copy.deepcopy(release);broken['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'SHA-256'):publication.verify_package(package,broken,envelope)
        broken=copy.deepcopy(release);broken['build_id']='wrong-build'
        with self.assertRaisesRegex(ValueError,'build_id'):publication.verify_package(package,broken,envelope)


if __name__ == '__main__':
    unittest.main()
