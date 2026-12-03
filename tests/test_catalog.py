import unittest, tempfile
from pathlib import Path
from src.core import init_db, catalog, register_product, status, shelves
class CatalogTest(unittest.TestCase):
    def test_register(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'db'; init_db(p)
            register_product('Chinelo Havaianas','a photo of Havaianas rubber flip-flops','B',p)
            init_db(p)
            self.assertEqual(len(catalog(p)),5)
            self.assertEqual(status('Chinelo Havaianas','B',p),'Conforme')
            self.assertIn('B',shelves(p))
            with self.assertRaises(ValueError): register_product('chinelo havaianas','test','',p)
            with self.assertRaises(ValueError): register_product('','test','',p)
