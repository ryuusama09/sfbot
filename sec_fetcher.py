import time, json, pathlib, requests

AAPL_CIK   = "0000320193"
UA         = {"User-Agent": "sec-qa-bot"}
RAW_DIR    = pathlib.Path("data/sec_raw"); RAW_DIR.mkdir(parents=True, exist_ok=True)

# ---------- sec_fetcher.py (only this function changed) ----------
def _latest_accession(fy: int) -> str:
    subs = requests.get(
        f"https://data.sec.gov/submissions/CIK{AAPL_CIK}.json",
        headers=UA, timeout=10
    ).json()

    forms   = subs["filings"]["recent"]["form"]
    dates   = subs["filings"]["recent"]["filingDate"]
    accnums = subs["filings"]["recent"]["accessionNumber"]

    for form, date, acc in zip(forms, dates, accnums):
        if form.upper() == "10-K" and date.startswith(str(fy)):
            return acc

    raise RuntimeError(f"No Apple 10-K filed in calendar {fy}")
# ------------------------------------------------------------------
# ---------- PATCH: sec_fetcher.py ---------------------------------
def _primary_html(accession: str) -> str:
    """Return the URL of the inline-XBRL HTML file for this accession."""
    cik_no_dash = int(AAPL_CIK)                  # 320193
    acc_no_dash = accession.replace("-", "")     # 000032019324000063
    j = requests.get(
        f"https://www.sec.gov/Archives/edgar/data/{cik_no_dash}/{acc_no_dash}/index.json",
        headers=UA, timeout=10
    ).json()

    def build_url(item):
        # some items lack 'href' – build it manually
        href = item.get("href") or f"/Archives/edgar/data/{cik_no_dash}/{acc_no_dash}/{item['name']}"
        return f"https://www.sec.gov{href}"

    # prefer the .htm whose type starts with "10-K"
    for item in j["directory"]["item"]:
        if item["name"].lower().endswith(".htm") and item.get("type", "").upper().startswith("10-K"):
            return build_url(item)

    # fallback to *first* .htm in the directory
    first_htm = next(i for i in j["directory"]["item"] if i["name"].lower().endswith(".htm"))
    return build_url(first_htm)
# ------------------------------------------------------------------


def fetch_10k(fy: int) -> pathlib.Path:
    """Download & cache Apple’s inline-XBRL 10-K HTML for fiscal year `fy`."""
    path = RAW_DIR / f"AAPL_{fy}_10-K.html"
    if path.exists():
        return path

    acc  = _latest_accession(fy)               # e.g. 0000320193-24-000063
    url  = _primary_html(acc)                  # real HTML file
    r    = requests.get(url, headers=UA, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"SEC download failed {url} → {r.status_code}")
    path.write_bytes(r.content)
    time.sleep(0.2)
    return path
