---
license: cc0-1.0
task_categories:
  - feature-extraction
  - time-series-forecasting
tags:
  - disasters
  - aviation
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
      num_examples: 45222
---

# US Disasters Mashup

I combine aviation accidents, severe storms, and earthquakes from three documented US government sources into one geocoded JSON file. The published payload contains **45,222 records**.

## Corrected December 27, 2026

Earlier copies had 54,575 records. If you use one, replace it.

- **Shipwrecks are gone (3,653 records).** They were credited to NOAA under CC0, but they came from OpenStreetMap, which uses a different license. Most of them weren't in the United States.
- **Exact repeats are gone (5,700 records).** 5,660 were aviation rows, 39 were storms, and one was an earthquake.

## What's In It

| Category | Records | Source | Date Range |
|----------|---------|--------|------------|
| Aviation Accidents | 26,750 | NTSB | 1974-2018, year only |
| Severe Storms | 14,731 | NOAA Storm Events | 1950-2025 |
| Earthquakes | 3,741 | USGS | 2000-2025 |

## Fields

Every record has core fields (category, latitude, longitude, name, date, subcategory). Additional fields depend on the category:

| Field | Coverage | Which Categories |
|-------|----------|-----------------|
| `category` | 100% | All |
| `latitude` / `longitude` | 100% | All |
| `name` | 100% | All; event description or location |
| `subcategory` | 100% | Tornado, Flash Flood, seismic, aviation, etc. |
| `date` | 100% | All; aviation dates are year-only |
| `aircraft_type` | 59% | Aviation only |
| `event_id` | 59% | Aviation only (NTSB event IDs) |
| `magnitude` | 24% | Storms (strings) + Earthquakes (numbers) |
| `fatalities` | 33% | Storms |
| `injuries` | 33% | Storms |
| `damage` | 32% | Storms (text format: "250K", "1.5M") |
| `state` | 33% | Storms |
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
- **Some aviation IDs repeat.** There are 26,750 aviation rows and 26,427 distinct event IDs. 321 IDs appear on more than one row, and those rows differ, so removing duplicates by ID can discard information.
- **Storm casualty fields are strings.** Convert `fatalities` and `injuries` to numbers before comparisons or totals. Storm `magnitude` is also a string or null.
- **Coverage is uneven.** These records are not a complete disaster census; category totals and date ranges do not establish changes in risk over time.
- **Coordinates extend beyond CONUS.** Some records are in Hawaii, Alaska, territories, or international waters. Expected for this data.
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

The JSON files are ordinary Git files as of December 27, 2026. Git LFS is no longer needed.

```bash
git clone https://github.com/data-poems/dataset-us-disasters.git
cd dataset-us-disasters
```

Loading JSON and rebuilding use Python 3's standard library. The notebook additionally requires Jupyter Notebook, pandas, and Matplotlib. No dependency versions are pinned in this repository. From the repository directory, with those packages already installed:

```bash
jupyter notebook demo_notebook.ipynb
```

The notebook converts casualty fields to numbers. Its timeline covers 1950 through 2025.

## Rebuild

The three source snapshots are **not included**. The original collection used the following JSON arrays, referenced from a `data_trove` upstream in repository history:

| Argument | Original snapshot path |
|----------|------------------------|
| `--aviation` | `strange-places-mysterious-phenomena/individual/aviation_accidents.json` |
| `--storms` | `standalone-datasets/noaa-significant-storms/noaa_significant_storms.json` |
| `--earthquakes` | `standalone-datasets/usgs-significant-earthquakes/usgs_significant_earthquakes.json` |

Obtain those snapshots from the original collection, or prepare compatible JSON arrays from the agency sources below. The repository has no downloader or pinned source checksums, so exact reproduction of the published payload requires the original snapshots. Raw agency exports may need conversion to this input format.

Each input must be an array of objects with `latitude`/`longitude` or `lat`/`lon`, and a string `date` or a `year`. Earthquake `date` also accepts Unix seconds, converted to an ISO date in UTC. Category fields read by the merger are:

- Aviation: `aircraft_make`, `aircraft_model`, `event_id`.
- Storms: `event_type`, `magnitude`, `fatalities`, `injuries`, `damage_property`, `state`.
- Earthquakes: `magnitude`, `depth`.

Optional names come from `name`, `title`, or `location`. Records without usable coordinates are skipped. String dates are truncated to ten characters, and year-only dates become `YYYY-01-01`. The merger drops rows that exactly repeat an earlier row, keeps repeated IDs whose rows differ, and does not coerce storm casualty fields.

For example, with compatible snapshots under `inputs/`:

```bash
python3 create_disaster_mashup.py --help
python3 create_disaster_mashup.py \
  --aviation inputs/aviation_accidents.json \
  --storms inputs/noaa_significant_storms.json \
  --earthquakes inputs/usgs_significant_earthquakes.json \
  --output rebuilt_disasters.json
```

This writes `rebuilt_disasters.json` and `rebuilt_disasters_metadata.json`. Without `--output`, the merger replaces `disasters_mashup.json` and `disasters_mashup_metadata.json` beside the script. All three paths are required. Missing files, invalid inputs, and sources with no usable records fail before output files are opened. `--metadata` can select a separate metadata path; output directories must already exist.

## Sources

The original collection identifies these public government sources; their live contents and the original snapshots have not been independently checked here:

- [NTSB Aviation Safety Data](https://www.ntsb.gov/safety/data)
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
  "description": "45,222 records from three documented government sources: NTSB aviation, NOAA storms, and USGS earthquakes. Aviation dates are year-only.",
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
  "keywords": ["disasters", "aviation accidents", "storms", "earthquakes", "geospatial", "united states"],
  "temporalCoverage": "1950/2025",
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
