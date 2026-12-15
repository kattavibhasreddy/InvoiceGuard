# Verification log

The following cases are the acceptance set I would use for a first council review. The demo queue contains representative outputs so reviewers can inspect the decision UX without uploading real personal or financial data.

| Case | Test invoice | Expected check | Observed / known result | How checked |
|---|---|---|---|---|
| 1 | Clean typed invoice, one page | Vendor, number, dates, 3 lines and totals agree | Northstar fixture shows 94% confidence and Â₹1,488 total; due date is deliberately flagged for human confirmation | Manually recomputed Â₹680 + Â₹360 + Â₹200 = Â₹1,240; Â₹1,240 + Â₹248 VAT = Â₹1,488 |
| 2 | Typed invoice with a changed supplier invoice number | Duplicate warning should be raised even when the amount is different | Not connected in static demo; duplicate result is shown as an explicit field and is a production blocker | Compare supplier + invoice number against payment-ledger records |
| 3 | Low-resolution scanned invoice | OCR should preserve vendor, total and dates or route to manual entry | Marlow & Sons fixture is shown at 61% as â€œNeeds attentionâ€; no automatic approval path | Inspect the scan at 200% and compare every extracted field to the source |
| 4 | Invoice with VAT arithmetic mismatch | Total mismatch should be more prominent than a confidence score | Greenline fixture is â€œCheck totalsâ€ at 76%; real arithmetic validation is a required backend rule | Recompute line sum, VAT and total with a calculator and record the variance |
| 5 | Invoice with due date very close to invoice date | Terms/date anomaly should be surfaced | Northstar due date is highlighted with â€œCheck dateâ€ and a plain-language reason | Compare the date to payment terms printed on the source |
| 6 | Multi-page invoice with repeated footer totals | Line items should not be double-counted | Not implemented in static demo; production acceptance test must compare page-level extraction to a manual line-item count | Count source rows and reconcile subtotal, VAT and total |
| 7 | Unsupported file / unreadable scan | User should get a safe error and a manual fallback | Upload UI accepts PDF/JPG/PNG and confirms intake; service-side validation is not present in this prototype | Try a corrupt PDF, password-protected PDF and oversized file in the production test harness |
| 8 | `test2.png` lower-resolution invoice with multi-line descriptions | Upscale/preprocess, recover dates, line items, subtotal and total | Local preprocessed OCR recovered vendor, invoice date, 2 line items, subtotal ₹1,039.99 and total ₹1,140.87; invoice number was read as `INVIC48` rather than `INV1048` by OCR | Compare against the source image; use the configured vision cross-check for production accuracy |
| 9 | `test3.png` slightly crossed scan with bright green horizontal line | Remove scan artifact, recover header/date and route dense table uncertainty safely | Green-line cleanup recovered the invoice date and INR normalization; the dense parts table remains a vision/OCR limitation and is not auto-approved | Compare all line items to the source; configure `OPENAI_API_KEY` for image vision extraction |

## What I checked in this repository

- Opened the static page and exercised the three navigation states.
- Confirmed each queue card opens a review dialog.
- Confirmed the upload button, browse control and drag/drop target produce a visible intake confirmation.
- Confirmed â€œApprove for paymentâ€ closes the review and shows an audit-oriented confirmation that it does not itself execute payment.
- Confirmed â€œRequest infoâ€ gives a separate safe outcome.
- Reviewed the code for the key safety claim: there is no network call, no automatic approval on upload, and no payment integration.

## Remaining verification before production

Run an annotated set of at least 100 representative council invoices, stratified by supplier, scan quality, language/currency and page count. Measure field-level precision/recall, duplicate-detection precision/recall, false approvals, review time and accessibility. Do not launch until the council agrees the false-approval threshold and the fallback process. For images, set `TESSERACT_CMD` where local OCR is used, or `OPENAI_API_KEY` in Vercel to enable the vision cross-check.


