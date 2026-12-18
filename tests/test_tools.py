import unittest
from unittest.mock import patch

from edubot.calculator import calculate
from edubot.wiki import wikipedia, wikidata
from edubot.weather import weather


class CalculatorTests(unittest.TestCase):
    def test_arithmetic(self):
        for expression, expected in [("(12+3)*4", "60"), ("2**3", "8"),
                                     ("-5/2", "-2.5"), ("9//2", "4")]:
            self.assertEqual(calculate(expression), expected)

    def test_rejects_unsafe_or_excessive_input(self):
        for expression in ["__import__('os')", "x", "True", "2**100", "[1]*2"]:
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                calculate(expression)
        with self.assertRaises(ZeroDivisionError):
            calculate("1/0")


class ServiceTests(unittest.TestCase):
    @patch("edubot.wiki.get_json")
    def test_wikipedia(self, get_json):
        get_json.return_value = {"query": {"pages": [{"title": "Earth", "extract": "A planet."}]}}
        self.assertIn("A planet.", wikipedia("Earth"))

    @patch("edubot.wiki.get_json")
    def test_wikidata(self, get_json):
        get_json.return_value = {"search": [{"id": "Q2", "label": "Earth"}]}
        self.assertIn("Q2", wikidata("Earth"))

    @patch("edubot.weather.get_json")
    def test_weather(self, get_json):
        get_json.side_effect = [
            {"results": [{"name": "London", "latitude": 51, "longitude": 0}]},
            {"current": {"weather_code": 0, "temperature_2m": 20,
                         "apparent_temperature": 19, "relative_humidity_2m": 60,
                         "wind_speed_10m": 8, "time": "2026-01-01T12:00"}}]
        self.assertIn("Clear sky", weather("London"))

    @patch("edubot.wiki.get_json", return_value={})
    @patch("edubot.weather.get_json", return_value={})
    def test_missing_results(self, _, __):
        self.assertIn("No Wikipedia", wikipedia("missing"))
        self.assertIn("No Wikidata", wikidata("missing"))
        self.assertIn("Location not found", weather("missing"))
