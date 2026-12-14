# Nassau Candy | Factory-to-customer shipping route efficiency analysis

[Illustrated PDF](Research_Paper.pdf) · [Data dictionary and factory assignments](Technical_Documentation.md)

## Background and problem statement

Nassau Candy distributes products across multiple US regions from five assigned factories. Managers need to distinguish recurring slow dispatch from isolated events, compare service classes, and decide where further investigation could improve reliability. This study asks which routes have long mean intervals, how often they exceed a common threshold and whether volume and poor performance coincide.

## Abstract

Recorded dispatch intervals cluster in three narrow bands separated by about a year. Order year accounts for a much larger difference in mean duration than geography. The analysis identifies records for audit. It cannot establish physical transit times.

## Data and methods

The source file `Nassau_Candy.csv..csv` contains 10,194 rows with 18 fields. Excluding 200 Canadian rows leaves 9,994 US rows. Dates were interpreted as day-month-year. All US intervals were nonnegative and complete. All 15 products matched the supplied five-factory crosswalk. Repeated IDs were counted once, leaving 8,389 distinct US IDs. Each ID has one consistent factory, state, region, mode and date pair. Product suffixes may distinguish items within a purchase, so these counts approximate shipment volume.

Ship date minus order date measures calendar days to dispatch. Population standard deviation describes dispersion. The share strictly above the US median of 1,274 days is 3,536 of 8,389 (42.15%). This exploratory threshold is not a contractual deadline. The relative score is 100 × (slowest mean − route mean) / (slowest mean − fastest mean) within the eligible group. Higher scores indicate shorter intervals.

## Exploratory results

The US mean is 1,321.85 days and the standard deviation is 262.12. The bands are 904–912 days (1,674 orders), 1,269–1,277 (3,925) and 1,634–1,642 (2,790). A date shift is plausible but unconfirmed. No offset was subtracted.

| Group | Orders | Mean days | SD days | Above median % |
|---|---:|---:|---:|---:|
| 2024 | 3414 | 1094.09 | 182.47 | 9.55 |
| 2025 | 4975 | 1478.14 | 181.6 | 64.52 |
| Gulf | 1350 | 1311.95 | 265.4 | 40.96 |
| Pacific | 2698 | 1323.05 | 264.31 | 43.33 |
| Interior | 1971 | 1323.75 | 263.16 | 42.16 |
| Atlantic | 2370 | 1324.54 | 256.66 | 41.48 |
| Standard Class | 5026 | 1317.61 | 261.95 | 47.06 |
| Second Class | 1621 | 1320.95 | 260.95 | 33.31 |
| Same Day | 440 | 1328.28 | 255.87 | 33.86 |
| First Class | 1302 | 1337.15 | 265.65 | 37.02 |

Atlantic has the highest regional mean. Pacific combines the most orders with the highest regional above-median share. Washington warrants a source audit at 432 orders, 1,364.63 days and 52.08% above median. Compare 2024 and 2025 separately before attributing differences to congestion.

The three nonstandard modes pooled as expedited average 1,328.18 days versus 1,317.61 for Standard Class. Their above-median share is lower (34.82% versus 47.06%). The clustered distribution makes conclusions sensitive to the threshold. Cost measures manufacturing expense. Freight premiums and savings per day cannot be estimated.

## Ten shortest mean intervals

Of 177 state routes, 54 have at least 30 orders. This screening rule limits the influence of very small samples. Unscreened extremes each contain one order. Rankings are descriptive.

| Group | Orders | Mean days | SD days | Above median % |
|---|---:|---:|---:|---:|
| Lot's O' Nuts → Virginia | 91 | 1228.79 | 247.39 | 21.98 |
| Wicked Choccy's → Virginia | 85 | 1247.42 | 255.65 | 29.41 |
| Lot's O' Nuts → Oregon | 62 | 1249.9 | 252.71 | 33.87 |
| Lot's O' Nuts → Delaware | 39 | 1264.15 | 254.62 | 35.9 |
| Wicked Choccy's → Connecticut | 30 | 1272.8 | 267.39 | 36.67 |
| Lot's O' Nuts → Massachusetts | 58 | 1279.29 | 258.29 | 32.76 |
| Wicked Choccy's → Delaware | 37 | 1283.68 | 216.42 | 35.14 |
| Lot's O' Nuts → Alabama | 30 | 1285.87 | 257.73 | 30 |
| Wicked Choccy's → Florida | 131 | 1298.44 | 256.56 | 38.17 |
| Wicked Choccy's → Colorado | 49 | 1302.55 | 243.37 | 30.61 |

## Ten longest mean intervals

| Group | Orders | Mean days | SD days | Above median % |
|---|---:|---:|---:|---:|
| Lot's O' Nuts → Connecticut | 40 | 1419.13 | 256.22 | 52.5 |
| Wicked Choccy's → Tennessee | 56 | 1397.68 | 232.04 | 55.36 |
| Wicked Choccy's → Washington | 187 | 1384.63 | 264.14 | 56.15 |
| Lot's O' Nuts → Tennessee | 88 | 1381.57 | 253.3 | 52.27 |
| Lot's O' Nuts → Maryland | 44 | 1381.02 | 228.33 | 45.45 |
| Wicked Choccy's → Indiana | 44 | 1373.41 | 251.17 | 47.73 |
| Lot's O' Nuts → New Jersey | 53 | 1363.45 | 265.01 | 54.72 |
| Wicked Choccy's → Kentucky | 45 | 1362.6 | 268.55 | 55.56 |
| Lot's O' Nuts → Indiana | 74 | 1362.26 | 239.07 | 45.95 |
| Lot's O' Nuts → Missouri | 30 | 1358.6 | 261.19 | 46.67 |

## Recommendations and limitations

Reconcile the three date bands against original dispatch scans, starting with Same Day orders. Compare both Virginia routes with Washington within the same month and service class. Obtain actual origin scans, shipment IDs, delivery dates, service commitments and freight invoices. Repeat the rankings after validation and check whether differences persist across months before rerouting. Factory assignments are inferred and no observed road paths or causal evidence of congestion are available.

## Conclusion

The order-year gap exceeds the spread of regional means. A dispatch timestamp audit should precede route or service changes. The results establish a baseline for repeating comparisons after validation and provide no basis for claims about actual transit congestion.
