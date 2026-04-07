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
DATA_DIR = BASE_DIR / "data" / "samet"
OUT_DIR  = BASE_DIR / "output"

VAR_ALVO = "TMIN"  # Mude para TMIN ou TMED conforme necessário
NOMES_LONGOS = {
    "TMAX": "Temperatura Máxima",
    "TMIN": "Temperatura Mínima",
    "TMED": "Temperatura Média",
}
MESES_ABREV = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
               "Jul", "Ago", "Set", "Out", "Nov", "Dez"]

# Recorte espacial — Manaus
LAT_LIMS = [-3.25, -2.85]
LON_LIMS = [-60.15, -59.80]


def carregar_serie(var_alvo: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Retorna (anos, meses, série_mensal) com média espacial sobre Manaus."""
    file_path = DATA_DIR / f"SAMeT_CPTEC_{var_alvo}_2000_2026.nc"
    ds = xr.open_dataset(file_path)

    var_interna = [v for v in ds.data_vars if v not in ("time", "lat", "lon", "crs")][0]

    recorte = ds[var_interna].sel(
        lat=slice(LAT_LIMS[0], LAT_LIMS[1]),
        lon=slice(LON_LIMS[0], LON_LIMS[1]),
    )

    # Média espacial → série temporal mensal
    serie = recorte.mean(dim=("lat", "lon")).compute()

    anos  = serie.time.dt.year.values
    meses = serie.time.dt.month.values
    vals  = serie.values

    return anos, meses, vals


def plotar_heatmap(anos, meses, vals, nome_extenso, var_alvo):
    """Heatmap meses (linhas) × anos (colunas)."""
    anos_unicos  = np.unique(anos)
    n_anos, n_meses = len(anos_unicos), 12

    matriz = np.full((n_meses, n_anos), np.nan)
    for i, (a, m, v) in enumerate(zip(anos, meses, vals)):
        col = np.where(anos_unicos == a)[0][0]
        matriz[m - 1, col] = v

    fig, ax = plt.subplots(figsize=(16, 5))

    im = ax.imshow(matriz, aspect="auto", cmap="Spectral_r",
                   vmin=np.nanpercentile(matriz, 5),
                   vmax=np.nanpercentile(matriz, 95))

    cbar = fig.colorbar(im, ax=ax, pad=0.02, shrink=0.9)
    cbar.set_label(f"{nome_extenso} (°C)", fontsize=11)

    ax.set_xticks(range(n_anos))
    ax.set_xticklabels(anos_unicos, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(12))
    ax.set_yticklabels(MESES_ABREV, fontsize=9)

    ax.set_xlabel("Ano", fontsize=11)
    ax.set_ylabel("Mês", fontsize=11)
    ax.set_title(f"{nome_extenso} — Média Mensal sobre Manaus/AM (2000–2026)",
                 fontsize=13, fontweight="bold", pad=12)

    plt.tight_layout()
    out = OUT_DIR / f"heatmap_{var_alvo}_meses_anos.png"
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    print(f">>> Heatmap salvo: {out}")


def plotar_tendencia(anos, meses, vals, nome_extenso, var_alvo):
    """Série anual com banda de variabilidade mensal e linha de tendência."""
    anos_unicos = np.unique(anos)

    medias_anuais = np.array([vals[anos == a].mean() for a in anos_unicos])
    desvios       = np.array([vals[anos == a].std()  for a in anos_unicos])

    # Regressão linear
    slope, intercept, r, p, _ = stats.linregress(anos_unicos, medias_anuais)
    tendencia = intercept + slope * anos_unicos

    # Significância
    sig_str = f"p={'<0.05' if p < 0.05 else f'{p:.2f}'}"
    dec_str = f"{slope * 10:+.3f} °C/década"

    fig, ax = plt.subplots(figsize=(13, 5))

    # Banda de variabilidade (±1 desvio padrão mensal)
    ax.fill_between(anos_unicos,
                    medias_anuais - desvios,
                    medias_anuais + desvios,
                    alpha=0.2, color="steelblue", label="±1 DP mensal")

    # Série anual
    ax.plot(anos_unicos, medias_anuais, "o-", color="steelblue",
            linewidth=1.8, markersize=5, label="Média anual")

    # Tendência linear
    ax.plot(anos_unicos, tendencia, "--", color="crimson", linewidth=2,
            label=f"Tendência: {dec_str}  ({sig_str})")

    ax.set_xlabel("Ano", fontsize=11)
    ax.set_ylabel(f"{nome_extenso} (°C)", fontsize=11)
    ax.set_title(f"{nome_extenso} — Tendência Anual sobre Manaus/AM (2000–2026)",
                 fontsize=13, fontweight="bold", pad=12)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(2))
    ax.xaxis.set_minor_locator(ticker.MultipleLocator(1))
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(fontsize=10)

    plt.tight_layout()
    out = OUT_DIR / f"tendencia_{var_alvo}_anual.png"
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    print(f">>> Tendência salvo: {out}")


def main():
    OUT_DIR.mkdir(exist_ok=True)
    nome_extenso = NOMES_LONGOS[VAR_ALVO]

    print(f"Carregando {VAR_ALVO}...")
    anos, meses, vals = carregar_serie(VAR_ALVO)

    print("Gerando heatmap meses × anos...")
    plotar_heatmap(anos, meses, vals, nome_extenso, VAR_ALVO)

    print("Gerando gráfico de tendência...")
    plotar_tendencia(anos, meses, vals, nome_extenso, VAR_ALVO)

    print("\nConcluído.")


if __name__ == "__main__":
    main()
