import json, sys
f = sys.argv[1]; plan = sys.argv[2]; ekey = sys.argv[3] if len(sys.argv) > 3 else '{}'
rows = [json.loads(l) for l in open(f) if l.strip()]
rows = [r for r in rows if r.get('plan') == plan and json.dumps(r.get('e', {}), sort_keys=True) == json.dumps(json.loads(ekey), sort_keys=True) and 'op' in r]
seen = {}
for r in rows: seen[json.dumps(r['op'])] = r
print('%-16s %8s %8s %8s %8s %8s %8s %8s %6s %6s %5s %8s %s' % ('op','de20','dext','dvancj','daport','dvaT','caja7','dinvpv','dagua','djor','demp','dmaiz','fallas'))
for k, r in seen.items():
    if r['op'] == 'base': print('base', r['o']); continue
    d = r['d']; s = -1 if r['op'][1] == 'rm' else 1   # rm: contribución del bloque = base - sin bloque
    print('%-16s %8d %8d %8d %8d %8d %8d %8d %6d %6d %5.1f %8d %s' % ('%s %s %s' % tuple(r['op']), s*d['e20'], s*d['ext'], s*d['vancj'], s*d['aporte'], s*d['vaT'], s*d['caja7'], s*d['invpv'], s*d['agua'], s*d['jor'], s*d['emp_prod'], s*d['maizc'], ','.join(r['fallas'])[:30]))
