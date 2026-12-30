import sys,runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
def audit(event,args):
    if event.startswith('socket.') or event in ('urllib.Request','http.client.connect'):
        raise RuntimeError('Network blocked during offline verification: '+event)
sys.addaudithook(audit)
sys.argv=[str(root/'run.py'),'--input-dir',str(root/'test_data/synthetic'),'--output-csv',str(root/'results/offline.csv')]
runpy.run_path(str(root/'run.py'),run_name='__main__')
print('Offline audit passed for in-process CLI; Python socket and HTTP audit events blocked.')

