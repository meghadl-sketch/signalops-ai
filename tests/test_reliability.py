import pytest
from engine import investigate, diagnostics, save, review
from agent import eligible_evidence, triage
@pytest.mark.parametrize('description,expected',[('Satellite TV signal lost after severe weather','satellite'),('Mobile network unavailable after SIM activation','mobile'),('Internet modem connectivity lost','internet'),('application login failed','authentication'),('high latency packet loss','latency'),('banana recipe','unknown')])
def test_categories(description,expected):
    r=investigate(description,'ERROR: service unavailable'); assert r['category']==expected; assert all(k['category']==expected for k in r['evidence'])
def test_filter():
    k={'category':'satellite','id':'KB-05'}; assert len(eligible_evidence('satellite',[(k,.3),(k,.8),({'category':'mobile'},.1)]))==1
def test_audit(): assert not any('TF-IDF' in x for x in triage({'description':'satellite TV','log':''})['report']['audit'])
def test_satellite_diagnostics(): assert 'ip' not in diagnostics('satellite')
@pytest.mark.parametrize('decision',['rejected','reinvestigate'])
def test_decisions(tmp_path,decision):
    db=tmp_path/'test.db'; r=investigate('modem','');save(r,db); result=review(r['id'],decision,db); assert result['status']==decision; assert result['requires_confirmation']==(decision=='reinvestigate')
