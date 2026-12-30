import unittest,sys
from pathlib import Path
from io import BytesIO
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.demo import inspect_bytes,csv_bytes
from src.pipeline import predict

class DemoTests(unittest.TestCase):
    def test_same_pipeline(self):
        p=next(Path('test_data/synthetic').glob('*.png'))
        data=p.read_bytes()
        for mode in ('baseline','hybrid'):
            r=inspect_bytes(data,mode)
            self.assertEqual(r['response'],predict(BytesIO(data),mode))
            self.assertGreater(r['seconds'],0)
            self.assertEqual(csv_bytes([(p.name,r)]).decode().splitlines()[0],'image,response,time_taken_seconds')
