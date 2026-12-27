import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from create_disaster_mashup import main, summarize_records


class MergerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.output = self.root / 'result.json'
        self.metadata = self.root / 'result_metadata.json'
        self.output.write_text('existing dataset')
        self.metadata.write_text('existing metadata')
        self.inputs = {}
        for key in ('aviation', 'storms', 'earthquakes'):
            path = self.root / f'{key}.json'
            path.write_text(json.dumps([{'latitude': 30, 'longitude': -80,
                                         'date': '2025-01-02', 'name': key}]))
            self.inputs[key] = path

    def args(self):
        return [value for key, path in self.inputs.items()
                for value in (f'--{key}', str(path))] + ['--output', str(self.output)]

    def run_merger(self, args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return main(args)

    def assert_rejected_without_writes(self, args):
        with self.assertRaises(SystemExit) as result:
            self.run_merger(args)
        self.assertEqual(result.exception.code, 2)
        self.assertEqual(self.output.read_text(), 'existing dataset')
        self.assertEqual(self.metadata.read_text(), 'existing metadata')

    def test_required_paths_prevent_default_overwrite(self):
        self.assert_rejected_without_writes([])

    def test_missing_last_input_preserves_both_outputs(self):
        self.inputs['earthquakes'].unlink()
        self.assert_rejected_without_writes(self.args())

    def test_malformed_last_input_preserves_both_outputs(self):
        for contents in ('{', '{}', '[1]'):
            with self.subTest(contents=contents):
                self.inputs['earthquakes'].write_text(contents)
                self.assert_rejected_without_writes(self.args())

    def test_empty_or_unusable_last_input_preserves_both_outputs(self):
        for contents in ('[]', '[{"name": "no coordinates"}]'):
            with self.subTest(contents=contents):
                self.inputs['earthquakes'].write_text(contents)
                self.assert_rejected_without_writes(self.args())

    def test_output_cannot_overwrite_input(self):
        before = self.inputs['aviation'].read_bytes()
        self.assert_rejected_without_writes(self.args() + ['--output', str(self.inputs['aviation'])])
        self.assertEqual(self.inputs['aviation'].read_bytes(), before)

    def test_output_and_metadata_must_differ(self):
        self.assert_rejected_without_writes(self.args() + ['--metadata', str(self.output)])

    def test_configurable_inputs_and_metadata_match_retained_rows(self):
        self.inputs['aviation'].write_text(json.dumps([
            {'latitude': 30, 'longitude': -80, 'year': 2012, 'event_id': 'test'},
            {'latitude': 31, 'longitude': -80, 'year': 2012, 'event_id': 'test'},
            {'latitude': 31, 'longitude': -80, 'year': 2012, 'event_id': 'test'},
        ]))
        self.inputs['earthquakes'].write_text(json.dumps([
            {'latitude': 30, 'longitude': -80, 'date': 0, 'magnitude': 4.5},
        ]))
        self.run_merger(self.args())
        rows = json.loads(self.output.read_text())
        metadata = json.loads(self.metadata.read_text())
        self.assertEqual(len(rows), 4)
        self.assertEqual(metadata['record_count'], 4)
        self.assertEqual(metadata['extra_event_id_records'], 1)
        self.assertEqual(metadata['categories']['aviation_accident']['record_count'], 2)
        self.assertEqual(metadata['categories']['aviation_accident']['year_range'], [2012, 2012])
        quake = next(r for r in rows if r['category'] == 'earthquake')
        self.assertEqual(quake['date'], '1970-01-01')
        self.assertEqual(metadata['categories']['earthquake']['iso_date_range'],
                         ['1970-01-01', '1970-01-01'])

    def test_date_statistics_exclude_truncated_or_invalid_dates(self):
        stats = summarize_records([
            {'date': value} for value in (
                '20030531T2', '1944-02-30', '~1700', None,
                '2000-01-01', '1994-06', '1435',
            )
        ])
        self.assertEqual(stats['iso_date_count'], 1)
        self.assertEqual(stats['iso_date_range'], ['2000-01-01', '2000-01-01'])
        self.assertEqual(stats['year_range'], [1435, 2000])

    def test_rebuilt_metadata_does_not_assume_published_snapshot_values(self):
        self.inputs['aviation'].write_text(json.dumps([
            {'latitude': 30, 'longitude': -80, 'date': '2025-05-20'},
        ]))
        self.inputs['storms'].write_text(json.dumps([
            {'latitude': 30, 'longitude': -80, 'date': '2025-05-20',
             'fatalities': 2, 'injuries': 3, 'magnitude': 4.5},
        ]))
        self.inputs['earthquakes'].write_text(json.dumps([
            {'latitude': 30, 'longitude': -80, 'date': '2025-05', 'depth': 12},
        ]))
        self.run_merger(self.args())
        rows = json.loads(self.output.read_text())
        metadata = json.loads(self.metadata.read_text())
        aviation = next(r for r in rows if r['category'] == 'aviation_accident')
        self.assertEqual(aviation['date'], '2025-05-20')
        self.assertEqual(metadata['categories']['aviation_accident']['iso_date_range'],
                         ['2025-05-20', '2025-05-20'])
        storm = next(r for r in rows if r['category'] == 'storm')
        for field, value in (('fatalities', 2), ('injuries', 3), ('magnitude', 4.5)):
            self.assertEqual(storm[field], value)
            coverage = metadata['categories']['storm']['field_coverage'][field]
            self.assertEqual(coverage['types'], {type(value).__name__: 1})
        self.assertEqual(metadata['categories']['earthquake']['iso_date_count'], 0)
        self.assertEqual(metadata['categories']['earthquake']['field_coverage']
                         ['depth_km']['nonempty_count'], 1)
        notes = ' '.join(metadata['notes'])
        for snapshot_claim in ('year-only', 'stored as strings', 'unpopulated',
                               'Earthquake dates are ISO strings'):
            self.assertNotIn(snapshot_claim, notes)


if __name__ == '__main__':
    unittest.main()
