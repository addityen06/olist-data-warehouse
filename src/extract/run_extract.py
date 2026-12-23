from pathlib import Path
from typing import Any

from src.extract.api_extractor import APIExtractor
from src.extract.csv_extractor import CSVExtractor
from src.extract.xml_extractor import XMLExtractor

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSV_DIR = PROJECT_ROOT / "data" / "raw" / "olist"
XML_PATH = PROJECT_ROOT / "data" / "external" / "supplier_catalog.xml"
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw" / "parquet"

CSV_SPECS: list[dict[str, Any]] = [
    {
        "dataset_name": "olist_customers",
        "filename": "olist_customers_dataset.csv",
        "dtype_maps": {"customer_zip_code_prefix": "str"},
    },
    {
        "dataset_name": "olist_geolocation",
        "filename": "olist_geolocation_dataset.csv",
        "dtype_maps": {"geolocation_zip_code_prefix": "str"},
    },
    {
        "dataset_name": "olist_order_items",
        "filename": "olist_order_items_dataset.csv",
        "date_cols": ["shipping_limit_date"],
    },
    {
        "dataset_name": "olist_order_payments",
        "filename": "olist_order_payments_dataset.csv",
    },
    {
        "dataset_name": "olist_order_reviews",
        "filename": "olist_order_reviews_dataset.csv",
        "date_cols": ["review_creation_date", "review_answer_timestamp"],
    },
    {
        "dataset_name": "olist_orders",
        "filename": "olist_orders_dataset.csv",
        "date_cols": [
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
        "partition_date_col": "order_purchase_timestamp",
        "partition_cols": ["order_year"],
    },
    {
        "dataset_name": "olist_products",
        "filename": "olist_products_dataset.csv",
    },
    {
        "dataset_name": "olist_sellers",
        "filename": "olist_sellers_dataset.csv",
        "dtype_maps": {"seller_zip_code_prefix": "str"},
    },
    {
        "dataset_name": "product_category_name_translation",
        "filename": "product_category_name_translation.csv",
    },
]


def main() -> None:
    for spec in CSV_SPECS:
        extractor = CSVExtractor(
            file_path=CSV_DIR / spec["filename"],
            output_dir=OUTPUT_DIR,
            date_cols=spec.get("date_cols"),
            dtype_maps=spec.get("dtype_maps"),
            partition_date_col=spec.get("partition_date_col"),
        )
        df = extractor.extract()
        extractor.save_parquet(
            df=df,
            dataset_name=spec["dataset_name"],
            partition_cols=spec.get("partition_cols"),
        )

    api_extractor = APIExtractor(output_dir=OUTPUT_DIR)
    fx_df = api_extractor.extract()
    api_extractor.save_parquet(
        df=fx_df,
        dataset_name="fx_rates",
        partition_cols=["extract_date"],
    )

    xml_extractor = XMLExtractor(file_path=XML_PATH, output_dir=OUTPUT_DIR)
    catalog_df = xml_extractor.extract()
    xml_extractor.save_parquet(df=catalog_df, dataset_name="supplier_catalog")


if __name__ == "__main__":
    main()
