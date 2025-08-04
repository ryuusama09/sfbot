import re

def parse(q: str):
    # capture all explicit years (2020-2099)
    years = [int(y) for y in re.findall(r"(20\d{2})", q)]

    # capture metric we explicitly support
    m = re.search(r"net sales|net income|total assets|total liabilities", q, re.I)

    # did the user ask to compare / versus?
    comp = bool(re.search(r"\bcompare|compared|versus|vs\.?\b", q, re.I))

    # default: if only one year present but “compare” asked, add previous year
    if comp and len(years) == 1:
        years.append(years[0] - 1)

    return dict(
        years=sorted(set(years)),      # unique & ascending
        metric=m.group(0).lower() if m else None,
        compare=comp
    )
