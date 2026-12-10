"""Ep. 02: o que cada governo paga para pegar dinheiro emprestado. Le dados/brutos e gera dados/ep02.csv.

taxa10a   = juro do titulo publico de ~10 anos, media de 2025 (OECD Economic Outlook, IRL).
            Brasil nao esta na OECD: Tesouro Prefixado com Juros Semestrais 2035, media 2025 (Tesouro Transparente).
divida    = divida bruta do governo geral, % do PIB, 2025 (World Bank, Fiscal Space Database, Fall 2026).
inflacao  = precos ao consumidor, 2025 (World Bank WDI FP.CPI.TOTL.ZG; falta -> OECD CPI_YTYPCT).
memoria   = media geometrica da inflacao anual 2015-2024 (WDI): o historico que o credor lembra.
taxa_real = (1 + taxa10a) / (1 + inflacao 2025) - 1.  E uma aproximacao pela inflacao PASSADA, nao a esperada.
juros_rec = juros pagos pelo governo CENTRAL, % da receita (WDI GC.XPN.INTP.RV.ZS), ano mais recente >= 2022.
"""
import csv, json, os, datetime as dt
import openpyxl

D = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(D, "brutos")

def wb(fn):
    d = {}
    for r in json.load(open(os.path.join(B, fn), encoding="utf-8"))[1]:
        if r["value"] is not None:
            d.setdefault(r["countryiso3code"], {})[int(r["date"])] = r["value"]
    return d

oecd = {}
for r in csv.DictReader(open(os.path.join(B, "oecd_eo_series.csv"), encoding="utf-8-sig")):
    if r["OBS_VALUE"]:
        oecd.setdefault(r["MEASURE"], {}).setdefault(r["REF_AREA"], {})[int(r["TIME_PERIOD"])] = float(r["OBS_VALUE"])

livro = openpyxl.load_workbook(os.path.join(B, "wb_fiscal_space_2026.xlsx"), read_only=True, data_only=True)
def aba(nome):
    linhas = list(livro[nome].iter_rows(values_only=True))
    anos = {int(c): j for j, c in enumerate(linhas[0]) if str(c).isdigit()}
    out, nomes = {}, {}
    for r in linhas[1:]:
        if r[0]:
            out[r[0]] = {a: float(r[j]) for a, j in anos.items() if isinstance(r[j], (int, float))}
            nomes[r[0]] = r[2]
    return out, nomes

divida, NOMES = aba("ggdy")
nota = aba("sovrate")[0]
estrang = aba("fordebtsh")[0]
moeda_ext = aba("fxsovsh")[0]
deficit = aba("fby")[0]
cpi = wb("wb_cpi_longo.json")
juros_rec = wb("wb_GC.XPN.INTP.RV.ZS.json")

def brasil_10a(ano=2025):
    """Prefixado com juros semestrais de vencimento mais longo, ate ano+11 (~10 anos), media do ano."""
    v = {}
    with open(os.path.join(B, "tesouro_prefixado_juros_semestrais_2015_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            venc = int(r["Data Vencimento"][-4:])
            if r["Data Base"].endswith(str(ano)) and venc <= ano + 11:
                v.setdefault(venc, []).append(float(r["Taxa Compra Manha"].replace(",", ".")))
    venc = max(k for k, x in v.items() if len(x) >= 200)
    return sum(v[venc]) / len(v[venc])

taxa = {k: v[2025] for k, v in oecd["IRL"].items() if 2025 in v and k in divida}
taxa["BRA"] = brasil_10a()

linhas = []
for k, i in sorted(taxa.items()):
    infl = cpi.get(k, {}).get(2025, oecd["CPI_YTYPCT"].get(k, {}).get(2025))
    passado = [cpi.get(k, {}).get(a) for a in range(2015, 2025)]
    d = divida[k].get(2025)
    if infl is None or d is None or None in passado:
        print("fora (falta dado):", k, NOMES[k], "infl", infl, "divida", d)
        continue
    mem = 1.0
    for p in passado:
        mem *= 1 + p / 100
    mem = (mem ** (1 / len(passado)) - 1) * 100
    jr = {a: v for a, v in juros_rec.get(k, {}).items() if a >= 2022}
    linhas.append(dict(
        iso=k, pais=NOMES[k], taxa10a=round(i, 2), divida_pib=round(d, 1), inflacao_2025=round(infl, 2),
        memoria_inflacao_2015_24=round(mem, 2), taxa_real=round(((1 + i / 100) / (1 + infl / 100) - 1) * 100, 2),
        juros_pct_receita=round(jr[max(jr)], 1) if jr else "", ano_juros=max(jr) if jr else "",
        nota_credito_1a21=round(nota[k][2025], 1) if 2025 in nota.get(k, {}) else "",
        pct_divida_estrangeiros=round(estrang[k][2025], 1) if 2025 in estrang.get(k, {}) else "",
        pct_divida_moeda_ext=round(moeda_ext[k][2025], 1) if 2025 in moeda_ext.get(k, {}) else "",
        saldo_fiscal_pib=round(deficit[k][2025], 2) if 2025 in deficit.get(k, {}) else ""))


# Conferencia de persistencia: media do juro real 2016-2025 e juro de 10 anos em 2026 (ate o ultimo mes publicado)
mensal = {}
for r in csv.DictReader(open(os.path.join(B, "oecd_juros_mensal_2026.csv"), encoding="utf-8-sig")):
    if r["OBS_VALUE"]:
        mensal.setdefault(r["REF_AREA"], []).append((r["TIME_PERIOD"], float(r["OBS_VALUE"])))
for l in linhas:
    k, reais = l["iso"], []
    for a in range(2016, 2026):
        i = brasil_10a(a) if k == "BRA" else oecd["IRL"][k].get(a)
        p = cpi.get(k, {}).get(a, oecd["CPI_YTYPCT"].get(k, {}).get(a))
        if i is not None and p is not None:
            reais.append(((1 + i / 100) / (1 + p / 100) - 1) * 100)
    l["taxa_real_media_2016_25"], l["anos_na_media"] = round(sum(reais) / len(reais), 2), len(reais)
    if k == "BRA":
        l["taxa10a_2026"], l["ultimo_mes_2026"] = round(brasil_10a(2026), 2), "2026-12 (parcial)"
    else:
        m = sorted(mensal.get(k, []))
        l["taxa10a_2026"] = round(sum(v for _, v in m) / len(m), 2) if m else ""
        l["ultimo_mes_2026"] = m[-1][0] if m else ""

for campo, col in [("rank_real_10anos", "taxa_real_media_2016_25"), ("rank_taxa", "taxa10a"), ("rank_divida", "divida_pib"), ("rank_real", "taxa_real")]:
    for n, l in enumerate(sorted(linhas, key=lambda x: -x[col]), 1):
        l[campo] = n

with open(os.path.join(D, "ep02.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(linhas[0])); w.writeheader(); w.writerows(linhas)

def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return num / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5

def postos(a):
    o = sorted(a)
    return [o.index(x) + (o.count(x) - 1) / 2 for x in a]

# Quanto cada candidato "explica": Pearson e Spearman (postos, nao se deixa levar por 1 pais extremo)
saida = []
for alvo in ("taxa10a", "taxa_real"):
    for col in ("divida_pib", "inflacao_2025", "memoria_inflacao_2015_24", "nota_credito_1a21",
                "pct_divida_estrangeiros", "pct_divida_moeda_ext", "saldo_fiscal_pib"):
        for rotulo, grupo in (("todos", linhas), ("sem TUR", [l for l in linhas if l["iso"] != "TUR"])):
            par = [(l[col], l[alvo]) for l in grupo if l[col] != ""]
            a, b = [p[0] for p in par], [p[1] for p in par]
            saida.append(dict(alvo=alvo, fator=col, amostra=rotulo, n=len(par),
                              pearson=round(pearson(a, b), 2), spearman=round(pearson(postos(a), postos(b)), 2)))
with open(os.path.join(D, "ep02_correlacoes.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(saida[0])); w.writeheader(); w.writerows(saida)

print(f"\n{len(linhas)} paises")
for l in sorted(linhas, key=lambda x: -x["taxa10a"]):
    print(f"{l['iso']} {l['taxa10a']:6.2f} divida {l['divida_pib']:6.1f} infl {l['inflacao_2025']:5.1f} mem {l['memoria_inflacao_2015_24']:5.1f} "
          f"real {l['taxa_real']:6.2f} (#{l['rank_real']}) jur/rec {l['juros_pct_receita']}({l['ano_juros']}) nota {l['nota_credito_1a21']} estr {l['pct_divida_estrangeiros']} fx {l['pct_divida_moeda_ext']} saldo {l['saldo_fiscal_pib']} | 10a {l['taxa_real_media_2016_25']}(#{l['rank_real_10anos']},n{l['anos_na_media']}) 2026 {l['taxa10a_2026']}")
for s in saida:
    print(s)
