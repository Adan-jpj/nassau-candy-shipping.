# Technical reference

## Scope and input

The source is the 18-column Nassau Candy Distributor order export. The geographic definitions and product assignments follow the Unified Mentor project brief. The dashboard uses Order ID, Order Date, Ship Date, Ship Mode, Country/Region, State/Province, Region and Product Name. Financial columns are unnecessary for these dispatch metrics.

| Source field | Definition and use |
|---|---|
| Row ID | Source row identifier used for traceability |
| Order ID | Distinct analysis key, potentially product-specific |
| Order Date | Order placement date, start of interval |
| Ship Date | Dispatch date, end of interval |
| Ship Mode | Service class used for filtering and comparison |
| Customer ID | Customer key, excluded from published data |
| Country/Region | Country used to restrict the study to US destinations |
| City | Destination city, unused in the route definition |
| State/Province | State or province used for state routes |
| Postal Code | Postal code, excluded from outputs |
| Division | Product category shown in the crosswalk |
| Region | Destination region used for regional routes |
| Product ID | Product identifier, retained only in source |
| Product Name | Lookup key for the inferred factory |
| Sales | Order line revenue |
| Units | Quantity on the order line |
| Gross Profit | Sales less manufacturing cost |
| Cost | Manufacturing expense, unsuitable as freight cost |

## Factory coordinates

| Factory | Latitude | Longitude |
|---|---:|---:|
| Lot's O' Nuts | 32.881893 | -111.768036 |
| Wicked Choccy's | 32.076176 | -81.088371 |
| Sugar Shack | 48.11914 | -96.18115 |
| Secret Factory | 41.446333 | -90.565487 |
| The Other Factory | 35.1175 | -89.971107 |

## Product crosswalk

| Division | Product | Assigned factory |
|---|---|---|
| Chocolate | Wonka Bar - Fudge Mallows | Lot's O' Nuts |
| Chocolate | Wonka Bar - Milk Chocolate | Wicked Choccy's |
| Chocolate | Wonka Bar - Nutty Crunch Surprise | Lot's O' Nuts |
| Chocolate | Wonka Bar - Triple Dazzle Caramel | Wicked Choccy's |
| Chocolate | Wonka Bar -Scrumdiddlyumptious | Lot's O' Nuts |
| Other | Fizzy Lifting Drinks | Sugar Shack |
| Other | Kazookles | The Other Factory |
| Other | Lickable Wallpaper | Secret Factory |
| Other | Wonka Gum | Secret Factory |
| Sugar | Everlasting Gobstopper | Secret Factory |
| Sugar | Fun Dip | Sugar Shack |
| Sugar | Hair Toffee | The Other Factory |
| Sugar | Laffy Taffy | Sugar Shack |
| Sugar | Nerds | Sugar Shack |
| Sugar | SweeTARTS | Sugar Shack |

## Reproducible method

1. Read the UTF-8 CSV as text, trim whitespace and keep United States destinations. Parse dates in DD-MM-YYYY format. Drop negative or invalid intervals, missing required values, unknown state names and unmatched products. Standardize capitalization and product whitespace.
2. Match each product to its assigned origin. Collapse identical analytical records and stop for review if one ID has conflicting shipment details. Each unique ID contributes one observation.
3. Calculate elapsed calendar days through dispatch. Group by factory and state or factory and region. Report count, arithmetic mean and population SD. Use the full US median as the initial strict threshold before filtering. DelayPct is the percentage of distinct IDs above it.
4. Rank eligible routes by mean. The default minimum of 30 limits single-order effects. Score = 100 × (maximum mean − route mean) / (maximum mean − minimum mean). All equal means receive 100. The dashboard uses unrounded means.
5. Flag states with at least 200 orders and a mean above the selected overall mean. Review regional volume and mean together. Treat these as leads for investigation. The map colors destinations by dispatch interval and shows inferred factories.
6. Group First Class, Second Class and Same Day as expedited. Compare their combined time and flag rate with Standard Class. Manufacturing costs do not establish freight charges. An incremental freight cost per day saved requires invoices and a positive, verified time saving on comparable orders.
7. Use date, region, state, service and factory filters before selecting a state and origin on the order timeline. Dates are inclusive. The hosted app reads results/dispatch_counts.csv.gz. Each row counts distinct US orders sharing order date, ship date, assigned factory, state, region and service. Counts are expanded for the timeline with generated labels. These labels cannot identify original orders. A local Nassau_Candy.csv takes precedence if present.

## Reconciliation of the original export

An independent calculation from 10,194 lines of data matched all five summary tables to within 0.005 days or percentage points for rounded figures. Counts matched exactly. The same orders appear once in each table, so do not add totals across tables.

| File | Groups | Distinct IDs | Above 1,274 days |
|---|---:|---:|---:|
| State.csv | 177 | 8,389 | 3,536 |
| Region.csv | 20 | 8,389 | 3,536 |
| Destinations.csv | 49 | 8,389 | 3,536 |
| Regions.csv | 4 | 8,389 | 3,536 |
| Services.csv | 4 | 8,389 | 3,536 |

The distribution is concentrated in three bands. The median is an exploratory cutoff and cannot identify contract violations. No correction was inferred from the apparent year shifts. The study cannot measure time to customer delivery, prove congestion or infer carrier causation.
