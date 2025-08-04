from query_parser import parse
from xbrl_facts import GAAP, fact
from llm_backoff import answer_llm

def answer(q: str) -> str:
    p = parse(q)

    # ———  comparison mode  ————————————————————————————————
    if p["metric"] in GAAP and p["compare"] and len(p["years"]) >= 2:
        y1, y2 = p["years"][-1], p["years"][-2]   # newest, previous
        try:
            v1, _ = fact(y1, p["metric"])
            v2, _ = fact(y2, p["metric"])
        except Exception:
            return answer_llm(q, y1)

        delta  = v1 - v2
        pct    = (delta / v2) * 100 if v2 else 0
        sign   = "increase" if delta > 0 else "decrease"
        return (f"Apple’s {p['metric']} was **${v1/1e9:,.1f} B** in FY {y1} "
                f"vs **${v2/1e9:,.1f} B** in FY {y2}, a {sign} of "
                f"**${abs(delta)/1e9:,.1f} B** ({abs(pct):.1f} %).")

    # ———  single-year factual  ————————————————————————————
    if p["metric"] in GAAP and len(p["years"]) == 1:
        try:
            v, tag = fact(p["years"][0], p["metric"])
            return (f"Apple reported **${v/1e9:,.1f} B** {p['metric']} "
                    f"in fiscal {p['years'][0]} (tag `{tag}`).")
        except Exception:
            return answer_llm(q, p["years"][0])

    # ———  narrative fallback  —————————————————————————————
    year_for_context = p["years"][-1] if p["years"] else 2024
    return answer_llm(q, year_for_context)
