---
name: wayfare-translate
description: Translate text between 20 languages (English, Urdu, Arabic, French, Spanish, German, Chinese, Hindi, Russian, Japanese, Korean, Italian, Portuguese, Turkish, Persian, Bengali, Dutch, Polish, Indonesian, Vietnamese) using the free MyMemory API. Use when the user asks to translate a word, sentence or short passage into or out of one of these languages.
summary: Quick text translation across 20 languages from your agent, with no API key.
version: 1.0.0
tags: [translation, languages, text]
keywords: [translate, translation, urdu, arabic, multilingual, mymemory]
use_cases:
  - Translate a message or short passage into another language
  - Check what a phrase in a foreign language means
  - Produce the same short text in several languages
---

# Wayfare Translate

Wayfare Translate turns text from one language into another. It runs a small
Python script that calls the free MyMemory Translation API. It needs Python 3
and an internet connection. It needs no API key and no extra packages.

## When to use it

Use this skill when the user wants text translated between any two of the
supported languages. If the user asks for a language that is not in the list
below, tell them it isn't supported rather than guessing.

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

## How to run it

1. Work out the source language and the target language, and map each to its
   code from the table. If the user didn't name the source language, infer it
   from the text.
2. Run `scripts/translate.py`, passing the text as one argument:

   ```bash
   python3 scripts/translate.py --from en --to ur "Where is the train station?"
   ```

   For long or multi-line text, pass it on standard input instead:

   ```bash
   python3 scripts/translate.py --from fr --to en < input.txt
   ```

3. The translation is printed to standard output. Give it to the user as is.
   If the script exits with an error, it prints a one-line reason to standard
   error; pass that reason on to the user.

Other options:

- `--list` prints every supported language code.
- `--email ADDRESS` passes a contact email to MyMemory, which raises its free
  daily limit. Only use it if the user gives you an address and asks for it.

## Limits

- Input is limited to 4,000 characters per run. The script splits longer text
  into pieces of under 500 bytes, as MyMemory requires, and joins the results.
- MyMemory has a free daily limit. When it is reached the script says so; ask
  the user to try again later.
- Translations come from MyMemory's translation memory and machine
  translation, so they may need a human check for anything important.

## Privacy

The text is sent to the MyMemory service (mymemory.translated.net) to be
translated. Don't use this skill for text the user wants kept private.
