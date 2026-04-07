import xarray as xr
import geopandas as gpd
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
from pathlib import Path
import numpy as np
import matplotlib.cm as cm
import contextily as cx
import imageio.v2 as imageio # Versão mais estável para Windows
import shutil
import warnings

warnings.filterwarnings("ignore")

# --- 1. CONFIGURAÇÃO DE CAMINHOS ---
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data" / "samet"
SHP_DIR = BASE_DIR / "data" / "shapes"
OUT_DIR = BASE_DIR / "output"
# Usamos uma pasta temporária simples para evitar conflitos com o OneDrive
TEMP_DIR = Path("C:/Temp/frames_manaus") 

# Criar pastas garantindo permissões
OUT_DIR.mkdir(exist_ok=True)
if TEMP_DIR.exists():
    shutil.rmtree(TEMP_DIR) # Limpa rodadas anteriores presas
TEMP_DIR.mkdir(parents=True, exist_ok=True)

meses_pt = {
    'January': 'Janeiro', 'February': 'Fevereiro', 'March': 'Março', 
    'April': 'Abril', 'May': 'Maio', 'June': 'Junho', 
    'July': 'Julho', 'August': 'Agosto', 'September': 'Setembro', 
    'October': 'Outubro', 'November': 'Novembro', 'December': 'Dezembro'
}

# Configuração da Variável
VAR_ALVO = "TMAX" # Mude para TMIN ou TMED conforme necessário
FILE_PATH = DATA_DIR / f"SAMeT_CPTEC_{VAR_ALVO}_2000_2026.nc"
NOMES_LONGOS = {"TMAX": "Temperatura Máxima", "TMIN": "Temperatura Mínima", "TMED": "Temperatura Média"}

# Zoom Manaus Completa
lat_lims = [-3.25, -2.85] 
lon_lims = [-60.15, -59.80]

def gerar_gif_hd():
    try:
        shapefile_path = list(SHP_DIR.glob("*.shp"))[0]
        manaus_shp = gpd.read_file(shapefile_path).to_crs(epsg=3857)
    except:
        print("Erro: Shapefile não encontrado."); return

    ds = xr.open_dataset(FILE_PATH)
    var_interna = [v for v in ds.data_vars if v not in ['time', 'lat', 'lon', 'crs']][0]
    nome_extenso = NOMES_LONGOS.get(VAR_ALVO, VAR_ALVO)
    
    lista_frames = []

    print(f"Iniciando processamento de {len(ds.time)} meses...")

    for i in range(len(ds.time)):
        # 1. Dados e Data
        mes_eng = ds.time.dt.strftime('%B').values[i]
        ano = ds.time.dt.strftime('%Y').values[i]
        mes_pt = meses_pt.get(str(mes_eng), str(mes_eng))
        data_str = f"{mes_pt} de {ano}"

        subset = ds[var_interna].isel(time=i)
        clima_rec = subset.sel(lat=slice(lat_lims[0]-0.1, lat_lims[1]+0.1), 
                               lon=slice(lon_lims[0]-0.1, lon_lims[1]+0.1)).compute()

        # 2. Suavização (Grade de 300 pontos para equilíbrio entre qualidade/velocidade)
        lats, lons = clima_rec.lat.values, clima_rec.lon.values
        new_lat = np.linspace(lats.min().item(), lats.max().item(), 300)
        new_lon = np.linspace(lons.min().item(), lons.max().item(), 300)
        clima_smooth = clima_rec.interp(lat=new_lat, lon=new_lon, method='linear')

        # 3. Média e Escala Dinâmica (Igual ao script anterior)
        media_area = float(clima_smooth.mean())
        vmin = float(clima_smooth.quantile(0.05))
        vmax = float(clima_smooth.quantile(0.95))

        # 4. Plotagem
        fig, ax = plt.subplots(figsize=(12, 10), subplot_kw={'projection': ccrs.Mercator()})
        ax.set_extent([lon_lims[0], lon_lims[1], lat_lims[0], lat_lims[1]], crs=ccrs.PlateCarree())

        # Fundo CartoDB
        cx.add_basemap(ax, source=cx.providers.CartoDB.Positron, zoom=12, alpha=0.9)

        # Calor com a escala dinâmica restaurada
        im = clima_smooth.plot.imshow(
            ax=ax, x='lon', y='lat', cmap='Spectral_r', 
            vmin=vmin, vmax=vmax,
            interpolation='bilinear', alpha=0.6, transform=ccrs.PlateCarree(),
            add_colorbar=True, cbar_kwargs={'label': f'{nome_extenso} (°C)', 'pad': 0.03, 'shrink': 0.6}
        )

        # Adiciona Shapefile
        manaus_shp.boundary.plot(ax=ax, color='black', linewidth=2, zorder=10)

        # Caixa de Texto Superior Esquerda
        texto = f"{data_str}\nMédia na Área: {media_area:.2f} °C"
        ax.text(0.02, 0.96, texto, transform=ax.transAxes, fontsize=12, fontweight='bold',
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

        plt.title(f"{VAR_ALVO} ({nome_extenso}) - Evolução Mensal", fontsize=14, fontweight='bold', pad=15)

        # Salva o frame
        frame_file = TEMP_DIR / f"f_{i:03d}.png"
        plt.savefig(frame_file, dpi=100, bbox_inches='tight')
        plt.close(fig)
        
        lista_frames.append(frame_file)
        if i % 12 == 0: print(f"-> Processando ano {ano}...")

    # --- COMPILAÇÃO DO GIF ---
    print("\nFinalizando GIF... aguarde.")
    gif_name = OUT_DIR / f"animacao_{VAR_ALVO}_Manaus_Dinamico.gif"
    
    with imageio.get_writer(gif_name, mode='I', fps=4) as writer:
        for filename in lista_frames:
            image = imageio.imread(filename)
            writer.append_data(image)

    print(f"\n>>> GIF Criado: {gif_name}")
    
    # Tenta limpar a pasta temporária
    try:
        shutil.rmtree(TEMP_DIR)
    except:
        print("Aviso: Não foi possível deletar os frames temporários (arquivos em uso).")

if __name__ == "__main__":
    gerar_gif_hd()