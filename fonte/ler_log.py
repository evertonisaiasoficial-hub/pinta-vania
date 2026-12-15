# "Roda o log": acha o relatório mais novo recebido e resume. Uso: python fonte/ler_log.py [arquivo]
import json, sys, pathlib, collections
casa = pathlib.Path.home()
pastas = [casa / 'Documents/Projetos/Jarvis/ipad/recebidos-arquivos', casa / 'Downloads']
if len(sys.argv) > 1:
    arq = pathlib.Path(sys.argv[1])
else:
    achados = [f for p in pastas if p.exists() for f in p.glob('*pinta-vania-log*')]
    if not achados:
        sys.exit('Nenhum relatório recebido ainda (botão "Enviar relatório" na tela inicial do jogo).')
    arq = max(achados, key=lambda f: f.stat().st_mtime)
d = json.loads(arq.read_text(encoding='utf-8'))
log = d['log']
print(arq, '\nversão', d['versao'], '| gerado', d['gerado'], '| tela', d['tela'])
print('eventos:', dict(collections.Counter(e['ev'] for e in log)))
print('resultado dos toques:', dict(collections.Counter(e['resultado'].split()[0] for e in log if e['ev'] == 'toque')))
for e in [e for e in log if e['ev'] == 'ERRO'][-15:]:
    print('ERRO', e)
for j in d['jogos']:
    print(f"parado em {j['desenho']}: {j['feitas']}/{j['total']}, tempo {j['tempo']}s, faltam [parte, número, x, y, raio]:", j['falta'][:25])
print('--- últimos 30 eventos ---')
for e in log[-30:]:
    print(e)
