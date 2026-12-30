import numpy as np

PALETTE = {
 'black': [(24,24,24)], 'grey': [(120,120,120),(165,165,165)],
 'white': [(245,245,245)], 'red': [(215,35,40)], 'maroon': [(110,25,48)],
 'orange': [(240,125,35)], 'yellow': [(240,215,45)],
 'green': [(45,155,65)], 'dark green': [(24,75,40)],
 'blue': [(35,85,205)], 'navy blue': [(25,40,95)],
 'light blue': [(115,185,235)], 'purple': [(125,65,180)],
 'pink': [(235,130,170)], 'brown': [(125,75,42)],
 'beige': [(200,175,135)], 'cream': [(240,225,185)]
}

def lab(rgb):
    a=np.asarray(rgb,dtype=float)/255
    a=np.where(a>0.04045, ((a+0.055)/1.055)**2.4, a/12.92)
    xyz=a @ np.array([[.4124564,.2126729,.0193339],[.3575761,.7151522,.1191920],[.1804375,.0721750,.9503041]])
    xyz=xyz / np.array([.95047,1,1.08883])
    f=np.where(xyz>0.008856, np.cbrt(xyz), 7.787*xyz+16/116)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],axis=-1)

NAMES=[n for n, vals in PALETTE.items() for _ in vals]
REF=lab([v for vals in PALETTE.values() for v in vals])

def name_color(value):
    d=np.linalg.norm(REF-value,axis=1)
    return NAMES[int(d.argmin())], float(d.min())

def analyze(rgb, mask=None, k=5):
    pixels=np.asarray(rgb).reshape(-1,3)
    if mask is not None:
        pixels=pixels[np.asarray(mask).reshape(-1)]
    if not len(pixels): return []
    # Evenly spaced deterministic sample, bounded memory.
    pixels=pixels[np.linspace(0,len(pixels)-1,min(3000,len(pixels)),dtype=int)]
    x=lab(pixels)
    centers=x[np.linspace(0,len(x)-1,min(k,len(x)),dtype=int)].copy()
    for _ in range(12):
        labels=((x[:,None,:]-centers[None,:,:])**2).sum(axis=2).argmin(axis=1)
        new=np.array([x[labels==i].mean(axis=0) if np.any(labels==i) else centers[i] for i in range(len(centers))])
        if np.max(np.abs(new-centers))<.2: break
        centers=new
    labels=((x[:,None,:]-centers[None,:,:])**2).sum(axis=2).argmin(axis=1)
    merged={}
    for i,c in enumerate(centers):
        count=int((labels==i).sum())
        if not count: continue
        n,d=name_color(c)
        prev=merged.get(n,[0,0.])
        merged[n]=[prev[0]+count,prev[1]+d*count]
    return [(n,c/len(x),d/c) for n,(c,d) in sorted(merged.items(),key=lambda p:-p[1][0]) if c/len(x)>=.10]

