from pathlib import Path
from streamlit.testing.v1 import AppTest
import sys

app = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('app.py')
t = AppTest.from_file(str(app.resolve()), default_timeout=90).run()
def check(n):
    assert not t.exception and not t.error, (t.exception,t.error)
    assert t.metric[0].value==n, [m.value for m in t.metric]
    assert len(t.tabs)==4
check('8,389')
assert t.metric[1].value=='1,321.85' and t.metric[3].value=='42.15%'
assert len(t.dataframe[0].value)==10 and len(t.dataframe[1].value)==10
assert len(t.dataframe[2].value)==177
t.sidebar.slider[0].set_value(1642).run()
check('8,389')
assert t.metric[3].value=='0.00%'
t.sidebar.multiselect[2].select('Same Day').run()
check('440')
t.sidebar.multiselect[2].unselect('Same Day').run()
t.sidebar.multiselect[1].select('Washington').run()
check('432')
t.sidebar.multiselect[1].unselect('Washington').run()
t.radio[0].set_value('Region').run()
check('8,389')
assert len(t.dataframe[2].value)==20
print('PASS: four tabs, headline KPIs, state and region routes, leaderboards, threshold, mode and state filters')
