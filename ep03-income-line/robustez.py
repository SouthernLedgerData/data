import json,os,subprocess
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'brutos'); L=lambda n:json.load(open(os.path.join(B,n),encoding='utf8'))
def hc(c,y,l):
    f=f'rob_{c}_{y}_{l:.2f}.json'; p=os.path.join(B,f)
    if not os.path.exists(p): subprocess.run(['curl','-gsS','-m','20',f'https://api.worldbank.org/pip/v1/pip?format=json&fill_gaps=false&country={c}&year={y}&povline={l:.2f}','-o',p])
    return 100*[x for x in L(f) if x['reporting_level']=='national'][0]['headcount']
F=2.4499*1.1929*365/12; print('fator R$/mes por US$/dia',round(F,2))
b=[x for x in L('pip_BRA_todos.json') if x['reporting_year']==2024 and x['reporting_level']=='national'][0]
print('media PIP R$',round(b['mean']*F),'mediana PIP R$',round(b['median']*F))
print('mediana IBGE 1328 = US$/dia',round(1328/F,2),'-> fila EUA',round(hc('USA',2024,1328/F),1))
# renda brasileira 13% menor (nivel IBGE): equivale a subir a linha
k=1503/1328; print('EUA P50 na fila BR com nivel IBGE',round(hc('BRA',2024,72.07*k),1),'| EUA P10',round(hc('BRA',2024,26.29*k),1))
for q,v in ((90,4026),(95,6027)): print('IBGE P',q,'na fila EUA',round(hc('USA',2024,v/F),1))
for c in ('BRA','POL','USA','PRT'):
    print(c,[(x['reporting_year'],round(x['median'],2),x.get('comparable_spell'),x.get('survey_acronym')) for x in L(f'pip_{c}_todos.json') if x.get('median') and x['reporting_level']=='national' and x['welfare_type']=='income' and x['reporting_year']>=2001][::2 if c!='POL' else 1])
print('Polonia na fila dos EUA: 2004',round(hc('USA',2004,15.7),1),' 2023',round(hc('USA',2023,38.84),1),'| Brasil 2004',round(hc('USA',2004,8.4),1))
for c,m in (('USA',72.07),('PRT',33.68),('POL',38.84),('BRA',16.91)): print(c,'R$/mes por pessoa',round(m*F),'| US$/mes EUA',round(m*1.1577*365/12))
for q,v in ((90,54.2),(95,80.81),(94,72.07)): print('BR P',q,'R$',round(v*F))
print('EUA P10 R$',round(26.29*F),'US$',round(26.29*1.1577*365/12))
