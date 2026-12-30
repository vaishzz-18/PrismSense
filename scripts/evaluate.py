import argparse,csv,time,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.pipeline import predict
from src.color import PALETTE

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--kind',choices=['synthetic','public','personal'],required=True)
    p.add_argument('--split',choices=['development','heldout','all'],default='heldout')
    p.add_argument('--mode',choices=['baseline','hybrid'],default='hybrid')
    a=p.parse_args()
    base=ROOT/'test_data'
    with (base/(a.kind+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    out=ROOT/'results'; out.mkdir(exist_ok=True)
    results=[]; scored=correct=0
    for r in rows:
        if a.split!='all' and r['split']!=a.split: continue
        t=time.perf_counter()
        try: response=predict(base/r['filename'],a.mode)
        except (OSError,ValueError): response='I could not read or analyse this image.'
        elapsed=time.perf_counter()-t
        expected=r.get('dominant','').strip().lower()
        found=sorted((response.lower().find(n),-len(n),n) for n in PALETTE if n in response.lower())
        pred=found[0][2] if found else ''
        match=(pred==expected) if expected and r.get('verification') in ('generated values','human verified') else ''
        if match!='': scored+=1; correct+=int(match)
        results.append(dict(image=r['filename'],expected_response=r.get('expected_response',''),actual_response=response,observed_issues='primary mismatch' if match is False else '',time_taken_seconds=f'{elapsed:.6f}',primary_match=match))
    dest=out/f'{a.kind}_{a.split}_{a.mode}.csv'
    with dest.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['image','expected_response','actual_response','observed_issues','time_taken_seconds','primary_match'])
        w.writeheader(); w.writerows(results)
    print(f'{a.kind} {a.split}: {len(results)} images; verified primary matches {correct}/{scored}; {dest}')
if __name__=='__main__': main()
