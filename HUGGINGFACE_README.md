---
license: cc0-1.0
task_categories:
  - feature-extraction
language:
  - en
tags:
  - disasters
  - aviation
  - storms
  - earthquakes
  - geospatial
  - united-states
  - safety
  - natural-disasters
  - accidents
pretty_name: US Disasters Mashup
size_categories:
  - 10K<n<100K
---

# US Disasters Mashup

45,222 records: plane crashes, severe storms, earthquakes

I combine NTSB aviation accidents, NOAA severe storms, and USGS earthquakes into one geocoded JSON file. The source agencies are identified by the original collection.

## Corrected December 27, 2026

Earlier copies had 54,575 records. If you use one, replace it.

- **Shipwrecks are gone (3,653 records).** They were credited to NOAA under CC0, but they came from OpenStreetMap, which uses a different license. Most of them weren't in the United States.
- **Exact repeats are gone (5,700 records).** 5,660 were aviation rows, 39 were storms, and one was an earthquake.

## Dataset Structure

The 45,222 rows comprise 26,750 aviation records, 14,731 storms, and 3,741 earthquakes. 321 aviation event IDs appear on more than one row, and those rows differ. Aviation dates have year-only precision (1974-2018); storms span 1950-2025 and earthquakes span 2000-2025. Storm casualties and magnitudes are strings; earthquake magnitudes are numbers. Earthquake depth is always null. Coverage includes locations outside the United States.

See [the README](https://github.com/data-poems/dataset-us-disasters#retrieve-and-explore) for retrieval, notebook requirements, source acquisition, and rebuilding. The three merger inputs are not included.

## Usage

```python
from datasets import load_dataset

# Load the dataset
dataset = load_dataset("lukeslp/us-disasters-mashup")

# Or load from local files
import json
with open('disasters_mashup.json') as f:
    data = json.load(f)

storm_fatalities = sum(
    int(row["fatalities"]) for row in data if row["category"] == "storm"
)
```

## Citation

```bibtex
@dataset{us_disasters_mashup_2026,
  title = {US Disasters Mashup},
  author = {Steuber, Luke},
  year = {2026},
  url = {https://huggingface.co/datasets/lukeslp/us-disasters-mashup}
}
```


## Distribution

- **GitHub**: [data-poems/dataset-us-disasters](https://github.com/data-poems/dataset-us-disasters)
- **Kaggle**: [lucassteuber/us-disasters-mashup](https://www.kaggle.com/datasets/lucassteuber/us-disasters-mashup)

## License

CC0-1.0
