import json
rows=[json.loads(l) for l in open('/home/claude/lab/a7/rob.jsonl')]
import sys
P=[tuple(x.split(':')) for x in sys.argv[1:]] or [('A25.json','A25'),('A5x.json','A27'),('B26.json','B26'),('B5x.json','B27'),('C27.json','C27'),('C28a.json','C28')]
E=[('base','Central, caña a USD 7'),('o7','7 personas de la Orden'),('o15','15 personas'),('prog','De 7 a 25 personas entre 2029 y 2035'),('p5','Caña a USD 5'),('y80','Rendimiento de guadúa −20 %'),('y600','Unas 600 cañas por hectárea'),('k3','Curva prudente'),('inv120','Inversión +20 %'),('p95','Precios −5 %'),('c110','Costos +10 %'),('agua80','Pozos y obras de agua al 80 %'),('nobuyer','Sin comprador')]
f=lambda x: '{:,}'.format(int(round(x))).replace(',','.')
print('| Escenario, plan fijo | '+' | '.join(n for _,n in P)+' |'); print('|---'*(len(P)+1)+'|')
for e,en in E:
    cells=[]
    for p,_ in P:
        r=[x for x in rows if x['plan']==p and x['esc']==e]
        if not r: cells.append('-'); continue
        r=r[-1]; mark='' if r['ext']<=r['tope'] else ' (pasa)'
        cells.append('%s%s / %s / %s %%' % (f(r['ext']), mark, f(r['e20']), ('%.0f' % (100*r['cob']))))
    print('| '+en+' | '+' | '.join(cells)+' |')
