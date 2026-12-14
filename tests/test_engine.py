import unittest,tempfile
from pathlib import Path
from engine import analyze,investigate,save,history,classify,retrieve,diagnostics
class Tests(unittest.TestCase):
    def test_parse(self): self.assertEqual(analyze('ERROR: lost\nINFO: restored')['total_records'],2)
    def test_unknown(self): self.assertEqual(analyze('bad')['severity_summary']['UNKNOWN'],1)
    def test_critical(self): self.assertEqual(investigate('modem','CRITICAL: outage')['severity'],'CRITICAL')
    def test_classify(self): self.assertEqual(classify('sim registration failed'),'mobile')
    def test_retrieve(self): self.assertEqual(retrieve('modem broadband')[0]['id'],'KB-01')
    def test_review(self): self.assertTrue(investigate('modem','')['requires_confirmation'])
    def test_database(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.db'; r=investigate('modem',''); save(r,p); self.assertEqual(history(p)[0]['id'],r['id'])
    def test_diagnostics(self): self.assertEqual(diagnostics()['mode'],'simulation')
