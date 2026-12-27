# Data Validation Report: US Disasters Mashup

**Checked locally**: 2026-12-27

**Dataset**: `disasters_mashup.json`, 11,036,528 bytes, 45,222 records

**SHA-256**: `8d841490ebc4ef50b60534d928945c4ada17d4545bbb6931b726f9cce3b96f8b`

I checked the retained JSON payload offline. These findings describe its contents; they do not independently establish source authenticity, geographic accuracy, or completeness. The original collection identifies three government sources. No source snapshots are included for comparison.

## Dataset Composition and Dates

| Category | Records | Share | Date coverage |
|----------|---------|-------|---------------|
| Aviation accidents | 26,750 | 59.2% | 1974-01-01 through 2018-01-01; year-only precision |
| Severe storms | 14,731 | 32.6% | 1950-01-03 through 2025-10-30 |
| Earthquakes | 3,741 | 8.3% | 2000-01-01 through 2025-12-21 |

All earthquake dates are already ISO `YYYY-MM-DD` strings, rather than Unix timestamps. All storm and aviation dates are also valid ISO strings. The January 1 aviation dates represent years; date-like prefixes in event IDs have not been verified as accident dates.

## Field Coverage and Types

Nonempty means present, non-null, and not an empty string. A string `"0"` counts as populated. Category-specific fields are absent from other categories.

| Field | Nonempty records | Coverage | Stored types |
|-------|------------------|----------|--------------|
| category, latitude, longitude, name, subcategory | 45,222 each | 100% | Strings, except numeric coordinates |
| date | 45,222 | 100% | String |
| aircraft_type, event_id | 26,750 each | 59.2% | String |
| magnitude | 10,832 | 24.0% | Storms: string or null; earthquakes: number |
| fatalities, injuries, state | 14,731 each | 32.6% | String |
| damage | 14,364 | 31.8% | String, including values such as `250K` |
| depth_km | 0 | 0% | Null |

Storm fatalities total 10,162 and injuries total 92,806 after conversion to integers. These totals apply only to storms. Aviation casualty fields are absent. The notebook converts both casualty columns before numeric comparisons and sums.

Latitude ranges from -14.3236 to 71.474444; longitude ranges from -178.676111 to 171.4689. All coordinates are numeric and within geographic bounds. Locations include areas outside the United States. Decimal precision alone does not establish location accuracy.

## Duplicate Records

- No row is an exact repeat of another.
- 26,750 aviation rows contain 26,427 distinct event IDs.
- 321 event IDs occur more than once, accounting for 323 extra rows. Those rows differ in at least one field, so removing rows by event ID requires deciding which to retain.

## Changes on December 27, 2026

The previous payload had 54,575 rows. This one removes 3,653 shipwrecks and 5,700 exact repeats (5,660 aviation, 39 storms, 1 earthquake). The shipwrecks were labeled as NOAA AWOIS records under CC0. The same 3,653 records name OpenStreetMap as their source in the Strange Places collection, and most lie outside the United States.

## Storm Subcategories

| Subcategory | Records |
|-------------|---------|
| Tornado | 6,320 |
| Flash Flood | 2,355 |
| Thunderstorm Wind | 2,252 |
| Flood | 1,774 |
| Hail | 1,232 |
| Lightning | 574 |
| Heavy Rain | 99 |
| Marine Strong Wind | 43 |
| Debris Flow | 43 |
| Marine Thunderstorm Wind | 25 |

## Limits

These findings apply to the checked snapshot. On rebuilds, `create_disaster_mashup.py` calculates metadata from the output records; per-category field coverage reports the stored types and nonempty counts. Aviation dates can retain day precision, storm casualty fields can be numeric, and earthquake depths can be populated when supplied in the inputs. Stored dates alone do not establish source date precision.

The metadata describes the retained values, including mixed types. The dataset is not a complete disaster census, and differences in source coverage prevent treating raw category counts as comparable measures of risk. The missing source snapshots prevent exact reconstruction and independent provenance checks. See the README for the documented input format and rebuild command.
