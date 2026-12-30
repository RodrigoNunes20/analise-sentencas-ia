import unittest
import tempfile
from pathlib import Path
from src.analyze import analyze, classify, write_report, safe_cell
class AnalysisTests(unittest.TestCase):
    def test_multi_labels(self):
        self.assertEqual(classify('Internet e impressão falharam'),['Redes','Impressão'])
    def test_normalization(self):
        self.assertEqual(classify('WI-FI sem CONEXÃO'),['Redes'])
    def test_empty(self):
        with self.assertRaises(ValueError): analyze(' \n ')
    def test_counts(self):
        data=analyze('Internet caiu.\nInternet e rede.\n\nNenhum assunto conhecido.')
        self.assertEqual(data['messages'],3)
        self.assertEqual(data['topics'],{'Redes':2,'Sem categoria':1})
        self.assertEqual(data['keywords']['internet'],2)
    def test_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_report(analyze('E-mail e senha.'),tmp)
            for name in ['summary.json','topics.csv','keywords.csv','report.md','report.html']:self.assertTrue((Path(tmp)/name).is_file())
    def test_csv(self):
        self.assertEqual(safe_cell('=FORMULA'),"'=FORMULA")
if __name__=='__main__':unittest.main()
