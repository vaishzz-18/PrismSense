import streamlit as st
import numpy as np
from PIL import Image
from src.demo import inspect_bytes,csv_bytes

st.set_page_config(page_title="PrismSense",layout="wide")
st.title("PrismSense")
st.caption("Offline colour intelligence | Wearable research demo")
st.write("Inspect local colour descriptions. A central region is a heuristic and cannot establish the wearer's intent.")
mode=st.radio("Analysis method",["Hybrid","Baseline"],horizontal=True).lower()
compare=st.checkbox("Compare both methods")
single,batch=st.tabs(["Single image","Batch images"])

def process(f):
    data=f.getvalue()
    try:
        r=inspect_bytes(data,mode)
        st.info(r['response'])
        st.metric("Pipeline time",f"{r['seconds']*1000:.1f} ms")
        st.caption("Includes decoding and prediction, excludes diagnostic rendering.")
        st.write("Quality check",r['quality'])
        a,b=st.columns(2)
        with a: st.image(data,caption="Original",use_container_width=True)
        with b:
            if r['mask'] is not None:
                st.image(Image.fromarray((r['mask']*255).astype(np.uint8)),caption="Selected pixels" if r['selected'] else "Full visible region",use_container_width=True)
        if r['colors']:
            st.dataframe([{"Colour":n,"Share":f"{p:.0%}","Lab distance":round(d,1)} for n,p,d in r['colors']],hide_index=True)
            st.caption("Shares are approximate. Lab distance is not confidence.")
        if compare:
            other=inspect_bytes(data,'baseline' if mode=='hybrid' else 'hybrid')
            st.write("Other method",other['response'])
            st.caption(f"Pipeline time {other['seconds']*1000:.1f} ms")
        return r
    except (OSError,ValueError,RuntimeError):
        st.error("This image could not be analysed.")
        return dict(response="I could not read or analyse this image.",seconds=None)

with single:
    f=st.file_uploader("Choose an image",type=["jpg","jpeg","png","bmp","webp","tif","tiff"],key="single")
    if f:
        r=process(f)
        st.download_button("Download CSV",csv_bytes([(f.name,r)]),"single.csv","text/csv")
with batch:
    files=st.file_uploader("Choose images",type=["jpg","jpeg","png","bmp","webp","tif","tiff"],accept_multiple_files=True,key="batch")
    if files and st.button("Analyse batch"):
        rows=[]
        for f in files:
            with st.expander(f.name):
                rows.append((f.name,process(f)))
        st.download_button("Download batch CSV",csv_bytes(rows),"batch.csv","text/csv")
st.caption("Research demo. Lighting affects colour. Do not use for safety-critical decisions.")

