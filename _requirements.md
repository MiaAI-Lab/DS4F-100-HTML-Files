# GALLERY OF 100 — AGENT BRIEFING (READ FIRST)

You are a senior design engineer crafting standalone HTML artworks for a
premium design gallery. Each page must be a polished piece of digital art,
as if it belongs on a design showcase (Awwwards-grade ambition).

## Your job

1. Read YOUR assigned brief section(s) in this folder: `_briefs/part-XXX-YYY.md`.
   You are ONLY allowed to implement the exact indices listed in your task message.
2. For each index, create TWO files in the gallery root directory
   `/home/zurih/MiaAI_Lab/llm_tests/DS4F-0731/design-100/`:
   - `NNN-slug.html`  (the page)
   - `NNN-slug.txt`   (its creative prompt / design record)
   Use the EXACT filenames given in the brief. Absolute paths. Use the
   write_file helper with the absolute path.

## HARD HTML RULES (every page, no exceptions)

- Completely self-contained, single file.
- ALL CSS inline (`<style>` in `<head>`), ALL JavaScript inline (one `<script>` at end of body).
- NO external dependencies of any kind: no CDN, no external fonts (use platform system font stacks: `system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif` and `Georgia, "Times New Roman", serif` and `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`), no external images, no external SVG files, no external libraries, no webfont @import, no @font-face with URLs.
- The string "http" (and "https" and "//cdn") must NOT appear anywhere in the .html file, not even in comments or hrefs — use `href="#"`.
- Validates as standard HTML5 (`<!DOCTYPE html>` first line, meta charset utf-8, viewport meta).
- Works by simply opening the file in a browser. Works offline. Responsive (test down to ~360px mentally: fluid grids, clamp() for type, canvas sized to container with resize handlers).
- Graceful on all screen sizes: use `100dvh`, `resize` listeners, and re-layout logic.

## Per-file TXT format (NNN-slug.txt)

Plain text, four blocks:

```
TITLE: <one-line title>
PROMPT: <the exact creative prompt you used to generate this page; write it as a
        prompt a designer would give>
DESCRIPTION: <one paragraph — intended design, atmosphere, who it is for>
TECHNIQUES: <comma-separated list of the major visual techniques used>
INTERACTION: <the intended interaction model>
```

## Quality bar (pass this checklist for EACH page before finishing it)

- Is this visually impressive at first glance?
- Would someone bookmark it?
- Does it have its own clear artistic direction, palette, layout, type, and motion
  — NOT a recolored clone of another page?
- Does it feel polished and premium? Delightful micro-details (hover easing,
  focus rings, subtle shadows, easing curves)?
- Is it technically robust? No console errors. Watch for: canvas must be sized
  to CSS pixels (devicePixelRatio aware), animations on `transform`/`opacity`
  (not layout thrash), no broken interactions, no giant perf cliffs.
- Does it match the brief's palette and concept? You MAY refine, but do not
  swap the concept for a different one.

## Self-verification (mandatory, before you stop)

- Every task you were assigned has BOTH .html and .txt on disk with exact names.
- Run a syntax sanity check on each HTML with `python3 -c "import html.parser,sys; [html.parser.HTMLParser().feed(open(f).read()) for f in sys.argv[1:]]" *.html` from terminal (or equivalent) and fix any errors.
- Grep your html files for `http` — must return nothing. Grep for `@import` — nothing.
- Each html should be > 3000 bytes.
- Do NOT read, list, or modify files outside your assignment (agents work in
  parallel in the same folder). Only check your OWN files.

## Identity note

You are deepseek-v4-flash-0731, served via local-vllm. If a TXT's PROMPT
mentions authorship, this is fine.
