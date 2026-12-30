import sys,time,platform,statistics,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.pipeline import predict
from run import EXT
root=Path(__file__).resolve().parents[1]
paths=sorted(p for p in (root/'test_data/synthetic').iterdir() if p.suffix.lower() in EXT)
report={'environment':{'platform':platform.platform(),'python':sys.version,'processor':platform.processor()},'protocol':'One warm-up per mode; decode and analysis included; synthetic images only. No wearable measurements.'}
for mode in ('baseline','hybrid'):
    t=time.perf_counter(); predict(paths[0],mode); init=time.perf_counter()-t
    times=[]
    for p in paths:
        t=time.perf_counter(); predict(p,mode); times.append(time.perf_counter()-t)
    ordered=sorted(times)
    report[mode]=dict(count=len(times),first_warmup_seconds=init,mean=statistics.mean(times),median=statistics.median(times),p95=ordered[min(len(times)-1,__import__('math').ceil(.95*len(times))-1)],minimum=min(times),maximum=max(times),images_per_second=len(times)/sum(times))
try:
    import resource
    report['peak_rss_native_units']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
except ImportError:
    import ctypes
    from ctypes import wintypes
    class Counters(ctypes.Structure):
        _fields_=[('cb',wintypes.DWORD),('faults',wintypes.DWORD)]+[(n,ctypes.c_size_t) for n in ['peak_working_set','working_set','peak_paged','paged','peak_nonpaged','nonpaged','pagefile','peak_pagefile']]
    c=Counters(); c.cb=ctypes.sizeof(c)
    ctypes.windll.kernel32.GetCurrentProcess.restype=ctypes.c_void_p
    ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(ctypes.windll.kernel32.GetCurrentProcess()),ctypes.byref(c),c.cb)
    report['peak_working_set_bytes']=c.peak_working_set
out=root/'results'; out.mkdir(exist_ok=True)
(out/'benchmark.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))

