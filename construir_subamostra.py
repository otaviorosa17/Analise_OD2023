"""
Construção da subamostra estratificada para o EP2.
Estratificação por quartis de renda média familiar, 13 zonas por estrato.
Gera a subamostra, a tabela comparativa (valores .tex) e salva os CSVs.
"""

import pandas as pd
import numpy as np
from pathlib import Path

SEED = 42
N_POR_ESTRATO = 13

BASE_DIR = Path(__file__).parent
ARQUIVO_BASE = BASE_DIR / "base_consolidada.csv"
ARQUIVO_SUBAMOSTRA = BASE_DIR / "subamostra.csv"
ARQUIVO_BASE_MODELAGEM = BASE_DIR / "base_modelagem.csv"
DIR_TABELAS = BASE_DIR / "tabelas"


def construir_subamostra(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["quartil_renda"] = pd.qcut(
        df["renda_media_familiar"], q=4, labels=["Q1", "Q2", "Q3", "Q4"]
    )
    subamostra = df.groupby("quartil_renda", observed=True).sample(
        n=N_POR_ESTRATO, random_state=SEED
    )
    return subamostra.sort_values("zona").reset_index(drop=True)


def fmt_num(val: float, decimals: int = 0) -> str:
    if decimals == 0:
        return f"{val:,.0f}".replace(",", ".")
    return f"{val:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_tabela_comparativa(base: pd.DataFrame, sub: pd.DataFrame):
    DIR_TABELAS.mkdir(exist_ok=True)

    variaveis = [
        ("Renda média familiar (R\\$)", "renda_media_familiar", 0),
        ("População", "populacao", 0),
        ("Viagens TC produzidas", "viagens_tc_produzidas", 0),
        ("Tempo médio coletivo (min)", "tempo_medio_coletivo", 1),
        ("Empregos", "empregos", 0),
    ]

    linhas = []
    for label, col, dec in variaveis:
        m_b = fmt_num(base[col].mean(), dec)
        dp_b = fmt_num(base[col].std(), dec)
        m_s = fmt_num(sub[col].mean(), dec)
        dp_s = fmt_num(sub[col].std(), dec)
        linhas.append(f"        {label} & {m_b} & {dp_b} & {m_s} & {dp_s} \\\\")

    corpo = "\n".join(linhas)

    tex = f"""\\begin{{table}}[H]
    \\centering
    \\begin{{tabularx}}{{\\textwidth}}{{X r r r r}}
        \\toprule
        \\textbf{{Variável}} & \\multicolumn{{2}}{{c}}{{\\textbf{{Base Completa (527)}}}} & \\multicolumn{{2}}{{c}}{{\\textbf{{Subamostra (52)}}}} \\\\
        \\cmidrule(lr){{2-3}} \\cmidrule(lr){{4-5}}
         & Média & DP & Média & DP \\\\
        \\midrule
{corpo}
        \\bottomrule
    \\end{{tabularx}}
    \\caption{{Comparação entre base completa e subamostra para variáveis-chave.}}
    \\label{{tab:subamostra_comparativo}}
\\end{{table}}
"""

    (DIR_TABELAS / "tab_subamostra_comparativo.tex").write_text(tex, encoding="utf-8")


def main():
    print("=" * 60)
    print("CONSTRUÇÃO DA SUBAMOSTRA ESTRATIFICADA")
    print("=" * 60)

    base = pd.read_csv(ARQUIVO_BASE)
    print(f"\nBase carregada: {len(base)} zonas, {base.shape[1]} colunas")

    # Verificar renda média familiar disponível
    n_validos = base["renda_media_familiar"].notna().sum()
    print(f"Zonas com renda média familiar válida: {n_validos}/{len(base)}")

    # Construir subamostra
    subamostra = construir_subamostra(base)
    print(f"\nSubamostra: {len(subamostra)} zonas ({100*len(subamostra)/len(base):.1f}%)")

    # Mostrar distribuição por estrato
    print("\nDistribuição por quartil de renda:")
    print(subamostra["quartil_renda"].value_counts().sort_index().to_string())

    # Limites dos quartis
    quartis = base["renda_media_familiar"].quantile([0.25, 0.5, 0.75])
    print(f"\nLimites dos quartis (renda média familiar):")
    print(f"  Q1: até R$ {quartis[0.25]:,.0f}")
    print(f"  Q2: R$ {quartis[0.25]:,.0f} a R$ {quartis[0.5]:,.0f}")
    print(f"  Q3: R$ {quartis[0.5]:,.0f} a R$ {quartis[0.75]:,.0f}")
    print(f"  Q4: acima de R$ {quartis[0.75]:,.0f}")

    # Tabela comparativa
    gerar_tabela_comparativa(base, subamostra)
    print(f"\nTabela comparativa salva em: {DIR_TABELAS}/")

    # Comparação rápida no terminal
    print("\n" + "-" * 60)
    print("COMPARAÇÃO BASE vs. SUBAMOSTRA")
    print("-" * 60)
    cols_comp = ["renda_media_familiar", "populacao", "viagens_tc_produzidas",
                 "tempo_medio_coletivo", "empregos"]
    for col in cols_comp:
        m_b, dp_b = base[col].mean(), base[col].std()
        m_s, dp_s = subamostra[col].mean(), subamostra[col].std()
        print(f"  {col}:")
        print(f"    Base:       {m_b:>12,.1f} ± {dp_b:>12,.1f}")
        print(f"    Subamostra: {m_s:>12,.1f} ± {dp_s:>12,.1f}")

    # Salvar CSVs
    subamostra.to_csv(ARQUIVO_SUBAMOSTRA, index=False, encoding="utf-8-sig")
    print(f"\nSubamostra salva em: {ARQUIVO_SUBAMOSTRA}")

    # Base de modelagem (excluindo subamostra)
    zonas_sub = set(subamostra["zona"])
    base_modelagem = base[~base["zona"].isin(zonas_sub)].copy()
    base_modelagem.to_csv(ARQUIVO_BASE_MODELAGEM, index=False, encoding="utf-8-sig")
    print(f"Base de modelagem salva em: {ARQUIVO_BASE_MODELAGEM} ({len(base_modelagem)} zonas)")

    print("\nConcluído.")


if __name__ == "__main__":
    main()
