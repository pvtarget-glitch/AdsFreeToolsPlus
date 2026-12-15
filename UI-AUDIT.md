# UI and functional audit

The audit covers 95 routes (91 tools plus Home, About, Support, and Privacy). Each is opened at 1440 × 900 and 375 × 812 in light and dark themes. Playwright checks viewport containment, control sizing, results, unexpected network/HTTP/console errors and visible Unicode replacement characters. Axe checks contrast. Its “incomplete” findings are recorded for manual review and are not represented as a contrast pass. The JSON report records each route/configuration, outcome, and explicit reason for any functional exception.

From the repository root:

```sh
docker compose up -d --build --wait
cd frontend
npm ci
npx playwright install chromium
PREVIEW_URL=http://127.0.0.1:8080/ node scripts/audit-ui.mjs
PREVIEW_URL=http://127.0.0.1:8080/ node scripts/smoke-server.mjs
```

The server audit repeats all four server tools at each viewport/theme. The FFmpeg case uploads a generated WAV, selects an output, waits for completion and downloads the real MP3 from the same API. The downloader metadata, DNS and article response fixtures are deterministic. No public media provider, host or website is probed by the UI suite. The pytest suite separately checks UTF-8 filenames from the real API, verified network policy and real media subprocesses with synthetic upstream responses.

## Defects corrected

- The Reader keeps foreground/background colors paired when switching tabs, and Video to GIF bounds clip sampling to the decoded video duration and shows errors in the page.
- The thread splitter now breaks oversized tokens on grapheme boundaries, without emitting empty posts or splitting emoji. Its preview follows the current theme.
- The active favorite star uses a theme color checked independently for contrast and exposes its pressed state to assistive technology.
- Base64 encoding rejected non-Latin text and emoji; encode/decode now operates on UTF-8 bytes.
- File Format Info accessed async metadata before it existed and compared spaced hex to compact signatures. Image and text preview sections now wait for their own results; PNG detection and dimensions are asserted separately from the reported MIME type.
- The grid/triangle preview and rendered favicon could widen a mobile layout; previews and long code output now remain within the available width.
- Slug Generator and Random Image used text-field-sized checkboxes; they now use compact native controls.
- File Checksum and Images to PDF secondary buttons, Diff Checker results and Regex Tester highlights had poor light-theme contrast; the corrected colors use the theme palette.
- Long server inspector and reader result boxes were scrollable without keyboard focus; they can now be focused and scrolled from the keyboard.

This is not a pixel-perfect visual review or an exhaustive validation of every input, codec, locale and browser. See the fixture manifest for specific exclusions (e.g. unavailable permissions, data or native audio facilities).
