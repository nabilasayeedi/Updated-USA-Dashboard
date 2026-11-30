"""US economy monitor. Pulls data live from FRED's public CSV endpoint (no API key).
FRED republishes series from BEA, BLS and the Federal Reserve Board; each chart names the
original publisher. Data are cached for 6 hours; the cache timestamp is the 'last successful refresh'."""
import io, urllib.request, datetime as dt
from zoneinfo import ZoneInfo
import pandas as pd, plotly.graph_objects as go, streamlit as st

START = "2015-01-01"
TTL_HOURS = 6
SERIES = [
 dict(id="A191RL1Q225SBEA", type="bar", title="Real GDP growth",
      units="% change from preceding quarter, seasonally adjusted annual rate", freq="Quarterly",
      source="U.S. Bureau of Economic Analysis", src_url="https://www.bea.gov/data/gdp/gross-domestic-product",
      transform="None (published growth rate)"),
 dict(id="CPIAUCSL", type="line", title="CPI inflation (year over year)",
      units="% change vs same month a year earlier", freq="Monthly",
      source="U.S. Bureau of Labor Statistics (CPI-U, all items, SA)", src_url="https://www.bls.gov/cpi/",
      transform="YoY % = (index_t / index_t-12 - 1) x 100, from index 1982-84=100", yoy=True),
 dict(id="UNRATE", type="line", title="Unemployment rate",
      units="% of labor force, seasonally adjusted", freq="Monthly",
      source="U.S. Bureau of Labor Statistics (CPS)", src_url="https://www.bls.gov/cps/",
      transform="None"),
 dict(id="DFF", type="line", title="Effective federal funds rate",
      units="% per annum", freq="Daily",
      source="Board of Governors of the Federal Reserve System (H.15)", src_url="https://www.federalreserve.gov/releases/h15/",
      transform="None"),
 dict(id="DGS10", type="line", title="10-year Treasury yield (constant maturity)",
      units="% per annum", freq="Daily (business days)",
      source="Board of Governors of the Federal Reserve System (H.15)", src_url="https://www.federalreserve.gov/releases/h15/",
      transform="None"),
 dict(id="DEXUSEU", type="line", title="Exchange rate: US dollars per 1 euro",
      units="USD per 1 EUR (euro is the base currency; a rise = euro up / dollar down)", freq="Daily (noon NY buying rates)",
      source="Board of Governors of the Federal Reserve System (H.10)", src_url="https://www.federalreserve.gov/releases/h10/",
      transform="None"),
 dict(id="DTWEXBGS", type="line", title="Nominal broad US dollar index (rebased)",
      units="Index, first observation in sample = 100 (original: Jan 2006 = 100)", freq="Daily",
      source="Board of Governors of the Federal Reserve System (H.10 trade-weighted index)", src_url="https://www.federalreserve.gov/releases/h10/",
      transform="Rebased: value / first value on or after sample start x 100", rebase=True),
]

def fetch(sid, cosd):
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={cosd}"
    last = None
    for _ in range(2):  # one retry
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "us-dashboard/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                df = pd.read_csv(io.StringIO(r.read().decode()))
            df.columns = ["date", "value"]
            df["date"] = pd.to_datetime(df["date"])
            df["value"] = pd.to_numeric(df["value"], errors="coerce")  # FRED marks gaps with "."
            return df.dropna().reset_index(drop=True)
        except Exception as e:
            last = e
    raise RuntimeError(f"{sid}: {last}")

def build(s):
    df = fetch(s["id"], "2013-12-01" if s.get("yoy") else START)
    raw_latest = df["value"].iloc[-1]
    if s.get("yoy"):
        df["value"] = df["value"].pct_change(12) * 100
    df = df[df["date"] >= START].dropna().reset_index(drop=True)
    if s.get("rebase"):
        df["value"] = df["value"] / df["value"].iloc[0] * 100
    if df.empty:
        raise RuntimeError(f"{s['id']}: no data")
    return {**s, "df": df, "raw_latest": raw_latest}

@st.cache_data(ttl=TTL_HOURS * 3600, show_spinner="Downloading latest data from source...")
def load_all():
    # Raises on any failure, so a failed download is never cached as a "successful refresh".
    result = [build(s) for s in SERIES]
    return {"fetched_at": dt.datetime.now(dt.timezone.utc), "series": result}

st.set_page_config(page_title="US Economy Monitor", layout="wide")
st.title("United States: economic monitor")

if st.button("Refresh data now"):
    st.cache_data.clear()

try:
    data = load_all()
except Exception as e:
    st.error(f"Data refresh failed: {e}")
    st.stop()

t = data["fetched_at"]
st.caption(f"**Last successful refresh:** {t:%Y-%m-%d %H:%M} UTC "
           f"({t.astimezone(ZoneInfo('America/Chicago')):%Y-%m-%d %H:%M} Chicago). "
           f"Data refresh automatically when the page is opened more than {TTL_HOURS} hours after the previous download. "
           "This is the download time, not the date of the newest observation; each chart lists that separately. "
           f"Sample starts {START}.")

cols = st.columns(2)
for i, s in enumerate(data["series"]):
    df = s["df"]
    fig = go.Figure(go.Bar(x=df["date"], y=df["value"]) if s["type"] == "bar"
                    else go.Scatter(x=df["date"], y=df["value"], mode="lines"))
    fig.update_layout(title=s["title"], height=300, margin=dict(l=10, r=10, t=40, b=10))
    with cols[i % 2]:
        st.plotly_chart(fig, use_container_width=True)
        st.caption(
            f"**Latest observation:** {df['date'].iloc[-1]:%Y-%m-%d} = {df['value'].iloc[-1]:.2f} · **Frequency:** {s['freq']}  \n"
            f"**Units:** {s['units']}  \n**Transformation:** {s['transform']}  \n"
            f"**Source:** [{s['source']}]({s['src_url']}) (retrieved via FRED series `{s['id']}`)")

with st.expander("Refresh log and source check"):
    st.write("Compare the latest values below with the publisher's own page (linked) to verify each series.")
    st.dataframe(pd.DataFrame([{
        "Series": s["title"], "FRED id": s["id"],
        "Latest obs date": f"{s['df']['date'].iloc[-1]:%Y-%m-%d}",
        "Value shown": round(s["df"]["value"].iloc[-1], 3),
        "Raw source value": round(s["raw_latest"], 3),
        "Rows": len(s["df"]), "Downloaded (UTC)": f"{t:%Y-%m-%d %H:%M:%S}",
        "Status": "OK", "Publisher page": s["src_url"]} for s in data["series"]]),
        use_container_width=True, hide_index=True)
    st.caption("'Raw source value' is the value as published (e.g. the CPI index level and the original-base dollar index); "
               "'Value shown' is after the transformation described under each chart.")
