import pandas as pd
from src.validator import validate
from src.loader import load

def test_validation():
    base={'id':1,'name':'Test fixture','language':'English','genres':['Drama'],'rating':{'average':8},'runtime':45,'premiered':'2020-01-01','status':'Ended'}
    valid,errors=validate([base,dict(base,id=-1),dict(base,rating={'average':11}),dict(base,premiered='bad')],save=False)
    assert len(valid)==1 and len(errors)==3

def test_storage(tmp_path):
    df=pd.DataFrame([dict(id=1,name='Fixture',language='English',genres='["Drama"]',rating=8.,runtime=45.,premiered=pd.Timestamp('2020-01-01'),status='Ended',year=2020,rating_percent=80.)])
    assert load(df,str(tmp_path/'test.db'))['identical']
