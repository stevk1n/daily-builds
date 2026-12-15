# Locale Lens

Check two game translation files before release. Find missing, extra, or blank strings, duplicate JSON keys, and accidentally changed placeholders. Translations can move placeholders but must keep the same names and count.

From this directory, with Python 3.9+:

```sh
python locale_lens.py example-en.json example-fr.json
python -m unittest -v
```

Replace the example paths with your own. Input is UTF-8 JSON with a flat object of string-to-string entries. Use named placeholders like `{player}`; double braces for literal braces (`{{` or `}}`). Format specifications and nested objects are not supported. The tool never edits your files.

Exit status: 0 for clean, 1 for differences, 2 for unreadable or invalid input.
