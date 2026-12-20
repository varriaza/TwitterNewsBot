from unittest import TestCase
from unittest.mock import Mock, mock_open, patch

from twitter.get_tweets import get_tweets


def page(day, cursor=None):
    response = Mock(status_code=200)
    response.json.return_value = {
        "status": "success",
        "data": {"tweets": [{
            "author": {"userName": "lab"}, "text": day,
            "createdAt": f"Thu Apr {day} 12:00:00 +0000 2025",
        }]},
        "has_next_page": bool(cursor), "next_cursor": cursor,
    }
    return response


@patch("requests.request")
class DailyCollectionTests(TestCase):
    def collect(self, keys="blipbird_api_key: new\ntwitter_api_io_key: old\nblipbird_max_pages: 3"):
        with patch("builtins.open", mock_open(read_data=keys)):
            return get_tweets("lab", "2025-04-10")

    def test_short_pages_and_date_cutoff(self, request):
        request.side_effect = [page("11", "a"), page("10", "b"), page("09", "c")]
        self.assertEqual([t.text for t in self.collect()], ["10"])
        self.assertEqual(request.call_count, 3)
        for call, cursor in zip(request.call_args_list, ("", "a", "b")):
            self.assertEqual(call.args[1], "https://api.blipbird.com/twitter/user/last_tweets")
            self.assertEqual(call.kwargs["headers"], {"X-API-Key": "new"})
            self.assertEqual(call.kwargs["params"]["cursor"], cursor)
            self.assertFalse(call.kwargs["allow_redirects"])

    def test_duplicate_cursor_stops_before_another_charge(self, request):
        request.side_effect = [page("11", "a"), page("10", "a")]
        with self.assertRaisesRegex(ValueError, "cursor"):
            self.collect()
        self.assertEqual(request.call_count, 2)

    def test_one_page_default_reports_incomplete_day(self, request):
        request.return_value = page("11", "next")
        with self.assertRaisesRegex(ValueError, "blipbird_max_pages"):
            self.collect("blipbird_api_key: new")
        request.assert_called_once()

    def test_old_key_stays_on_legacy_host(self, request):
        request.return_value = page("10")
        self.assertEqual(len(self.collect("twitter_api_io_key: old")), 1)
        self.assertEqual(request.call_args.args[1], "https://api.twitterapi.io/twitter/user/last_tweets")
        self.assertEqual(request.call_args.kwargs["headers"], {"X-API-Key": "old"})

    def test_provider_error_aborts_instead_of_ranking_a_partial_day(self, request):
        request.return_value = Mock(status_code=200)
        request.return_value.json.return_value = {"status": "error", "data": {"tweets": []}}
        with self.assertRaises(RuntimeError):
            self.collect()
        request.assert_called_once()
