"""Two real answers from the SEC's submissions API (the "filings" part only), copied unchanged
from data.sec.gov/submissions/CIK0001917376.json and CIK0002091505.json. Both are small funds
that filed a Form D. They are real records, not made-up ones."""

FORM_D_2022 = {
    "filings": {
        "recent": {
            "accessionNumber": ["0001917376-22-000001"],
            "filingDate": ["2022-04-26"],
            "reportDate": [""],
            "acceptanceDateTime": ["2022-04-26T17:17:39.000Z"],
            "act": ["33"],
            "form": ["D"],
            "fileNumber": ["021-443456"],
            "filmNumber": ["22855409"],
            "items": ["06c,3C,3C.1"],
            "core_type": ["D"],
            "size": [7225],
            "isXBRL": [0],
            "isInlineXBRL": [0],
            "isXBRLNumeric": [None],
            "primaryDocument": ["xslFormDX01/primary_doc.xml"],
            "primaryDocDescription": [""],
        },
        "files": [],
    }
}

FORM_D_2026 = {
    "filings": {
        "recent": {
            "accessionNumber": ["0002091505-26-000005"],
            "filingDate": ["2026-03-16"],
            "reportDate": [""],
            "acceptanceDateTime": ["2026-03-16T20:04:44.000Z"],
            "act": ["33"],
            "form": ["D"],
            "fileNumber": ["021-576636"],
            "filmNumber": ["26756626"],
            "items": ["06b,3C,3C.1,3C.7"],
            "core_type": ["D"],
            "size": [11077],
            "isXBRL": [0],
            "isInlineXBRL": [0],
            "isXBRLNumeric": [None],
            "primaryDocument": ["xslFormDX01/primary_doc.xml"],
            "primaryDocDescription": [""],
        },
        "files": [],
    }
}

# The format of the SEC's ticker list (https://www.sec.gov/files/company_tickers.json): Apple's entry.
TICKER_LIST = {"0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."}}
