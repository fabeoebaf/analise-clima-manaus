# Análise Climática de Manaus

Projeto desenvolvido no **LabClim** (Laboratório de Climatologia) da Universidade do Estado do Amazonas (UEA), para análise e visualização de dados de temperatura da área urbana de Manaus/AM.

## 🛠️ Instalação e Requisitos

Certifique-se de ter o Python 3.9+ instalado. Recomenda-se o uso de um ambiente virtual (venv).

```bash
git clone https://github.com/LabClimUEA/analise-clima-manaus.git
cd analise-clima-manaus
pip install -r requirements.txt
```

> As principais bibliotecas utilizadas são: `xarray`, `cartopy`, `geopandas`, `contextily`, `imageio`, `scipy` e `matplotlib`.

## 📖 Como Utilizar

### Gerar Mapas Estáticos

Gera mapas de temperatura média, máxima e mínima (média temporal do período completo) com suavização e fundo de mapa:

```bash
python src/final.py
```

### Gerar Animação (GIF)

Percorre todos os time-steps do arquivo NetCDF e compila um GIF na pasta `output/`:

```bash
python src/plot_clima_manaus.py
```

Para alternar entre `TMAX`, `TMIN` ou `TMED`, edite a variável `VAR_ALVO` no início do script.

## 🔬 Metodologia e Dados

Os dados utilizados são do **SAMeT** (South America Regional Reanalysis), fornecidos pelo CPTEC/INPE.

- **Resolução Espacial:** 5 km × 5 km
- **Resolução Temporal:** Mensal

Os mapas utilizam interpolação bilinear para representação de gradientes térmicos urbanos, facilitando a identificação de núcleos de calor densos em comparação com áreas de floresta e corpos d'água.

## 🎓 Institucional

- **Pesquisador:** Fábio
- **Instituição:** UEA — Escola Superior de Tecnologia (EST)
- **Localização:** Manaus, AM
