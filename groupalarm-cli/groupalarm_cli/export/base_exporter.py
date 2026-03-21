"""Base exporter class"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
import pandas as pd


class BaseExporter(ABC):
    """Abstract base class for export formats"""

    def __init__(self, output_dir: Optional[Path] = None):
        """
        Initialize exporter.
        
        Args:
            output_dir: Output directory for exports (defaults to current dir)
        """
        self.output_dir = Path(output_dir or ".")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def export(self, df: pd.DataFrame, filename: str) -> Path:
        """
        Export DataFrame to file.
        
        Args:
            df: DataFrame to export
            filename: Output filename (without extension)
            
        Returns:
            Path to created file
        """
        pass

    def get_output_path(self, filename: str, extension: str) -> Path:
        """
        Get full output path with extension.
        
        Args:
            filename: Base filename
            extension: File extension (with dot, e.g., '.csv')
            
        Returns:
            Full output path
        """
        if filename.endswith(extension):
            return self.output_dir / filename
        return self.output_dir / f"{filename}{extension}"
