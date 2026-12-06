# Hosted first-open expiry (opt-in prototype)

This mode creates a normal PDF access ticket with a clickable HTTPS link; original content is not in the ticket. The recipient opens the direct reading link (or clicks the optional PDF ticket link). A visible, non-prerendered browser tab automatically starts reading; no extra Start button. Plain HTTP GETs and status checks do not start the clock. Automated scanners that actually execute the viewer as a visible browser could still activate a ticket. Each ticket has one shared server-controlled deadline, stored in SQLite. Every page request is checked.

## Setup

Install existing requirements plus requirements-timed-reader.txt. Create a private directory outside any webroot with restrictive permissions. Set PIXLOCKET_TIMED_DB to an absolute SQLite file path on persistent storage (parent must exist), PIXLOCKET_TIMED_ADMIN_KEY to a random secret of 32+ characters (generate with Python secrets.token_urlsafe(32)), and PIXLOCKET_PUBLIC_ORIGIN to the actual HTTPS origin or http://localhost:8765 for local testing only. Never commit the key or give it to recipients.

Start python app.py, visit /api/timed-reader directly, enter the key and upload a trusted PDF. Choose two minutes, download the ticket, open it in Chrome/Edge and click its link. The existing /pdf-expiry page links to the tool after frontend rebuild. For a friend to open it, deploy on a reachable persistent HTTPS server, not localhost. Disabled on Vercel: ephemeral SQLite is unsuitable. Use a persistent host, or later implement managed database/object storage.

## Acceptance

Open a ticket, confirm status alone does not activate it, open the direct reading link, close and reopen at 60 seconds (same deadline), reopen at 120 seconds (locked). Check direct page requests return HTTP 410 after expiry; change recipient clock; restart server with same DB; test concurrent first starts. Run python -m unittest discover -s tests -v. The reader keeps a white paper surface after expiry and clears all page imagery. A small toolbar notice explains the expiry. Chromium browser acceptance is also covered by the separate Playwright CI test; actual Chrome and Edge manual checks remain useful.

## Constraints

Not DRM. Screenshots, saved page images and screen recordings cannot be revoked. No offline access, native PDF content viewing, searchable text, or recipient identity binding. Anyone with a ticket shares the same deadline. JPEGs (max dimension 1800 px) are stored unencrypted in SQLite, not original PDF bytes. Limits: 10 MiB input, 200 pages, 40 MiB raster output, 25 active documents and 150 MiB logical storage. Unopened tickets expire after 30 days. Expired rows are removed lazily on access/create; backups and SQLite freed pages may retain bytes. Only process trusted PDFs: native rendering is in-process. Before production add isolated rendering, rate limiting, owner access controls, storage cleanup and monitoring. No OS payloads or deletion of recipient files.
