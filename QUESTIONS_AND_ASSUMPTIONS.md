# Questions & Assumptions

The questions below should be answered with the council's accounts, procurement, IT security, information-governance and payment-system owners before any pilot. The prototype proceeds using the assumptions stated.

| Question to ask | Working assumption for this prototype | Why it matters |
|---|---|---|
| Which invoice formats, languages and scan quality are common? Are handwritten invoices accepted? | English-language PDF and common image formats; printed text only. | Determines OCR, language packs and achievable accuracy. |
| Which fields are mandatory for payment? | Vendor, invoice number, invoice date and total are mandatory; due date, currency, tax and line items are useful. | Controls validation and exception routing. |
| Which currencies, date formats and tax regimes are used? | GBP is the likely council currency, but currency is extracted rather than assumed; printed date format is preserved. | Avoids silently misreading dates or amounts. |
| What is the authoritative supplier identity key? | Vendor name is display-only; no supplier master lookup exists. | Supplier aliases and impersonation require authoritative matching. |
| What constitutes a duplicate? | Exact file hash is a definite repeat; same invoice number is a potential duplicate. | Invoice numbers may be reused by different suppliers; amount/date alone is insufficient. |
| Must invoices match a purchase order, contract, goods receipt or budget code? | Not in this prototype. | Three-way matching is a key accounts-payable control. |
| Which accounting/payment platform must receive approved invoices? | No integration; this is a standalone review prototype. | Integration needs API, idempotency, permissions and reconciliation design. |
| What does “safe to approve” mean, and who can approve? | No invoice is declared safe to approve. The app only reports whether its limited automated checks raised warnings. A clerk must review every source document. | Approval authority and segregation of duties are governance decisions. |
| What evidence must be retained? | Extracted fields, warnings and file hash are stored locally; no full audit history. | Real operations require immutable audit events and retention schedules. |
| Can invoice text be sent to an external AI provider? Which model, region and retention terms are approved? | AI is optional and disabled unless an operator configures a key. No real invoices should be sent until approved. | Supplier invoices may contain personal and commercially sensitive information. |
| What are the hosting, residency, encryption, backup and retention requirements? | Local demo only; SQLite and local uploads. | Free hosting may sleep, lose files or lack persistent storage and compliance guarantees. |
| What volumes, peak loads and service levels are expected? | Single clerk, low-volume demonstration. | Determines queueing, concurrency, database and monitoring needs. |
| What accessibility and browser requirements apply? | Responsive browser UI with basic keyboard-operable controls. | Must be tested against the council's accessibility standard and assistive technologies. |
| How will extraction quality be accepted? | No accuracy claim; field-level evaluation on representative, council-approved invoices is required before pilot. | Averages can hide critical failures in totals, supplier or bank details. |

## Assumptions carried forward

- Prototype is a decision-support tool, not an autonomous payment or approval system.
- All uploads are synthetic. No production data is permitted.
- English printed invoices and PDF/image uploads are the initial scope.
- Missing or unreadable values remain blank and trigger review.
- Arithmetic tolerance is 0.02 currency units to allow minor decimal rounding; the council must approve the final tolerance.
- Exact file hash blocks re-recording the same bytes; invoice-number matches are warnings only.
- AI extraction is optional. If unavailable, a simple regex baseline runs and its use is disclosed.
