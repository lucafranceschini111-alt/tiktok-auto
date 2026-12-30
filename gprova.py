import sys,json,glob; from monta import *
S='/tmp/claude-0/s/212487285059/scratchpad/'
for f in sorted(glob.glob(S+'u????.png')):
    k=int(f[-8:-4]); PUN.update({int(a):b for a,b in json.load(open(f[:-3]+'json')).items()}); grafica(colore(Image.open(f).convert('RGB').resize((1080,1920))),k,k/30).save(f.replace('/u','/x'))
