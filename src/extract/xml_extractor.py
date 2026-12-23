from pathlib import Path
import xml.etree.ElementTree as ET

import pandas as pd

from src.extract.base_extractor import BaseExtractor


def _required_text(node: ET.Element, tag: str) -> str:
    element = node.find(tag)
    if element is None or element.text is None:
        raise ValueError(f"Missing required XML tag <{tag}> in <{node.tag}>")
    return element.text.strip()


class XMLExtractor(BaseExtractor):
    def __init__(self, file_path: Path, output_dir: Path) -> None:
        super().__init__(output_dir=output_dir, source_system="supplier_catalog_xml")
        self.file_path = file_path

    def extract(self) -> pd.DataFrame:
        if not self.file_path.exists():
            raise FileNotFoundError(f"Missing XML file: {self.file_path}")

        self.logger.info("Reading XML: %s", self.file_path.name)
        root = ET.parse(self.file_path).getroot()
        snapshot_date = root.attrib.get("snapshot_date", "").strip()

        rows = [
            {
                "hub_code": _required_text(hub, "hub_code"),
                "seller_state": _required_text(hub, "seller_state"),
                "warehouse_region": _required_text(hub, "warehouse_region"),
                "sla_days": int(_required_text(hub, "sla_days")),
                "shipping_fee_multiplier": float(
                    _required_text(hub, "shipping_fee_multiplier")
                ),
                "is_priority_hub": (
                    _required_text(hub, "is_priority_hub").lower() == "true"
                ),
                "snapshot_date": snapshot_date,
            }
            for hub in root.findall("hub")
        ]

        if not rows:
            raise ValueError(f"No <hub> records found in {self.file_path}")

        return pd.DataFrame(rows)
