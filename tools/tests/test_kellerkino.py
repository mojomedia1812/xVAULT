"""Kellerkino title, episode and source parsing with synthetic responses."""

import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).resolve().parents[2]


def thumbnail(path, title):
    return f'<a class="movie-thumb" href="{path}"><img alt="{title}"></a>'


def detail(title, year, post_id, imdb='', media='Movie'):
    schema = {'@context': 'https://schema.org', '@type': media, 'name': title,
              'datePublished': '2026-03-19'}
    if imdb:
        schema['sameAs'] = [f'https://www.imdb.com/title/{imdb}/']
    return (f'<h1>{title}</h1><div class="info-row info-row-jahr">Jahr:'
            f'<a href="/xfsearch/year/{year}/">{year}</a></div>'
            f'<div id="streams" data-news-id="{post_id}"></div>'
            f'<script type="application/ld+json">{json.dumps(schema)}</script>')


def stream(primary_id, season=0, episode=0, platform='voe'):
    return {'season': season, 'episode': episode, 'platform': platform,
            'language': 'german', 'voice': 'default', 'primary_id': primary_id}


class KellerkinoTests(unittest.TestCase):
    def setUp(self):
        module_name = 'kellerkino_under_test'
        spec = importlib.util.spec_from_file_location(module_name, ROOT / 'sites' / 'kellerkino.py')
        module = importlib.util.module_from_spec(spec)
        dependencies = {
            module_name: module,
            'resources.lib.control': SimpleNamespace(getSetting=lambda key, default='': default),
            'resources.lib.log_utils': SimpleNamespace(log=Mock(), LOGERROR=4),
            'resources.lib.requestHandler': SimpleNamespace(cRequestHandler=Mock(side_effect=AssertionError('live request'))),
        }
        with patch.dict(sys.modules, dependencies):
            spec.loader.exec_module(module)
            self.scraper = module.source()
        self.scraper._request = self.request
        self.catalog = ''
        self.details = {}
        self.streams = {}
        self.requests = []
        self.request_hosts = []

    def request(self, url, accept='text/html', referer=None):
        target = urlsplit(url)
        self.request_hosts.append(target.hostname)
        self.assertIn(target.hostname, ('kellerkino.to', 'www.kellerkino.to'))
        self.requests.append(target.path)
        params = parse_qs(target.query)
        if target.path == '/' and params.get('do') == ['search']:
            self.assertEqual(params.get('subaction'), ['search'])
            self.assertTrue(params.get('story'))
            return self.catalog
        if target.path == '/engine/ajax/controller.php':
            post = params['post_id'][0]
            self.requests.append(f'streams:{post}')
            return json.dumps(self.streams[post])
        return self.details[target.path]

    def add_title(self, path, title, year, post_id, imdb='', media='Movie', sources=()):
        self.catalog += thumbnail(path, title)
        self.details[path] = detail(title, year, post_id, imdb, media)
        self.streams[str(post_id)] = {'ok': True, 'kind': 'movie' if media == 'Movie' else 'serial',
                                      'sources': list(sources)}

    def test_inception_requires_matching_title_and_imdb(self):
        self.add_title('/filme/10-inception-the-cobol-job.html', 'Inception: The Cobol Job', 2010, 10,
                       'tt1790736', sources=[stream('decoytitle01')])
        self.add_title('/filme/11-inception.html', 'Inception', 2010, 11,
                       'tt0000011', sources=[stream('decoyimdb001')])
        self.add_title('/filme/3743-inception.html', 'Inception', 2010, 3743,
                       'tt1375666', sources=[stream('fixturevoe01')])

        rows = self.scraper.run(['Inception'], 2010, imdb='tt1375666')

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['movie_identity']['imdb'], 'tt1375666')
        self.assertEqual(rows[0]['movie_identity']['year'], '2010')
        self.assertEqual(rows[0]['language'], 'de')
        self.assertEqual([request for request in self.requests if request.startswith('streams:')], ['streams:3743'])
        self.assertEqual(self.scraper.resolve(rows[0]['url']), rows[0]['url'])

    def test_release_year_without_imdb_uses_details_instead_of_upload_date(self):
        self.add_title('/filme/111-forrest-gump.html', 'Forrest Gump', 1995, 111,
                       sources=[stream('wrongyear001')])
        self.add_title('/filme/112-forrest-gump.html', 'Forrest Gump', 1994, 112,
                       sources=[stream('rightyear001')])

        rows = self.scraper.run(['Forrest Gump'], 1994)

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['movie_identity']['year'], '1994')
        self.assertEqual([request for request in self.requests if request.startswith('streams:')], ['streams:112'])

    def test_series_results_match_exact_episode_across_seasons(self):
        self.add_title('/filme/180-yellowjackets.html', 'Yellowjackets', 2021, 180,
                       sources=[stream('filmdecoy001')])
        self.add_title('/serien/179-yellowjackets.html', 'Yellowjackets', 2021, 179,
                       'tt11041332', 'TVSeries', sources=[stream('seasonone001', 1, 2),
                           stream('seasonone002', 1, 3), stream('seasontwo001', 2, 2)])

        rows = self.scraper.run(['Yellowjackets'], 2021, season='2', episode='2', imdb='tt11041332')

        self.assertEqual(len(rows), 1)
        self.assertTrue(urlsplit(rows[0]['url']).path.endswith('/seasontwo001'))
        self.assertNotIn('/filme/180-yellowjackets.html', self.requests)

    def test_primary_imdb_reference_survives_malformed_tvseries_metadata(self):
        path = '/serien/179-yellowjackets.html'
        self.add_title(path, 'Yellowjackets', 2021, 179, 'tt11041332', 'TVSeries',
                       sources=[stream('seasontwo001', 2, 1)])
        self.details[path] = self.details[path].replace('"datePublished":', '"count": 2 635, "datePublished":')

        self.assertEqual(self.scraper.run(['Yellowjackets'], 2021, 2, 1, 'tt1111111'), [])
        self.assertNotIn('streams:179', self.requests)
        self.assertEqual(len(self.scraper.run(['Yellowjackets'], 2021, 2, 1, 'tt11041332')), 1)

    def test_skips_bad_platforms_and_ids_and_deduplicates_before_playback(self):
        good = stream('fixturevoe02')
        self.catalog += thumbnail('https://outside.invalid/filme/190-fight-club.html', 'Fight Club')
        self.add_title('/filme/191-fight-club.html', 'Fight Club', 1999, 191,
                       'tt0137523', sources=[good, good, stream('fixturebad01', platform='unknown-hoster'),
                           stream('x/../../y'), stream('https://outside.invalid/evil'), stream('')])

        rows = self.scraper.run(['Fight Club'], 1999, imdb='tt0137523')

        self.assertEqual(len(rows), 1)
        url = urlsplit(rows[0]['url'])
        self.assertEqual(url.scheme, 'https')
        self.assertEqual(url.hostname, 'voe.sx')
        self.assertTrue(url.path.endswith('/fixturevoe02'))
        self.assertNotIn('outside.invalid', self.request_hosts)
        for unsafe in (None, 'https://outside.invalid/e/fixturevoe02', rows[0]['url'] + '?redirect=other'):
            self.assertIsNone(self.scraper.resolve(unsafe))


if __name__ == '__main__':
    unittest.main()
