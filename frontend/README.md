# AdsFreeTools

A privacy-first toolbox with 87 developer and everyday utilities. Convert files, format data, generate a QR code, and more in an installable PWA or a self-hosted Docker container. No ads, analytics, accounts, or application backend. File and text conversions run in the browser. My IP and Random Image Generator use third-party services only on request; browser text-to-speech may offer remote voices.

[Live demo](https://pvtarget-glitch.github.io/AdsFreeTools/) · [Source](https://github.com/pvtarget-glitch/AdsFreeTools)

## Getting started

After the first successful Pages deployment, open the demo and select a tool. Bookmark its complete URL, including the part after `#`. If your browser offers an install button, use it to add the PWA to your device.

### Self-host with Docker

```sh
git clone https://github.com/pvtarget-glitch/AdsFreeTools.git
cd AdsFreeTools
docker compose up -d
```

Open [localhost:8080](http://localhost:8080/). Use `docker compose down` to stop the service. After fetching changes, run `docker compose up -d --build`.

The build produces static files. Nginx serves them from the root with cross-origin isolation headers. For access outside localhost, serve the site over HTTPS. Third-party resources may require explicit CORS or CORP support.

### Local development

Use Node.js 22.12+ and npm. From the repository directory:

```sh
npm ci
npm run dev
```

Follow the URL printed by Vite. The default base is `/AdsFreeTools/`; set `VITE_BASE=/` when serving from a domain root.

## Tools by category

### Text & Data (11)

- [JSON Formatter](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/json-formatter)
- [Markdown to HTML](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/markdown-to-html)
- [HTML to Markdown](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/html-to-markdown)
- [Lorem Ipsum](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/lorem-generator)
- [Diff Checker](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/diff-checker)
- [Word Counter](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/word-counter)
- [Case Converter](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/case-converter)
- [Text Cleaner](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/text-cleaner)
- [Char Frequency](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/char-frequency)
- [Text to Speech](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/text-to-speech)
- [String Reverser](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/string-reverser)

### Web & Social (11)

- [URL Encoder](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/url-encoder)
- [URL Parser](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/url-parser)
- [Slug Generator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/slug-generator)
- [Meta Tags](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/meta-tags)
- [HTML Entities](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/html-entities)
- [Instagram Bio](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/instagram-bio)
- [Twitter Splitter](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/twitter-splitter)
- [Hashtag Generator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/hashtag-generator)
- [My IP Address](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/my-ip)
- [Subnet Calculator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/subnet)
- [HTTP Status Codes](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/http-status)

### Security & Hashing (6)

- [Password Generator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/password-generator)
- [Hash Generator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/hash-generator)
- [UUID Generator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/uuid-generator)
- [JWT Decoder](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/jwt-decoder)
- [Caesar Cipher](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/caesar-cipher)
- [File Checksum](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/file-checksum)

### PDF Tools (6)

- [Markdown to PDF](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/markdown-to-pdf)
- [Text to PDF](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/text-to-pdf)
- [Images to PDF](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/images-to-pdf)
- [PDF to Text](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/pdf-to-text)
- [PDF to Images](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/pdf-to-images)
- [PDF Merger](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/pdf-merger)

### Images & Design (13)

- [Image Compressor](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/image-compressor)
- [Image Resizer](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/image-resizer)
- [Image to Base64](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/image-to-base64)
- [Image to Text](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/image-to-text)
- [QR Generator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/qr-code-generator)
- [Favicon Generator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/favicon)
- [Random Image](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/lorem-picsum)
- [HEIC to JPG](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/heic-converter)
- [Video to GIF](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/video-to-gif)
- [Screen Recorder](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/screen-recorder)
- [Audio Recorder](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/audio-recorder)
- [Photo Filters](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/photo-filters)
- [Aspect Ratio](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/aspect-ratio)

### CSS Generators (8)

- [Color Converter](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/color-converter)
- [Gradient Generator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/gradient-generator)
- [Box Shadow](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/box-shadow-generator)
- [Flexbox Playground](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/flexbox)
- [Grid Playground](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/grid)
- [Border Radius](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/border-radius)
- [CSS Triangle](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/css-triangle)
- [Font Pairing](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/font-pairing)

### Math & Converters (7)

- [Percentage Calc](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/percentage)
- [Unit Converter](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/unit-converter)
- [Currency Converter](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/currency-converter)
- [Loan Calculator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/loan-calculator)
- [Tip Calculator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/tip-calculator)
- [Base Converter](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/number-base)
- [Binary Text](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/binary-converter)

### Date & Time (6)

- [Unix Timestamp](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/timestamp-converter)
- [Discord Timestamp](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/discord-timestamp)
- [Date Difference](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/date-difference)
- [Days Counter](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/days-counter)
- [Cron Generator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/cron-generator)
- [Stopwatch](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/stopwatch)

### Developer Utilities (12)

- [Base64 Encoder](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/base64-encoder)
- [API Formatter](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/api-formatter)
- [Regex Tester](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/regex-tester)
- [CSV to JSON](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/csv-to-json)
- [JSON to CSV](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/json-to-csv)
- [XML to JSON](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/xml-to-json)
- [YAML to JSON](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/yaml-to-json)
- [JSON to YAML](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/json-to-yaml)
- [File Analyzer](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/file-format-info)
- [Key Code Tester](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/key-code)
- [Chmod Calculator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/chmod-calculator)
- [SVG Optimizer](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/svg-optimizer)

### Miscellaneous (7)

- [Random Number](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/random-number)
- [Dice Roller](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/dice-roller)
- [Decision Maker](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/decision-maker)
- [Name Generator](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/name-generator)
- [Morse Code](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/morse-code)
- [Device Info](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/device-info)
- [Virtual Piano](https://pvtarget-glitch.github.io/AdsFreeTools/#/tools/piano)

## Deployment and support

See [deployment](DEPLOY.md) for Pages configuration, HTTPS, and optional USDT support. The requested Docker build uses Node 20; that release line has reached end of life and is used only in the build stage. The runtime is Nginx.

## Contributing

Create a branch from `main`. Include a small, non-sensitive example input, its expected output and a regression test. Register new tools in the catalogue and router. Check keyboard navigation, light and dark themes, and small screens.

```sh
npx playwright install --with-deps chromium
npm test
npm run build
npm run test:smoke
```

Describe any network requests or new dependencies in your pull request. Never attach personal data to examples or issue reports.

## License

Project-owned code is available under the [MIT License](LICENSE). Third-party libraries and assets retain their respective licenses.
