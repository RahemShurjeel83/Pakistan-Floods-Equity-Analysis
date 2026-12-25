# Pakistan 2022 Floods: Poverty and Flood Exposure
**[Open the interactive map](https://rahemshurjeel83.github.io/Pakistan-Floods-Equity-Analysis/)**

Were poorer districts more exposed to the 2022 floods, and which districts combine high poverty with high exposure?

![Priority map](outputs/map.png)

## Results
1. **No clear link between poverty and exposure** (119 districts). A 0.1 higher poverty index went with +0.8 percentage points exposure, controlling for rainfall (95% interval -1.7 to +3.3, p = 0.52; R² = 0.41). Comparing within provinces gave a similar result (p = 0.60).
2. **Rainfall was strongly associated with exposure:** about +7.5 points per 100 mm (+5.4 within provinces).
3. **19 priority districts** are in both the poorest third and the most exposed third. **9 stay on the list** under every cut-off and both poverty measures tested: Badin, Jaffarabad, Kashmore, Nasirabad, Shikarpur, Sohbatpur, Sujawal, Tando Muhammad Khan, Thatta.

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
- Two regressions with robust (HC3) standard errors, then a priority screen with sensitivity checks.

## Limitations
- **Exposure is not damage.** It means people living in or close to flooded areas.
- Satellite data can miss short flash floods. A "-" in the flood file is treated as zero.
- Rainfall is modelled, not measured, and taken at one point per district.
