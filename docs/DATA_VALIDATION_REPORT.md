# Data Validation Report: US Disasters Mashup

**Checked locally**: 2026-12-02

**Dataset**: `disasters_mashup.json`, 13,076,229 bytes, 54,575 records

**SHA-256**: `d9c14a9fcc02be4021049465e0a4af8f46f2ebfa13373a220ac7c80e8b51201e`

I checked the retained JSON payload offline. These findings describe its contents; they do not independently establish source authenticity, geographic accuracy, or completeness. The original collection identifies four government sources. No source snapshots are included for comparison.

## Dataset Composition and Dates

| Category | Records | Share | Date coverage |
|----------|---------|-------|---------------|
| Aviation accidents | 32,410 | 59.4% | 1974-01-01 through 2018-01-01; year-only precision |
| Severe storms | 14,770 | 27.1% | 1950-01-03 through 2025-10-30 |
| Earthquakes | 3,742 | 6.9% | 2000-01-01 through 2025-12-21 |
| Shipwrecks | 3,653 | 6.7% | 519 nonempty dates, including partial and truncated text |

All earthquake dates are already ISO `YYYY-MM-DD` strings, rather than Unix timestamps. All storm and aviation dates are also valid ISO strings. The January 1 aviation dates represent years; date-like prefixes in event IDs have not been verified as accident dates.

Shipwrecks have 3,134 null dates (85.8%). Of the 519 nonempty values, only 219 are valid ISO dates, from 1639-07-16 through 2025-07-24. Exact year strings and valid year-month or ISO dates span 1435-2025. This range excludes ambiguous text such as `~1700`, truncated dates, and `fix me`; it is not a complete temporal extent. The merger truncates string dates to ten characters.

## Field Coverage and Types

Nonempty means present, non-null, and not an empty string. A string `"0"` counts as populated. Category-specific fields are absent from other categories.

| Field | Nonempty records | Coverage | Stored types |
|-------|------------------|----------|--------------|
| category, latitude, longitude, name, subcategory | 54,575 each | 100% | Strings, except numeric coordinates |
| date | 51,441 | 94.3% | String or null |
| aircraft_type, event_id | 32,410 each | 59.4% | String |
| magnitude | 10,864 | 19.9% | Storms: string or null; earthquakes: number |
| fatalities, injuries, state | 14,770 each | 27.1% | String |
| damage | 14,402 | 26.4% | String, including values such as `250K` |
| vessel_type | 342 | 0.6% | String |
| cargo | 21 | <0.1% | String |
| depth_km | 0 | 0% | Null |

Storm fatalities total 10,171 and injuries total 92,921 after conversion to integers. These totals include the retained rows and apply only to storms. Aviation casualty fields are absent. The notebook converts both casualty columns before numeric comparisons and sums.

Latitude ranges from -77.42499 to 82.171136; longitude ranges from -179.283333 to 178.827866. All coordinates are numeric and within geographic bounds. Locations include areas outside the United States. Decimal precision alone does not establish location accuracy.

## Duplicate Records

- 32,410 aviation rows contain 26,427 distinct event IDs.
- 4,763 event IDs occur more than once, accounting for 5,983 extra rows.
- 321 repeated IDs have rows that differ in at least one field.
- Across the entire payload, 5,700 rows are exact repeats of another row.

The payload retains these rows. A total of 48,592 would describe keeping one aviation row per event ID alongside all other categories, not the published payload. Removing rows by event ID requires deciding which differing records to retain.

## Storm Subcategories

| Subcategory | Records |
|-------------|---------|
| Tornado | 6,334 |
| Flash Flood | 2,358 |
| Thunderstorm Wind | 2,257 |
| Flood | 1,777 |
| Hail | 1,246 |
| Lightning | 574 |
| Heavy Rain | 99 |
| Marine Strong Wind | 43 |
| Debris Flow | 43 |
| Marine Thunderstorm Wind | 25 |

## Limits

These findings apply to the checked snapshot. On rebuilds, `create_disaster_mashup.py` calculates metadata from the output records; per-category field coverage reports the stored types and nonempty counts. Aviation dates can retain day precision, storm casualty fields can be numeric, and earthquake depths can be populated when supplied in the inputs. Stored dates alone do not establish source date precision.

The metadata describes the retained values, including mixed types and partial dates. The dataset is not a complete disaster census, and differences in source coverage prevent treating raw category counts as comparable measures of risk. The missing source snapshots prevent exact reconstruction and independent provenance checks. See the README for the documented input format and rebuild command.
