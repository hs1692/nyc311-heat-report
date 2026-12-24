import unittest
from unittest.mock import Mock

from src.nyc311_extract import API_URL, FIELDS, fetch_heat_requests


def record(key, **extra):
    return {"unique_key": key, "agency": "HPD",
            "complaint_type": "HEAT/HOT WATER", **extra}


def getter(*pages):
    responses = []
    for batch in pages:
        response = Mock()
        response.json.return_value = batch
        responses.append(response)
    return Mock(side_effect=responses)


class ExtractionTests(unittest.TestCase):
    def test_disjoint_pages_and_short_final_page(self):
        get = getter([record("10"), record("9")], [record("8")])
        result = fetch_heat_requests(page_size=2, max_pages=4, get=get)
        self.assertEqual([r["unique_key"] for r in result.records], ["10", "9", "8"])
        self.assertEqual((result.pages_requested, result.exhausted), (2, True))
        self.assertEqual(get.call_count, 2)
        for index, call in enumerate(get.call_args_list):
            self.assertEqual(call.args, (API_URL,))
            params = call.kwargs["params"]
            self.assertEqual(params["$offset"], index * 2)
            self.assertEqual(params["$limit"], 2)
            self.assertEqual(params["$order"], "created_date DESC, unique_key DESC")
            self.assertEqual(params["$where"], "agency = 'HPD' AND complaint_type = 'HEAT/HOT WATER'")
            self.assertEqual(call.kwargs["timeout"], 30)
        self.assertEqual(tuple(result.records[0]), FIELDS)
        self.assertIsNone(result.records[0]["closed_date"])

    def test_exact_page_cap_is_not_reported_as_exhaustion(self):
        get = getter([record("10"), record("9")], [record("8"), record("7")])
        result = fetch_heat_requests(page_size=2, max_pages=2, get=get)
        self.assertEqual((len(result.records), result.pages_requested, result.exhausted), (4, 2, False))
        self.assertEqual(get.call_count, 2)

    def test_empty_first_page(self):
        result = fetch_heat_requests(get=getter([]))
        self.assertEqual((result.records, result.pages_requested, result.exhausted), ([], 1, True))

    def test_duplicate_across_pages(self):
        get = getter([record("10"), record("9")], [record("9")])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            fetch_heat_requests(page_size=2, get=get)

    def test_duplicate_inside_page(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            fetch_heat_requests(get=getter([record("10"), record("10")]))

    def test_missing_id_and_wrong_scope(self):
        for bad in (record(None), record("1", agency="DOT")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                fetch_heat_requests(get=getter([bad]))

    def test_invalid_page_limits(self):
        get = Mock()
        for args in ({"page_size": 0}, {"max_pages": -1}, {"page_size": True}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                fetch_heat_requests(get=get, **args)
        get.assert_not_called()

    def test_http_error_stops_before_json(self):
        response = Mock()
        response.raise_for_status.side_effect = RuntimeError("HTTP error")
        get = Mock(return_value=response)
        with self.assertRaisesRegex(RuntimeError, "HTTP error"):
            fetch_heat_requests(get=get)
        response.json.assert_not_called()

    def test_invalid_page_shape(self):
        with self.assertRaisesRegex(ValueError, "Invalid page"):
            fetch_heat_requests(get=getter({"error": "not a list"}))


if __name__ == "__main__":
    unittest.main()
