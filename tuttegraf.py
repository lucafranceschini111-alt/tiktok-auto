import monta; from monta import *
err=set()
for k in range(0,NF,2):
    try: grafica(Image.new('RGB',(1080,1920),(90,120,90)),k,k/30)
    except Exception as e: err.add((next(q['n'] for q in J if k/30<q['b']),repr(e)))
print('SCRITTE',NF,'errori:',err)
