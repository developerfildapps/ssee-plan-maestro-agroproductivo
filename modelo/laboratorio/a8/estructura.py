import json, sys
G = dict(queso=('QUE',), vacas=('VAS','VAK'), tilapia=('TIL',), pollos=('POC',), cerdas=('CEC',), chacinados=('CHP',), planta=('PRE',), gur=('GUR',), gul=('GUL',), gub=('GUB',),
         frutales=('FRU',), platano=('PLA',), cacao=('CAC',), cafe=('CAF',), mani_cascara=('MNI',), mani_tost=('MAN',), arroz=('ARR',), maiz=('MZP','MZB','MZL'), miel=('MIE',), huerta=('HUE',))
for f in sys.argv[1:]:
    p = json.load(open(f))['plan']; b = p['b']; out = {}
    for k, acts in G.items():
        v = [sum(b[a][i] for a in acts if a in b) for i in range(len(b['GUR']))]
        tot = sum(v)
        if tot > 1e-9: out[k] = (2027 + next(i for i, x in enumerate(v) if x > 1e-9), round(tot, 2))
    print(f.split('/')[-1], 'locales', {l: 2027 + y for l, y in p['com']['locales'].items()}, out)
