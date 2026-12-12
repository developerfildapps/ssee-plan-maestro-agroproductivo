#!/bin/bash
# sincroniza la plataforma, el modelo, las corridas y las pruebas con el repositorio (versión 19)
set -e; R=/home/claude/ssee-plan-maestro-agroproductivo; W=/home/claude/web/ssee
cp /home/claude/web/pruebas/auditoria_ui.py /home/claude/web/pruebas/recorrer.py /home/claude/web/pruebas/interaccion.py $W/tests/navegador/
cd $W && tar --exclude=node_modules --exclude=dist --exclude=.git -cf - . | (cd $R && tar -xf -)
cp /home/claude/v6/*.py $R/modelo/ && cp /home/claude/auditoria/audit_modelo.py $R/modelo/
# historial: versión comercial (v13.2) y versión 18
mkdir -p $R/modelo/corridas/historico_antes_reoptimizacion/resultados $R/modelo/corridas/historico_antes_reoptimizacion/exportadas
cp /home/claude/v132/r/*.json /home/claude/v132/r/log_auditoria.txt $R/modelo/corridas/historico_antes_reoptimizacion/resultados/
cp /home/claude/v132/web/*.json $R/modelo/corridas/historico_antes_reoptimizacion/exportadas/
mkdir -p $R/modelo/corridas/historico_v18/resultados $R/modelo/corridas/historico_v18/exportadas
cp /home/claude/v18b/r/*.json $R/modelo/corridas/historico_v18/resultados/ && cp /home/claude/v18b/web/*.json $R/modelo/corridas/historico_v18/exportadas/
# vigentes: versión 19
rm -f $R/modelo/corridas/resultados/*.json $R/modelo/corridas/resultados/*.txt && cp /home/claude/v19b/r/*.json $R/modelo/corridas/resultados/
rm -f $R/modelo/corridas/exportadas/*.json && cp /home/claude/v19b/web/*.json $R/modelo/corridas/exportadas/
mkdir -p $R/modelo/corridas/v19/metricas $R/modelo/corridas/v19/estres $R/modelo/corridas/v19/frontera $R/modelo/corridas/v19/optimizador $R/modelo/corridas/v19/busqueda $R/modelo/corridas/v19/datos $R/modelo/corridas/v19/version18_medida
cp /home/claude/v19b/met/*.json $R/modelo/corridas/v19/metricas/ && cp /home/claude/v19b/est/*.json $R/modelo/corridas/v19/estres/ && cp /home/claude/v19b/config.json $R/modelo/corridas/v19/
cp /home/claude/v19/fr/*.json $R/modelo/corridas/v19/frontera/ && cp /home/claude/v19/mf/*.json $R/modelo/corridas/v19/optimizador/ && cp /home/claude/v19/r1/*.log $R/modelo/corridas/v19/optimizador/
cp /home/claude/v19/ls/*.log $R/modelo/corridas/v19/busqueda/ && cp /home/claude/v19/datos/*.json $R/modelo/corridas/v19/datos/ && cp /home/claude/v19/m18/*.json $R/modelo/corridas/v19/version18_medida/
cp /home/claude/v19/*.py /home/claude/v19/*.sh /home/claude/v19/lista_w1.jsonl $R/modelo/corridas/v19/
mkdir -p $R/modelo/corridas/v18 && cp /home/claude/v18/*.py /home/claude/v18/*.sh $R/modelo/corridas/v18/ 2>/dev/null || true
rm -rf /tmp/zipm && mkdir -p /tmp/zipm && cp -r $R/modelo /tmp/zipm/ && rm -rf /tmp/zipm/modelo/corridas/resultados /tmp/zipm/modelo/corridas/exportadas /tmp/zipm/modelo/corridas/historico_v18 /tmp/zipm/modelo/__pycache__
(cd /tmp/zipm && rm -f out.zip && zip -qr out.zip modelo)
cp /tmp/zipm/out.zip "$R/public/descargas/SSEE modelo python v19.zip"; cp /tmp/zipm/out.zip "$W/public/descargas/SSEE modelo python v19.zip"
python3 - <<'PY'
import json, os
for base in ('/home/claude/web/ssee', '/home/claude/ssee-plan-maestro-agroproductivo'):
    idx = json.load(open(base + '/public/descargas/indice.json'))
    for x in idx:
        p = base + '/public/descargas/' + x['archivo']
        if os.path.exists(p):
            s = os.path.getsize(p); x['tamano'] = s
            x['formato'] = x['formato'].split('·')[0].strip() + ' · ' + (f"{round(s/1024)} KB" if s < 1048576 else f"{s/1048576:.1f} MB".replace('.', ','))
    json.dump(idx, open(base + '/public/descargas/indice.json', 'w'), ensure_ascii=False, indent=1)
PY
rm -rf $R/modelo/__pycache__
echo sincronizado
