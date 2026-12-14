import pytest
from agent import validate_selection
from engine import investigate,save,review

def test_valid(): assert validate_selection('{"evidence_ids":["KB-01"]}',[{'id':'KB-01','procedure':'Check modem'}])==['Check modem']
def test_invalid():
    with pytest.raises(ValueError): validate_selection('{"evidence_ids":["fake"]}',[])
def test_review(tmp_path):
    db=tmp_path/'test.db'; r=investigate('modem',''); save(r,db); assert review(r['id'],'approved',db)['status']=='approved'
    with pytest.raises(ValueError): review(r['id'],'rejected',db)
