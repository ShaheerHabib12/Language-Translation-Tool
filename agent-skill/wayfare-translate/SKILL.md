---
name: wayfare-translate
description: Use when the user asks to translate text, asks "how do I say this in Urdu/Arabic/French...", wants a message or passage put into another language, asks what a foreign phrase means in English, or wants the same short text in several languages. Covers 20 languages (English, Urdu, Arabic, French, Spanish, German, Chinese, Hindi, Russian, Japanese, Korean, Italian, Portuguese, Turkish, Persian, Bengali, Dutch, Polish, Indonesian, Vietnamese) through the free MyMemory API, with no API key.
summary: Translate text between 20 languages from your agent with one Python script. No API key, no installs.
version: 1.1.0
tags: [translation, languages, multilingual, localization, text]
keywords: [translate, translation, urdu, arabic, hindi, french, spanish, multilingual, mymemory]
use_cases:
  - Translate an email, chat message or short passage into another language
  - Check what a phrase in a foreign language means in English
  - Produce the same short text in several languages at once
  - Translate UI strings or short documentation snippets during development
---

# Wayfare Translate

Translate text between 20 languages by running `scripts/translate.py`. The
script uses only the Python 3 standard library and calls the free MyMemory
Translation API over HTTPS. It needs no API key, writes no files and installs
nothing.

## Requirements

- Python 3.10 or newer (`python3`, or `python` / `py` on Windows)
- Internet access to `api.mymemory.translated.net`

## Supported languages

| Code | Language | Code | Language |
|------|----------|------|----------|
| en | English | it | Italian |
| ur | Urdu | pt | Portuguese |
| ar | Arabic | tr | Turkish |
| fr | French | fa | Persian |
| es | Spanish | bn | Bengali |
| de | German | nl | Dutch |
| zh | Chinese | pl | Polish |
| hi | Hindi | id | Indonesian |
| ru | Russian | vi | Vietnamese |
| ja | Japanese | ko | Korean |

If the user asks for a language that isn't in this table, say it isn't
supported. Don't guess a code.

## Steps

1. **Pick the languages.** Map the target language the user named to its code.
   If they didn't name the source language, infer it from the text. If you
   can't tell, ask.
2. **Run the script.** Pass short text as one argument:

   ```bash
   python3 scripts/translate.py --from en --to ur "Where is the train station?"
   ```

   Pass long or multi-line text on standard input, so quoting can't break it:

   ```bash
   python3 scripts/translate.py --from fr --to en < message.txt
   ```

   On Windows, use `python` or `py` in place of `python3`.
3. **For several target languages,** run the script once per language.
4. **Read the result.** Plain mode prints only the translation. Add `--json`
   when you need structured output (see below).
5. **Reply to the user** using the output format below.

## Options

| Option | Meaning |
|---|---|
| `--from CODE` | Source language (default `en`) |
| `--to CODE` | Target language (required) |
| `--json` | Print a JSON object instead of plain text |
| `--list` | Print the supported codes (add `--json` for a JSON object) |
| `--email ADDRESS` | Contact email passed to MyMemory, which raises its free daily limit. Use only if the user gives an address and asks for this. |

## Output

Plain mode prints the translated text and nothing else.

`--json` prints:

```json
{
  "source": "en",
  "source_name": "English",
  "target": "ur",
  "target_name": "Urdu",
  "text": "Where is the train station?",
  "translation": "<translated text>",
  "pieces": 1,
  "provider": "MyMemory"
}
```

`pieces` is how many requests the text was split into (MyMemory takes at most
500 bytes per request).

**Errors:** the script exits with code 1 and prints `Error: <reason>` on
standard error (and `{"error": "<reason>"}` on standard output with
`--json`). Exit code 2 means the arguments were wrong. Tell the user the
reason in plain words; don't retry more than once.

## How to answer the user

- Put the translation first, on its own, so it's easy to copy.
- Name the language pair in a short line, for example "English → Urdu".
- For several languages, give one labelled line per language.
- For anything important (legal, medical, signage), add one line suggesting a
  fluent speaker checks it, since the result is machine translation.

See `examples/examples.md` for worked requests and replies, and
`references/languages.md` for language notes.

## Limits

- Up to 4,000 characters per run. Split longer text and run it in parts.
- MyMemory has a free daily limit. When it's reached the script says so; tell
  the user to try again later.

## Privacy

The text is sent to the MyMemory service to be translated. Don't send text
the user wants kept private, and tell them this if they ask.
