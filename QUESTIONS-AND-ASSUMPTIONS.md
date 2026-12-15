# Questions & Assumptions

These are the questions I would take to the council before connecting the tool to real invoices or payment systems. Where there is no answer yet, the prototype uses the assumption in the right-hand column.

| Question for the council | Assumption used to keep this prototype moving |
|---|---|
| Which payment/accounting system receives approved invoices, and is there an API or import format? | No integration in this prototype; approval is a visible demo action only. |
| What fields are mandatory for payment: PO number, cost centre, VAT number, bank details, approver, service date? | Vendor, invoice number, invoice/due dates, line items, subtotal, VAT and total are the initial field set. |
| What counts as a duplicate: same invoice number, supplier + number, supplier + amount + date, or a wider fuzzy match? | Exact supplier/invoice-number matching plus amount/date should be the starting rule; the UI shows a clear â€œNo match foundâ€ result. |
| What accuracy threshold is acceptable, and which fields must always be human-verified? | Any low-confidence field is highlighted; every invoice still requires a human approval. |
| Which languages, currencies, VAT schemes and date formats occur? | INR-only invoices are shown. Date parsing must be locale-aware in production. |
| How often are scans skewed, handwritten, low resolution or multi-page? | The design includes a scan item and assumes messy multi-page scans are common; extraction quality is not claimed here. |
| Can invoice content leave the council environment? What are retention and deletion requirements? | The prototype keeps no files and makes no network request. Production needs a DPIA, retention schedule, encryption and supplier/security review. |
| Who may view invoices, correct fields and approve payment? Is dual control required? | One accounts-clerk persona is shown. Production needs SSO, RBAC and separation of extraction correction from approval if policy requires it. |
| What evidence is required for audit and disputes? | Production should retain original, extracted snapshot, model/version, corrections, reviewer, timestamps and decision reason. |
| What happens when extraction fails or the supplier disputes a value? | The intended fallback is â€œRequest infoâ€ / manual entry; no invoice should silently pass. |
| What accessibility and browser constraints apply? | Keyboard-friendly buttons, semantic labels and responsive layout are used; a formal WCAG test is still needed. |

## Product assumptions

This is a focused review queue rather than a full accounts-payable replacement. The safest useful first slice is: upload â†’ extract â†’ compare to source â†’ flag uncertainty/duplicates â†’ clerk approves or requests information. Automatic payment, bank-detail changes and accounting exports are intentionally out of scope until the council answers the questions above.


