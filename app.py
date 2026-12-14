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
file = st.file_uploader("Select the Nassau Candy CSV", type="csv")
if file is None and st.sidebar.checkbox("Try all filters with simulated orders"):
    from io import StringIO
    demo = []
    for j, (state,region) in enumerate([("Texas","Interior"),("Virginia","Atlantic"),("Washington","Pacific"),("Florida","Gulf")]):
        for i in range(180):
            start = pd.Timestamp("2025-01-01") + pd.Timedelta(days=i)
            mode = ["Standard Class","Second Class","First Class","Same Day"][i%4]
            delay = [5,3,1,0][i%4] + (i*j%7)//3
            end = start + pd.Timedelta(days=delay)
            demo.append([f"DEMO-{j}-{i}",state,region,mode,start.strftime("%d-%m-%Y"),end.strftime("%d-%m-%Y"),"United States",list(products)[i%15]])
    file = StringIO(pd.DataFrame(demo,columns=["Order ID","State/Province","Region","Ship Mode","Order Date","Ship Date","Country/Region","Product Name"]).to_csv(index=False))
    st.warning("Simulated orders for testing only. Clear the checkbox to return to the published results.")
if file is None:
    from pathlib import Path
    file = Path(__file__).with_name("Nassau_Candy.csv")
    if not file.exists():
        st.info("Precomputed US results from 8,389 order IDs. Upload the original CSV above for date filters, custom thresholds and order timelines.")
        st.warning("Recorded dispatch gaps span 904–1,642 days. Verify dates before interpreting performance.")
        for box,label,value in zip(st.columns(4),["US orders","Mean days","Median days","Above 1,274 days"],["8,389","1,321.85","1,274","42.15%"]):
            box.metric(label,value)
        section = st.radio("View", ["Routes", "US map", "Shipping modes"], horizontal=True)
        results = file.parent/"results"
        if section == "US map":
            states_view = pd.read_csv(results/"Destinations.csv")
            states_view["Code"] = states_view.State.map(abbr)
            figure = px.choropleth(states_view,locations="Code",locationmode="USA-states",scope="usa",color="Mean",hover_name="State",hover_data=["Orders","DelayPct"],color_continuous_scale="YlOrRd")
            figure.add_scattergeo(lat=coords.lat,lon=coords.lon,text=coords.Factory,mode="markers",name="Factories",marker=dict(color="navy",size=9))
            st.plotly_chart(figure)
            st.subheader("Regional performance")
            st.dataframe(pd.read_csv(results/"Regions.csv"),hide_index=True)
            st.subheader("States above the national mean with at least 200 orders")
            st.dataframe(states_view[(states_view.Orders>=200)&(states_view.Mean>1321.85)].iloc[::-1],hide_index=True)
            st.stop()
        if section == "Shipping modes":
            modes_view = pd.read_csv(results/"Services.csv")
            st.plotly_chart(px.bar(modes_view,x="Mode",y="Mean",text="Mean",labels={"Mean":"Mean days to dispatch"}))
            st.dataframe(modes_view,hide_index=True)
            st.info("The Cost field measures manufacturing expense. Freight charges are unavailable.")
            st.stop()
        group = st.radio("Route summary", ["State", "Region"], horizontal=True)
        data = pd.read_csv(file.parent/"results"/(group+".csv"))
        minimum = st.slider("Minimum orders per route",1,100,30)
        view = data[data.Orders >= minimum].copy()
        st.caption("DelayPct is the percentage above 1,274 days. Mean and SD are in calendar days.")
        if not view.empty:
            low, high = view.Mean.min(), view.Mean.max()
            view["Score"] = (100*(high-view.Mean)/(high-low)).round(2) if high>low else 100
            st.caption("Score ranges from 0 for the longest eligible mean to 100 for the shortest. Scores use rounded means in this summary.")
            st.dataframe(view, hide_index=True)
            with st.expander("Ten shortest and ten longest means"):
                st.write("Shortest eligible means")
                st.dataframe(view.head(10),hide_index=True)
                st.write("Longest eligible means")
                st.dataframe(view.tail(10).iloc[::-1],hide_index=True)
            st.download_button("Download route table",view.to_csv(index=False),"route_summary.csv")
        else:
            st.info("Lower the minimum order count to see routes.")
        st.stop()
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
