import xarray as xr
import geopandas as gpd
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
from pathlib import Path
import numpy as np
import contextily as cx
import imageio.v2 as imageio
import shutil
import warnings

warnings.filterwarnings("ignore")

# --- CONFIGURAÇÃO DE CAMINHOS ---
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data" / "mswp"
SHP_DIR  = BASE_DIR / "data" / "shapes"
OUT_DIR  = BASE_DIR / "output"
TEMP_DIR = OUT_DIR / "temp_frames_precip"

FILE_PATH = DATA_DIR / "MSWEP_ANOM_AS.nc"

# Zoom Manaus Completa (lat decrescente no MSWEP — slice invertido)
LAT_LIMS = [-2.85, -3.25]   # norte → sul (ordem do eixo)
LON_LIMS = [-60.15, -59.80]

meses_pt = {
    'January': 'Janeiro', 'February': 'Fevereiro', 'March': 'Março',
    'April': 'Abril', 'May': 'Maio', 'June': 'Junho',
    'July': 'Julho', 'August': 'Agosto', 'September': 'Setembro',
    'October': 'Outubro', 'November': 'Novembro', 'December': 'Dezembro'
}


def gerar_gif_precip():
    # Preparar pastas
    OUT_DIR.mkdir(exist_ok=True)
    shutil.rmtree(TEMP_DIR, ignore_errors=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    try:
        shapefile_path = list(SHP_DIR.glob("*.shp"))[0]
        manaus_shp = gpd.read_file(shapefile_path).to_crs(epsg=3857)
    except Exception as e:
        print(f"Erro: Shapefile não encontrado — {e}"); return

    ds = xr.open_dataset(FILE_PATH)
    print(f"Iniciando processamento de {len(ds.time)} meses...")

    # Escala fixa simétrica em torno de zero (dados de anomalia)
    precip_total = ds['precipitation'].sel(
        lat=slice(LAT_LIMS[0] + 0.2, LAT_LIMS[1] - 0.2),
        lon=slice(LON_LIMS[0] - 0.2, LON_LIMS[1] + 0.2)
    ).compute()
    abs_max = float(np.nanpercentile(np.abs(precip_total.values), 95))
    vmin, vmax = -abs_max, abs_max

    lista_frames = []

    for i in range(len(ds.time)):
        # 1. Dados e Data
        mes_eng = ds.time.dt.strftime('%B').values[i]
        ano     = ds.time.dt.strftime('%Y').values[i]
        mes_pt  = meses_pt.get(str(mes_eng), str(mes_eng))
        data_str = f"{mes_pt} de {ano}"

        # 2. Recorte espacial com buffer para cobrir toda a extensão do mapa
        precip_rec = ds['precipitation'].isel(time=i).sel(
            lat=slice(LAT_LIMS[0] + 0.2, LAT_LIMS[1] - 0.2),
            lon=slice(LON_LIMS[0] - 0.2, LON_LIMS[1] + 0.2)
        ).compute()

        # 3. Suavização
        lats = precip_rec.lat.values
        lons = precip_rec.lon.values
        new_lat = np.linspace(lats.min(), lats.max(), 500)
        new_lon = np.linspace(lons.min(), lons.max(), 500)
        precip_smooth = precip_rec.interp(lat=new_lat, lon=new_lon, method='linear')

        # 4. Média para exibição (escala vmin/vmax já fixada acima)
        media_area = float(precip_smooth.mean())

        # 5. Plotagem
        fig, ax = plt.subplots(figsize=(12, 10), subplot_kw={'projection': ccrs.Mercator()})
        ax.set_extent([LON_LIMS[0], LON_LIMS[1], -3.25, -2.85], crs=ccrs.PlateCarree())

        cx.add_basemap(ax, source=cx.providers.CartoDB.Positron, zoom=12, alpha=0.9)

        precip_smooth.plot.imshow(
            ax=ax, x='lon', y='lat',
            cmap='RdBu',
            vmin=vmin, vmax=vmax,
            interpolation='bilinear', alpha=0.65,
            transform=ccrs.PlateCarree(),
            add_colorbar=True,
            cbar_kwargs={'label': 'Anomalia de Precipitação (mm/mês)', 'pad': 0.03, 'shrink': 0.6}
        )

        manaus_shp.boundary.plot(ax=ax, color='black', linewidth=2, zorder=10)

        texto = f"{data_str}\nMédia na Área: {media_area:.1f} mm/mês"
        ax.text(0.02, 0.96, texto, transform=ax.transAxes, fontsize=12, fontweight='bold',
                verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

        plt.title("Anomalia de Precipitação — Evolução Mensal\nManaus/AM (MSWEP 2000–2024)",
                  fontsize=14, fontweight='bold', pad=15)

        frame_file = TEMP_DIR / f"f_{i:03d}.png"
        plt.savefig(frame_file, dpi=100, bbox_inches='tight')
        plt.close(fig)

        lista_frames.append(frame_file)
        if i % 12 == 0:
            print(f"-> Processando ano {ano}...")

    # --- COMPILAÇÃO DO GIF ---
    print("\nFinalizando GIF... aguarde.")
    gif_name = OUT_DIR / "animacao_precip_Manaus.gif"

    with imageio.get_writer(gif_name, mode='I', fps=4) as writer:
        for filename in lista_frames:
            image = imageio.imread(filename)
            writer.append_data(image)

    print(f"\n>>> GIF Criado: {gif_name}")

    try:
        shutil.rmtree(TEMP_DIR)
    except Exception as e:
        print(f"Aviso: Não foi possível deletar os frames temporários — {e}")


if __name__ == "__main__":
    gerar_gif_precip()
