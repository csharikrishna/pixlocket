# PDF expiry lab — experimental, not DRM

## Workflow

1. Build the frontend with `cd frontend && npm ci && npm run build`.
2. Start the backend using the existing setup and visit `/pdf-expiry`.
3. Upload a static PDF of at most 3 MiB and 100 pages. Choose a duration (default: 3 days from generation).
4. Download the newly generated file and open it in Adobe Acrobat Reader desktop with JavaScript enabled.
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

The source document is not modified. A new document is assembled from static pages; bookmarks, metadata, hyperlinks and interactive features are not preserved. Forms, signatures, existing layers, comments, embedded scripts/attachments and encrypted inputs are rejected where detected. This is not a comprehensive PDF sanitizer. Only process trusted PDFs. Input and output are bounded at 3/4 MiB respectively, suitable for small serverless requests; memory/CPU isolation for untrusted public uploads is a separate production requirement.

Endpoint: POST `/api/pdf-expiry?minutes=4320`, raw `application/pdf` body. Response is a PDF attachment with `X-PixLocket-Expires-At` and `Cache-Control: no-store`. No database or permanent upload storage is introduced.

## References

- [Adobe getOCGs API](https://opensource.adobe.com/dc-acrobat-sdk-docs/library/jsapiref/doc.html#getocgs)
- [pypdf PdfWriter](https://pypdf.readthedocs.io/en/stable/modules/PdfWriter.html)
