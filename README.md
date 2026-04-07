# Análise Climática de Manaus

Projeto desenvolvido no **LabClim** (Laboratório de Climatologia) da Universidade do Estado do Amazonas (UEA), para análise e visualização de dados de temperatura e precipitação da área urbana de Manaus/AM.

## 🛠️ Instalação e Requisitos

Certifique-se de ter o Python 3.9+ instalado. Recomenda-se o uso de um ambiente virtual (venv).

```bash
git clone https://github.com/LabClimUEA/analise-clima-manaus.git
cd analise-clima-manaus
pip install -r requirements.txt
```

> As principais bibliotecas utilizadas são: `xarray`, `cartopy`, `geopandas`, `contextily`, `imageio`, `scipy` e `matplotlib`.

## 📖 Como Utilizar

### GIF de Temperatura (SAMeT/CPTEC)

Gera uma animação mensal com mapa espacial de temperatura sobre Manaus:

```bash
python src/plot_clima_manaus.py
```

Para alternar entre `TMAX`, `TMIN` ou `TMED`, edite `VAR_ALVO` no início do script. Output: `output/animacao_<VAR>_Manaus_Dinamico.gif`.

### Análise Temporal de Temperatura

Gera dois gráficos: heatmap de meses × anos e série anual com tendência linear:

```bash
python src/analise_temporal.py
```

Para alternar a variável, edite `VAR_ALVO` no início do script. Outputs em `output/`.

### GIF de Precipitação (MSWEP)

Gera uma animação mensal com mapa espacial de precipitação sobre Manaus:

```bash
python src/plot_precip_manaus.py
```

Output: `output/animacao_precip_Manaus.gif`.

## 🔬 Metodologia e Dados

### Temperatura — SAMeT (CPTEC/INPE)

- **Resolução Espacial:** 5 km × 5 km
- **Resolução Temporal:** Mensal (2000–2026)
- Variáveis: TMAX, TMIN, TMED

### Precipitação — MSWEP

- **Resolução Espacial:** ~10 km × 10 km
- **Resolução Temporal:** Mensal (2000–2024)
- Variável: precipitação (mm/mês)

Os mapas utilizam interpolação bilinear (grade 300×300) para representação de gradientes urbanos, com escala de cores dinâmica por frame para maximizar o contraste espacial (ilhas de calor, variação de precipitação).

## 🎓 Institucional

- **Pesquisador:** Fábio
- **Instituição:** UEA — Escola Superior de Tecnologia (EST)
- **Localização:** Manaus, AM
