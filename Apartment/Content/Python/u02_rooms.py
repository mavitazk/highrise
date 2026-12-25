"""Reads Content/Data/light.json: the numbers of the light (for u02_daylight.py) and the rooms of every unit (UNITS). The file itself explains its fields."""
import json,os
def fixed(v):return tuple(fixed(x) for x in v) if isinstance(v,list) else {k:fixed(x) for k,x in v.items()} if isinstance(v,dict) else v      # lists become tuples, as the scripts expect
DATA=fixed(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Data','light.json'),encoding='utf-8')))
UNITS=DATA['UNITS']
