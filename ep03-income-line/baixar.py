# Banco Mundial PIP (CC BY 4.0): renda/dia por pessoa, PPC 2021. Só países com pesquisa de RENDA. O percentil é o headcount com povline = mediana do outro país.
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, 'brutos')
def get(url, nome):
    f = os.path.join(B, nome)
    if not (os.path.exists(f) and os.path.getsize(f) > 50):
        subprocess.run(['curl', '-sS', '--retry', '1', '-m', '25', url, '-o', f], check=False)
    try: return json.load(open(f, encoding='utf8'))
    except Exception as e: print('falhou', nome, e); os.path.exists(f) and os.remove(f); return None
U = 'https://api.worldbank.org/pip/v1/pip?format=json&fill_gaps=false&country={}&year={}&povline={}'
C = 'USA CAN CHE DEU GBR FRA ESP ITA PRT POL TUR CHL MEX BRA ARG PHL'.split()
with ThreadPoolExecutor(6) as ex:
    base = dict(zip(C, ex.map(lambda c: get(U.format(c, 'all', 3), f'pip_{c}_todos.json'), C)))
R = {}
for c, d in base.items():
    d = [x for x in d or [] if x.get('median')]
    if not d: print('sem dado', c); continue
    d.sort(key=lambda x: (x['reporting_year'], x['reporting_level'] == 'national')); R[c] = d[-1]
T = [(a, b) for a in ('USA', 'BRA') for b in R]
def perc(t):
    a, b = t; m = round(R[b]['median'], 2); d = get(U.format(a, R[a]['reporting_year'], m), f'perc_{b}_na_fila_{a}.json')
    d = [x for x in d or [] if x['reporting_level'] == R[a]['reporting_level'] and x['welfare_type'] == R[a]['welfare_type']]; return d[-1]['headcount'] if d else None
with ThreadPoolExecutor(6) as ex: H = dict(zip(T, ex.map(perc, T)))
out = ['iso,pais,ano,tipo,nivel,mediana_dia,media_dia,gini,pos_na_fila_eua,pos_na_fila_brasil']
for c, r in sorted(R.items(), key=lambda x: -x[1]['median']):
    out.append(','.join(map(str, [c, r['country_name'], r['reporting_year'], r['welfare_type'], r['reporting_level'], round(r['median'], 2), round(r['mean'], 2), round(r['gini'], 3), round(100 * (H[('USA', c)] or 0), 1), round(100 * (H[('BRA', c)] or 0), 1)])))
open(os.path.join(AQUI, 'ep03.csv'), 'w', encoding='utf8').write('\n'.join(out) + '\n'); print('\n'.join(out))
