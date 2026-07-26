# Landing Page

Day 18 deliverable: the one public-facing surface for the business. A
single self-contained static HTML file — no build step, no dependencies,
no external font/CDN calls (CSP-safe if ever hosted as a Claude Artifact or
similar sandboxed environment).

## Before going live

- **Wire the contact form.** `index.html`'s form currently only shows a
  client-side "sent" message — it does not actually send anywhere. Point it
  at a real form backend (Formspree, a mailto: fallback, or your own
  endpoint) before publishing.
- **Replace `[Preparer]`-style placeholders** — there are none left in the
  visible copy, but confirm the disclaimer text matches
  `templates/standing-disclaimer.txt` exactly if that template changes.
- **Host it somewhere with a real domain** — not a Gmail address, per the
  curriculum's guidance that a business domain materially affects reply
  rates and credibility.
- **Keep prices in sync with `templates/sku-sheet.md`.** The page currently
  mirrors that file's numbers exactly; if you change pricing there, update
  `index.html` too — there is no shared source of truth between them (a
  static page has no templating engine here by design, to keep this
  dependency-free).

## Design notes

Institutional-document aesthetic (serif display type, hairline rules,
numbered sections mirroring the actual report skeleton in
`templates/report-skeleton.md`) rather than startup-marketing style —
deliberate, since the buyer is a compliance-literate RIA principal or
newsletter writer, not a retail consumer. The page's own structure (Scope →
Method → Perimeter → Contact) is meant to demonstrate the product's
rigor before a prospect even opens a sample report.

Supports light/dark themes via `prefers-color-scheme` and `data-theme`
attribute override. No JavaScript beyond the form's placeholder submit
handler.
