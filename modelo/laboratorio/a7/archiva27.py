import json, sys, os; sys.path.insert(0, '/home/claude/lab'); import archivo as AR
O = '/home/claude/lab/a7/out/'
R = 'calendario constructivo, propagación corregida, margen hídrico 10 %, reserva de un mes, política P0; Orden 25 salvo indicación'
L = [('A_A27', 'A5x', 'A', 'A diseñada para caña USD 5: cerdos un año después, cría un año antes, chacinados 146 %, maní 125 %, 0,25 ha maní a frutales. Evaluada a USD 7'),
     ('A_A27_7', 'A7x', 'A', 'A con 7 personas de la Orden (métricas a 25 personas; a 7: 97.787 / 130.062)'),
     ('A_A27_7h300', 'A7h300', 'A', 'A con 7 personas y tope de 300 jornales contratados por mes (métricas a 25)'),
     ('A_A27sb', 'A5sbx', 'A', 'A27 sin guadúa ni pasturas en el bajo, planta de 9 módulos'),
     ('A_A27_600', 'Ay600', 'A', 'A rediseñada para unas 600 cañas por hectárea (métricas a rendimiento pleno)'),
     ('A_A27_y80', 'Ay80b', 'A', 'A rediseñada para 20 % menos de caña (métricas a rendimiento pleno)'),
     ('A_A27_i120', 'Ai120', 'A', 'A27 adaptada a inversión +20 % (métricas a inversión normal)'),
     ('A_A25s1', 'A25s1', 'A', 'A25 con plantación escalonada y cría al 90 %'),
     ('B_B27', 'B5x', 'B', 'B26 con maní dos años antes, 0,25 ha maní a frutales y 0,25 a plátano, lechería un año antes, Paján un año después'),
     ('B_B27_7', 'B7x', 'B', 'B con 7 personas de la Orden (métricas a 25; a 7: 199.953 / 70.216)'),
     ('B_B27_7h300', 'B7h300', 'B', 'B con 7 personas y tope de 300 jornales contratados (métricas a 25)'),
     ('B_B27sb', 'B5sbx', 'B', 'B27 sin guadúa ni pasturas en el bajo'),
     ('B_B27_k3', 'B27_k3', 'B', 'B27 adaptada a curva prudente desde 2031'), ('B_B27_p95', 'B27_p95', 'B', 'B27 adaptada a precios -5 % desde 2028'),
     ('B_B27_c110', 'B27_c110', 'B', 'B27 adaptada a costos +10 % desde 2028'), ('B_B27_prog', 'B27_prog', 'B', 'B27 con incorporación progresiva: tres pasos, pasa el tope'),
     ('B_B27_i120', 'Bi120', 'B', 'B27 con inversión +20 %: cinco pasos, pasa el tope'),
     ('C_C28', 'C28a', 'C', 'C25 con la unidad porcina, la tilapia y la guadúa de C27, planta alineada'),
     ('C_C28p1', 'C28p1', 'C', 'C28 con cerdos en 2033'), ('C_C28p6', 'C28p6', 'C', 'C28 con cerdos en 2038'),
     ('C_C28sb', 'C28asb', 'C', 'C28 sin guadúa ni pasturas en el bajo, planta de 9 módulos'), ('C_C28nc', 'C28nc', 'C', 'C28 sin venta de caña ni guadúa de ribera'),
     ('C_C27s1', 'C27s1', 'C', 'C27 con plantación escalonada, cerdos un año después y 0,5 ha de maní a frutales y plátano'),
     ('C_C27sb', 'C27sb', 'C', 'C27 sin guadúa ni pasturas en el bajo, planta de 9 módulos'),
     ('C_C28_p95', 'C28_p95', 'C', 'C28 con precios -5 %: cuatro pasos, pasa el tope por 1.733')]
for id_, f, pres, nota in L:
    p = O + f + '.json'
    if not os.path.exists(p): print('falta', f); continue
    r = json.load(open(p)); m = r.get('metr') or {}
    met = dict(ext=m.get('ext'), e20=m.get('e20'), e25=m.get('e25'), vancj=m.get('van_cj', m.get('vancj')), aporte=m.get('aporte'), sost60=m.get('sost'), va_transf=m.get('vaT'), esc=r.get('esc'), iteracion=27, reglas=R)
    est = 'factible' if (not m.get('fallas')) and m.get('ext', 1e12) <= AR.TOPES[pres] + 1 and not r.get('esc', {}).get('st') and not r.get('esc', {}).get('orden') and r.get('esc', {}).get('p_canap', 7) == 7 and not r.get('esc', {}).get('fy') else 'escenario'
    AR.registrar(id_, p, met, est, nota, pres); print(id_, est, met['ext'], met['e20'])
print(len(AR.cargar()))
