# Ep. 1 - The Same Salary in 12 Countries: Who Actually Lives Better?

Data and calculation behind the Southern Ledger video.

- `ep01.csv`: the table used in the video, one row per country.
- `calcular.py`: rebuilds `ep01.csv` from the files in `brutos/` (Python 3, standard library only). Comments are in Portuguese.
- `brutos/`: the files as downloaded from the sources.

## Sources
- ILOSTAT (ILO): hourly earnings, median hourly earnings and weekly hours. CC BY 4.0. https://ilostat.ilo.org/data/
- World Bank: PPP conversion factor, private consumption (PA.NUS.PRVT.PP) and official exchange rate (PA.NUS.FCRF). CC BY 4.0. https://data.worldbank.org
- IBGE, PNAD Continua, table 5436 (Brazil cross-check). https://sidra.ibge.gov.br/tabela/5436

Pay is before tax. Price levels are national averages. Found a mistake? Leave a comment on the video.
