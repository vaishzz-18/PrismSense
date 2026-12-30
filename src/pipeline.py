import numpy as np
from PIL import Image, ImageOps
from .color import lab, analyze, name_color

def load_image(path, size=320):
    with Image.open(path) as im:
        im=ImageOps.exif_transpose(im)
        if im.mode in ('RGBA','LA') or 'transparency' in im.info:
            rgba=im.convert('RGBA')
            # Transparent pixels have no observable colour.
            alpha=rgba.getchannel('A')
            rgba.thumbnail((size,size))
            arr=np.asarray(rgba)
            valid=arr[...,3]>=128
            return arr[...,:3].copy(),valid
        im=im.convert('RGB')
        im.thumbnail((size,size))
        arr=np.asarray(im).copy()
        return arr,np.ones(arr.shape[:2],dtype=bool)

def quality(rgb, valid):
    g=np.asarray(rgb,dtype=float) @ np.array([.2126,.7152,.0722])
    if not valid.any(): return 'empty'
    v=g[valid]
    if np.median(v)<25: return 'dark'
    if np.mean(v>248)>.92: return 'bright'
    if min(g.shape)>12:
        lap=4*g[1:-1,1:-1]-g[:-2,1:-1]-g[2:,1:-1]-g[1:-1,:-2]-g[1:-1,2:]
        if lap.var()<3 and v.std()>10: return 'blur'
    return 'ok'

def foreground(rgb, valid):
    h,w=valid.shape
    if min(h,w)<8 or not valid.any(): return valid,False
    y,x=np.indices((h,w))
    central=((x-(w-1)/2)/(w*.40))**2+((y-(h-1)/2)/(h*.40))**2<1
    edge=((x<w*.10)|(x>=w*.90)|(y<h*.10)|(y>=h*.90)) & valid
    if not edge.any(): return valid,False
    l=lab(rgb)
    bg=np.median(l[edge],axis=0)
    dist=np.linalg.norm(l-bg,axis=2)
    mask=central & valid & (dist>20)
    fraction=mask.sum()/max(1,valid.sum())
    # Reject tiny fragments and cases without sufficient separation.
    if .08<fraction<.68 and np.median(dist[mask])>24:
        return mask,True
    return valid,False

def predict(path, mode='hybrid', size=320, debug=None):
    rgb,valid=load_image(path,size)
    q=quality(rgb,valid)
    if q!='ok':
        return {'dark':'The image is too dark to identify the colour confidently.',
        'bright':'The image is too bright to identify the colour confidently.',
        'blur':'The image is blurry. Please try again.',
        'empty':'The image has no visible pixels.'}[q]
    mask,selected=foreground(rgb,valid) if mode=='hybrid' else (valid,False)
    if mode=='baseline':
        n,_=name_color(lab(rgb[valid]).mean(axis=0))
        return f'The image is mostly {n}.'
    colors=analyze(rgb,mask)
    if debug:
        from pathlib import Path
        import json
        p=Path(debug); p.mkdir(parents=True,exist_ok=True)
        stem=path.name
        Image.fromarray((mask*255).astype('uint8')).save(p/(stem+'-mask.png'))
        (p/(stem+'.json')).write_text(json.dumps({'colors':colors,'foreground_selected':selected},indent=2))
    if not colors: return 'I cannot identify the colour confidently.'
    n,share,d=colors[0]
    if d>35: return 'I cannot identify the colour confidently. Please try again.'
    others=[c[0] for c in colors[1:] if c[1]>=.18]
    subject='The main area' if selected else 'The image'
    if others:
        return f'{subject} is mostly {n} with some '+ ' and '.join(others[:2])+'.'
    return f'{subject} appears mostly {n}.'

