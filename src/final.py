import xarray as xr
import geopandas as gpd
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from pathlib import Path
import numpy as np
import matplotlib.cm as cm
import contextily as cx
import warnings

warnings.filterwarnings("ignore")

# --- 1. CONFIGURAÇÃO DE CAMINHOS ---
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data" / "samet"
SHP_DIR = BASE_DIR / "data" / "shapes"
OUT_DIR = BASE_DIR / "output"
OUT_DIR.mkdir(exist_ok=True)

files = {"TMED": DATA_DIR / "SAMeT_CPTEC_TMED.nc", 
         "TMAX": DATA_DIR / "SAMeT_CPTEC_TMAX.nc", 
         "TMIN": DATA_DIR / "SAMeT_CPTEC_TMIN.nc"}

# Mapeamento para os títulos automáticos
nomes_completos = {
    "TMED": "Temperatura Média",
    "TMAX": "Temperatura Máxima",
    "TMIN": "Temperatura Mínima"
}

# Zoom Manaus Completa
lat_lims = [-3.25, -2.85] 
lon_lims = [-60.15, -59.80]

def gerar_mapas():
    try:
        shapefile_path = list(SHP_DIR.glob("*.shp"))[0]
        manaus_shp = gpd.read_file(shapefile_path).to_crs(epsg=3857)
    except Exception as e:
        print(f"Erro no Shapefile: {e}"); return

    for var_label, file_path in files.items():
        if not file_path.exists(): continue
        
        # Pega o nome extenso baseado na sigla
        nome_extenso = nomes_completos.get(var_label, var_label)
        
        print(f"\nGerando mapa: {var_label} ({nome_extenso})...")
        ds = xr.open_dataset(file_path)
        var_interna = [v for v in ds.data_vars if v not in ['time', 'lat', 'lon', 'crs']][0]

        # 1. Média Temporal e Recorte
        clima_total = ds[var_interna].mean(dim='time')
        clima_recorte = clima_total.sel(lat=slice(lat_lims[0]-0.1, lat_lims[1]+0.1), 
                                       lon=slice(lon_lims[0]-0.1, lon_lims[1]+0.1)).compute()

        # 2. Suavização (Grade Fina)
        lat_min, lat_max = clima_recorte.lat.min().item(), clima_recorte.lat.max().item()
        lon_min, lon_max = clima_recorte.lon.min().item(), clima_recorte.lon.max().item()
        new_lat = np.linspace(lat_min, lat_max, 500)
        new_lon = np.linspace(lon_min, lon_max, 500)
        clima_smooth = clima_recorte.interp(lat=new_lat, lon=new_lon, method='linear')

        media_area = float(clima_smooth.mean())

        # 3. Plotagem
        fig, ax = plt.subplots(figsize=(14, 12), subplot_kw={'projection': ccrs.Mercator()})
        ax.set_extent([lon_lims[0], lon_lims[1], lat_lims[0], lat_lims[1]], crs=ccrs.PlateCarree())

        # Fundo CartoDB
        cx.add_basemap(ax, source=cx.providers.CartoDB.Positron, zoom=12, alpha=0.9)

        # Calor suavizado com contraste 5-95%
        vmin, vmax = float(clima_smooth.quantile(0.05)), float(clima_smooth.quantile(0.95))
        im = clima_smooth.plot.imshow(
            ax=ax, x='lon', y='lat', 
            cmap=cm.get_cmap('Spectral_r', 20), 
            vmin=vmin, vmax=vmax,
            interpolation='bilinear', alpha=0.6,
            transform=ccrs.PlateCarree(),
            add_colorbar=True,
            cbar_kwargs={'label': f'{nome_extenso} (°C)', 'pad': 0.03, 'shrink': 0.6}
        )

        # --- CAIXA DE TEXTO (Média na Área) ---
        texto_media = f"Média na Área: {media_area:.2f} °C"
        ax.text(0.02, 0.97, texto_media, 
                transform=ax.transAxes, 
                fontsize=13, fontweight='bold',
                verticalalignment='top', 
                bbox=dict(boxstyle='round,pad=0.8', facecolor='white', alpha=0.8, edgecolor='gray'))

        # Shape e Grades
        manaus_shp.boundary.plot(ax=ax, color='black', linewidth=2.2, zorder=10)
        gl = ax.gridlines(draw_labels=True, linestyle='--', alpha=0.3, zorder=11)
        gl.top_labels = gl.right_labels = False

        # --- TÍTULO ADAPTADO ---
        
        
        plt.title(f"{nome_extenso} (2000-2026)\nManaus/AM - Área Urbana e Entorno", 
                  fontsize=16, fontweight='bold', pad=25)

        plt.savefig(OUT_DIR / f"mapa_{var_label}_final.png", dpi=300, bbox_inches='tight')
        print(f"   >>> Concluído: {var_label}")
        plt.close()

if __name__ == "__main__":
    gerar_mapas()