from pathlib import Path
from tempfile import TemporaryDirectory
from streamlit.testing.v1 import AppTest

with TemporaryDirectory() as tmp:
    app = Path(tmp)/"app.py"
    app.write_bytes(Path(__file__).with_name("app.py").read_bytes())
    (app.parent/"Nassau_Candy.csv").write_text(
        "Order ID,State/Province,Region,Ship Mode,Order Date,Ship Date,Country/Region,Product Name\n"
        "A,Texas,Interior,Standard Class,01-01-2024,05-01-2024,United States,Nerds\n"
        "A,Texas,Interior,Standard Class,01-01-2024,05-01-2024,United States,Nerds\n"
        "B,Ohio,Interior,Same Day,01-01-2024,01-01-2024,United States,Wonka Gum\n"
        "C,Ohio,Interior,Same Day,02-01-2024,01-01-2024,United States,Nerds\n"
        "D,Ontario,Interior,Same Day,01-01-2024,03-01-2024,Canada,Nerds\n",
        encoding="utf-8")
    t = AppTest.from_file(str(app), default_timeout=60).run()
    assert not t.exception and not t.error, t.exception
    assert t.metric[0].value == "2" and t.metric[1].value == "2.00"
    assert t.metric[3].value == "50.00%"
    t.sidebar.number_input[0].set_value(1).run()
    assert not t.exception and len(t.dataframe[0].value)==2
    t.sidebar.slider[0].set_value(4).run()
    assert not t.exception and t.metric[3].value == "0.00%"
    t.sidebar.multiselect[1].select("Ohio").run()
    assert not t.exception and t.metric[0].value == "1"
print("Dashboard smoke tests passed")

import csv
for group, count in [("State",177), ("Region",20)]:
    with (Path(__file__).parent/"results"/(group+".csv")).open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == count and sum(int(r["Orders"]) for r in rows) == 8389
    assert sum(round(int(r["Orders"])*float(r["DelayPct"])/100) for r in rows) == 3536
print("Aggregate checks passed")

if not Path(__file__).with_name("Nassau_Candy.csv").exists():
    preview = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=60).run()
    assert not preview.exception and len(preview.dataframe[0].value) == 54
    for section in ["US map", "Shipping modes"]:
        preview.radio[0].set_value(section).run()
        assert not preview.exception and not preview.error

    preview.sidebar.checkbox[0].check().run()
    assert not preview.exception and preview.metric[0].value == "720"
    assert len(preview.tabs) == 4
    preview.sidebar.multiselect[2].select("Same Day").run()
    assert not preview.exception and preview.metric[0].value == "180"
    print("Simulated order controls passed")
