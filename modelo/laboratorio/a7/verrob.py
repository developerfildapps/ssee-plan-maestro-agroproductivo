import json, sys
rows=[json.loads(l) for l in open('/home/claude/lab/a7/rob.jsonl')]
plans=[]; 
for r in rows:
    if r['plan'] not in plans: plans.append(r['plan'])
sel = sys.argv[1:] or plans
E=['base','p5','y80','y600','k3','inv120','p95','c110','o7','o15','prog','nobuyer','agua80']
print('%-10s'%'esc' + ''.join('%-22s'%p[:20] for p in sel))
for e in E:
    line='%-10s'%e
    for p in sel:
        r=[x for x in rows if x['plan']==p and x['esc']==e]
        if not r or 'ext' not in r[-1]: line+='%-22s'%'-'; continue
        r=r[-1]; ok='' if r['ext']<=r['tope'] else '*'
        line+='%-22s'%('%d%s/%d/%.0f'%(r['ext']//1000,ok,r['e20']//1000,100*r['cob']))
    print(line)
