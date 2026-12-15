import re, sqlite3
from decimal import Decimal, InvalidOperation

def money(value):
    if value is None: return None
    try:
        cleaned = str(value).replace(',', '').replace('\u20b9', '').replace('Rs.', '').replace('Rs', '').replace('£', '').replace('$', '').replace('€', '').strip()
        return float(Decimal(cleaned))
    except (InvalidOperation, ValueError): return None

def parse_decimal(text, pattern):
    match = re.search(pattern, text, re.I | re.M)
    return money(match.group(1)) if match else None

def rule_extract(text):
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    vendor = lines[0][:120] if lines else None
    inv_candidates = re.findall(r'(?:invoice\s*(?:no\.?|number|#)|inv\s*#)\s*[:#-]?\s*([A-Z0-9][A-Z0-9/-]{2,})', text, re.I)
    inv_candidates = [x for x in inv_candidates if x.upper() not in {'PHONE', 'NUMBER', 'DATE'}]
    if not inv_candidates:
        inv_candidates = re.findall(r'\b[A-Z]{1,5}\d{2,}\s*[-/]\s*\d{3,}\b|\bINV\d{3,}\b', text, re.I)
    inv = inv_candidates[0] if inv_candidates else None
    date_pattern = r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2}|(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{1,2},?\s+\d{4})'
    dates = re.findall(r'(?:invoice\s*date|date\s*of\s*issue|date)\s*[:#-]?\s*' + date_pattern, text, re.I)
    if not dates:
        dates = re.findall(date_pattern, text, re.I)
    due_match = re.search(r'due\s*date\s*[:#-]?\s*' + date_pattern, text, re.I)
    due = due_match.group(1) if due_match else None
    # This deployment is INR-only; normalize legacy/sample currency markers to INR.
    currency = 'INR' if re.search(r'\u20b9|\bINR\b|\bRs\.?\b|£|\bGBP\b|€|\bEUR\b|\$|\bUSD\b|\b(?:subtotal|total|tax|vat|gst|pst)\b|\d+\.\d{2}', text, re.I) else None
    money_prefix = r'(?:[\u20b9£$€]|INR\s*|Rs\.?\s*|GBP\s*|USD\s*|EUR\s*)?'
    total = parse_decimal(text, rf'(?<!net )\b(?:grand\s*total|amount\s*due|total\s*due|total)\b\s*[: ]\s*{money_prefix}([\d,]+\.\d{{2}})')
    subtotal = parse_decimal(text, rf'(?:subtotal|net\s*total)\s*[: ]\s*{money_prefix}([\d,]+\.\d{{2}})')
    tax = parse_decimal(text, rf'(?:vat|tax)\s*(?:\(?\d+%\)?)?\s*[: ]\s*{money_prefix}([\d,]+\.\d{{2}})')
    items = []
    for line in lines:
        m = re.match(r'^(.+?)\s{1,}(\d+(?:\.\d+)?)\s+[\u20b9£$€]?([\d,]+\.\d{2})\s+[\u20b9£$€]?([\d,]+\.\d{2})$', line)
        if m and not re.search(r'(subtotal|total|vat|tax)', m.group(1), re.I):
            items.append({'description':m.group(1),'quantity':float(m.group(2)),'unit_price':money(m.group(3)),'line_total':money(m.group(4))})
    return {'vendor':vendor,'invoice_number':inv,'invoice_date':dates[0] if dates else None,'due_date':due,'currency':currency,'line_items':items,'subtotal':subtotal,'tax':tax,'total':total,'extraction_method':'rule-based fallback'}

def verify(data, file_hash, db_path):
    warnings, checks = [], []
    for field in ('vendor','invoice_number','invoice_date','total'):
        if not data.get(field): warnings.append(f'Missing or unreadable required field: {field.replace("_", " ")}.')
    if data.get('total') is not None and data.get('total') < 0: warnings.append('Negative invoice total; human review required.')
    if all(data.get(k) is not None for k in ('subtotal','tax','total')):
        delta=abs(round(data['subtotal']+data['tax']-data['total'],2))
        checks.append({'name':'Subtotal + tax = total','passed':delta<=0.02,'detail':f'Difference: {delta:.2f} {data.get("currency") or "currency units"}'})
        if delta>0.02: warnings.append('Arithmetic mismatch: subtotal plus tax does not equal total.')
    else: checks.append({'name':'Subtotal + tax = total','passed':None,'detail':'Insufficient extracted values to verify.'})
    for item in data.get('line_items') or []:
        if all(item.get(k) is not None for k in ('quantity','unit_price','line_total')):
            if abs(round(item['quantity']*item['unit_price']-item['line_total'],2))>0.02:
                warnings.append(f"Line item calculation mismatch: {item.get('description','unnamed item')}.")
    conn=sqlite3.connect(db_path); conn.row_factory=sqlite3.Row
    existing=conn.execute('SELECT id,vendor,invoice_number,total FROM invoices WHERE file_hash=?',(file_hash,)).fetchone()
    duplicate={'type':'exact_file','invoice_id':existing['id']} if existing else None
    if not duplicate and data.get('invoice_number'):
        rows=conn.execute('SELECT id,vendor,invoice_number,total FROM invoices WHERE lower(trim(invoice_number))=lower(trim(?))',(data['invoice_number'],)).fetchall()
        if rows: duplicate={'type':'same_invoice_number','matches':[dict(r) for r in rows]}
    conn.close()
    if duplicate: warnings.append('Potential duplicate detected. Do not approve until a clerk investigates.')
    if not data.get('line_items'): warnings.append('No line items confidently extracted; compare against the source document.')
    if not data.get('currency'): warnings.append('Currency not identified; confirm before processing.')
    return {'status':'REVIEW REQUIRED' if warnings or duplicate else 'READY FOR CLERK CHECK','warnings':warnings,'checks':checks,'duplicate':duplicate}

