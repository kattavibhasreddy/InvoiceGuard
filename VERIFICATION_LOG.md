# Verification Log

Date: 15 December 2026. Runtime used for logic verification: Python 3.13.5 and PyMuPDF 1.26.7. AI provider was not configured; extraction used the regex fallback. Five synthetic PDF invoices are included in `sample_invoices/`. They are generated test fixtures, not council documents.

## Five invoice cases

| # | Test invoice | Extracted result | What went wrong / verification outcome |
|---|---|---|---|
| 1 | `01_clean_northstar.pdf` â€” clean one-line item, dates, subtotal Â₹40, VAT Â₹8, total Â₹48 | Vendor `Northstar Office Supplies Ltd`; invoice `NS-10482`; item count 1; total 48.00 INR | Key fields and one item extracted. Arithmetic is consistent. This is the happy path, not a general accuracy claim. |
| 2 | `02_missing_invoice_number.pdf` â€” otherwise clean invoice with no invoice number | Vendor and dates found; invoice number remains null; total 120.00 INR | Correctly does not invent an invoice number. It is flagged for review because a required identifier is missing; line items are also not reconstructed from the simple description line. |
| 3 | `03_arithmetic_mismatch.pdf` â€” subtotal 100, VAT 20, printed total 125 | Invoice `AC-771`; subtotal 100; tax 20; total 125 | Correctly flags the Â₹5 arithmetic mismatch. One simple line item was found. |
| 4 | `04_duplicate_candidate.pdf` â€” same vendor and invoice number `NS-10482` as case 1, but different amount | Invoice `NS-10482`; total 60.00 INR | When case 1 is present in the database, the invoice-number match is flagged as a potential duplicate. The different amount does not clear the duplicate warning. A clerk must investigate whether this is an amended invoice or a reused number. |
| 5 | `05_messy_layout.pdf` â€” multi-column item table, â€œNet totalâ€, â€œTax (20%)â€, â€œAmount Dueâ€ | Vendor `RIVERBANK REPAIRS`; invoice `RB/2026/09`; subtotal 77.50; tax 15.50; total 93.00; item count 0 | Totals and invoice number were extracted, but the line-item table was missed. The UI warns that no line items were confidently extracted. This is a known parser limitation, not a successful line-item extraction. |

## Automated tests

`python -m unittest discover -s tests -v` runs 10 tests. All 10 passed in the recorded run:

- 5 logic tests: clean extraction, missing invoice number, arithmetic mismatch, duplicate invoice number, and line-item arithmetic mismatch.
- 5 PDF fixture tests: the five files above are opened with PyMuPDF, their text is passed through the fallback extractor, and the expected outcomes are asserted.

The tests validate the implemented rules against these fixtures. They do not measure field-level accuracy on a representative council dataset. No live AI-provider call or scanned-image OCR benchmark was performed.

## What the prototype got wrong / what remains unverified

- The regex baseline is brittle. It treats the first non-empty line as the vendor, may misread locale-specific dates, and misses complex or multi-line tables. Case 5 demonstrates a real failure: it extracts totals but misses all line items.
- The PDF fixtures have embedded text. Image OCR, scanned-PDF OCR, rotated pages, handwriting, low contrast, multi-page invoices and scanner-specific artefacts were not tested.
- No calibrated confidence score is provided. A model-generated value can still be wrong even when no arithmetic warning appears.
- Duplicate-number detection does not understand supplier aliases, credit notes, amended invoices or cross-system records. A duplicate warning requires investigation.
- No live AI-provider call was made. The optional AI path must be evaluated separately with approved test documents and a fixed model/version.

The logic and PDF fixture suite passed. The full Flask web server was not started in this environment because Flask was not preinstalled and outbound package installation was unavailable; install `requirements.txt` to run the browser UI. The evidence supports a tested extraction/validation core and a prototype codebase, not a verified live web deployment or readiness for live council payment processing.


