import pandas as pd

MESES_PT = {
    1:"Janeiro", 2:"Fevereiro", 3:"Março", 4:"Abril",
    5:"Maio", 6:"Junho", 7:"Julho", 8:"Agosto",
    9:"Setembro", 10:"Outubro", 11:"Novembro", 12:"Dezembro",
}

def limpar_dados(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["precipitacao_mm"] = df["precipitacao_mm"].fillna(0)
    df["chuva_mm"]        = df["chuva_mm"].fillna(0)
    df["horas_chuva"]     = df["horas_chuva"].fillna(0)
    df["temp_max"]        = df["temp_max"].ffill()
    df["temp_min"]        = df["temp_min"].ffill()
    df["ano"]             = df["data"].dt.year
    df["mes"]             = df["data"].dt.month
    df["mes_nome"]        = df["mes"].map(MESES_PT)
    df["dia"]             = df["data"].dt.day
    df["chuva_bool"]      = df["precipitacao_mm"] > 0
    df["mes_sao_joao"]    = df["mes"] == 6
    return df

def agregar_mensal(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["ano","mes","mes_nome"])
        .agg(
            total_chuva=("precipitacao_mm","sum"),
            dias_com_chuva=("chuva_bool","sum"),
            media_diaria=("precipitacao_mm","mean"),
            max_diario=("precipitacao_mm","max"),
            temp_max_media=("temp_max","mean"),
            temp_min_media=("temp_min","mean"),
        )
        .reset_index()
        .sort_values(["ano","mes"])
    )

def agregar_anual(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("ano")
        .agg(
            total_chuva=("precipitacao_mm","sum"),
            dias_com_chuva=("chuva_bool","sum"),
            maior_dia=("precipitacao_mm","max"),
            media_diaria=("precipitacao_mm","mean"),
        )
        .reset_index()
    )

def agregar_junho(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df[df["mes"]==6].groupby("ano")
        .agg(
            chuva_junho=("precipitacao_mm","sum"),
            dias_chuva_junho=("chuva_bool","sum"),
            pico_junho=("precipitacao_mm","max"),
        )
        .reset_index()
    )