---
license: cc0-1.0
task_categories:
  - feature-extraction
  - time-series-forecasting
tags:
  - disasters
  - aviation
  - maritime
  - weather
  - seismic
  - geospatial
  - united-states
  - safety
size_categories:
  - 10K<n<100K
dataset_info:
  splits:
    - name: train
      num_examples: 54575
---

# US Disasters Mashup

I combine aviation accidents, shipwrecks, severe storms, and earthquakes from four documented US government sources into one geocoded JSON file. The published payload contains **54,575 records**, including repeated aviation event IDs.

## What's In It

| Category | Records | Source | Date Range |
|----------|---------|--------|------------|
| Aviation Accidents | 32,410 | NTSB | 1974-2018 |
| Severe Storms | 14,770 | NOAA Storm Events | 1950-2025 |
| Earthquakes | 3,742 | USGS | 2000-2025 |
| Shipwrecks | 3,653 | NOAA AWOIS | 1435-2025 in unambiguous year-bearing values; many dates missing or truncated |

## Fields

Every record has core fields (category, latitude, longitude, name, date, subcategory). Additional fields depend on the category:

| Field | Coverage | Which Categories |
|-------|----------|-----------------|
| `category` | 100% | All |
| `latitude` / `longitude` | 100% | All |
| `name` | 100% | All; event description or location |
| `subcategory` | 100% | Tornado, Flash Flood, seismic, maritime, aviation, etc. |
| `date` | 94.3% | Includes mixed and partial shipwreck dates |
| `aircraft_type` | 59% | Aviation only |
| `event_id` | 59% | Aviation only (NTSB event IDs) |
| `magnitude` | 20% | Storms (strings) + Earthquakes (numbers) |
| `fatalities` | 27% | Storms |
| `injuries` | 27% | Storms |
| `damage` | 26% | Storms (text format: "250K", "1.5M") |
| `state` | 27% | Storms |
| `vessel_type` | 0.6% | Shipwrecks (sparse) |
| `cargo` | <0.1% | Shipwrecks (sparse) |
| `depth_km` | 0% | Earthquakes (all null) |

### Example Records

**Storm:**
```json
{
  "category": "storm",
  "latitude": 34.88,
  "longitude": -99.28,
  "name": "Tornado in OKLAHOMA, KIOWA",
  "date": "1950-04-28",
  "subcategory": "Tornado",
  "magnitude": "0",
  "fatalities": "1",
  "injuries": "1",
  "damage": "250K",
  "state": "OKLAHOMA"
}
```

**Aviation:**
```json
{
  "category": "aviation_accident",
  "latitude": 20.000833,
  "longitude": -155.6675,
  "name": "Aviation Accident - SCHLEICHER ASH25M",
  "date": "2012-01-01",
  "subcategory": "aviation",
  "aircraft_type": "SCHLEICHER ASH25M",
  "event_id": "20121010X84549"
}
```

## Known Quirks

A few things worth knowing if you're working with this data:

- **Aviation dates are year-only.** Aviation records show `YYYY-01-01`. Some event IDs contain a different date-like prefix, which is not verified here as the accident date.
- **Earthquake dates are ISO format** (`YYYY-MM-DD`), converted from Unix timestamps.
- **Aviation records retain repeated IDs.** There are 32,410 aviation rows and 26,427 distinct event IDs: 5,983 extra rows across 4,763 repeated IDs. Rows differ for 321 of those IDs, so removing duplicates by ID can discard information.
- **Storm casualty fields are strings.** Convert `fatalities` and `injuries` to numbers before comparisons or totals. Storm `magnitude` is also a string or null.
- **Shipwreck dates vary.** Only 519 of 3,653 are nonempty, and these include partial, approximate, and truncated text.
- **Coverage is uneven.** These records are not a complete disaster census; category totals and date ranges do not establish changes in risk over time.
- **Coordinates extend beyond CONUS.** Some records are in Hawaii, Alaska, territories, or international waters. Expected for aviation and maritime data.
- **`depth_km` is always null.** The field exists in the schema but was never populated.

## Loading

```python
import json

with open("disasters_mashup.json") as f:
    disasters = json.load(f)

# Filter by category
storms = [d for d in disasters if d["category"] == "storm"]
aviation = [d for d in disasters if d["category"] == "aviation_accident"]

# Casualties are strings in the JSON
storm_fatalities = sum(int(d["fatalities"]) for d in storms)
```

## Retrieve and Explore

The JSON files are stored with Git LFS. A clone without LFS objects contains pointer files rather than usable data. With Git and Git LFS installed:

```bash
git clone https://github.com/data-poems/dataset-us-disasters.git
cd dataset-us-disasters
git lfs install --local
git lfs pull
```

Loading JSON and rebuilding use Python 3's standard library. The notebook additionally requires Jupyter Notebook, pandas, and Matplotlib. No dependency versions are pinned in this repository. From the repository directory, with those packages already installed:

```bash
jupyter notebook demo_notebook.ipynb
```

The notebook converts casualty fields to numbers. Its timeline uses parseable dates from 1950 through 2025; mixed or truncated shipwreck dates may be excluded.

## Rebuild

The four source snapshots are **not included**. The original collection used the following JSON arrays, referenced from a `data_trove` upstream in repository history:

| Argument | Original snapshot path |
|----------|------------------------|
| `--aviation` | `strange-places-mysterious-phenomena/individual/aviation_accidents.json` |
| `--shipwrecks` | `strange-places-mysterious-phenomena/individual_complete/noaa_shipwrecks.json` |
| `--storms` | `standalone-datasets/noaa-significant-storms/noaa_significant_storms.json` |
| `--earthquakes` | `standalone-datasets/usgs-significant-earthquakes/usgs_significant_earthquakes.json` |

Obtain those snapshots from the original collection, or prepare compatible JSON arrays from the agency sources below. The repository has no downloader or pinned source checksums, so exact reproduction of the published payload requires the original snapshots. Raw agency exports may need conversion to this input format.

Each input must be an array of objects with `latitude`/`longitude` or `lat`/`lon`, and a string `date` or a `year`. Earthquake `date` also accepts Unix seconds, converted to an ISO date in UTC. Category fields read by the merger are:

- Aviation: `aircraft_make`, `aircraft_model`, `event_id`.
- Shipwrecks: `vessel_type`, `cargo`.
- Storms: `event_type`, `magnitude`, `fatalities`, `injuries`, `damage_property`, `state`.
- Earthquakes: `magnitude`, `depth`.

Optional names come from `name`, `title`, or `location`. Records without usable coordinates are skipped. String dates are truncated to ten characters, and year-only dates become `YYYY-01-01`. The merger retains repeated IDs and does not coerce storm casualty fields.

For example, with compatible snapshots under `inputs/`:

```bash
python3 create_disaster_mashup.py --help
python3 create_disaster_mashup.py \
  --aviation inputs/aviation_accidents.json \
  --shipwrecks inputs/noaa_shipwrecks.json \
  --storms inputs/noaa_significant_storms.json \
  --earthquakes inputs/usgs_significant_earthquakes.json \
  --output rebuilt_disasters.json
```

This writes `rebuilt_disasters.json` and `rebuilt_disasters_metadata.json`. Without `--output`, the merger replaces `disasters_mashup.json` and `disasters_mashup_metadata.json` beside the script. All four paths are required. Missing files, invalid inputs, and sources with no usable records fail before output files are opened. `--metadata` can select a separate metadata path; output directories must already exist.

## Sources

The original collection identifies these public government sources; their live contents and the original snapshots have not been independently checked here:

- [NTSB Aviation Safety Data](https://www.ntsb.gov/safety/data)
- [NOAA AWOIS Wrecks & Obstructions](https://www.nauticalcharts.noaa.gov/data/wrecks-and-obstructions.html)
- [NOAA Storm Events Database](https://www.ncdc.noaa.gov/stormevents/)
- [USGS Earthquake Hazards](https://earthquake.usgs.gov/)

The metadata files describe the retained payload, including field types, nonempty counts, and date ranges. [Data validation report](docs/DATA_VALIDATION_REPORT.md) has the local findings and limits.

## Where to Get It

- **GitHub**: [data-poems/dataset-us-disasters](https://github.com/data-poems/dataset-us-disasters)
- **Hugging Face**: [lukeslp/us-disasters-mashup](https://huggingface.co/datasets/lukeslp/us-disasters-mashup)
- **Kaggle**: [lucassteuber/us-disasters-mashup](https://www.kaggle.com/datasets/lucassteuber/us-disasters-mashup)
- **Demo Notebook**: [demo_notebook.ipynb](demo_notebook.ipynb)

## License

[CC0 1.0 Universal](LICENSE.md) (Public Domain Dedication).

## Citation

```bibtex
@dataset{steuber2026disasters,
  title={US Disasters Mashup},
  author={Steuber, Luke},
  year={2026},
  publisher={GitHub/HuggingFace/Kaggle},
  url={https://github.com/data-poems/dataset-us-disasters}
}
```

## Structured Data (JSON-LD)

```json
{
  "@context": "https://schema.org",
  "@type": "Dataset",
  "name": "US Disasters Mashup",
  "description": "54,575 records from four documented government sources: NTSB aviation, NOAA shipwrecks and storms, and USGS earthquakes. Includes repeated aviation IDs and mixed shipwreck dates.",
  "url": "https://github.com/data-poems/dataset-us-disasters",
  "sameAs": [
    "https://huggingface.co/datasets/lukeslp/us-disasters-mashup",
    "https://www.kaggle.com/datasets/lucassteuber/us-disasters-mashup"
  ],
  "license": "https://creativecommons.org/publicdomain/zero/1.0/",
  "creator": {
    "@type": "Person",
    "name": "Luke Steuber",
    "url": "https://lukesteuber.com"
  },
  "keywords": ["disasters", "aviation accidents", "shipwrecks", "storms", "earthquakes", "geospatial", "united states"],
  "temporalCoverage": "1435/2025",
  "spatialCoverage": {
    "@type": "Place",
    "name": "United States and locations beyond its borders"
  },
  "distribution": [
    {
      "@type": "DataDownload",
      "encodingFormat": "application/json",
      "contentUrl": "https://github.com/data-poems/dataset-us-disasters"
    }
  ]
}
```
