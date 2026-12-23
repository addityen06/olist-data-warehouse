from pathlib import Path
import numpy as np 
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from src.extract.base_extractor import BaseExtractor

class APIExtractor(BaseExtractor):
    def __init__(
        self,
        output_dir: Path,
        base_currency: str = "BRL",
        target_currencies: tuple[str, ...] = ("USD", "EUR", "GBP"),
        url: str = "https://api.frankfurter.app/latest",
    ) -> None:
        super().__init__(output_dir=output_dir, source_system="frankfurter_api")
        self.base_currency = base_currency
        self.target_currencies = target_currencies
        self.url = url

    def _build_session(self) -> requests.Session:
        retry = Retry(
            total = 3,
            backoff_factor = 1.0,
            status_forcelist = [429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )
        session = requests.Session()
        session.mount("https://", HTTPAdapter(max_retries=retry))
        return session
    def extract(self) -> pd.DataFrame:
        params = {
            "from": self.base_currency,
            "to": ",".join(self.target_currencies),
        }
        self.logger.info("Fetching FX rates from %s", self.url)
        with self._build_session() as session:
            response = session.get(self.url, params=params, timeout=15)
            response.raise_for_status()
            payload = response.json()
            rates_dict = payload.get("rates", {})
        if not rates_dict:
            raise ValueError("FX API response contained no rates.")

        rows = [
            {
                "rate_date": payload["date"],
                "base_currency": payload["base"],
                "target_currency": currency,
                "rate_from_brl": float(rate),
                "extract_date": payload["date"],
            }
            for currency, rate in rates_dict.items()
        ]
        df = pd.DataFrame(rows)
        rates = df["rate_from_brl"].to_numpy(dtype=np.float64)
        df["brl_per_unit"] = np.where(rates > 0, np.round(1.0 / rates, 6), np.nan)
        return df