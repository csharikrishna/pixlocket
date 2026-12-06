# PDF expiry lab — experimental, not DRM

## Workflow

1. Build the frontend with `cd frontend && npm ci && npm run build`.
2. Start the backend using the existing setup and visit `/pdf-expiry`.
3. Upload a PDF of up to 10 MiB. Choose **Browser Timed (.html)** (for Chrome/Edge/Firefox/Brave, built locally client-side for any page count) or **Acrobat OCG (.pdf)** (for Adobe Acrobat Reader desktop, up to 500 static pages). Choose a duration (default: 3 days from generation).
4. In **Browser Timed (.html)** mode, double-click the downloaded `.html` file in any browser: it renders the native PDF view with a live countdown banner until the UTC deadline, then wipes the blob view and shows the locked notice on timeout or reopen. In **Acrobat OCG (.pdf)** mode, open in Adobe Acrobat Reader desktop with JavaScript enabled.
5. The notice page remains visible; the original pages are in an optional-content group, initially OFF. The document-level JavaScript checks the local time against an absolute UTC deadline and attempts to enable the group only before expiry. Expired openings show an alert.

## Manual acceptance gate

- Use the one-minute preset. Open the PDF immediately and check the notice and original page rendering.
- Close the PDF and reopen after one minute; confirm the alert and blank original pages.
- Repeat with a multi-page PDF containing images, text, and a landscape page.
- Repeat using a fresh copy on another computer with the same reader.
- Test browser PDF viewers and JavaScript-disabled readers separately. Do not mark them supported unless verified.
- Verify unchanged source files, original page count plus one notice page, no network requests or background activity.
- Verify existing PNG studio, templates, and unlock navigation still work.

## Constraints

This is document visibility control, not security: all original page data is still in the PDF, and layer toggles, other readers, extraction, saved copies, clock changes and screenshots can bypass the restriction. A reader ignoring optional content may show all pages; a reader ignoring JavaScript may show only the notice even before expiry. Expiry is evaluated on opening, not during an already-open session. There is no first-open countdown, deletion, forced file closure, persistence, tracking or network callback.

The source document is not modified. In Acrobat OCG mode, a new document is assembled from static pages up to 10 MiB / 500 pages locally (hosted Vercel serverless requests remain subject to platform body limits near 4.5 MB); forms, signatures, existing layers, comments, embedded scripts/attachments and encrypted inputs are rejected where detected. In Browser Timed HTML mode, up to 10 MiB PDFs of any complexity are wrapped locally in the browser without hitting server payload caps.

Endpoint: POST `/api/pdf-expiry?minutes=4320&output_format=pdf|html`, raw `application/pdf` body. Response returns the timed artifact with `X-PixLocket-Expires-At` and `Cache-Control: no-store`. No database or permanent upload storage is introduced.

## References

- [Adobe getOCGs API](https://opensource.adobe.com/dc-acrobat-sdk-docs/library/jsapiref/doc.html#getocgs)
- [pypdf PdfWriter](https://pypdf.readthedocs.io/en/stable/modules/PdfWriter.html)
