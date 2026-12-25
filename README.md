# Pakistan 2022 Floods: Poverty and Flood Exposure
**[Open the interactive map](https://rahemshurjeel83.github.io/Pakistan-Floods-Equity-Analysis/)**

Were poorer districts more exposed to the 2022 floods, and which districts combine high poverty with high exposure?

![Priority map](outputs/map.png)

## Results
1. **No clear link between poverty and exposure** (119 districts). A 0.1 higher poverty index went with +0.8 percentage points exposure, controlling for rainfall (R² = 0.41). Comparing within provinces gave a similar result. The ranges below include zero in every version.
2. **Rainfall was strongly associated with exposure:** about +7.5 points per 100 mm. Within provinces it was +5.4, but this link is less certain than the HC3 errors suggest: p rises from below 0.001 to 0.025 when errors are grouped by division.
3. **19 priority districts** are in both the poorest third and the most exposed third. **9 stay on the list** under every cut-off and both poverty measures tested: Badin, Jaffarabad, Kashmore, Nasirabad, Shikarpur, Sohbatpur, Sujawal, Tando Muhammad Khan, Thatta.

Both models with two kinds of error estimate. Numbers are percentage points of exposure, with 95% ranges:

| Model | Errors | Poverty, per 0.1 | p | Rainfall, per 100 mm | p |
|---|---|---|---|---|---|
| Main | HC3 | 0.8 (-1.7 to 3.3) | 0.52 | 7.5 (5.7 to 9.4) | below 0.001 |
| Main | By division | 0.8 (-2.7 to 4.3) | 0.65 | 7.5 (4.3 to 10.8) | below 0.001 |
| Within provinces | HC3 | 0.8 (-2.3 to 3.9) | 0.60 | 5.4 (2.3 to 8.4) | below 0.001 |
| Within provinces | By division | 0.8 (-2.7 to 4.3) | 0.65 | 5.4 (0.7 to 10.1) | 0.025 |

HC3 treats districts as independent. Neighbouring districts often flood together, so the second version groups the errors by division (32 divisions).

**Extra check, added after the main results were known.** Exposure is a share from 0 to 1, so I also fitted a fractional logit, a model that always predicts between 0 and 1. With HC3 errors it also found no clear link with poverty (p = 0.70, within provinces p = 0.40). More rainfall still went with more exposure (p below 0.001 in both).

## Data sources and licences
Downloaded 24 December 2026. The [MIT licence](LICENSE) covers only the code in this repository, not the data.

| Data | Source | Terms | In this repository? |
|---|---|---|---|
| Poverty | [Multidimensional Poverty Index Report 2019-20](https://ophi.org.uk/Publications/National-MPI/Pakistan-MPI-2019%E2%80%9320), Appendix D | None found in the report | Only the district figures used here |
| Flood exposure, 1 July to 31 August 2022 | [UNOSAT product 3346](https://unosat.org/products/3346) | [Website terms](https://www.unitar.org/legal): non-commercial use with credit, written permission for substantial copies. UNOSAT shares [related flood data on HDX](https://data.humdata.org/dataset/satellite-detected-water-extents-between-01-and-29-august-2022-over-pakistan) under CC BY-SA | Only the district figures used here |
| District borders, admin 3 | [OCHA boundaries on HDX](https://data.humdata.org/dataset/cod-ab-pak) | [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/) | Yes. Simplified for the map |
| Rainfall, same period | [Open-Meteo historical API](https://open-meteo.com/) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Yes. Daily values added up per district |

`src/download_data.py` fetches the poverty report and the flood table from their publishers.

**Credits**
- Poverty: Ministry of Planning, Development & Special Initiatives, Government of Pakistan, *Multidimensional Poverty Index Report 2019-20*, hosted by OPHI, University of Oxford.
- Flood exposure: United Nations Satellite Centre (UNOSAT), UNITAR. A preliminary analysis, not yet validated in the field.
- Borders: OCHA Field Information Services Section and WFP, through the Humanitarian Data Exchange.
- Rainfall: [Weather data by Open-Meteo.com](https://open-meteo.com/).

None of these organisations has reviewed or endorsed this project.

## Method
- Extracted 126 districts from the PDF; combined six Karachi districts (121 units).
- Standardised names (`src/names.py`). 95 of 126 matched the flood file exactly at first; 119 of 121 units are in the final table. Duki and Shaheed Sikandar Abad have no flood data.
- Shaheed Sikandar Abad is matched to Surab in the border and rainfall files, because the district was renamed ([Dawn, 11 July 2026](https://www.dawn.com/news/2014627)). This does not affect the results, as it is not in the final table.
- Two regressions, each with robust (HC3) standard errors and with errors clustered by division, then a priority screen with sensitivity checks.

## How to run
Tested on Windows 11 with Python 3.13, in a fresh copy of this repository.

```
git clone https://github.com/RahemShurjeel83/Pakistan-Floods-Equity-Analysis.git
cd Pakistan-Floods-Equity-Analysis
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python run_all.py
.venv\Scripts\python -m pytest
```

On macOS or Linux, use `python3 -m venv .venv` and then `.venv/bin/python` instead of `.venv\Scripts\python`.

- The first run downloads the poverty report and the flood table (about 13 MB), so it needs internet.
- Rainfall is already saved in `data/raw`, so it is not downloaded again. `src/get_rainfall.py` shows how it was collected.
- Results are written to `outputs`. The tests should end with "6 passed".

## Limitations
- **Exposure is not damage.** It means people living in or close to flooded areas.
- Satellite data can miss short flash floods. A "-" in the flood file is treated as zero.
- Rainfall is modelled, not measured, and taken at one point per district.
- The linear model fits weakly at low exposure. It predicts impossible negative values for 13 of 119 districts (17 within provinces), and 35 districts have under 1% exposed.
- Grouping errors by division does not remove all links between neighbours. Districts on either side of a division border can still flood together, so the ranges may still be too narrow.
