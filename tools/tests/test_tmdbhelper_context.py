import unittest
from unittest.mock import Mock

from resources.lib.tmdbhelper_context import widget_params


class TMDbHelperContextTests(unittest.TestCase):
    def item(self, media_type, query):
        item = Mock()
        item.getPath.return_value = 'plugin://plugin.video.themoviedb.helper/?' + query
        item.getProperty.side_effect = {
            'tvshow.year': '2012',
            'tvshow.originaltitle': 'Original Show',
            'tvshow.premiered': '2012-01-02',
        }.get
        item.getArt.return_value = 'poster.jpg'
        tag = item.getVideoInfoTag.return_value
        tag.getMediaType.return_value = media_type
        tag.getTitle.return_value = 'Title, with "quotes"'
        tag.getOriginalTitle.return_value = 'Original Title'
        tag.getTVShowTitle.return_value = 'Show Title'
        tag.getYear.return_value = 2026
        tag.getSeason.return_value = 2
        tag.getEpisode.return_value = 3
        tag.getPremieredAsW3C.return_value = '2026-03-04'
        tag.getUniqueID.side_effect = {
            'imdb': 'tt7654321',
            'tmdb': '567',
            'tvshow.tmdb': '423',
            'tvshow.imdb': 'tt1234567',
        }.get
        return item

    def test_movie_keeps_its_identity_and_title(self):
        params = widget_params(self.item('movie', 'info=play&tmdb_id=567'))
        self.assertEqual(params['action'], 'manualTMDbHelper')
        self.assertEqual(params['title'], 'Title, with "quotes"')
        self.assertEqual(params['tmdb_id'], '567')
        self.assertEqual(params['imdb_id'], 'tt7654321')
        self.assertEqual(params['year'], 2026)

    def test_special_uses_show_identity_but_preserves_episode_details(self):
        params = widget_params(self.item('episode', 'info=play&tmdb_id=423&season=0&episode=1'))
        self.assertEqual(params['title'], 'Show Title')
        self.assertEqual(params['tmdb_id'], '423')
        self.assertEqual(params['imdb_id'], 'tt1234567')
        self.assertEqual(params['year'], '2012')
        self.assertEqual(params['premiered'], '2012-01-02')
        self.assertEqual((params['season'], params['episode']), (0, 1))
        self.assertEqual(params['episode_title'], 'Title, with "quotes"')
        self.assertEqual(params['episode_premiered'], '2026-03-04')

    def test_missing_episode_url_coordinates_use_the_video_tag(self):
        params = widget_params(self.item('episode', 'info=play'))
        self.assertEqual((params['season'], params['episode']), (2, 3))
        self.assertEqual(params['tmdb_id'], '423')

    def test_invalid_url_id_falls_back_to_the_series_id_and_never_uses_an_episode_id(self):
        item = self.item('episode', 'info=play&tmdb_id=0')
        self.assertEqual(widget_params(item)['tmdb_id'], '423')
        item.getVideoInfoTag.return_value.getUniqueID.side_effect = {'tmdb': '567', 'imdb': 'tt7654321'}.get
        self.assertIsNone(widget_params(item))

    def test_rejects_another_addon_series_folders_and_invalid_episode_numbers(self):
        other_addon = self.item('movie', '')
        other_addon.getPath.return_value = 'plugin://plugin.video.themoviedb.helper.extra/?info=play'
        self.assertIsNone(widget_params(other_addon))
        self.assertIsNone(widget_params(self.item('tvshow', 'info=seasons')))
        self.assertIsNone(widget_params(self.item('episode', 'season=2&episode=0')))
