# Ep. 3 - Would America's Middle Class Be Rich in Brazil?

Data and calculation behind the Southern Ledger video. Income per person per day, in 2021 PPP dollars.

- `ep03_countries.csv`: median income of 16 countries and where that person would stand (0 to 100) in the US and Brazilian lines.
- `ep03_swaps.csv`: 14 places in the US and Brazilian lines, moved to the other country.
- `ep03_brazil_poland_median.csv`: the median over time. Check `comparable_period` before comparing years: survey methods changed.
- `baixar.py`, `conferir.py`, `robustez.py`: download, calculation and robustness checks (Python 3 and curl). Comments are in Portuguese.
- `brutos/`: the files as downloaded from the sources.

How a swap works: ask PIP for the income at a given place (`popshare`), then ask what share of the other country lives below that income (`povline`).

## Sources
- World Bank, Poverty and Inequality Platform (PIP). CC BY 4.0. https://pip.worldbank.org
- IBGE, table 7438, 2024 (cross-check for Brazil). https://sidra.ibge.gov.br/tabela/7438

## Limits
Brazil's income is before tax and includes an estimated value for homeowners; US income is after tax. Very rich people tend to be missing from surveys. Public health care and free universities are not counted. Argentina covers urban areas only. Found a mistake? Leave a comment on the video.
