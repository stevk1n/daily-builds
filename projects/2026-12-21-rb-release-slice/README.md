# Release Slice

Extract one version’s notes from a Markdown changelog, ready to paste into a release draft. The source file is never edited.

```sh
ruby release_slice.rb sample.md 1.2.0
ruby test_release_slice.rb
```

Requires Ruby 3.0+ and no gems. Use bracketed level-two headings such as `## [1.2.0] - 2026-12-21` or `## [Unreleased]`. Matching is exact and case-sensitive. The tool preserves subheadings and fenced code, and stops at the next level-one or level-two heading outside a fence. If the changelog has a conventional reference link for the selected version, the tool includes it. Other references are not resolved: this is a targeted changelog reader, not a general Markdown parser. A missing or duplicate matching heading returns a nonzero exit code without writing release notes.
