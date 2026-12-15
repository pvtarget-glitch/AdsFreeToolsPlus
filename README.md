# AdsFreeToolsPlus

AdsFreeToolsPlus is the self-hosted companion to [AdsFreeTools](https://github.com/pvtarget-glitch/AdsFreeTools). The original runs 87 utilities in the browser. Plus keeps all 87 and adds four server tools, for **91 total**, using Vue 3, FastAPI, native FFmpeg, and yt-dlp. No analytics, advertisements, or managed backend.

## Quick start

Requirements: a Linux Docker Engine (with seccomp support) or Docker Desktop and Docker Compose.

```sh
git clone https://github.com/pvtarget-glitch/AdsFreeToolsPlus.git
cd AdsFreeToolsPlus
docker compose up -d
```

Open [http://localhost:8080/](http://localhost:8080/). The image builds the Vue frontend with Node and serves it with the API from the same Python 3.12 container. Compose publishes the port **only to 127.0.0.1**. The download and config folders are created under `data/`; their permissions are initialized for the dedicated non-root service user. Stop with `docker compose down`. Download and config mounts survive a rebuild.

Set `APP_PASSWORD` in a local `.env` before storing private cookies or accepting requests from other users. There is one shared operator account and one shared history, not separate accounts. For another device, use your own HTTPS reverse proxy or SSH port forwarding; do not bind the unauthenticated service to a public address. Never put credentials or the `data/` directory in Git.

## Server Tools

- **Universal Media Downloader** (`/#/media-downloader`): fetch metadata and supported formats, request an optional thumbnail, download MP4 or MP3/FLAC/M4A, or choose a source format. WebSocket progress, HTTP fallback, history, file download and deletion. Playlists are capped at 20 entries. Use this only for media you are allowed to download. DRM, some provider-specific formats, some live streams, browser impersonation, and provider-specific WebSocket extractors are not supported. Provider access can change independently of this app.
- **Native FFmpeg Converter** (`/#/server-media-converter`): upload a local media file and choose MP4, WebM, MKV, MP3, WAV, or OGG, plus quality, audio-only, or up to 1080p / 720p / 480p. Shows progress and before/after sizes.
- **Network, DNS & TLS Inspector** (`/#/network-inspector`): examine one public host or HTTP(S) URL. Shows redirect hops, HTTP headers and timings, certificate issuer and expiration for trusted TLS, and common DNS records. TCP checks are off by default. Manually select up to four ports for a single authorized public host. Ports 80 and 443 need no configuration; any other port requires an exact match in `TCP_PROBE_HOSTS`. Invalid certificates are reported without disabling TLS verification.
- **Web Page to Markdown** (`/#/web-reader`): fetch a public HTML page and extract readable Markdown, plain text, links, canonical URL and OpenGraph/SEO metadata. It does not execute scripts, load subresources or render returned HTML. JavaScript-only pages and non-HTML responses are not supported.

## Private cookies, proxy and engine updates

With `APP_PASSWORD` configured, the media tool accepts a Netscape-format `cookies.txt` no larger than 512 KiB. It is stored as a private file under `data/config`, never returned by the API, and copied into the worker only for the run. You can remove it in the UI when you are done. Downloads execute with only the cookie jar for that operator and honour the cookie domain/security attributes. Do not mount another application's files there.

The server does not accept arbitrary proxy URLs from the browser. Set `MEDIA_ALLOWED_PROXIES` to an operator-approved, comma-separated list such as `socks5://proxy.example.org:1080`, then choose an entry in the tool. A configured HTTP proxy must support CONNECT; SOCKS5 must support numeric IPs. Proxy URL credentials and remote DNS are intentionally not supported. Only an explicitly configured IP literal can name a private proxy. Treat the proxy as trusted infrastructure.

The **Update yt-dlp** control reports the installed version and explains how to rebuild; it does not install code through HTTP. To adopt a newer engine, update the version in `backend/requirements.in`, regenerate both hash-locked requirements with `uv pip compile --no-header --generate-hashes`, review the diff, run CI, and rebuild:

```sh
docker compose build --pull
docker compose up -d
```

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `PORT` | `8080` | Host-side Compose port. In standalone Uvicorn deployment, pass the desired port to Uvicorn. |
| `APP_PASSWORD` | empty | Optional single-operator password for API and WebSocket. Required for cookie upload or proxy selection. |
| `CLEANUP_HOURS` | `24` | Generated-file and job-history retention. The active input is deleted after a job completes. |
| `MAX_UPLOAD_MIB` | `250` | Maximum conversion input size. |
| `MAX_OUTPUT_MIB` | `2048` | 5–2048 MiB per job for transfers and outputs, also enforced per file. Metadata jobs use 16 MiB. Retained files share a separate 2 GiB storage quota. |
| `MEDIA_SLOTS` | `2` | Concurrent media jobs. Requests can be retried if slots are occupied. |
| `TCP_PROBE_HOSTS` | empty | Exact host allowlist for TCP checks outside 80/443. Private addresses remain blocked. Only targets you administer or are explicitly authorized to test. |
| `MEDIA_ALLOWED_PROXIES` | empty | Approved `http://` and `socks5://` routes for the media worker. |
| `APP_HOSTS` | `localhost,127.0.0.1,[::1]` | Allowed Host names, without ports. Add the externally visible host when proxying. |
| `APP_ORIGINS` | empty | Extra exact browser origins for a trusted HTTPS reverse proxy, such as `https://tools.example.org`. |
| `SECURE_COOKIES` | off | Set to `1` when serving authenticated users over HTTPS. |
| `DATA_DIR` | `./data` outside Compose | Persistent storage path. |

HTTP requests accept only HTTP(S) on ports 80 and 443. Every outbound media request uses a private Unix broker; worker subprocesses and their descendants cannot create IP sockets. The broker pins freshly validated public DNS addresses, does not delegate target resolution to a proxy, validates TLS with the actual domain, and rechecks every redirect and secondary fetch. The reader and inspector use the same policy. Private/link-local destinations and metadata ranges are rejected. File, job, transfer and time limits apply. Keep this as a trusted self-hosted tool behind your own network controls, not a public multi-tenant download service.

Each media job has a shared budget of 10,000 broker requests (including fragment redirects), a 20-minute deadline and a cumulative byte cap. Each fragment has its own redirect chain of at most six redirects. Missing fragments fail the job rather than silently producing incomplete media. Errors are mapped to fixed diagnostics for access denial, source throttling, size, timeout and network policy; raw worker output is never sent to the browser.

## Development and verification

Run on Linux with Python 3.12, Node.js 22, FFmpeg and libseccomp. Start the API and frontend in separate terminals:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install --require-hashes -r backend/requirements-test.txt
uvicorn backend.app.main:app --host 127.0.0.1 --port 8080
```

```sh
cd frontend
npm ci --ignore-scripts
npm run dev
```

To test the production entry point, run `npm run build` in `frontend/`, then restart the API so it mounts `frontend/dist`. CI runs the Python API/transport tests, Vue build, native Docker build and real-container Playwright smoke tests. Live media-provider compatibility is not inferred from deterministic fixtures used in CI.

## License and attribution

MIT for project-owned code, see [LICENSE](LICENSE). The client is derived from [AdsFreeTools](https://github.com/pvtarget-glitch/AdsFreeTools), base revision `12225524d0b8ec21cf1588cdcf51b9a7fe53e351`; original notices are retained. The Vue build emits third-party notices. Python libraries, system tools, and codecs retain their own licenses.

### Pause, resume and cancel downloads

Paused downloads free a media slot but keep their private partial files and last progress
until resumed, cancelled, expired by `CLEANUP_HOURS`, or the app is stopped. Resume
reuses the same job; it may require a free slot. HTTP sources that honor Range can resume
from the saved offset; sources without Range may restart the current file, and expired
or changed sources can fail. The byte, request and run-time budgets are not reset by pausing.
Cancelling discards partial files; finished downloads can still be deleted from history.
