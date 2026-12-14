import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Nassau Candy", layout="wide")
st.title("Nassau Candy · Dispatch performance")
st.caption("Order to shipment in calendar days. Delivery dates and freight charges are unavailable.")
products = {
  "Wonka Bar - Milk Chocolate": "Wicked Choccy's",
  "Wonka Bar - Triple Dazzle Caramel": "Wicked Choccy's",
  "Wonka Bar - Nutty Crunch Surprise": "Lot's O' Nuts",
  "Wonka Bar -Scrumdiddlyumptious": "Lot's O' Nuts",
  "Wonka Bar - Fudge Mallows": "Lot's O' Nuts",
  "Wonka Gum": "Secret Factory",
  "Kazookles": "The Other Factory",
  "Lickable Wallpaper": "Secret Factory",
  "Fizzy Lifting Drinks": "Sugar Shack",
  "Laffy Taffy": "Sugar Shack",
  "SweeTARTS": "Sugar Shack",
  "Nerds": "Sugar Shack",
  "Hair Toffee": "The Other Factory",
  "Everlasting Gobstopper": "Secret Factory",
  "Fun Dip": "Sugar Shack"
}
coords = pd.DataFrame({
    "Factory": ["Lot's O' Nuts","Wicked Choccy's","Sugar Shack","Secret Factory","The Other Factory"],
    "lat":[32.881893,32.076176,48.11914,41.446333,35.1175],
    "lon":[-111.768036,-81.088371,-96.18115,-90.565487,-89.971107]})
states = "Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware District_of_Columbia Florida Georgia Hawaii Idaho Illinois Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri Montana Nebraska Nevada New_Hampshire New_Jersey New_Mexico New_York North_Carolina North_Dakota Ohio Oklahoma Oregon Pennsylvania Rhode_Island South_Carolina South_Dakota Tennessee Texas Utah Vermont Virginia Washington West_Virginia Wisconsin Wyoming".replace("_","~").split()
abbr = dict(zip([s.replace("~"," ") for s in states], "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()))
from pathlib import Path

root = Path(__file__).resolve().parent
file = root / "Nassau_Candy.csv"
if not file.is_file():
    # Anonymous counts retain the joint distribution needed by every filter.
    counts = pd.read_csv(root / "results" / "dispatch_counts.csv.gz",
                         parse_dates=["Ordered", "Shipped"])
    d = counts.loc[counts.index.repeat(counts["Orders"])].reset_index(drop=True)
    d = d.drop(columns="Orders")
    d["Order"] = [f"Dispatch-{n:05d}" for n in range(1, len(d)+1)]
    d["Days"] = (d.Shipped-d.Ordered).dt.days
    d = d[["Order","Factory","State","Region","Mode","Ordered","Shipped","Days"]]
    st.caption("Built-in US data · Timeline labels are generated from route counts. Source order IDs are private.")
else:
    try:
        d = pd.read_csv(file,dtype=str,encoding="utf-8-sig")
    except (ValueError,UnicodeError) as e:
        st.error(str(e))
        st.stop()
    d.columns = d.columns.str.strip()
    d = d.rename(columns={"Order ID":"Order","State/Province":"State","Ship Mode":"Mode","Order Date":"Ordered","Ship Date":"Shipped","Country/Region":"Country"})
    required = ["Order","State","Region","Mode","Ordered","Shipped","Country","Product Name"]
    if missing := sorted(set(required)-set(d.columns)):
        st.error("Missing columns " + str(missing))
        st.stop()
    for c in required:
        d[c] = d[c].astype("string").str.strip().str.replace(r"\s+"," ",regex=True).replace("",pd.NA)
    n = len(d)
    d = d[d.Country.str.upper().isin(["UNITED STATES","USA","US"])].copy()
    st.caption(f"{n:,} source rows · {n-len(d):,} outside US scope or missing country")
    for c in ["Ordered","Shipped"]:
        d[c] = pd.to_datetime(d[c],format="%d-%m-%Y",errors="coerce")
    d["Days"] = (d.Shipped-d.Ordered).dt.days
    d["State"] = d.State.str.title().replace({"District Of Columbia":"District of Columbia"})
    d["Region"] = d.Region.str.title()
    d["Mode"] = d.Mode.str.title()
    def key(s):
        return "".join(s.lower().split())
    d["Factory"] = d["Product Name"].fillna("").map(key).map({key(k):v for k,v in products.items()})
    bad = d[required+["Factory"]].isna().any(axis=1) | (d.Days<0) | ~d.State.isin(abbr)
    if bad.any():
        st.warning(f"{bad.sum()} invalid or incomplete rows excluded")
        st.caption("Check dates, missing fields, product mapping and destination spelling in the source file.")
    d = d[~bad].copy()
    fields = ["Order","Factory","State","Region","Mode","Ordered","Shipped","Days"]
    d = d[fields].drop_duplicates()
    if d.Order.duplicated().any():
        st.error("Conflicting shipment details for repeated order IDs. Reconcile before ranking.")
        st.stop()
    if d.empty:
        st.warning("No valid US records. Expected DD-MM-YYYY dates.")
        st.stop()
if d.Days.min()>90:
    st.warning("All dispatch gaps exceed 90 days. Verify source dates before operational use.")
threshold = st.sidebar.slider("Flag days strictly above",0,max(1,int(d.Days.max())),int(d.Days.median()))
minimum = st.sidebar.number_input("Minimum orders for rankings",1,value=30)
span = st.sidebar.date_input("Order dates",(d.Ordered.min().date(),d.Ordered.max().date()))
if len(span)!=2:
    st.stop()
d = d[d.Ordered.dt.date.between(*span)].copy()
for c in ["Region","State","Mode","Factory"]:
    selected = st.sidebar.multiselect(c,sorted(d[c].unique()))
    if selected:
        d = d[d[c].isin(selected)].copy()
if d.empty:
    st.info("No matching orders. Broaden the filters.")
    st.stop()
d = d.copy()
d["Flag"] = 100*(d.Days>threshold)
d["Service"] = d.Mode.map({"Standard Class":"Standard","First Class":"Expedited","Second Class":"Expedited","Same Day":"Expedited"}).fillna("Other")
def stats(cols):
    return d.groupby(cols,as_index=False).agg(Orders=("Order","size"),Mean=("Days","mean"),SD=("Days",lambda x:x.std(ddof=0)),DelayPct=("Flag","mean")).sort_values("Mean",kind="stable")
for box,label,value in zip(st.columns(4),["Orders","Mean days","Median days","Above threshold"],[f"{len(d):,}",f"{d.Days.mean():,.2f}",d.Days.median(),f"{d.Flag.mean():.2f}%"]):
    box.metric(label,value)
overview,geo,modes,detail = st.tabs(["Routes","US map","Shipping modes","Order timeline"])
with overview:
    dest = st.radio("Destination",["State","Region"],horizontal=True)
    routes = stats(["Factory",dest])
    r = routes[routes.Orders>=minimum].copy()
    if not r.empty:
        lo,hi = r.Mean.min(),r.Mean.max()
        r["Score"] = 100*(hi-r.Mean)/(hi-lo) if hi>lo else 100
        st.caption("Fastest eligible mean scores 100 and slowest scores 0. All ties score 100.")
        for col,title,t in zip(st.columns(2),["Shortest means","Longest means"],[r.head(10),r.tail(10).iloc[::-1]]):
            col.subheader(title)
            col.dataframe(t.round(2),hide_index=True)
        st.download_button("Export rankings",r.to_csv(index=False),"rankings.csv")
    else:
        st.info("Lower the minimum order count to see rankings.")
    st.subheader("All routes")
    st.dataframe(routes.round(2),hide_index=True)
with geo:
    s = stats(["State"])
    s["Code"] = s.State.map(abbr)
    fig = px.choropleth(s,locations="Code",locationmode="USA-states",scope="usa",color="Mean",hover_name="State",hover_data=["Orders","DelayPct"],color_continuous_scale="YlOrRd")
    fig.add_scattergeo(lat=coords.lat,lon=coords.lon,text=coords.Factory,mode="markers",name="Factories",marker=dict(color="navy",size=9))
    st.plotly_chart(fig)
    st.subheader("Regional volume and mean dispatch time")
    st.plotly_chart(px.scatter(stats(["Region"]),x="Orders",y="Mean",color="Region",size="Orders",hover_data=["DelayPct"]))
    st.write("States with at least 200 orders and an above-average interval")
    st.dataframe(s[(s.Orders>=200)&(s.Mean>d.Days.mean())].iloc[::-1].round(2),hide_index=True)
with modes:
    st.plotly_chart(px.box(d,x="Mode",y="Days",color="Mode"))
    for c in ["Mode","Service"]:
        st.dataframe(stats([c]).round(2),hide_index=True)
    st.info("Cost is manufacturing expense. Freight cost per day saved cannot be calculated.")
with detail:
    state = st.selectbox("Destination state",sorted(d.State.unique()))
    st.dataframe(s[s.State==state].round(2),hide_index=True)
    z = d[d.State==state]
    factory = st.selectbox("Origin",sorted(z.Factory.unique()))
    z = z[z.Factory==factory].sort_values("Ordered")
    st.dataframe(z,hide_index=True)
    ids = st.multiselect("Orders to plot",z.Order.tolist(),default=z.Order.head(10).tolist())
    if ids:
        st.plotly_chart(px.timeline(z[z.Order.isin(ids)],x_start="Ordered",x_end="Shipped",y="Order",color="Mode",hover_data=["Days"]))
