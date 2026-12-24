# 1) cortes de renda (popshare) de EUA e Brasil e a posição de cada corte na outra fila; 2) IBGE 7438; 3) evolução da mediana
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brutos')
def get(url, nome):
    f = os.path.join(B, nome)
    if not (os.path.exists(f) and os.path.getsize(f) > 50): subprocess.run(['curl', '-gsS', '-m', '25', url, '-o', f])
    try: return json.load(open(f, encoding='utf8'))
    except Exception as e:
        print('falhou', nome, repr(e)); return None
P = 'https://api.worldbank.org/pip/v1/pip?format=json&fill_gaps=false&country={}&year=2024&'
Q = [5, 10, 20, 25, 30, 40, 50, 60, 70, 75, 80, 90, 95, 99]
nat = lambda d: ([x for x in d or [] if x['reporting_level'] == 'national'] or [None])[0]
def corte(t):
    c, q = t; r = nat(get(P.format(c) + f'popshare={q/100}', f'corte_{c}_{q}.json')); return r and r['poverty_line']
T = [(c, q) for c in ('USA', 'BRA') for q in Q]
with ThreadPoolExecutor(6) as ex: K = dict(zip(T, ex.map(corte, T)))
def cruz(t):
    c, q = t; o = 'BRA' if c == 'USA' else 'USA'
    r = nat(get(P.format(o) + f'povline={K[t]:.2f}', f'cruz_{c}_{q}_em_{o}.json')) if K[t] else None; return r and 100 * r['headcount']
with ThreadPoolExecutor(6) as ex: X = dict(zip(T, ex.map(cruz, T)))
for c in ('USA', 'BRA'):
    print(c, 'percentil: corte US$/dia -> posição na outra fila')
    for q in Q: print('  P%d: %s -> %s' % (q, K[(c, q)] and round(K[(c, q)], 2), X[(c, q)] and round(X[(c, q)], 1)))
b = [x for x in json.load(open(os.path.join(B, 'pip_BRA_todos.json'))) if x['reporting_level'] == 'national']
r = [x for x in b if x['reporting_year'] == 2024][-1]
u = [x for x in json.load(open(os.path.join(B, 'pip_USA_todos.json'))) if x['reporting_year'] == 2024][-1]
for n, z in (('BRA', r), ('USA', u)): print(n, {k: z[k] for k in ('ppp', 'cpi', 'survey_acronym', 'distribution_type', 'welfare_type') if k in z})
f = r['ppp'] * r['cpi'] * 365 / 12; fu = u['ppp'] * u['cpi'] * 365 / 12
print('R$/mês por pessoa (preços 2024): mediana BR %.0f | mediana EUA em R$ %.0f | mediana EUA em US$/mês %.0f | mediana BR em US$ dos EUA %.0f' % (r['median'] * f, u['median'] * f, u['median'] * fu, r['median'] * fu))
i = get('https://servicodados.ibge.gov.br/api/v3/agregados/7438/periodos/2024/variaveis/10769?localidades=N1[all]&classificacao=1019[all]', 'ibge_7438_2024.json')
if i:
    for z in i[0]['resultados']: print('IBGE', list(z['classificacoes'][0]['categoria'].values())[0], z['series'][0]['serie'])
print('mediana/dia por ano'); 
for c in ('BRA', 'USA', 'POL', 'PRT', 'CHL'):
    d = [x for x in json.load(open(os.path.join(B, f'pip_{c}_todos.json'))) if x.get('median') and x['reporting_level'] == 'national' and x['welfare_type'] == 'income']
    print(c, {x['reporting_year']: round(x['median'], 1) for x in d if x['reporting_year'] in (1990, 1993, 2001, 2004, 2009, 2014, 2015, 2019, 2021, 2022, 2023, 2024)})
