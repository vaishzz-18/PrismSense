import argparse,csv,time
from pathlib import Path
from src.pipeline import predict

EXT={'.jpg','.jpeg','.png','.bmp','.webp','.tif','.tiff'}

def main():
    p=argparse.ArgumentParser(description='Offline colour analysis')
    p.add_argument('--input-dir',required=True,type=Path)
    p.add_argument('--output-csv',required=True,type=Path)
    p.add_argument('--mode',choices=['baseline','hybrid'],default='hybrid')
    p.add_argument('--size',type=int,default=320)
    p.add_argument('--recursive',action='store_true')
    p.add_argument('--debug-dir',type=Path)
    a=p.parse_args()
    if not a.input_dir.is_dir(): p.error('input directory does not exist')
    if not 32<=a.size<=2048: p.error('size must be between 32 and 2048')
    paths=sorted((x for x in (a.input_dir.rglob('*') if a.recursive else a.input_dir.iterdir()) if x.is_file() and x.suffix.lower() in EXT),key=lambda x:str(x).lower())
    a.output_csv.parent.mkdir(parents=True,exist_ok=True)
    with a.output_csv.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['image','response','time_taken_seconds'])
        for path in paths:
            start=time.perf_counter()
            try: response=predict(path,a.mode,a.size,a.debug_dir)
            except (OSError,ValueError,RuntimeError,MemoryError) as e:
                response='I could not read or analyse this image.'
            elapsed=time.perf_counter()-start
            w.writerow([str(path.relative_to(a.input_dir)),response,f'{elapsed:.6f}'])
    print(f'Processed {len(paths)} images into {a.output_csv}')
if __name__=='__main__': main()

