"""
Análise exploratória dos dados (Seção 6) do EP2.
Gera: tabelas descritivas, histogramas+boxplots, mapas coropléticos,
scatterplots, heatmap de correlação e arquivo de achados numéricos.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import geopandas as gpd
from pathlib import Path

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "savefig.bbox": "tight",
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
})

BASE_DIR = Path(__file__).parent
ARQUIVO_SUBAMOSTRA = BASE_DIR / "subamostra_curada.csv"
SHAPEFILE = BASE_DIR.parent / "Site_190225" / "002_Site Metro Mapas_190225" / "Shape" / "Zonas_2023.shp"
DIR_TABELAS = BASE_DIR / "tabelas"
DIR_FIGURAS = BASE_DIR / "figuras"


def fmt_num(val: float, decimals: int = 2) -> str:
    if abs(val) >= 1000:
        s = f"{val:,.{decimals}f}"
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    else:
        s = f"{val:.{decimals}f}".replace(".", ",")
    return s


# ============================================================
# 6.1 ESTATÍSTICAS DESCRITIVAS
# ============================================================

def gerar_tabela_descritiva(df: pd.DataFrame, variaveis: list, titulo: str,
                            label: str, arquivo: str):
    """Gera tabela .tex com média, mediana, DP, mín, máx."""
    linhas = []
    for nome_exibicao, col, dec in variaveis:
        s = df[col].dropna()
        linhas.append(
            f"        {nome_exibicao} & {fmt_num(s.mean(), dec)} & "
            f"{fmt_num(s.median(), dec)} & {fmt_num(s.std(), dec)} & "
            f"{fmt_num(s.min(), dec)} & {fmt_num(s.max(), dec)} \\\\"
        )
    corpo = "\n".join(linhas)

    tex = f"""\\begin{{table}}[H]
    \\centering
    \\begin{{tabularx}}{{\\textwidth}}{{X r r r r r}}
        \\toprule
        \\textbf{{Variável}} & \\textbf{{Média}} & \\textbf{{Mediana}} & \\textbf{{DP}} & \\textbf{{Mín}} & \\textbf{{Máx}} \\\\
        \\midrule
{corpo}
        \\bottomrule
    \\end{{tabularx}}
    \\caption{{{titulo}}}
    \\label{{{label}}}
\\end{{table}}
"""
    (DIR_TABELAS / arquivo).write_text(tex, encoding="utf-8")


def estatisticas_descritivas(df: pd.DataFrame):
    print("Gerando tabelas descritivas...")
    DIR_TABELAS.mkdir(exist_ok=True)

    socioeconomicas = [
        ("Renda média familiar (R\\$)", "renda_media_familiar", 0),
        ("Renda mediana familiar (R\\$)", "renda_mediana_familiar", 0),
        ("Renda per capita (R\\$)", "renda_per_capita", 0),
        ("Prop. renda até R\\$ 2.640", "prop_renda_ate_2640", 3),
        ("Prop. renda acima R\\$ 15.840", "prop_renda_mais_15840", 3),
    ]
    gerar_tabela_descritiva(df, socioeconomicas,
                            "Estatísticas descritivas --- variáveis socioeconômicas.",
                            "tab:desc_socio", "tab_desc_socioeconomicas.tex")

    infraestrutura = [
        ("Empregos", "empregos", 0),
        ("Matrículas escolares", "matriculas_escolares", 0),
        ("Empregos por habitante", "empregos_por_habitante", 3),
    ]
    gerar_tabela_descritiva(df, infraestrutura,
                            "Estatísticas descritivas --- variáveis de infraestrutura.",
                            "tab:desc_infra", "tab_desc_infraestrutura.tex")

    mobilidade = [
        ("Viagens produzidas", "viagens_produzidas", 0),
        ("Viagens TC produzidas", "viagens_tc_produzidas", 0),
        ("Dependência TC", "dependencia_tc", 3),
        ("Tempo médio coletivo (min)", "tempo_medio_coletivo", 1),
        ("Tempo médio individual (min)", "tempo_medio_individual", 1),
        ("Automóveis per capita", "automoveis_per_capita", 3),
    ]
    gerar_tabela_descritiva(df, mobilidade,
                            "Estatísticas descritivas --- variáveis de mobilidade.",
                            "tab:desc_mobilidade", "tab_desc_mobilidade.tex")

    territoriais = [
        ("População", "populacao", 0),
        ("Área (ha)", "area_ha", 0),
        ("Densidade populacional (hab/ha)", "densidade_pop", 1),
        ("Domicílios", "domicilios", 0),
    ]
    gerar_tabela_descritiva(df, territoriais,
                            "Estatísticas descritivas --- variáveis territoriais.",
                            "tab:desc_territorial", "tab_desc_territoriais.tex")

    print("  Tabelas salvas em tabelas/")


# ============================================================
# 6.2 DISTRIBUIÇÕES (HISTOGRAMA + BOXPLOT)
# ============================================================

def plot_hist_box(df: pd.DataFrame, col: str, xlabel: str, arquivo: str):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8, 3.2),
                                    gridspec_kw={"width_ratios": [2, 1]})
    ax1.hist(df[col].dropna(), bins=15, color="#4C72B0", edgecolor="white", alpha=0.85)
    ax1.set_xlabel(xlabel)
    ax1.set_ylabel("Frequência")
    ax1.set_title("Histograma")

    ax2.boxplot(df[col].dropna(), vert=True, widths=0.5,
                patch_artist=True,
                boxprops=dict(facecolor="#4C72B0", alpha=0.6),
                medianprops=dict(color="red", linewidth=1.5))
    ax2.set_ylabel(xlabel)
    ax2.set_title("Boxplot")
    ax2.set_xticks([])

    plt.tight_layout()
    plt.savefig(DIR_FIGURAS / arquivo)
    plt.close()


def distribuicoes(df: pd.DataFrame):
    print("Gerando gráficos de distribuição...")
    DIR_FIGURAS.mkdir(exist_ok=True)

    plots = [
        ("renda_media_familiar", "Renda média familiar (R$)", "dist_renda.pdf"),
        ("dependencia_tc", "Dependência do transporte coletivo", "dist_dependencia_tc.pdf"),
        ("tempo_medio_coletivo", "Tempo médio - coletivo (min)", "dist_tempo_coletivo.pdf"),
        ("densidade_pop", "Densidade populacional (hab/ha)", "dist_densidade.pdf"),
    ]
    for col, xlabel, arq in plots:
        plot_hist_box(df, col, xlabel, arq)

    print(f"  4 figuras salvas em figuras/")


# ============================================================
# 6.3 ANÁLISE ESPACIAL (MAPAS COROPLÉTICOS)
# ============================================================

def mapas_coropleticos(df: pd.DataFrame):
    print("Gerando mapas coropléticos...")
    DIR_FIGURAS.mkdir(exist_ok=True)

    gdf_all = gpd.read_file(SHAPEFILE)
    gdf_all = gdf_all.rename(columns={"NumeroZona": "zona"})

    zonas_sub = set(df["zona"].tolist())
    gdf_all["na_subamostra"] = gdf_all["zona"].isin(zonas_sub)

    gdf_sub = gdf_all[gdf_all["na_subamostra"]].merge(
        df[["zona", "renda_media_familiar", "dependencia_tc",
            "viagens_atraidas", "tempo_medio_coletivo"]],
        on="zona", how="left"
    )
    gdf_fundo = gdf_all[~gdf_all["na_subamostra"]]

    mapas = [
        ("renda_media_familiar", "Renda média familiar (R$)", "mapa_renda.pdf", "YlOrRd"),
        ("dependencia_tc", "Dependência do transporte coletivo", "mapa_dependencia_tc.pdf", "YlGnBu"),
        ("viagens_atraidas", "Viagens atraídas", "mapa_viagens_atraidas.pdf", "Purples"),
        ("tempo_medio_coletivo", "Tempo médio - coletivo (min)", "mapa_tempo_coletivo.pdf", "OrRd"),
    ]

    for col, titulo, arq, cmap in mapas:
        fig, ax = plt.subplots(1, 1, figsize=(8, 8))
        gdf_fundo.plot(ax=ax, color="#e0e0e0", edgecolor="#cccccc", linewidth=0.3)
        gdf_sub.plot(column=col, ax=ax, legend=True, cmap=cmap,
                     edgecolor="#666666", linewidth=0.4,
                     legend_kwds={"shrink": 0.6, "label": titulo})
        ax.set_title(titulo)
        ax.set_axis_off()
        plt.savefig(DIR_FIGURAS / arq)
        plt.close()

    print(f"  4 mapas salvos em figuras/")


# ============================================================
# 6.4 RELAÇÕES ENTRE VARIÁVEIS
# ============================================================

def scatterplots(df: pd.DataFrame):
    print("Gerando scatterplots...")
    DIR_FIGURAS.mkdir(exist_ok=True)

    pares = [
        ("renda_media_familiar", "dependencia_tc",
         "Renda média familiar (R$)", "Dependência TC",
         "scatter_renda_tc.pdf"),
        ("empregos", "viagens_atraidas",
         "Empregos", "Viagens atraídas",
         "scatter_empregos_viagens.pdf"),
        ("densidade_pop", "dependencia_tc",
         "Densidade populacional (hab/ha)", "Dependência TC",
         "scatter_densidade_tc.pdf"),
        ("renda_media_familiar", "tempo_medio_coletivo",
         "Renda média familiar (R$)", "Tempo médio coletivo (min)",
         "scatter_renda_tempo.pdf"),
    ]

    for x_col, y_col, xlabel, ylabel, arq in pares:
        dados = df[[x_col, y_col]].dropna()
        corr = dados[x_col].corr(dados[y_col])

        fig, ax = plt.subplots(figsize=(6, 4.5))
        ax.scatter(dados[x_col], dados[y_col], alpha=0.7, s=40, color="#4C72B0",
                   edgecolor="white", linewidth=0.5)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(f"{ylabel} vs. {xlabel}\n(r = {corr:.3f})")

        # Linha de tendência
        z = np.polyfit(dados[x_col], dados[y_col], 1)
        p = np.poly1d(z)
        x_sorted = np.sort(dados[x_col])
        ax.plot(x_sorted, p(x_sorted), "--", color="red", alpha=0.7, linewidth=1.2)

        plt.tight_layout()
        plt.savefig(DIR_FIGURAS / arq)
        plt.close()

    print(f"  4 scatterplots salvos em figuras/")


def heatmap_correlacao(df: pd.DataFrame):
    print("Gerando heatmap de correlação...")
    DIR_FIGURAS.mkdir(exist_ok=True)

    cols = [
        "renda_media_familiar", "populacao", "empregos",
        "viagens_produzidas", "viagens_tc_produzidas",
        "tempo_medio_coletivo", "automoveis_particulares",
        "densidade_pop", "dependencia_tc", "automoveis_per_capita",
        "empregos_por_habitante",
    ]
    labels = [
        "Renda média", "População", "Empregos",
        "Viagens prod.", "Viagens TC",
        "Tempo coletivo", "Automóveis",
        "Densidade", "Dep. TC", "Auto. p/capita",
        "Empregos/hab.",
    ]

    corr = df[cols].corr()

    fig, ax = plt.subplots(figsize=(9, 7.5))
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r",
                center=0, vmin=-1, vmax=1, square=True, ax=ax,
                xticklabels=labels, yticklabels=labels,
                annot_kws={"size": 8}, linewidths=0.5)
    ax.set_title("Matriz de correlação (Pearson) — variáveis selecionadas")
    plt.tight_layout()
    plt.savefig(DIR_FIGURAS / "heatmap_correlacao.pdf")
    plt.close()

    print(f"  Heatmap salva em figuras/heatmap_correlacao.pdf")


# ============================================================
# ACHADOS NUMÉRICOS (auxiliar para preencher o texto)
# ============================================================

def gerar_achados(df: pd.DataFrame):
    print("Gerando resumo de achados numéricos...")

    linhas = []
    linhas.append("ACHADOS NUMÉRICOS DA ANÁLISE EXPLORATÓRIA")
    linhas.append("=" * 60)

    # Correlações principais
    pares = [
        ("renda_media_familiar", "dependencia_tc", "Renda × Dep. TC"),
        ("empregos", "viagens_atraidas", "Empregos × Viagens atraídas"),
        ("densidade_pop", "dependencia_tc", "Densidade × Dep. TC"),
        ("renda_media_familiar", "tempo_medio_coletivo", "Renda × Tempo coletivo"),
        ("automoveis_per_capita", "dependencia_tc", "Automóveis p/c × Dep. TC"),
    ]
    linhas.append("\nCORRELAÇÕES:")
    for x, y, label in pares:
        r = df[[x, y]].dropna().corr().iloc[0, 1]
        linhas.append(f"  {label}: r = {r:.3f}")

    # Médias por quartil de renda
    linhas.append("\nDEPENDÊNCIA TC POR QUARTIL DE RENDA:")
    for q in ["Q1", "Q2", "Q3", "Q4"]:
        subset = df[df["quartil_renda"] == q]
        linhas.append(
            f"  {q}: dep_tc = {subset['dependencia_tc'].mean():.3f}, "
            f"renda_media = R$ {subset['renda_media_familiar'].mean():,.0f}"
        )

    # Estatísticas da dependência TC
    linhas.append(f"\nDEPENDÊNCIA TC GERAL:")
    linhas.append(f"  Média: {df['dependencia_tc'].mean():.3f}")
    linhas.append(f"  Mediana: {df['dependencia_tc'].median():.3f}")
    linhas.append(f"  DP: {df['dependencia_tc'].std():.3f}")
    linhas.append(f"  Mín: {df['dependencia_tc'].min():.3f}")
    linhas.append(f"  Máx: {df['dependencia_tc'].max():.3f}")

    texto = "\n".join(linhas)
    (BASE_DIR / "achados_numericos.txt").write_text(texto, encoding="utf-8")
    print(texto)


# ============================================================
# MAIN
# ============================================================

def main():
    df = pd.read_csv(ARQUIVO_SUBAMOSTRA)
    print(f"Subamostra curada carregada: {len(df)} zonas, {df.shape[1]} colunas\n")

    estatisticas_descritivas(df)
    distribuicoes(df)
    mapas_coropleticos(df)
    scatterplots(df)
    heatmap_correlacao(df)
    gerar_achados(df)

    print("\nConcluído. Todos os artefatos gerados.")


if __name__ == "__main__":
    main()
