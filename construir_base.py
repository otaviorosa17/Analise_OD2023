"""
Construção da base consolidada para o EP2 - Introdução à Ciência de Dados (ACH2177).
Integra as Tabelas 01, 05, 06, 20 e 24 da Pesquisa OD 2023.
"""

import pandas as pd
import numpy as np
from pathlib import Path

ARQUIVO_OD = Path(__file__).parent / "Tabelas_Site_OD2023_REV_190225.xlsx"
ARQUIVO_SAIDA = Path(__file__).parent / "base_consolidada.csv"

HEADER_ROW = 7  # linha do cabeçalho real (0-indexed) nas tabelas simples
DATA_START = 9  # linha onde começam os dados (0-indexed)


def ler_tab1(xlsx: str) -> pd.DataFrame:
    df = pd.read_excel(xlsx, sheet_name="Tab1", header=None, skiprows=DATA_START)
    df.columns = [
        "zona", "nome_zona", "domicilios", "familias", "populacao",
        "matriculas_escolares", "empregos", "automoveis_particulares",
        "viagens_produzidas", "viagens_atraidas", "area_ha"
    ]
    df = df[df["zona"].apply(lambda x: str(x).strip().isdigit())].copy()
    df["zona"] = df["zona"].astype(int)
    for col in df.columns[2:]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.reset_index(drop=True)


def ler_tab5(xlsx: str, populacao: pd.Series) -> pd.DataFrame:
    df = pd.read_excel(xlsx, sheet_name="Tab5", header=None, skiprows=DATA_START)
    df.columns = [
        "zona", "renda_ate_2640", "renda_2640_5280", "renda_5280_10560",
        "renda_10560_15840", "renda_mais_15840", "total"
    ]
    df = df[df["zona"].apply(lambda x: str(x).strip().isdigit())].copy()
    df["zona"] = df["zona"].astype(int)

    faixas = ["renda_ate_2640", "renda_2640_5280", "renda_5280_10560",
              "renda_10560_15840", "renda_mais_15840"]
    for col in faixas:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["total_faixas"] = pd.to_numeric(df["total"], errors="coerce")

    resultado = df[["zona"]].copy()
    for faixa in faixas:
        resultado[f"prop_{faixa}"] = df[faixa] / df["total_faixas"]

    return resultado.reset_index(drop=True)


def ler_tab6(xlsx: str) -> pd.DataFrame:
    df = pd.read_excel(xlsx, sheet_name="Tab6", header=None, skiprows=DATA_START)
    df.columns = ["zona", "renda_total", "renda_media_familiar",
                  "renda_per_capita", "renda_mediana_familiar"]
    df = df[df["zona"].apply(lambda x: str(x).strip().isdigit())].copy()
    df["zona"] = df["zona"].astype(int)
    for col in ["renda_total", "renda_media_familiar", "renda_per_capita", "renda_mediana_familiar"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.reset_index(drop=True)


def ler_tab20(xlsx: str) -> pd.DataFrame:
    df = pd.read_excel(xlsx, sheet_name="Tab20", header=None, skiprows=DATA_START)
    df.columns = ["zona", "tempo_medio_coletivo", "tempo_medio_individual",
                  "tempo_medio_a_pe", "tempo_medio_bicicleta"]
    df = df[df["zona"].apply(lambda x: str(x).strip().isdigit())].copy()
    df["zona"] = df["zona"].astype(int)
    for col in ["tempo_medio_coletivo", "tempo_medio_individual",
                "tempo_medio_a_pe", "tempo_medio_bicicleta"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.reset_index(drop=True)


def ler_tab24(xlsx: str) -> pd.DataFrame:
    df = pd.read_excel(xlsx, sheet_name="Tab24", header=None, skiprows=DATA_START)

    # Primeira coluna é zona de origem, colunas 1-527 são zonas de destino, última é Total
    n_zonas = 527
    # Filtra apenas linhas com zona numérica válida
    df = df[df.iloc[:, 0].apply(lambda x: str(x).strip().isdigit())].copy()
    df.iloc[:, 0] = df.iloc[:, 0].astype(int)

    # Colunas de destino: posições 1 a 527 (excluindo coluna 0=origem e última=Total)
    colunas_destino = df.iloc[:, 1:n_zonas + 1]
    colunas_destino = colunas_destino.apply(pd.to_numeric, errors="coerce").fillna(0)

    resultado = pd.DataFrame()
    resultado["zona"] = df.iloc[:, 0].values
    resultado["viagens_tc_produzidas"] = colunas_destino.sum(axis=1).values
    resultado["viagens_tc_atraidas"] = 0.0  # placeholder

    # Calcular atraídas (soma por coluna)
    matriz = colunas_destino.values  # shape (527, 527)
    zonas = df.iloc[:, 0].values
    atraidas = matriz.sum(axis=0)  # soma por coluna = atraídas por zona de destino

    # Mapear colunas de destino para zonas (header da Tab24, row 8, cols 1-527 = zonas 1-527)
    df_atraidas = pd.DataFrame({"zona": range(1, n_zonas + 1), "viagens_tc_atraidas": atraidas})

    resultado = resultado.drop(columns=["viagens_tc_atraidas"])
    resultado = resultado.merge(df_atraidas, on="zona", how="left")

    # Flag: zona sem nenhum dado de TC (linha e coluna inteiramente zero)
    produzidas_zero = resultado["viagens_tc_produzidas"] == 0
    atraidas_zero = resultado["viagens_tc_atraidas"] == 0
    resultado["sem_dados_tc"] = (produzidas_zero & atraidas_zero).astype(int)

    return resultado.reset_index(drop=True)


def main():
    print(f"Lendo arquivo: {ARQUIVO_OD}")
    print()

    # Leitura das tabelas
    tab1 = ler_tab1(ARQUIVO_OD)
    print(f"Tab1: {len(tab1)} zonas, {tab1.shape[1]} colunas")

    tab5 = ler_tab5(ARQUIVO_OD, tab1["populacao"])
    print(f"Tab5: {len(tab5)} zonas, {tab5.shape[1]} colunas")

    tab6 = ler_tab6(ARQUIVO_OD)
    print(f"Tab6: {len(tab6)} zonas, {tab6.shape[1]} colunas")

    tab20 = ler_tab20(ARQUIVO_OD)
    print(f"Tab20: {len(tab20)} zonas, {tab20.shape[1]} colunas")

    tab24 = ler_tab24(ARQUIVO_OD)
    print(f"Tab24: {len(tab24)} zonas, {tab24.shape[1]} colunas")

    # Consolidação via merge sequencial
    base = tab1.copy()
    base = base.merge(tab5, on="zona", how="left")
    base = base.merge(tab6, on="zona", how="left")
    base = base.merge(tab20, on="zona", how="left")
    base = base.merge(tab24, on="zona", how="left")

    # Arredondar para inteiro as colunas que o Excel exibe sem decimais
    # (os decimais são artefato de ponto flutuante, não valores reais)
    colunas_inteiras = [
        "domicilios", "familias", "populacao", "matriculas_escolares",
        "empregos", "automoveis_particulares", "viagens_produzidas",
        "viagens_atraidas", "viagens_tc_produzidas", "viagens_tc_atraidas"
    ]
    for col in colunas_inteiras:
        base[col] = base[col].round(0).astype("Int64")

    # Validação
    print("\n" + "=" * 60)
    print("VALIDAÇÃO DA BASE CONSOLIDADA")
    print("=" * 60)
    print(f"Dimensões: {base.shape[0]} linhas × {base.shape[1]} colunas")
    print(f"Range de zonas: {base['zona'].min()} a {base['zona'].max()}")
    print(f"\nColunas ({base.shape[1]}):")
    for col in base.columns:
        print(f"  {col}")
    print(f"\nValores ausentes por coluna:")
    na_counts = base.isna().sum()
    na_cols = na_counts[na_counts > 0]
    if len(na_cols) == 0:
        print("  Nenhum valor ausente.")
    else:
        for col, count in na_cols.items():
            print(f"  {col}: {count} ({100*count/len(base):.1f}%)")
    print(f"\nPrimeiras 5 linhas:")
    print(base.head().to_string())

    # Salvar
    base.to_csv(ARQUIVO_SAIDA, index=False, encoding="utf-8-sig")
    print(f"\nBase salva em: {ARQUIVO_SAIDA}")


if __name__ == "__main__":
    main()
