"""CSV exporter implementation"""

import logging
from pathlib import Path
from typing import Optional
import pandas as pd

from groupalarm_cli.export.base_exporter import BaseExporter
from groupalarm_cli.config.constants import CSV_SEPARATOR, CSV_ENCODING


class CSVExporter(BaseExporter):
    """CSV export implementation"""

    def __init__(self, output_dir: Optional[Path] = None):
        """Initialize CSV exporter"""
        super().__init__(output_dir)
        self._logger = logging.getLogger(__name__)

    def export(self, df: pd.DataFrame, filename: str) -> Path:
        """
        Export DataFrame to CSV.
        
        Args:
            df: DataFrame to export
            filename: Output filename (without extension)
            
        Returns:
            Path to created file
        """
        if df.empty:
            self._logger.warning(f"DataFrame is empty, skipping CSV export")
            return None
        
        output_path = self.get_output_path(filename, ".csv")
        
        try:
            df.to_csv(
                output_path,
                index=False,
                sep=CSV_SEPARATOR,
                encoding=CSV_ENCODING,
            )
            
            self._logger.info(f"Exported {len(df)} rows to {output_path}")
            return output_path
            
        except Exception as e:
            self._logger.error(f"Failed to export CSV: {str(e)}")
            raise


class CSVImporter:
    """Import data from CSV files"""

    @staticmethod
    def read(filepath: Path, encoding: str = CSV_ENCODING) -> pd.DataFrame:
        """
        Read CSV file.
        
        Args:
            filepath: Path to CSV file
            encoding: File encoding
            
        Returns:
            DataFrame with CSV data
        """
        logger = logging.getLogger(__name__)
        
        try:
            df = pd.read_csv(
                filepath,
                sep=CSV_SEPARATOR,
                encoding=encoding,
                dtype=str,
            )
            
            logger.info(f"Imported {len(df)} rows from {filepath}")
            return df
            
        except FileNotFoundError:
            logger.error(f"File not found: {filepath}")
            raise
        except Exception as e:
            logger.error(f"Failed to import CSV: {str(e)}")
            raise
