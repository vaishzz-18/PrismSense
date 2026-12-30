from io import BytesIO,StringIO
from time import perf_counter
import csv
from .pipeline import predict,load_image,quality,foreground
from .color import analyze,lab,name_color

def inspect_bytes(data,mode='hybrid'):
    start=perf_counter()
    response=predict(BytesIO(data),mode)
    seconds=perf_counter()-start
    rgb,valid=load_image(BytesIO(data))
    q=quality(rgb,valid)
    if q!='ok':
        return dict(response=response,seconds=seconds,quality=q,mask=None,colors=[],selected=False)
    mask,selected=foreground(rgb,valid) if mode=='hybrid' else (valid,False)
    if mode=='baseline':
        n,d=name_color(lab(rgb[valid]).mean(axis=0))
        colors=[(n,1.,d)]
    else: colors=analyze(rgb,mask)
    return dict(response=response,seconds=seconds,quality=q,mask=mask,colors=colors,selected=selected)

def csv_bytes(rows):
    buf=StringIO(newline=''); w=csv.writer(buf)
    w.writerow(['image','response','time_taken_seconds'])
    for name,r in rows: w.writerow([name,r['response'],f"{r['seconds']:.6f}" if r['seconds'] is not None else ''])
    return buf.getvalue().encode('utf-8')

