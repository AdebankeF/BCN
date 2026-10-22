"""CSV cells that Excel or Google Sheets won't run as formulas.

A member could type "=HYPERLINK(...)" as their name; when Banks opens an export,
the spreadsheet would treat it as a formula. Prefixing a quote keeps it as text.
"""
FORMULA_STARTS = ('=', '+', '-', '@', '\t', '\r')


def safe_cell(value):
    if isinstance(value, str) and value.startswith(FORMULA_STARTS):
        return "'" + value
    return value


def safe_row(values):
    return [safe_cell(v) for v in values]
