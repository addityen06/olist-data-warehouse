from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from src.utils.logger import get_logger

class BaseExtractor(ABC):
    def __init__(self, output_dir: Path, source_system: str) -> None:
        self.output_dir = output_dir
        self.source_system = source_system
        self.logger = get_logger(self.__class__.__name__)
    @abstractmethod
    def extract(self) -> pd.DataFrame:
        pass

    def save_parquet(
            self,
            df: pd.DataFrame,
            dataset_name: str,
            partition_cols: Optional[list[str]] = None,
    ) -> Path:
        df_out = df.copy()
        df_out["_extracted_at"] = pd.Timestamp.now(tz="UTC")
        df_out["_source_system"] = self.source_system

        dataset_dir = self.output_dir / dataset_name
        dataset_dir.mkdir(parents=True, exist_ok=True)

        table = pa.Table.from_pandas(df_out, preserve_index=False)

        if partition_cols:
            pq.write_to_dataset(
                table,
                root_path = str(dataset_dir),
                partition_cols = partition_cols,
                compression = "snappy",
                existing_data_behavior = "delete_matching",
            )
        else:
            pq.write_table(
                table,
                where = str(dataset_dir / f"{dataset_name}.parquet"),
                compression = "snappy",
            )
        self.logger.info(
            "Saved %s (%d rows) to %s", dataset_name, len(df_out), dataset_dir
        )
        return dataset_dir


    