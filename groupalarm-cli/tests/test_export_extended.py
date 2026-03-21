"""Extended tests for export modules (JSON units, CSV round-trips)"""

import json
import pytest
import pandas as pd
from pathlib import Path

from groupalarm_cli.export import (
    CSVExporter,
    CSVImporter,
    JSONExporter,
    JSONImporter,
    BaseExporter,
)


class TestBaseExporter:
    """Test BaseExporter utility methods"""

    def test_output_dir_created(self, tmp_path):
        out = tmp_path / "new_dir"
        assert not out.exists()

        class ConcreteExporter(BaseExporter):
            def export(self, df, filename):
                pass

        exporter = ConcreteExporter(out)
        assert out.exists()

    def test_get_output_path_adds_extension(self, tmp_path):
        class ConcreteExporter(BaseExporter):
            def export(self, df, filename):
                pass

        exporter = ConcreteExporter(tmp_path)
        path = exporter.get_output_path("test", ".csv")
        assert str(path).endswith("test.csv")

    def test_get_output_path_no_double_extension(self, tmp_path):
        class ConcreteExporter(BaseExporter):
            def export(self, df, filename):
                pass

        exporter = ConcreteExporter(tmp_path)
        path = exporter.get_output_path("test.csv", ".csv")
        assert str(path).endswith("test.csv")
        assert not str(path).endswith("test.csv.csv")


class TestCSVRoundTrip:
    """Test CSV export -> import round-trip"""

    def test_round_trip_preserves_data(self, tmp_path):
        df = pd.DataFrame({
            "id": [1, 2],
            "name": ["Alice", "Bob"],
            "value": ["100", "200"],
        })
        exporter = CSVExporter(tmp_path)
        path = exporter.export(df, "roundtrip")
        assert path.exists()

        imported = CSVImporter.read(path)
        assert len(imported) == 2
        assert list(imported.columns) == ["id", "name", "value"]

    def test_csv_with_special_chars(self, tmp_path):
        df = pd.DataFrame({
            "name": ["Müller", "Größe"],
            "desc": ["Ärzte & Co.", "Über"],
        })
        exporter = CSVExporter(tmp_path)
        path = exporter.export(df, "special")

        imported = CSVImporter.read(path)
        assert imported.iloc[0]["name"] == "Müller"
        assert imported.iloc[1]["desc"] == "Über"


class TestJSONExporterUnits:
    """Test JSONExporter.export_units"""

    def test_export_units_basic(self, tmp_path):
        df = pd.DataFrame({
            "id": [1],
            "name": ["Unit A"],
            "shortname": ["UA"],
            "description": ["Desc"],
            "categoryID": [5],
            "isLocked": [False],
            "unitParts": [[{"labelName": "Admin", "amount": 3}]],
        })
        exporter = JSONExporter(tmp_path)
        path = exporter.export_units(df)
        assert path.exists()

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert len(data) == 1
        assert data[0]["name"] == "Unit A"
        assert data[0]["unitParts"][0]["labelName"] == "Admin"
        assert data[0]["unitParts"][0]["amount"] == 3

    def test_export_units_empty_df(self, tmp_path):
        exporter = JSONExporter(tmp_path)
        result = exporter.export_units(pd.DataFrame())
        assert result is None

    def test_export_units_json_string_parts(self, tmp_path):
        df = pd.DataFrame({
            "id": [1],
            "name": ["Unit A"],
            "shortname": [None],
            "description": [None],
            "categoryID": [None],
            "isLocked": [None],
            "unitParts": [json.dumps([{"labelName": "User", "amount": 2}])],
        })
        exporter = JSONExporter(tmp_path)
        path = exporter.export_units(df)

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data[0]["unitParts"][0]["labelName"] == "User"

    def test_export_units_nan_parts(self, tmp_path):
        df = pd.DataFrame({
            "id": [1],
            "name": ["Unit A"],
            "shortname": [None],
            "description": [None],
            "categoryID": [None],
            "isLocked": [None],
            "unitParts": [float("nan")],
        })
        exporter = JSONExporter(tmp_path)
        path = exporter.export_units(df)

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data[0]["unitParts"] == []


class TestJSONImporterUnits:
    """Test JSONImporter.read_units"""

    def test_read_units_basic(self, tmp_path):
        units_data = [
            {
                "id": 1,
                "name": "Unit A",
                "unitParts": [{"labelName": "Admin", "amount": 3}],
            },
        ]
        path = tmp_path / "units.json"
        with open(path, "w") as f:
            json.dump(units_data, f)

        df = JSONImporter.read_units(path)
        assert len(df) == 1
        assert df.iloc[0]["name"] == "Unit A"
        # unitParts should be a JSON string
        parts = json.loads(df.iloc[0]["unitParts"])
        assert parts[0]["labelName"] == "Admin"

    def test_read_units_invalid_format(self, tmp_path):
        path = tmp_path / "bad.json"
        with open(path, "w") as f:
            json.dump({"not": "a list"}, f)

        with pytest.raises(ValueError, match="list"):
            JSONImporter.read_units(path)

    def test_read_units_missing_file(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            JSONImporter.read_units(tmp_path / "missing.json")

    def test_read_units_invalid_json(self, tmp_path):
        path = tmp_path / "broken.json"
        path.write_text("not json at all {{{")

        with pytest.raises(json.JSONDecodeError):
            JSONImporter.read_units(path)


class TestJSONRoundTrip:
    """Test JSON export -> import round-trip"""

    def test_units_round_trip(self, tmp_path):
        # Export
        df = pd.DataFrame({
            "id": [1, 2],
            "name": ["Unit A", "Unit B"],
            "shortname": ["UA", "UB"],
            "description": ["First", "Second"],
            "categoryID": [1, 2],
            "isLocked": [False, True],
            "unitParts": [
                [{"labelName": "Admin", "amount": 3}],
                [{"labelName": "User", "amount": 1}, {"labelName": "Guest", "amount": 2}],
            ],
        })
        exporter = JSONExporter(tmp_path)
        path = exporter.export_units(df, "test_units")

        # Re-import
        imported = JSONImporter.read_units(path)
        assert len(imported) == 2

        parts_0 = json.loads(imported.iloc[0]["unitParts"])
        assert parts_0[0]["labelName"] == "Admin"

        parts_1 = json.loads(imported.iloc[1]["unitParts"])
        assert len(parts_1) == 2
