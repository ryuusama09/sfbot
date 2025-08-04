import arelle_compat  
import numpy as np, pathlib, yaml
from arelle import Cntlr, ModelXbrl
from sec_fetcher import fetch_10k

CFG = yaml.safe_load(open("config.yml"))
FACT_DIR = pathlib.Path(CFG["cache_dir"]) / "sec_facts"; FACT_DIR.mkdir(parents=True, exist_ok=True)

GAAP = {
    "net sales":       ["NetSales", "RevenueFromContractWithCustomerExcludingAssessedTax"],
    "net income":      ["NetIncomeLoss"],
    "total assets":    ["Assets"],
    "total liabilities":["Liabilities"],
}

def _cache(year: int):
    html = fetch_10k(year)
    x = ModelXbrl.load(Cntlr.Cntlr().modelManager, html.as_posix())
    fy_end = max(f.context.endDatetime for f in x.facts if f.context and f.context.periodType == "instant")
    store = {}
    for alias, tags in GAAP.items():
        for f in x.facts:
            if (f.qname.localName in tags and f.context and
                    f.context.endDatetime == fy_end):
                store[alias] = (int(f.value), f.concept.qname.localName); break
    np.savez_compressed(FACT_DIR / f"AAPL_{year}.npz", **store)

def fact(year: int, alias: str):
    path = FACT_DIR / f"AAPL_{year}.npz"
    if not path.exists(): _cache(year)
    data = np.load(path, allow_pickle=True)
    if alias not in data: raise KeyError(alias)
    return data[alias][0], data[alias][1]
