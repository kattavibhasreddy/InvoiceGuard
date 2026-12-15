# InvoiceGuard

InvoiceGuard is a small council invoice-review tool. AI can save typing, but a human remains responsible for approval.

## Run locally

The deployable app is the Flask server in `app.py`. Install `requirements.txt`, then run:

```bash
flask --app app run
```

The server accepts PDF, PNG, JPG and TIFF files, extracts a PDF text layer or falls back to Tesseract OCR, normalizes the review currency to INR, optionally calls OpenAI when `OPENAI_API_KEY` is configured, and applies deterministic validation before a record can be saved. Without an OpenAI key it uses the explainable rule-based fallback in `invoice_logic.py`.

For Vercel image uploads, add `OPENAI_API_KEY` to the `invoiceguard` project's Production Environment Variables and redeploy. Vercel does not include the native Tesseract executable, so the hosted vision path is required for reliable PNG/JPG extraction there. Never commit the key to the repository.

For a no-backend visual walkthrough, open `index.html` or serve this folder with any static server:

```bash
npx serve .
```

The Flask app can be deployed using the included `render.yaml` to Render's free web-service tier, or the included `vercel.json`/`api/index.py` to Vercel. Vercel storage is ephemeral, so the Vercel demo is for review only; production needs durable encrypted storage. Static hosts can serve the walkthrough, but need a separate backend for upload/OCR/API behavior.

## What is included

- Review queue with confidence, priority cues, totals and a clear next action.
- Flask upload API with type/size checks, SHA-256 exact-file deduplication, invoice-number duplicate candidates, arithmetic checks, and editable extracted values before saving.
- A highlighted field and plain-language explanation of why the clerk needs to look at it.
- Human-only approval action and an audit-history destination.
- Upload/drop area accepting PDF, JPG and PNG files.
- Questions and assumptions in [QUESTIONS-AND-ASSUMPTIONS.md](./QUESTIONS-AND-ASSUMPTIONS.md).
- Verification evidence in [VERIFICATION-LOG.md](./VERIFICATION-LOG.md).

## Design choices

The queue is the product, not an OCR demo. Each item exposes confidence and the review screen puts source-derived values beside structured data. Suspicious values are shown inline, not hidden behind a generic score. Approval is explicit and never automatic.

The Python path is the production-shaped demo; the root `index.html` is a dependency-free visual walkthrough with representative fixture data. The prototype deliberately stops before payment-system integration.

## Known limits

- The static walkthrough uses fixture data. The Flask app processes uploads and can call OpenAI only when configured.
- The app exposes source text for inspection rather than rendering the original PDF beside extracted fields.
- Image uploads are preprocessed with upscaling, contrast cleanup, green-line removal and small-angle deskew candidates. If `OPENAI_API_KEY` is configured, image uploads also use a vision extraction pass; without it, image quality remains bounded by the installed Tesseract binary.
- Duplicate detection is local SQLite exact-file/invoice-number matching, not a live payment-ledger integration.
- There is no login, malware scanning, retention policy, supplier master-data lookup, or accounting-system integration.
- INR tax rules, dates, OCR quality and line-item arithmetic need production validation against council policy.

## AI use

AI-assisted coding was used to produce the interface and documentation. The extraction method is surfaced to the reviewer; deterministic validation remains the gate. In production, model name/version, prompt/schema, confidence calibration, raw output, corrections and review decisions should be logged for audit.

## Verification

The repository includes unit tests for extraction and validation plus five sample PDF fixtures in `sample_invoices/`. Run them with:

```bash
python -m unittest discover -s tests -v
```

The detailed cases and known failures are recorded in [VERIFICATION-LOG.md](./VERIFICATION-LOG.md).
