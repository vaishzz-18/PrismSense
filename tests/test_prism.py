import unittest,tempfile,sys,csv,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image
from src.pipeline import predict
from src.color import name_color,lab

class TestPrism(unittest.TestCase):
    def test_palette(self):
        for rgb,name in [((215,35,40),'red'),((35,85,205),'blue'),((120,120,120),'grey'),((24,24,24),'black')]:
            self.assertEqual(name_color(lab(rgb))[0],name)
    def test_batch(self):
        with tempfile.TemporaryDirectory(prefix='prism space ') as d:
            p=Path(d); Image.new('RGB',(100,100),(215,35,40)).save(p/'red.PNG')
            Image.new('L',(50,50),120).save(p/'grey.jpg')
            Image.new('RGBA',(50,50),(0,0,255,0)).save(p/'alpha.png')
            (p/'broken.jpg').write_bytes(b'bad'); (p/'ignore.txt').write_text('x')
            out=p/'out'/'results.csv'
            subprocess.run([sys.executable,'run.py','--input-dir',str(p),'--output-csv',str(out)],check=True)
            with out.open(encoding='utf-8',newline='') as f:
                r=csv.DictReader(f); rows=list(r)
            self.assertEqual(r.fieldnames,['image','response','time_taken_seconds'])
            self.assertEqual(len(rows),4)
            self.assertTrue(all(float(r['time_taken_seconds'])>0 for r in rows))
            self.assertIn('could not read',next(r['response'] for r in rows if r['image']=='broken.jpg'))
            self.assertEqual(predict(p/'red.PNG'),predict(p/'red.PNG'))
    def test_dark_bright(self):
        with tempfile.TemporaryDirectory() as d:
            for v,word in [(0,'dark'),(255,'bright')]:
                p=Path(d)/f'{v}.png'; Image.new('RGB',(40,40),(v,)*3).save(p)
                self.assertIn(word,predict(p))
if __name__=='__main__': unittest.main()

