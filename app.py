"""NHS A&E performance story dashboard. Run: streamlit run app.py"""
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

NAME = "Ibinabo Adiela"
EMAIL, PHONE = "ibinaboadiela@gmail.com", "+2348161158650"
LINKS = [("LinkedIn", "linkedin.com/in/ibinaboadiela"), ("GitHub", "github.com/lilyflowr"),
         ("Portfolio", "ibinaboadiela.vercel.app")]
NAVY, TEAL, CORAL, SUN, MINT, SKY = "#0B2A4A", "#0AA5A0", "#FF5D5D", "#FFB703", "#2EC27E", "#3A86FF"
TARGET = 78

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
.stApp{background:#EEF6F7}
.block-container{padding:3.5rem 1.5rem 2rem;max-width:1400px}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0B2A4A,#0E5A6B)}
[data-testid="stSidebar"] label p{color:#fff}
.ae{font-family:'Manrope','Segoe UI',sans-serif;color:#0B2A4A;line-height:1.45}
.ae *{box-sizing:border-box}
.me{color:#fff}.me .n{font-size:22px;font-weight:800}
.me a{display:block;color:#fff!important;text-decoration:none;background:rgba(255,255,255,.14);
 border-radius:12px;padding:8px 12px;margin-top:8px;font-size:12.5px;overflow-wrap:anywhere}
.hero{background:linear-gradient(115deg,#0B2A4A,#0E6E7C 55%,#0AA5A0);color:#fff;border-radius:24px;padding:24px 28px}
.hero .h{font-size:clamp(22px,3vw,32px);font-weight:800;line-height:1.2}
.hero .p{margin-top:8px;font-size:14px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin:14px 0}
.kpis div{border-radius:18px;padding:15px 18px;box-shadow:0 6px 18px rgba(11,42,74,.13)}
.kpis b{display:block;font-size:30px;font-weight:800}.kpis span{font-size:12.5px;font-weight:600}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.card{background:#fff;border-radius:22px;padding:20px;box-shadow:0 8px 24px rgba(11,42,74,.10);min-width:0}
.wide{grid-column:1/-1}
.t{font-size:17px;font-weight:800;line-height:1.3}.s{font-size:12.5px;color:#52708A;margin:3px 0 14px}
.r{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(50px,1fr) 58px;gap:10px;align-items:center;margin:9px 0;font-size:12.5px}
.r .tr{background:#EDF3F6;border-radius:9px;height:22px;position:relative}
.r .tr i{display:block;height:100%;border-radius:9px}
.r .tr u{position:absolute;top:-3px;bottom:-3px;width:2px;background:#0B2A4A}
.r b{text-align:right}
.key{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:12px;font-weight:600;margin-bottom:12px}
.key i{display:inline-block;width:14px;height:5px;border-radius:3px;margin-right:6px;vertical-align:middle}
.plot{position:relative;height:250px;margin:6px 8px 0 36px}
.plot svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.gl{position:absolute;left:-36px;right:0;border-top:1px solid #E3ECF1;font-size:11px;color:#52708A;height:0}
.gl span{position:relative;top:-8px;background:#fff;padding-right:4px}
.pt{position:absolute;border-radius:50%;transform:translate(-50%,-50%);border:2px solid #fff}
.tag{position:absolute;transform:translate(-50%,-145%);font-size:11.5px;font-weight:800;white-space:nowrap}
.xa{display:flex;justify-content:space-between;margin:10px 0 0 36px;font-size:11px;color:#52708A}
.step{display:flex;gap:12px;background:#F1F8F8;border-radius:16px;padding:14px}
.step i{flex:0 0 8px;border-radius:8px}.step b{display:block;font-size:14px}.step span{font-size:12.5px}
.steps{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
@media(max-width:850px){.grid,.steps{grid-template-columns:minmax(0,1fr)}.card{padding:16px}}
</style>"""


@st.cache_data
def load():
    df = pd.read_csv(Path(__file__).parent / "data.csv", parse_dates=["period"])
    df["region"] = df["region"].str.replace("NHS England ", "").str.replace(" Of ", " of ").str.replace(" And ", " and ").str.strip()
    # a renamed trust keeps one row, under its latest name
    df["org_name"] = df["org_code"].map(df.sort_values("period").groupby("org_code")["org_name"].last())
    return df


def pct(part, whole):
    return part / whole * 100 if whole else None


def fmt(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}K" if n >= 1e4 else f"{n:,.0f}"


def card(title, sub, body, wide=False):
    return f'<div class="card{" wide" if wide else ""}"><div class="t">{title}</div><div class="s">{sub}</div>{body}</div>'


def bars(rows, top=None, mark=None):
    """rows: (label, value, text, colour). mark draws a target line."""
    top = top or max((v for _, v, _, _ in rows), default=1) or 1
    line = f'<u style="left:{mark / top * 100}%"></u>' if mark else ""
    return "".join(f'<div class="r"><span>{escape(str(l))}</span><div class="tr"><i style="width:{v / top * 100:.1f}%;background:{c}"></i>{line}</div><b>{t}</b></div>'
                   for l, v, t, c in rows)


def grid_lines(lo, hi, f):
    return "".join(f'<div class="gl" style="top:{(1 - k / 3) * 100}%"><span>{f(lo + (hi - lo) * k / 3)}</span></div>' for k in range(4))


def trend(m):
    """Monthly lines: Major A&E against all departments."""
    series = [("Major A&E (Type 1)", "p1", CORAL), ("All departments", "pa", TEAL)]
    values = pd.concat([m["p1"], m["pa"]]).dropna()
    lo = int(min(values.min(), TARGET) // 10 * 10)
    hi = min(100, int(max(values.max(), TARGET) // 10 * 10) + 10)
    n = len(m)
    x = lambda i: 50 if n == 1 else i / (n - 1) * 100
    y = lambda v: (hi - v) / (hi - lo) * 100
    svg = f'<line x1="0" x2="100" y1="{y(TARGET)}" y2="{y(TARGET)}" stroke="{NAVY}" stroke-width="2" stroke-dasharray="6 5" vector-effect="non-scaling-stroke"/>'
    dots = ""
    for _, col, colour in series:
        points = [(x(i), y(v), v, d) for i, (d, v) in enumerate(zip(m.index, m[col])) if pd.notna(v)]
        if not points:
            continue
        line = " ".join(f"{a:.2f},{b:.2f}" for a, b, _, _ in points)
        svg += f'<polyline points="{line}" fill="none" stroke="{colour}" stroke-width="3.5" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>'
        dots += "".join(f'<div class="pt" title="{d:%b %Y}: {v:.1f}%" style="left:{a}%;top:{b}%;width:10px;height:10px;background:{colour}"></div>' for a, b, v, d in points)
        a, b, v, _ = points[-1]
        dots += f'<div class="tag" style="left:{min(a, 96)}%;top:{b}%;color:{NAVY}">{v:.1f}%</div>'
    key = "".join(f'<span><i style="background:{c}"></i>{name}</span>' for name, _, c in series)
    picks = range(n) if n <= 6 else sorted({round(k * (n - 1) / 4) for k in range(5)})
    ticks = "".join(f"<span>{m.index[i]:%b %y}</span>" for i in picks)
    return (f'<div class="key">{key}<span><i style="background:{NAVY}"></i>{TARGET}% target</span></div>'
            f'<div class="plot">{grid_lines(lo, hi, lambda v: f"{v:.0f}%")}<svg viewBox="0 0 100 100" preserveAspectRatio="none">{svg}</svg>{dots}</div>'
            f'<div class="xa">{ticks}</div>')


def scatter(m):
    """One dot per month: 12-hour waits against Major A&E performance."""
    d = m.dropna(subset=["p1"])
    x0, x1 = d["w12"].min(), d["w12"].max()
    y0, y1 = d["p1"].min() - 1, d["p1"].max() + 1
    span = (x1 - x0) or 1
    dots = "".join(
        f'<div class="pt" title="{i:%b %Y}: {r.w12:,.0f} waits, {r.p1:.1f}%" style="left:{4 + (r.w12 - x0) / span * 92}%;top:{(y1 - r.p1) / (y1 - y0) * 100}%;width:14px;height:14px;background:{SKY if i.month in (12, 1, 2) else SUN}"></div>'
        for i, r in d.iterrows())
    return (f'<div class="key"><span><i style="background:{SKY}"></i>Winter month</span><span><i style="background:{SUN}"></i>Other month</span></div>'
            f'<div class="plot">{grid_lines(y0, y1, lambda v: f"{v:.0f}%")}{dots}</div>'
            f'<div class="xa"><span>{fmt(x0)} waits</span><span>12-hour waits in the month →</span><span>{fmt(x1)}</span></div>')


def top_months(m):
    """Months with the most 12-hour waits."""
    top = m["w12"].sort_values(ascending=False).head(8)
    return card(f"{top.index[0]:%B %Y} had the most 12-hour waits", "Months with the most waits after the decision to admit",
                bars([(f"{d:%B %Y}", v, f"{v:,.0f}", CORAL if i == 0 else "#9FB8FF") for i, (d, v) in enumerate(top.items())]))


def weakest_months(m):
    low = m["p1"].dropna().sort_values().head(8)
    return card(f"{low.index[0]:%B %Y} was the weakest month for Major A&amp;E", "Lowest share seen within 4 hours",
                bars([(f"{d:%B %Y}", v, f"{v:.1f}%", CORAL if i == 0 else "#FFB3B3") for i, (d, v) in enumerate(low.items())], 100, TARGET))


def render(df):
    s = df.sum(numeric_only=True)
    p1 = pct(s["type1_within_4hrs"], s["type1_attendances"])
    pa = pct(s["total_within_4hrs"], s["total_attendances"])
    p3 = pct(s["type3_within_4hrs"], s["type3_attendances"])
    p2 = pct(s["type2_within_4hrs"], s["type2_attendances"])
    w12 = s["over12hrs_decision_to_admit"]
    months = df["period"].nunique()

    m = df.groupby("period").sum(numeric_only=True)
    m["p1"] = m["type1_within_4hrs"] / m["type1_attendances"].where(m["type1_attendances"] > 0) * 100
    m["pa"] = m["total_within_4hrs"] / m["total_attendances"].where(m["total_attendances"] > 0) * 100
    m["w12"] = m["over12hrs_decision_to_admit"]

    dates = f"{df['period'].min():%B %Y} to {df['period'].max():%B %Y}"
    if p1 is not None:
        headline = f"Only {p1:.1f}% of Major A&amp;E patients were seen within 4 hours"
    else:
        headline = f"{pa:.1f}% of patients here were seen within 4 hours (no Major A&amp;E)"
    out = (f'<div class="ae"><div class="hero"><div class="h">{headline}</div><div class="p">NHS England A&amp;E data, {dates}. '
           f'The {TARGET}% target applies to all departments combined, which includes faster minor units.</div></div>')

    kpis = [("Major A&amp;E within 4 hours", f"{p1:.1f}%" if p1 is not None else "n/a", "#FFD9D9"),
            ("All departments within 4 hours", f"{pa:.1f}%", "#C9F0EE"),
            ("Major A&amp;E waits over 4 hours", fmt(s["type1_attendances"] - s["type1_within_4hrs"]), "#FFE8B0"),
            ("12+ hour waits after decision to admit", fmt(w12), "#D6E4FF"),
            ("Attendances, all departments", fmt(s["total_attendances"]), "#D3F5E2")]
    out += '<div class="kpis">' + "".join(f'<div style="background:{c}"><b>{v}</b><span>{k}</span></div>' for k, v, c in kpis) + '</div><div class="grid">'

    hit = int((m["p1"] >= TARGET).sum())
    valid = int(m["p1"].notna().sum())
    if not valid:
        title = "Four-hour performance by month"
    elif not hit:
        title = f"Major A&amp;E stayed below {TARGET}% in every month"
    else:
        title = f"Major A&amp;E reached {TARGET}% in {hit} of {valid} months"
    out += card(title, "Share seen within 4 hours, by month", trend(m), wide=True)

    types = [(n, v, f"{v:.1f}%", c) for n, v, c in [("Major A&E (Type 1)", p1, CORAL), ("Single specialty (Type 2)", p2, SKY), ("Minor units (Type 3)", p3, MINT)] if v is not None]
    gap = f"Minor units score {p3 - p1:.0f} points higher than Major A&amp;E" if p1 is not None and p3 is not None else "Performance by department type"
    share = [(n, pct(s[f"type{k}_attendances"], s["total_attendances"]), c) for n, k, c in [("Major A&amp;E", 1, CORAL), ("Single specialty", 2, SKY), ("Minor units", 3, MINT)]]
    mix = ('<div class="t" style="margin-top:28px">Who attends where</div><div class="s">Share of all attendances</div>'
           + bars([(n.replace("&amp;", "&"), v, f"{v:.1f}%", c) for n, v, c in share if v], 100))
    out += card(gap, f"Seen within 4 hours. Black line marks {TARGET}%.", bars(types, 100, TARGET) + mix)

    pairs = m.dropna(subset=["p1"])
    r = pairs["p1"].corr(pairs["w12"]) if len(pairs) >= 12 and pairs["w12"].nunique() > 1 and pairs["p1"].nunique() > 1 else None
    if r is None:
        why, note = "Long waits and performance by month", "Too few months to judge a link"
    elif r <= -0.4:
        why, note = "Months with more 12-hour waits perform worse", f"Correlation {r:.2f}. A link, not proof of cause."
    else:
        why, note = "12-hour waits show no strong link here", f"Correlation {r:.2f}"
    out += card(why, note, scatter(m) if len(pairs) else "<div>No Major A&amp;E data.</div>")

    reg = df.groupby("region")[["type1_within_4hrs", "type1_attendances"]].sum()
    reg = (reg["type1_within_4hrs"] / reg["type1_attendances"].where(reg["type1_attendances"] > 0) * 100).dropna().sort_values()
    if len(reg) > 1:
        out += card(f"{reg.index[0]} has the lowest Major A&amp;E score", "Seen within 4 hours",
                    bars([(n, v, f"{v:.1f}%", CORAL if i == 0 else "#9FD8D6") for i, (n, v) in enumerate(reg.items())], 100, TARGET))
    else:
        out += top_months(m)

    major = df[df["type1_attendances"] > 0]
    t = major.groupby("org_name").agg(a=("type1_attendances", "sum"), w=("type1_within_4hrs", "sum"), n=("period", "nunique"))
    t = t[t["n"] >= months / 2]
    t = (t["w"] / t["a"] * 100).sort_values().head(8)
    if len(t) >= 3:
        out += card("Where Major A&amp;E waits are worst", "Lowest share within 4 hours. Trusts with a Major A&amp;E only, so like is compared with like.",
                    bars([(n.replace(" NHS Foundation Trust", "").replace(" NHS Trust", ""), v, f"{v:.1f}%", CORAL if i < 3 else "#FFB3B3") for i, (n, v) in enumerate(t.items())], 100, TARGET))
    elif valid:
        out += weakest_months(m)
    elif len(reg) > 1:
        out += top_months(m)

    steps = []
    if p1 is not None:
        steps.append(("Report Major A&amp;E on its own", f"It sits {pa - p1:.1f} points below the all-department figure.", CORAL))
    long = df.groupby("org_name")["over12hrs_decision_to_admit"].sum().sort_values(ascending=False)
    if w12 and (long > 0).sum() > 40:
        steps.append(("Start bed-flow work in 20 trusts", f"They hold {long.head(20).sum() / w12:.0%} of all 12-hour waits.", TEAL))
    elif w12:
        steps.append(("Review admission and discharge flow", f"{w12:,.0f} patients waited 12 hours or more for admission.", TEAL))
    winter = m[m.index.month.isin([12, 1, 2])]
    other = m[~m.index.month.isin([12, 1, 2])]
    if len(winter) and len(other) and winter["w12"].mean() > other["w12"].mean():
        steps.append(("Add bed capacity before December", f"Winter months average {fmt(winter['w12'].mean())} long waits, against {fmt(other['w12'].mean())} in other months.", SKY))
    steps.append(("Track long waits weekly with 4-hour scores", "Flag trusts where both worsen together, then check discharge delays.", SUN))
    out += card("What to do next", "Actions for this selection",
                '<div class="steps">' + "".join(f'<div class="step"><i style="background:{c}"></i><div><b>{a}</b><span>{b}</span></div></div>' for a, b, c in steps) + "</div>", wide=True)
    return out + "</div></div>"


st.set_page_config(page_title=f"NHS A&E performance | {NAME}", layout="wide", initial_sidebar_state="expanded")
st.html(CSS)
df = load()
with st.sidebar:
    links = "".join(f'<a href="https://{u}" target="_blank">{n}</a>' for n, u in LINKS)
    st.html(f'<div class="ae me"><div class="n">{NAME}</div><div>Data analyst</div>'
            f'<a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:{PHONE}">{PHONE}</a>{links}</div>')
    for col, label in [("nhs_year", "NHS year"), ("season", "Season"), ("region", "Region"), ("org_name", "Trust")]:
        chosen = st.multiselect(label, sorted(df[col].unique()), placeholder="All")
        if chosen:
            df = df[df[col].isin(chosen)]

if df.empty or not df["total_attendances"].sum():
    st.info("No attendances match these filters. Remove one to continue.")
    st.stop()
st.html(CSS + render(df))
with st.expander("How the numbers are calculated"):
    st.write("Percentages are patients seen within 4 hours divided by attendances, summed before dividing. "
             "Type 1 means major, consultant-led, 24-hour A&E. 12-hour waits are counted from the decision to "
             "admit, not from arrival. Trust rankings include trusts reporting in at least half of the selected months. "
             "Source: NHS England A&E Attendances and Emergency Admissions.")
