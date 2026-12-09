"""Ep. 01: salario medio em 12 paises. Le os brutos (ILOSTAT + World Bank) e gera dados/ep01.csv.
Salario mensal = ganho medio por hora (ILO EAR_EHRA_SEX_CUR_NB, ambos os sexos) x horas semanais
efetivamente trabalhadas (ILO HOW_TEMP_SEX_NB) x 52/12. Ano mais recente disponivel de cada pais."""
import csv, json, os
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "brutos")
PAISES = ["CHE","USA","GBR","CAN","FRA","PRT","TUR","ARG","BRA","MEX","PHL","IND"]
NOMES = {"CHE":"Switzerland","USA":"United States","GBR":"United Kingdom","CAN":"Canada","FRA":"France",
         "PRT":"Portugal","TUR":"Turkey","ARG":"Argentina","BRA":"Brazil","MEX":"Mexico","PHL":"Philippines","IND":"India"}
def ler(fns):
    out = []
    for fn in fns:
        out += list(csv.DictReader(open(os.path.join(B, fn), encoding="utf-8-sig")))
    return out
ganho = {}
for r in ler(["ilo_ganho_hora_1.csv","ilo_ganho_hora_2.csv"]):
    k = r["ref_area"]
    if k in PAISES:
        ganho.setdefault(k, {}).setdefault(r["time"], {})[r["classif1"][9:]] = (float(r["obs_value"]), r["source"])
horas = {}
for r in ler(["ilo_horas_1.csv","ilo_horas_2.csv"]):
    k = r["ref_area"]
    if k in PAISES:
        horas.setdefault(k, {})[r["time"]] = float(r["obs_value"])
def wb(fn):
    d = {}
    for r in json.load(open(os.path.join(B, fn)))[1]:
        if r["value"] is not None:
            d.setdefault(r["countryiso3code"], {})[r["date"]] = r["value"]
    return d
mediana = {}
for r in ler(["ilo_mediana_hora.csv"]):
    k = r["ref_area"]
    if k in PAISES:
        mediana.setdefault(k, {}).setdefault(r["time"], {})[r["classif1"][9:]] = float(r["obs_value"])
ppp, fx = wb("wb_PA.NUS.PRVT.PP.json"), wb("wb_PA.NUS.FCRF.json")
linhas = []
for k in PAISES:
    ano = max(ganho[k]); g = ganho[k][ano]
    h_ano = ano if ano in horas[k] else max(horas[k]); h = horas[k][h_ano]
    f = h * 52 / 12
    usd, intl = g["USD"][0] * f, g["PPP"][0] * f
    # cruzamento: nivel de precos implicito na ILO (USD/PPP) x World Bank (PPP consumo / cambio)
    anos_wb = sorted(set(ppp.get(k, {})) & set(fx.get(k, {})))
    a_wb = ano if ano in anos_wb else anos_wb[-1]
    nivel_wb = ppp[k][a_wb] / fx[k][a_wb]
    linhas.append(dict(iso=k, pais=NOMES[k], ano_salario=ano, fonte_ilo=g["LCU"][1], ano_horas=h_ano,
        horas_semana=round(h, 2), ganho_hora_usd=round(g["USD"][0], 2), ganho_hora_ppp=round(g["PPP"][0], 2),
        mensal_usd=round(usd), mensal_ppp=round(intl),
        mediana_hora_usd=round(mediana[k][ano]["USD"], 2), mediana_hora_ppp=round(mediana[k][ano]["PPP"], 2),
        mediana_mensal_ppp=round(mediana[k][ano]["PPP"] * f), media_sobre_mediana=round(g["LCU"][0] / mediana[k][ano]["LCU"], 2),
        nivel_precos_ilo=round(g["USD"][0] / g["PPP"][0], 3), nivel_precos_wb=round(nivel_wb, 3), ano_wb=a_wb))
bra = next(l for l in linhas if l["iso"] == "BRA")
for l in linhas:
    l["x_brasil_usd"] = round(l["mensal_usd"] / bra["mensal_usd"], 2)
    l["x_brasil_ppp"] = round(l["mensal_ppp"] / bra["mensal_ppp"], 2)
    l["rank_usd"] = sorted(linhas, key=lambda x: -x["mensal_usd"]).index(l) + 1
    l["rank_ppp"] = sorted(linhas, key=lambda x: -x["mensal_ppp"]).index(l) + 1
    l["x_brasil_mediana_ppp"] = round(l["mediana_hora_ppp"] / bra["mediana_hora_ppp"], 2)
    l["rank_mediana_ppp"] = sorted(linhas, key=lambda x: -x["mediana_hora_ppp"]).index(l) + 1
    l["horas_p_1000_mediana"] = round(1000 / l["mediana_hora_ppp"], 1)
    l["horas_p_1000_ppp"] = round(1000 / l["ganho_hora_ppp"], 1)
cols = list(linhas[0])
with open(os.path.join(os.path.dirname(B), "ep01.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, cols); w.writeheader(); w.writerows(linhas)
for l in sorted(linhas, key=lambda x: x["rank_usd"]):
    print(f"{l['pais']:15} {l['ano_salario']} {l['fonte_ilo']:9} usd {l['mensal_usd']:5} (#{l['rank_usd']:2}, {l['x_brasil_usd']}x) | "
          f"med {l['mediana_hora_ppp']:5} (#{l['rank_mediana_ppp']:2}, {l['x_brasil_mediana_ppp']}x, media/med {l['media_sobre_mediana']}, h/1000 {l['horas_p_1000_mediana']}) | ppp {l['mensal_ppp']:5} (#{l['rank_ppp']:2}, {l['x_brasil_ppp']}x) | precos ilo {l['nivel_precos_ilo']} wb {l['nivel_precos_wb']}({l['ano_wb']}) | h {l['horas_semana']} | h/1000 {l['horas_p_1000_ppp']}")
