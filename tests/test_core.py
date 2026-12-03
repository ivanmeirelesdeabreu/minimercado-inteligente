import unittest,tempfile
from pathlib import Path
from src.core import init_db,status,save
class TestCore(unittest.TestCase):
    def test_planograma(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.db'; init_db(p); init_db(p)
            self.assertEqual(status('Fanta','A',p),'Anomalia')
            self.assertEqual(status('Pepsi','A',p),'Conforme')
            self.assertEqual(status('Pepsi','isolado',p),'Não aplicável')
            self.assertEqual(status('Pepsi','B',p),'Sem planograma')
            save(dict(arquivo='teste.jpg',real=None,previsto='Pepsi',score=.8,margem=.6,prateleira='A',status='Conforme'),p)
if __name__=='__main__': unittest.main()
