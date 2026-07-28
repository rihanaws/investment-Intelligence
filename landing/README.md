# Landing Page

Day 18 deliverable: the one public-facing surface for the business. A
single self-contained static HTML file — no build step, no dependencies,
no external font/CDN calls (CSP-safe if ever hosted as a Claude Artifact or
similar sandboxed environment).

## Before going live

- **Set the Formspree form ID.** The form POSTs to
  `https://formspree.io/f/FORM_ID` — replace `FORM_ID` with a real one
  (formspree.io → New Form; the endpoint looks like
  `https://formspree.io/f/abcdwxyz`). **Until you do, the form deliberately
  refuses to submit** and tells the visitor to email `rihan@afilo.io`
  instead. That refusal is the point: the original version printed "Sent"
  without transmitting anything, so a real prospect would have silently
  vanished. A form that admits it isn't wired up costs one lead; a form
  that fakes success costs every lead and you never find out.

  Free tier is ~50 submissions/month, which is well above the curriculum's
  60-name / 3-touch outreach volume. Nothing else in the page depends on
  Formspree — swap the `action` for any endpoint that accepts a POST and
  returns JSON, and the handler works unchanged.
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
attribute override. The only JavaScript on the page is the contact form's
submit handler.

## Contact form behavior

Submits via `fetch` so the visitor stays on the page. Four states, all
verified in-browser (light and dark) against a stubbed backend:

| Situation | What the visitor sees |
|---|---|
| `FORM_ID` not replaced | Refuses to submit; names the email address |
| Success (`response.ok`) | Confirmation, fields cleared, button disabled and reading "Sent" |
| Server rejects | Formspree's own validation message, then the email address; **entered data preserved** so nothing is retyped |
| Network unreachable | "Couldn't reach the server", then the email address |

The invariant worth preserving if you edit this: **never report success
that didn't happen.** Every failure path ends by naming `rihan@afilo.io`.
If you add a state, it either got a real `ok` response or it points at
email.

Progressive enhancement: with JS disabled the form falls back to a native
POST to the same endpoint (Formspree renders its own confirmation page),
and the mailto: link beneath the form is plain HTML that always works. The
status region is `role="status" aria-live="polite"` so screen readers
announce the outcome without moving focus.
