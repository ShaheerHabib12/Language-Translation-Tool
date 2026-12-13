# Examples

These show how an agent should use the skill. The translated wording comes
from MyMemory at run time, so it is shown here as `<translation>`.

## 1. One sentence

**User:** How do I say "Where is the train station?" in Urdu?

**Agent runs:**

```bash
python3 scripts/translate.py --from en --to ur "Where is the train station?"
```

**Agent replies:**

> <translation>
>
> English → Urdu

## 2. A foreign phrase into English

**User:** What does "Je suis désolé pour le retard" mean?

**Agent runs:**

```bash
python3 scripts/translate.py --from fr --to en "Je suis désolé pour le retard"
```

**Agent replies:** gives the English translation, then "French → English".

## 3. Several languages

**User:** Give me "Thank you for your order" in Arabic, Spanish and Japanese.

**Agent runs** the script three times, once with each of `--to ar`,
`--to es` and `--to ja`, and replies with one line per language:

> **Arabic:** <translation>
> **Spanish:** <translation>
> **Japanese:** <translation>

## 4. A longer message from a file

**User:** Translate the attached note (message.txt) into German.

**Agent runs:**

```bash
python3 scripts/translate.py --from en --to de --json < message.txt
```

It reads `translation` from the JSON and gives it to the user.

## 5. Unsupported language

**User:** Translate this into Swahili.

**Agent replies:** Swahili isn't one of the 20 languages this skill covers,
and lists the nearest options only if the user asks.

## 6. Daily limit reached

The script prints `Error: The free MyMemory translation limit has been
reached. Try again later.` and exits with code 1.

**Agent replies:** The free translation service has hit its daily limit, so
please try again later.
