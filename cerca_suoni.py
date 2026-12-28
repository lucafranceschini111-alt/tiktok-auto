import fsspec,pyarrow.parquet as pq,json,sys,time
from concurrent.futures import ThreadPoolExecutor
B='https://huggingface.co/datasets/benjamin-paine/freesound-laion-640k/resolve/main/data/'
F=[f'test-{i:05d}-of-00123.parquet' for i in range(123)]+[f'train-{i:05d}-of-01352.parquet' for i in range(1352)]
fs=fsspec.filesystem('https',block_size=2**18,client_kwargs={'trust_env':True}); t0=time.time()
def f(n):
    for k in range(3):
        try:
            with fs.open(B+n) as h:
                p=pq.ParquetFile(h); o=[]
                for g in range(p.num_row_groups):
                    t=p.read_row_group(g,columns=['title','description','username','freesound_id','license']).to_pylist()
                    o+=[(n,g,i,r['title'],r['username'],r['freesound_id'],r['license'],(r['description'] or '')[:300]) for i,r in enumerate(t) if any(w in ((r['title'] or '')+' '+(r['description'] or '')).lower() for w in('elephant','elefant'))]
                return o
        except Exception as e: err=e; time.sleep(1)
    return [('ERR',n,repr(err)[:150])]
R=[]
with ThreadPoolExecutor(24) as ex:
    for i,o in enumerate(ex.map(f,F)):
        R+=o
        if i%100==0: print(i,round(time.time()-t0),len(R),flush=True); json.dump(R,open('trovati.json','w'))
json.dump(R,open('trovati.json','w')); print('FINE',len(R),sum(r[0]=='ERR' for r in R),round(time.time()-t0))
