from pathlib import Path
from typing import Optional
import pandas as pd

from src.extract.base_extractor import BaseExtractor

class CSVExtractor(BaseExtractor):
    def __init__(
            self,
            file_path: Path,
            output_dir: Path,
            date_cols: Optional[list[str]] = None,
            dtype_maps: Optional[dict[str, str]] = None,
            partition_date_col: Optional[str] = None,
    )-> None:
        super().__init__(output_dir=output_dir, source_system="olist_csv")
        self.file_path = file_path
        self.date_cols = date_cols or []
        self.dtype_map = dtype_maps or {}
        self.partition_date_col = partition_date_col

    def extract(self) -> pd.DataFrame:
        if not self.file_path.exists():
            raise FileNotFoundError(f"Missing CSV file: {self.file_path}")
        self.logger.info("Reading CSV: %s", self.file_path.name)
        df = pd.read_csv(
            self.file_path,
            dtype = self.dtype_map,
            low_memory = False,
        )
        df.columns = [col.strip() for col in df.columns]

        for col in self.date_cols:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors = "coerce")
        if self.partition_date_col and self.partition_date_col in df.columns:
            df["order_year"] = (
                df[self.partition_date_col].dt.year.fillna(0).astype(int).astype(str)
            )
        return df