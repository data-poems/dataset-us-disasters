---
license: cc0-1.0
task_categories:
  - feature-extraction
language:
  - en
tags:
  - disasters
  - aviation
  - shipwrecks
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

54,575 records: plane crashes, shipwrecks, severe storms, earthquakes

I combine NTSB aviation accidents, NOAA shipwrecks, NOAA severe storms, and USGS earthquakes into one geocoded JSON file. The payload retains 5,983 extra aviation rows with repeated event IDs, including IDs with differing rows. The source agencies are identified by the original collection.

## Dataset Structure

The 54,575 rows comprise 32,410 aviation records, 14,770 storms, 3,742 earthquakes, and 3,653 shipwrecks. Aviation dates have year-only precision (1974-2018); storms span 1950-2025 and earthquakes span 2000-2025. Shipwreck dates include missing, partial, and truncated text. Storm casualties and magnitudes are strings; earthquake magnitudes are numbers. Earthquake depth is always null. Coverage includes locations outside the United States.

See [the README](https://github.com/data-poems/dataset-us-disasters#retrieve-and-explore) for Git LFS retrieval, notebook requirements, source acquisition, and rebuilding. The four merger inputs are not included.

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
