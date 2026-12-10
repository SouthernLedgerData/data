# Ep. 2 - Why Do Some Countries Pay 4x More to Borrow the Same Money?

Data and calculation behind the Southern Ledger video.

- `ep02.csv`: the table used in the video, one row per country (42 countries).
- `ep02_correlacoes.csv`: how each candidate factor moves with the interest rate (Pearson and Spearman, with and without Turkey).
- `calcular.py`: rebuilds both files from `brutos/` (Python 3 and openpyxl). Comments are in Portuguese.
- `brutos/`: the files as downloaded from the sources.

## Sources
- OECD, 10-year interest rates (Economic Outlook and 2026 monthly series). CC BY 4.0. https://data-explorer.oecd.org
- Brazil National Treasury (Tesouro Transparente), fixed-rate bond with semiannual coupons. ODbL. https://www.tesourotransparente.gov.br
- World Bank, A Cross-Country Database of Fiscal Space (Kose, Kurlat, Ohnsorge and Sugawara). CC BY 4.0. https://www.worldbank.org/en/research/brief/fiscal-space
- World Bank, World Development Indicators (inflation; interest as a share of revenue). CC BY 4.0. https://data.worldbank.org
- Central Bank of Brazil, series 13762 (debt cross-check).

"Rate minus inflation" uses past inflation, not expected inflation. The sample is mostly rich or European countries. Found a mistake? Leave a comment on the video.
