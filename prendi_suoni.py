import json,fsspec,pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
from cerca_b import B
ID={437973,437950,479814,479813,437977,527845}; R=[r for r in json.load(open('trovati.json')) if r[5] in ID]; fs=fsspec.filesystem('https',block_size=2**20,client_kwargs={'trust_env':True})
def f(r):
    with fs.open(B+r[0]) as h: a=pq.ParquetFile(h).read_row_group(r[1],columns=['audio']).to_pylist()[r[2]]['audio']; open(f'{r[5]}.bin','wb').write(a['bytes']); return r[5],r[3],len(a['bytes']),a.get('path')
with ThreadPoolExecutor(6) as ex: [print(*q) for q in ex.map(f,R)]
