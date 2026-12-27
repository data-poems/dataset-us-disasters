#!/usr/bin/env python3
"""
Disaster Mashup Dataset Creator

Combines multiple disaster data sources into a unified dataset:
- NTSB Aviation Accidents (26,750)
- NOAA Significant Storms (14,731)
- USGS Significant Earthquakes (3,741)

Rows that exactly repeat an earlier row are dropped.

All sources are PUBLIC DOMAIN (US Government data).
"""

import argparse
import json
from collections import Counter
from pathlib import Path
from datetime import date, datetime, timezone

CATEGORIES = {
    'aviation': 'aviation_accident',
    'storms': 'storm',
    'earthquakes': 'earthquake',
}

def normalize_record(record: dict, category: str) -> dict:
    """Normalize a record to the unified schema."""

    # Get latitude/longitude (different sources use different keys)
    lat = record.get('latitude') or record.get('lat')
    lon = record.get('longitude') or record.get('lon')

    # Convert to float if string
    try:
        lat = float(lat) if lat else None
        lon = float(lon) if lon else None
    except (ValueError, TypeError):
        lat = lon = None

    # Skip records without valid coordinates
    if lat is None or lon is None:
        return None

    # Get date
    date = record.get('date', '')
    if category == 'earthquake' and isinstance(date, (int, float)):
        date = datetime.fromtimestamp(date, tz=timezone.utc).date().isoformat()
    if not date:
        year = record.get('year')
        if year and str(year) != '0':
            date = f"{year}-01-01"

    # Get name/title
    name = (record.get('name') or
            record.get('title') or
            record.get('location') or
            'Unknown')

    # Build normalized record
    normalized = {
        'category': category,
        'latitude': round(lat, 6),
        'longitude': round(lon, 6),
        'name': name[:200] if name else 'Unknown',
        'date': date[:10] if date else None,
    }

    # Add category-specific fields
    if category == 'aviation_accident':
        normalized['subcategory'] = 'aviation'
        normalized['aircraft_type'] = record.get('aircraft_make', '') + ' ' + record.get('aircraft_model', '')
        normalized['event_id'] = record.get('event_id')

    elif category == 'storm':
        normalized['subcategory'] = record.get('event_type', 'storm')
        normalized['magnitude'] = record.get('magnitude')
        normalized['fatalities'] = record.get('fatalities')
        normalized['injuries'] = record.get('injuries')
        normalized['damage'] = record.get('damage_property')
        normalized['state'] = record.get('state')

    elif category == 'earthquake':
        normalized['subcategory'] = 'seismic'
        normalized['magnitude'] = record.get('magnitude')
        normalized['depth_km'] = record.get('depth')

    return normalized


def load_and_normalize(source_path: Path, category: str) -> list:
    """Load a source file and normalize all records."""
    with open(source_path, encoding='utf-8') as f:
        data = json.load(f)
    if not isinstance(data, list) or not all(isinstance(r, dict) for r in data):
        raise ValueError(f'{source_path}: expected a JSON array of objects')

    records = []
    for record in data:
        normalized = normalize_record(record, category)
        if normalized:
            records.append(normalized)

    return records


def drop_exact_repeats(records: list) -> list:
    """Keep the first of any rows that match in every field."""
    seen = set()
    kept = []
    for record in records:
        key = json.dumps(record, sort_keys=True)
        if key not in seen:
            seen.add(key)
            kept.append(record)
    return kept


def summarize_records(records: list) -> dict:
    """Describe stored values without coercing mixed or incomplete date formats."""
    iso_dates = []
    years = []
    for record in records:
        value = record.get('date')
        if not isinstance(value, str):
            continue
        try:
            if len(value) == 4 and value.isdigit():
                years.append(date(int(value), 1, 1).year)
            elif len(value) == 7 and value[4] == '-':
                years.append(date.fromisoformat(value + '-01').year)
            elif len(value) == 10:
                parsed_date = date.fromisoformat(value)
                if parsed_date.isoformat() != value:
                    continue
                iso_dates.append(value)
                years.append(parsed_date.year)
        except ValueError:
            pass

    fields = sorted({key for record in records for key in record})
    ids = [r['event_id'] for r in records if r.get('event_id')]
    id_counts = Counter(ids)
    return {
        'record_count': len(records),
        'iso_date_count': len(iso_dates),
        'iso_date_range': [min(iso_dates), max(iso_dates)] if iso_dates else None,
        'year_range': [min(years), max(years)] if years else None,
        'year_range_basis': 'Exact YYYY, valid YYYY-MM, or ISO YYYY-MM-DD values only',
        'unique_event_ids': len(id_counts),
        'repeated_event_ids': sum(count > 1 for count in id_counts.values()),
        'extra_event_id_records': len(ids) - len(id_counts),
        'field_coverage': {
            key: {
                'nonempty_count': sum(r.get(key) is not None and r.get(key) != '' for r in records),
                'types': dict(sorted(Counter(
                    type(r[key]).__name__ for r in records if key in r
                ).items())),
            } for key in fields
        },
    }


def build_metadata(records: list) -> dict:
    """Create metadata from the payload that is actually being written."""
    return {
        'dataset_name': 'US Disasters Mashup',
        'description': 'Aviation accidents, severe storms, and earthquakes',
        'license': 'CC0-1.0',
        'source': 'NTSB aviation, NOAA Storm Events, USGS earthquakes (as documented by the original collection)',
        **summarize_records(records),
        'categories': {
            category: summarize_records([r for r in records if r['category'] == category])
            for category in sorted({r['category'] for r in records})
        },
        'notes': [
            'Exact repeats are dropped; aviation event IDs can still repeat on rows that differ.',
            'Date ranges describe stored values, not source date precision.',
            'Per-category field coverage reports stored types and nonempty counts.',
            'Coordinates are not filtered to the United States.',
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for key in CATEGORIES:
        parser.add_argument(f'--{key}', type=Path, required=True, help='Source JSON array')
    parser.add_argument('--output', type=Path,
                        default=Path(__file__).parent / 'disasters_mashup.json')
    parser.add_argument('--metadata', type=Path,
                        help='Defaults to <output stem>_metadata.json beside the output')
    args = parser.parse_args(argv)
    sources = {key: getattr(args, key) for key in CATEGORIES}
    missing = [str(path) for path in sources.values() if not path.is_file()]
    if missing:
        parser.error('Missing input files: ' + ', '.join(missing))
    output_path = args.output
    meta_path = args.metadata or output_path.with_name(output_path.stem + '_metadata.json')
    input_paths = {p.resolve() for p in sources.values()}
    if output_path.resolve() in input_paths or meta_path.resolve() in input_paths:
        parser.error('Output paths must not overwrite inputs')
    if output_path.resolve() == meta_path.resolve():
        parser.error('Dataset and metadata output paths must differ')
    if not output_path.parent.is_dir() or not meta_path.parent.is_dir():
        parser.error('Output directories must already exist')

    print("=" * 60)
    print("DISASTER MASHUP DATASET CREATOR")
    print("=" * 60)

    all_records = []

    # Load each source
    for source_key, category in CATEGORIES.items():
        print(f"\nLoading {source_key}...")
        try:
            records = load_and_normalize(sources[source_key], category)
            if not records:
                raise ValueError(f'{source_key}: no records with usable coordinates')
        except (OSError, ValueError, TypeError, AttributeError, OverflowError) as exc:
            parser.error(str(exc))
        print(f"  Loaded {len(records):,} records")
        all_records.extend(records)

    loaded = len(all_records)
    all_records = drop_exact_repeats(all_records)
    print(f"\nDropped {loaded - len(all_records):,} exact repeats")

    print(f"\n{'='*60}")
    print(f"TOTAL RECORDS: {len(all_records):,}")

    # Count by category
    cat_counts = Counter(r['category'] for r in all_records)
    for cat, count in sorted(cat_counts.items()):
        print(f"  {cat}: {count:,}")

    # Validate and serialize everything before opening either output for writing.
    metadata = build_metadata(all_records)
    payload = json.dumps(all_records, ensure_ascii=False, allow_nan=False)
    metadata_payload = json.dumps(metadata, indent=2, allow_nan=False) + '\n'
    output_path.write_text(payload, encoding='utf-8')

    print(f"\nSaved to: {output_path}")
    print(f"File size: {output_path.stat().st_size / 1024 / 1024:.2f} MB")

    meta_path.write_text(metadata_payload, encoding='utf-8')

    print(f"Metadata saved to: {meta_path}")


if __name__ == '__main__':
    main()
