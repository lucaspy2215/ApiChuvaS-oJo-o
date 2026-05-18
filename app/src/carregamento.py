import requests
import pandas as pd
from datetime import datetime

LATITUDE  = -7.2306
LONGITUDE = -35.8811

def buscar_dados_chuva(ano_inicio: int = 2015, ano_fim: int = None) -> pd.DataFrame:
    if ano_fim is None:
        ano_fim = datetime.now().year - 1

    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": f"{ano_inicio}-01-01",
        "end_date":   f"{ano_fim}-12-31",
        "daily": [
            "precipitation_sum",
            "rain_sum",
            "precipitation_hours",
            "temperature_2m_max",
            "temperature_2m_min",
        ],
        "timezone": "America/Fortaleza",
    }

    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    df = pd.DataFrame({
        "data":            data["daily"]["time"],
        "precipitacao_mm": data["daily"]["precipitation_sum"],
        "chuva_mm":        data["daily"]["rain_sum"],
        "horas_chuva":     data["daily"]["precipitation_hours"],
        "temp_max":        data["daily"]["temperature_2m_max"],
        "temp_min":        data["daily"]["temperature_2m_min"],
    })
    df["data"] = pd.to_datetime(df["data"])
    return df