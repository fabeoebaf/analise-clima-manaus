import xarray as xr
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
from scipy import stats
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")

# --- CONFIGURAÇÃO ---
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data" / "mswp"
OUT_DIR  = BASE_DIR / "output"

FILE_PATH = DATA_DIR / "MSWEP_ANOM_AS.nc"

MESES_ABREV = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
               "Jul", "Ago", "Set", "Out", "Nov", "Dez"]

# Recorte espacial — Manaus (lat decrescente no MSWEP)
LAT_LIMS = [-2.85, -3.25]
LON_LIMS = [-60.15, -59.80]


def carregar_serie() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Retorna (anos, meses, série_mensal) com média espacial sobre Manaus."""
    ds = xr.open_dataset(FILE_PATH)

    recorte = ds['precipitation'].sel(
        lat=slice(LAT_LIMS[0], LAT_LIMS[1]),
        lon=slice(LON_LIMS[0], LON_LIMS[1]),
    )

    serie = recorte.mean(dim=("lat", "lon")).compute()

    anos  = serie.time.dt.year.values
    meses = serie.time.dt.month.values
    vals  = serie.values

    return anos, meses, vals


def plotar_heatmap(anos, meses, vals):
    """Heatmap meses (linhas) × anos (colunas)."""
    anos_unicos = np.unique(anos)
    n_anos = len(anos_unicos)

    matriz = np.full((12, n_anos), np.nan)
    for a, m, v in zip(anos, meses, vals):
        col = np.where(anos_unicos == a)[0][0]
        matriz[m - 1, col] = v

    fig, ax = plt.subplots(figsize=(16, 5))

    im = ax.imshow(matriz, aspect="auto", cmap="YlGnBu",
                   vmin=np.nanpercentile(matriz, 5),
                   vmax=np.nanpercentile(matriz, 95))

    cbar = fig.colorbar(im, ax=ax, pad=0.02, shrink=0.9)
    cbar.set_label("Precipitação (mm/mês)", fontsize=11)

    ax.set_xticks(range(n_anos))
    ax.set_xticklabels(anos_unicos, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(12))
    ax.set_yticklabels(MESES_ABREV, fontsize=9)

    ax.set_xlabel("Ano", fontsize=11)
    ax.set_ylabel("Mês", fontsize=11)
    ax.set_title("Precipitação — Média Mensal sobre Manaus/AM (MSWEP 2000–2024)",
                 fontsize=13, fontweight="bold", pad=12)

    plt.tight_layout()
    out = OUT_DIR / "heatmap_precip_meses_anos.png"
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    print(f">>> Heatmap salvo: {out}")


def plotar_tendencia(anos, meses, vals):
    """Série anual com banda de variabilidade mensal e linha de tendência."""
    anos_unicos = np.unique(anos)

    totais_anuais = np.array([vals[anos == a].sum()  for a in anos_unicos])
    desvios       = np.array([vals[anos == a].std()  for a in anos_unicos])

    # Regressão linear
    slope, intercept, r, p, _ = stats.linregress(anos_unicos, totais_anuais)
    tendencia = intercept + slope * anos_unicos

    sig_str = f"p={'<0.05' if p < 0.05 else f'{p:.2f}'}"
    dec_str = f"{slope * 10:+.1f} mm/década"

    fig, ax = plt.subplots(figsize=(13, 5))

    # Banda de variabilidade mensal propagada para o anual
    ax.fill_between(anos_unicos,
                    totais_anuais - desvios * 12,
                    totais_anuais + desvios * 12,
                    alpha=0.2, color="steelblue", label="±1 DP mensal (×12)")

    ax.plot(anos_unicos, totais_anuais, "o-", color="steelblue",
            linewidth=1.8, markersize=5, label="Total anual")

    ax.plot(anos_unicos, tendencia, "--", color="crimson", linewidth=2,
            label=f"Tendência: {dec_str}  ({sig_str})")

    ax.set_xlabel("Ano", fontsize=11)
    ax.set_ylabel("Precipitação (mm/ano)", fontsize=11)
    ax.set_title("Precipitação — Tendência Anual sobre Manaus/AM (MSWEP 2000–2024)",
                 fontsize=13, fontweight="bold", pad=12)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(2))
    ax.xaxis.set_minor_locator(ticker.MultipleLocator(1))
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(fontsize=10)

    plt.tight_layout()
    out = OUT_DIR / "tendencia_precip_anual.png"
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    print(f">>> Tendência salvo: {out}")


def main():
    OUT_DIR.mkdir(exist_ok=True)

    print("Carregando precipitação MSWEP...")
    anos, meses, vals = carregar_serie()

    print("Gerando heatmap meses × anos...")
    plotar_heatmap(anos, meses, vals)

    print("Gerando gráfico de tendência...")
    plotar_tendencia(anos, meses, vals)

    print("\nConcluído.")


if __name__ == "__main__":
    main()
