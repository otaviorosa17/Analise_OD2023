"""
Curadoria dos dados da subamostra para o EP2.
Verifica ausentes, inconsistências, outliers e cria variáveis derivadas.
Gera tabelas .tex para o relatório.
"""

import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).parent
ARQUIVO_SUBAMOSTRA = BASE_DIR / "subamostra.csv"
ARQUIVO_SUBAMOSTRA_CURADA = BASE_DIR / "subamostra_curada.csv"
DIR_TABELAS = BASE_DIR / "tabelas"


def verificar_ausentes(df: pd.DataFrame):
    print("=" * 60)
    print("1. VALORES AUSENTES")
    print("=" * 60)
    na = df.isna().sum()
    na_cols = na[na > 0]
    if len(na_cols) == 0:
        print("  Nenhum valor ausente na subamostra.")
    else:
        for col, count in na_cols.items():
            print(f"  {col}: {count} ({100*count/len(df):.1f}%)")

    # Zeros estruturais
    tempo_pe_zero = (df["tempo_medio_a_pe"] == 0).sum()
    print(f"\n  Zeros estruturais em tempo_medio_a_pe: {tempo_pe_zero}/52 zonas")
    print()


def verificar_inconsistencias(df: pd.DataFrame):
    print("=" * 60)
    print("2. INCONSISTÊNCIAS LÓGICAS")
    print("=" * 60)

    checks = [
        ("viagens_tc > viagens_produzidas",
         (df["viagens_tc_produzidas"] > df["viagens_produzidas"]).sum()),
        ("soma prop_renda fora [0.99, 1.01]",
         ((df[[c for c in df.columns if c.startswith("prop_renda")]].sum(axis=1) < 0.99) |
          (df[[c for c in df.columns if c.startswith("prop_renda")]].sum(axis=1) > 1.01)).sum()),
        ("populacao < familias",
         (df["populacao"] < df["familias"]).sum()),
        ("renda_mediana > 2x renda_media",
         (df["renda_mediana_familiar"] > 2 * df["renda_media_familiar"]).sum()),
        ("tempos negativos",
         sum((df[c] < 0).sum() for c in df.columns if "tempo" in c)),
    ]

    for desc, count in checks:
        status = "OK" if count == 0 else f"FALHA ({count})"
        print(f"  {desc}: {status}")
    print()


def identificar_outliers(df: pd.DataFrame) -> pd.DataFrame:
    print("=" * 60)
    print("3. OUTLIERS (IQR × 1.5)")
    print("=" * 60)

    cols_analise = [
        ("Renda média familiar (R\\$)", "renda_media_familiar"),
        ("População", "populacao"),
        ("Viagens TC produzidas", "viagens_tc_produzidas"),
        ("Empregos", "empregos"),
        ("Área (ha)", "area_ha"),
    ]

    registros = []
    for label, col in cols_analise:
        s = df[col]
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outliers = df[(s < lower) | (s > upper)]

        if len(outliers) > 0:
            print(f"  {col}: {len(outliers)} outlier(s)")
            nomes = outliers["nome_zona"].tolist()
            registros.append({
                "label": label,
                "n": len(outliers),
                "zonas": ", ".join(nomes[:4]) + ("..." if len(nomes) > 4 else ""),
            })

    print()
    return pd.DataFrame(registros)


def gerar_tabela_outliers(outliers_df: pd.DataFrame):
    DIR_TABELAS.mkdir(exist_ok=True)

    linhas = []
    for _, row in outliers_df.iterrows():
        linhas.append(
            f"        {row['label']} & {row['n']} & {row['zonas']} \\\\"
        )
    corpo = "\n".join(linhas)

    tex = f"""\\begin{{table}}[H]
    \\centering
    \\begin{{tabularx}}{{\\textwidth}}{{X c X}}
        \\toprule
        \\textbf{{Variável}} & \\textbf{{Nº outliers}} & \\textbf{{Zonas}} \\\\
        \\midrule
{corpo}
        \\bottomrule
    \\end{{tabularx}}
    \\caption{{Valores extremos identificados na subamostra (critério IQR $\\times$ 1{{,}}5).}}
    \\label{{tab:outliers}}
\\end{{table}}
"""
    (DIR_TABELAS / "tab_outliers.tex").write_text(tex, encoding="utf-8")
    print(f"  Tabela de outliers salva em: {DIR_TABELAS / 'tab_outliers.tex'}")


def criar_variaveis_derivadas(df: pd.DataFrame) -> pd.DataFrame:
    print("=" * 60)
    print("4. VARIÁVEIS DERIVADAS")
    print("=" * 60)

    df = df.copy()
    df["densidade_pop"] = df["populacao"] / df["area_ha"]
    df["dependencia_tc"] = df["viagens_tc_produzidas"] / df["viagens_produzidas"]
    df["automoveis_per_capita"] = df["automoveis_particulares"] / df["populacao"]
    df["empregos_por_habitante"] = df["empregos"] / df["populacao"]

    novas = ["densidade_pop", "dependencia_tc", "automoveis_per_capita", "empregos_por_habitante"]
    print("  Variáveis criadas:")
    for col in novas:
        print(f"    {col}: média={df[col].mean():.4f}, mediana={df[col].median():.4f}")
    print()

    return df


def main():
    df = pd.read_csv(ARQUIVO_SUBAMOSTRA)
    print(f"Subamostra carregada: {len(df)} zonas\n")

    verificar_ausentes(df)
    verificar_inconsistencias(df)
    outliers_df = identificar_outliers(df)
    gerar_tabela_outliers(outliers_df)
    df = criar_variaveis_derivadas(df)

    # Salvar subamostra curada
    df.to_csv(ARQUIVO_SUBAMOSTRA_CURADA, index=False, encoding="utf-8-sig")
    print(f"Subamostra curada salva em: {ARQUIVO_SUBAMOSTRA_CURADA}")
    print(f"Dimensões finais: {df.shape[0]} zonas × {df.shape[1]} colunas")


if __name__ == "__main__":
    main()
