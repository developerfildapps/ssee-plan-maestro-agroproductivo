import json
r=json.load(open('/home/claude/v6/res_inv83.json'))
f=lambda x: f'{round(x):,}'.replace(',','.')
for k,x in r.items():
    print(k,'reg',f(x['regimen']),f"{x['cob']*100:.1f}",'pico',f(x['pico']),x['anio_pico'],'rec',x['recupero'],'tot10',f(x['total10']),'et',[f(e) for e in x['etapas']])
x=r['central_sin']
for c,v in x['cat'].items(): print('  ',c,[f(e) for e in v])
print('otros',f(x['otros']),'ventas',f(x['ventas']),'costos',f(x['costos']),'ing pollo',x['ing']['pollo'],'ganado',x['ing']['ganado'])
print('estres c',{q:(f(v),round(v/4950,1)) for q,v in x['estres'].items()})
print('estres p',{q:(f(v),round(v/4950,1)) for q,v in r['prudente_sin']['estres'].items()})
print('ganado p',r['prudente_sin']['ing']['ganado'],'pollo p',r['prudente_sin']['ing']['pollo'])
