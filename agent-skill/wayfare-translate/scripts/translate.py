#!/usr/bin/env python3
"""Wayfare translate: translate text between 20 languages from the command line.

Uses the free MyMemory Translation API (https://mymemory.translated.net/).
Needs only the Python 3 standard library. No API key is required.

Usage:
  python3 translate.py --from en --to ur "Hello, how are you?"
  echo "Bonjour" | python3 translate.py --from fr --to en
  python3 translate.py --from en --to ja --json "Good morning"
  python3 translate.py --list

Exit codes: 0 success, 1 translation error (message on stderr), 2 bad arguments.

What this script does, for anyone auditing it: it reads text from its
argument or standard input, sends it to the MyMemory API over HTTPS in pieces
of under 500 bytes, and prints the result. It writes no files, installs
nothing, reads no environment variables and needs no credentials.
"""

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API_URL = "https://api.mymemory.translated.net/get"
MAX_CHUNK_BYTES = 450  # MyMemory accepts at most 500 bytes of text per request
MAX_INPUT_CHARS = 4000
TIMEOUT_SECONDS = 15

LANGUAGES = {
    "en": "English", "ur": "Urdu", "ar": "Arabic", "fr": "French",
    "es": "Spanish", "de": "German", "zh": "Chinese", "hi": "Hindi",
    "ru": "Russian", "ja": "Japanese", "ko": "Korean", "it": "Italian",
    "pt": "Portuguese", "tr": "Turkish", "fa": "Persian", "bn": "Bengali",
    "nl": "Dutch", "pl": "Polish", "id": "Indonesian", "vi": "Vietnamese",
}

SENTENCE_RE = re.compile(r"[^.!?。！？؟\n]*(?:[.!?。！？؟\n]+\s*|$)")


class TranslationError(Exception):
    pass


def byte_len(text):
    return len(text.encode("utf-8"))


def split_into_chunks(text):
    """Split text into pieces of at most MAX_CHUNK_BYTES, at sentence or word
    boundaries where possible. Joining the pieces gives back the original text."""
    chunks = []
    current = ""

    def push():
        nonlocal current
        if current.strip():
            chunks.append(current)
        current = ""

    for sentence in filter(None, SENTENCE_RE.findall(text)):
        if byte_len(current + sentence) <= MAX_CHUNK_BYTES:
            current += sentence
            continue
        push()
        if byte_len(sentence) <= MAX_CHUNK_BYTES:
            current = sentence
            continue
        for word in re.split(r"(\s+)", sentence):
            if byte_len(current + word) <= MAX_CHUNK_BYTES:
                current += word
                continue
            push()
            for ch in word:
                if byte_len(current + ch) > MAX_CHUNK_BYTES:
                    push()
                current += ch
    push()
    return chunks


def translate_chunk(chunk, source, target, email=None):
    params = {"q": chunk.strip(), "langpair": f"{source}|{target}"}
    if email:
        params["de"] = email
    url = f"{API_URL}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": "wayfare-translate/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        if err.code == 429:
            raise TranslationError("The free MyMemory translation limit has been reached. Try again later.")
        raise TranslationError(f"The translation service returned HTTP {err.code}.")
    except (urllib.error.URLError, TimeoutError) as err:
        raise TranslationError(f"Could not reach the translation service: {err}")

    translated = (data.get("responseData") or {}).get("translatedText") or ""
    status = str(data.get("responseStatus", "200"))
    if status == "429" or "MYMEMORY WARNING" in translated.upper():
        raise TranslationError("The free MyMemory translation limit has been reached. Try again later.")
    if status != "200":
        raise TranslationError(data.get("responseDetails") or "Translation failed.")
    if not translated:
        raise TranslationError("The translation service returned no text.")

    lead = chunk[: len(chunk) - len(chunk.lstrip())]
    trail = chunk[len(chunk.rstrip()):]
    return lead + html.unescape(translated) + trail


def translate_detailed(text, source, target, email=None):
    """Translate text and return a dict with the result and some metadata."""
    text = text.strip()
    if not text:
        raise TranslationError("There is no text to translate.")
    if len(text) > MAX_INPUT_CHARS:
        raise TranslationError(f"The text is longer than {MAX_INPUT_CHARS} characters. Split it and translate each part.")
    for code in (source, target):
        if code not in LANGUAGES:
            raise TranslationError(f"Unsupported language code '{code}'. Run with --list to see the supported codes.")
    if source == target:
        raise TranslationError("The source and target languages must be different.")
    chunks = split_into_chunks(text)
    translation = "".join(translate_chunk(c, source, target, email) for c in chunks).strip()
    return {
        "source": source,
        "source_name": LANGUAGES[source],
        "target": target,
        "target_name": LANGUAGES[target],
        "text": text,
        "translation": translation,
        "pieces": len(chunks),
        "provider": "MyMemory",
    }


def translate(text, source, target, email=None):
    """Translate text and return only the translated string."""
    return translate_detailed(text, source, target, email)["translation"]


def _use_utf8_output():
    """Windows consoles may default to a code page that can't print Urdu,
    Arabic or Chinese, so switch standard output and error to UTF-8."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _use_utf8_output()
    parser = argparse.ArgumentParser(description="Translate text between 20 languages using the free MyMemory API.")
    parser.add_argument("text", nargs="?", help="Text to translate. If left out, text is read from standard input.")
    parser.add_argument("--from", dest="source", default="en", help="Source language code (default: en)")
    parser.add_argument("--to", dest="target", help="Target language code, for example ur, fr or ja")
    parser.add_argument("--email", help="Optional contact email passed to MyMemory, which raises its free daily limit")
    parser.add_argument("--json", action="store_true", help="Print the result as JSON (handy for agents and scripts)")
    parser.add_argument("--list", action="store_true", help="List the supported language codes and exit")
    args = parser.parse_args(argv)

    if args.list:
        if args.json:
            print(json.dumps(LANGUAGES, ensure_ascii=False, indent=2))
        else:
            for code, name in LANGUAGES.items():
                print(f"{code}\t{name}")
        return 0
    if not args.target:
        parser.error("--to is required (run with --list to see the language codes)")

    text = args.text if args.text is not None else sys.stdin.read()
    try:
        result = translate_detailed(text, args.source.lower(), args.target.lower(), args.email)
    except TranslationError as err:
        if args.json:
            print(json.dumps({"error": str(err)}, ensure_ascii=False))
        print(f"Error: {err}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(result["translation"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
