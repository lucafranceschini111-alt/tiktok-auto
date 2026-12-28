import json
J=json.load(open('tempi.json')); LAVA=('chi','scontro','lotta','attacco','vince','fine')
def quando(n,parola,j=0): return [w['a'] for w in json.load(open('parole.json')) if w['n']==n and parola in w['p'].lower()][j]-next(q for q in J if q['n']==n)['a']
