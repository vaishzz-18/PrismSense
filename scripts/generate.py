import csv,random
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
ROOT=Path(__file__).resolve().parents[1]
FIELDS=['filename','source_url','creator','license','category','dominant','secondary','expected_response','lighting','difficulty','verification','split','kind']
def main():
    out=ROOT/'test_data/synthetic'; out.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(42)
    palette={'red':(215,35,40),'green':(45,155,65),'blue':(35,85,205),'yellow':(240,215,45),'orange':(240,125,35),'purple':(125,65,180),'grey':(120,120,120),'white':(245,245,245),'brown':(125,75,42),'pink':(235,130,170)}
    rows=[]
    for i in range(40):
        name=list(palette)[i%10]; col=np.array(palette[name]); arr=np.zeros((160,200,3),float)+col
        variant=i//10
        if variant==1: arr[:,100:]=palette[list(palette)[(i+3)%10]]
        if variant==2:
            arr*=np.linspace(.72,1.12,200)[None,:,None]
            arr+=rng.normal(0,3,arr.shape)
        if variant==3:
            arr[:]=[65,65,65]; arr[25:135,35:165]=col
        im=Image.fromarray(np.clip(arr,0,255).astype('uint8'))
        if variant==3 and i%2: im=im.filter(ImageFilter.GaussianBlur(1))
        fn=f'{i:02d}_{name}.png'; im.save(out/fn)
        second=list(palette)[(i+3)%10] if variant==1 else ''
        rows.append(dict(filename='synthetic/'+fn,source_url='',creator='Procedural generator',license='Project generated',category=['solid','two colours','gradient noise','background interference'][variant],dominant=name,secondary=second,expected_response='Mostly '+name+(' with '+second if second else ''),lighting='gradient' if variant==2 else 'normal',difficulty='medium' if variant>=2 else 'easy',verification='generated values',split='heldout' if (i//10+i%10)%4==0 else 'development',kind='synthetic'))
    with (ROOT/'test_data/synthetic.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
if __name__=='__main__': main()

