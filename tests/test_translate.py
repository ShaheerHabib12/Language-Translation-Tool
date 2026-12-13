"""Tests for agent-skill/wayfare-translate/scripts/translate.py.

The network is never used: urllib.request.urlopen is replaced with a fake.
Run from the repository root:  python3 -m unittest discover -s tests
"""

import importlib.util
import io
import json
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "agent-skill" / "wayfare-translate" / "scripts" / "translate.py"
spec = importlib.util.spec_from_file_location("wayfare_translate", SCRIPT)
translate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(translate)


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def api_reply(text, status=200):
    body = {"responseStatus": status, "responseData": {"translatedText": text}}
    return FakeResponse(json.dumps(body).encode("utf-8"))


class SplitIntoChunksTests(unittest.TestCase):
    CASES = {
        "short": "Hello world.",
        "leading punctuation": "...hi there",
        "one long word": "a" * 1200,
        "urdu": "اردو " * 300,
        "mixed scripts and lines": "First line\nSecond line!  Third? 你好。" * 40,
        "many words": "word " * 900,
    }

    def test_every_piece_fits_the_api_limit(self):
        for label, text in self.CASES.items():
            with self.subTest(label):
                pieces = translate.split_into_chunks(text)
                self.assertTrue(pieces)
                self.assertTrue(all(translate.byte_len(p) <= translate.MAX_CHUNK_BYTES for p in pieces))

    def test_pieces_join_back_to_the_original(self):
        for label, text in self.CASES.items():
            with self.subTest(label):
                self.assertEqual("".join(translate.split_into_chunks(text)).strip(), text.strip())

    def test_short_text_is_one_piece(self):
        self.assertEqual(translate.split_into_chunks("Hello."), ["Hello."])

    def test_whitespace_only_gives_no_pieces(self):
        self.assertEqual(translate.split_into_chunks("   \n  "), [])


class TranslateTests(unittest.TestCase):
    def test_translates_and_decodes_html_entities(self):
        with mock.patch.object(translate.urllib.request, "urlopen", return_value=api_reply("It&#39;s fine")):
            self.assertEqual(translate.translate("It is fine", "en", "fr"), "It's fine")

    def test_long_text_is_sent_in_several_requests(self):
        calls = []

        def fake(request, timeout):
            calls.append(request.full_url)
            return api_reply("ok.")

        with mock.patch.object(translate.urllib.request, "urlopen", side_effect=fake):
            result = translate.translate_detailed("Sentence number one. " * 60, "en", "de")
        self.assertGreater(len(calls), 1)
        self.assertEqual(result["pieces"], len(calls))
        self.assertTrue(all("langpair=en%7Cde" in url for url in calls))

    def test_email_is_passed_as_de_parameter(self):
        seen = {}

        def fake(request, timeout):
            seen["url"] = request.full_url
            return api_reply("hola")

        with mock.patch.object(translate.urllib.request, "urlopen", side_effect=fake):
            translate.translate("hello", "en", "es", email="me@example.com")
        self.assertIn("de=me%40example.com", seen["url"])

    def test_quota_warning_text_is_an_error(self):
        warning = api_reply("MYMEMORY WARNING: YOU USED ALL AVAILABLE FREE TRANSLATIONS FOR TODAY")
        with mock.patch.object(translate.urllib.request, "urlopen", return_value=warning):
            with self.assertRaisesRegex(translate.TranslationError, "limit"):
                translate.translate("hello", "en", "fr")

    def test_http_429_is_reported_as_the_daily_limit(self):
        error = urllib.error.HTTPError("url", 429, "Too Many Requests", {}, None)
        with mock.patch.object(translate.urllib.request, "urlopen", side_effect=error):
            with self.assertRaisesRegex(translate.TranslationError, "limit"):
                translate.translate("hello", "en", "fr")

    def test_network_failure_is_reported(self):
        error = urllib.error.URLError("no route")
        with mock.patch.object(translate.urllib.request, "urlopen", side_effect=error):
            with self.assertRaisesRegex(translate.TranslationError, "Could not reach"):
                translate.translate("hello", "en", "fr")

    def test_api_error_status_is_reported(self):
        body = {"responseStatus": 403, "responseDetails": "INVALID LANGUAGE PAIR", "responseData": {}}
        reply = FakeResponse(json.dumps(body).encode())
        with mock.patch.object(translate.urllib.request, "urlopen", return_value=reply):
            with self.assertRaisesRegex(translate.TranslationError, "INVALID LANGUAGE PAIR"):
                translate.translate("hello", "en", "fr")

    def test_input_checks(self):
        with self.assertRaisesRegex(translate.TranslationError, "no text"):
            translate.translate("   ", "en", "fr")
        with self.assertRaisesRegex(translate.TranslationError, "Unsupported"):
            translate.translate("hello", "en", "sw")
        with self.assertRaisesRegex(translate.TranslationError, "different"):
            translate.translate("hello", "en", "en")
        with self.assertRaisesRegex(translate.TranslationError, "4000"):
            translate.translate("a" * 4001, "en", "fr")

    def test_twenty_languages(self):
        self.assertEqual(len(translate.LANGUAGES), 20)


class CommandLineTests(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = translate.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_plain_output(self):
        with mock.patch.object(translate.urllib.request, "urlopen", return_value=api_reply("Bonjour")):
            code, out, _ = self.run_cli("--from", "en", "--to", "fr", "Hello")
        self.assertEqual((code, out.strip()), (0, "Bonjour"))

    def test_json_output(self):
        with mock.patch.object(translate.urllib.request, "urlopen", return_value=api_reply("Bonjour")):
            code, out, _ = self.run_cli("--to", "fr", "--json", "Hello")
        data = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(data["translation"], "Bonjour")
        self.assertEqual((data["source"], data["target"], data["target_name"]), ("en", "fr", "French"))

    def test_error_exit_code_and_json_error(self):
        code, out, err = self.run_cli("--to", "xx", "--json", "Hello")
        self.assertEqual(code, 1)
        self.assertIn("error", json.loads(out))
        self.assertIn("Unsupported", err)

    def test_list(self):
        code, out, _ = self.run_cli("--list")
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().splitlines()), 20)


if __name__ == "__main__":
    unittest.main()
