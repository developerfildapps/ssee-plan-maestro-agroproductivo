# -*- coding: utf-8 -*-
def f0(x): return f'{round(x):,}'.replace(',', '.')
VAR = dict(mercado=lambda v: f'mercado de {f0(v*1000)} consumidores', chac=lambda v: f'chacinado a USD {v:.2f}'.replace('.', ','), pollo=lambda v: f'pollo a USD {v:.2f}'.replace('.', ','), cerdo=lambda v: f'cerdo a USD {v:.2f}'.replace('.', ','),
           jornales_orden=lambda v: f'{round(v*100)} % del trabajo de la Orden', adm=lambda v: 'administración al doble', ped_f=lambda v: f'canal por pedidos {v:g} veces más caro'.replace('.', ','), mortalidad=lambda v: '5 % menos de pollo por lote',
           pollo_mayor=lambda v: f'pollo mayorista a USD {v:.2f}'.replace('.', ','))
FL = dict(noguadua='sin comprador de caña curada', canacruda='caña sin curar', aguaex='sin pozos nuevos ni albarrada', sinpiloto='sin año de pruebas', cerdocom='granja porcina comercial con excepción por barreras')
def nombre(r):
    sp = r['spec']; e = dict(sp.get('esc', {})); fl = [f for f in sp.get('flags', []) if f != 'base']; compra = e.pop('compra', False)
    if 'base' in sp.get('flags', []): b = 'Plan base'
    elif sp.get('canal') == 'pedidos': b = 'Pedidos con producto comprado y propio' if compra else 'Pedidos con producción propia'
    elif sp.get('canal') == 'mixto': b = 'Pedidos y local' + (' con producto comprado' if compra else '')
    else: b = 'Local propio con producción propia'
    ex = [VAR[k](v) for k, v in e.items() if k in VAR] + [FL[f] for f in fl if f in FL]
    if sp.get('tec', 'cen') != 'cen': ex.append('columna conservadora' if sp['tec'] == 'con' else 'columna optimizada')
    if sp.get('precio', 'loc') == 'ref': ex.append('precio de referencia de ciudad')
    if sp.get('obj') == 'empleo': ex.append('máximo empleo' + (' con 90 % del valor' if 'emp90' in r['nombre'] else ' con 75 % del valor' if 'emp75' in r['nombre'] else ''))
    return b + (', ' + ', '.join(ex) if ex else '')
def riesgo(r):
    sp = r['spec']; e = sp.get('esc', {})
    if 'base' in sp.get('flags', []): return 'Depende del comprador de caña curada (USD 70.000 de sus ventas)'
    t = 'Precio local y mercado de 5.000 consumidores sin confirmar'
    if e.get('compra'): t += '; precio de compra mayorista sin cotizar'
    if sp.get('canal') == 'pedidos': t += '; costo del canal sin medir'
    return t
