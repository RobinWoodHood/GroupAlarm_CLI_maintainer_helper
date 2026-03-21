"""Tests for export modules"""

import pytest
import pandas as pd
from pathlib import Path
from groupalarm_cli.export import CSVExporter, JSONExporter, CSVImporter, JSONImporter


class TestCSVExporter:
    """Test CSV export functionality"""

    def test_export_to_csv(self, tmp_path, sample_users_df):
        """Test exporting DataFrame to CSV"""
        exporter = CSVExporter(tmp_path)
        result_path = exporter.export(sample_users_df, "test_users")
        
        assert result_path is not None
        assert result_path.exists()
        assert result_path.suffix == ".csv"
        assert "test_users" in str(result_path)

    def test_export_empty_dataframe(self, tmp_path):
        """Test exporting empty DataFrame"""
        exporter = CSVExporter(tmp_path)
        df_empty = pd.DataFrame()
        
        result = exporter.export(df_empty, "empty")
        assert result is None


class TestCSVImporter:
    """Test CSV import functionality"""

    def test_import_csv(self, tmp_path, sample_users_df):
        """Test importing CSV file"""
        # Create CSV file
        csv_file = tmp_path / "test.csv"
        sample_users_df.to_csv(csv_file, index=False, sep=";", encoding="utf-8-sig")
        
        # Import
        importer = CSVImporter()
        result_df = importer.read(csv_file)
        
        assert len(result_df) == len(sample_users_df)
        assert list(result_df.columns) == list(sample_users_df.columns)

    def test_import_missing_file(self, tmp_path):
        """Test importing non-existent file"""
        importer = CSVImporter()
        
        with pytest.raises(FileNotFoundError):
            importer.read(tmp_path / "nonexistent.csv")


class TestJSONExporter:
    """Test JSON export functionality"""

    def test_export_to_json(self, tmp_path, sample_users_df):
        """Test exporting DataFrame to JSON"""
        exporter = JSONExporter(tmp_path)
        result_path = exporter.export(sample_users_df, "test_users")
        
        assert result_path is not None
        assert result_path.exists()
        assert result_path.suffix == ".json"

    def test_export_empty_dataframe(self, tmp_path):
        """Test exporting empty DataFrame to JSON"""
        exporter = JSONExporter(tmp_path)
        df_empty = pd.DataFrame()
        
        result = exporter.export(df_empty, "empty")
        assert result is None


class TestJSONImporter:
    """Test JSON import functionality"""

    def test_import_json(self, tmp_path, sample_users_df):
        """Test importing JSON file"""
        # Create JSON file
        json_file = tmp_path / "test.json"
        sample_users_df.to_json(json_file, orient="records")
        
        # Import
        importer = JSONImporter()
        result_df = importer.read(json_file, orient="records")
        
        assert len(result_df) == len(sample_users_df)

    def test_import_invalid_json(self, tmp_path):
        """Test importing invalid JSON file"""
        # Create invalid JSON file
        json_file = tmp_path / "invalid.json"
        json_file.write_text("{ invalid json }")
        
        importer = JSONImporter()
        
        with pytest.raises(Exception):  # JSONDecodeError
            importer.read(json_file)

    def test_import_missing_file(self, tmp_path):
        """Test importing non-existent file"""
        importer = JSONImporter()
        
        with pytest.raises(FileNotFoundError):
            importer.read(tmp_path / "nonexistent.json")
