import ee
import geemap
import geopandas as gpd
import os
import pandas as pd

# 1. Configurações de Identificação e Caminhos
projeto_id = 'dengue-x-calor' 

# DEFINE O DIRETÓRIO ONDE O SCRIPT ESTÁ (Caminho para salvar CSV e HTML)
diretorio_script = os.path.dirname(os.path.abspath(__file__))

# CAMINHO DO SHAPEFILE (Conforme seu print do VS Code)
caminho_shp = os.path.expanduser("~/dev/datascience/dados_censitarios/PI_setores_CD2022/PI_setores_CD2022.shp")

try:
    ee.Initialize(project=projeto_id)
    print("✅ Conectado ao Google Earth Engine!")
except Exception as e:
    print(f"❌ Erro de conexão: {e}")

# 2. Carregar Setores Censitários
if not os.path.exists(caminho_shp):
    print(f"❌ Erro: Arquivo não encontrado em: {caminho_shp}")
    exit()

print(f"📂 Lendo setores: {caminho_shp}")
gdf_pi = gpd.read_file(caminho_shp)

# Filtro de Teresina (Código IBGE: 2211001)
teresina_setores = gdf_pi[gdf_pi['CD_MUN'] == '2211001'].copy()

if teresina_setores.empty:
    print("⚠️ Teresina não encontrada! Colunas disponíveis:", gdf_pi.columns)
    exit()
else:
    print(f"📍 {len(teresina_setores)} setores carregados em Teresina.")

# 3. Processamento de Satélite
# Converter GDF para FeatureCollection do Earth Engine
teresina_ee = geemap.gdf_to_ee(teresina_setores)

data_inicio, data_fim = '2023-09-01', '2023-12-31'
colecao = (ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")
           .filterBounds(teresina_ee)
           .filterDate(data_inicio, data_fim)
           .filter(ee.Filter.lt('CLOUD_COVER', 10)))

# Pegar projeção e calcular mediana
proj_ref = colecao.first().projection()
imagem_bruta = colecao.median().clip(teresina_ee)

# Criar imagem de temperatura (LST)
lst_celsius = ee.Image(
    imagem_bruta.select('ST_B10')
    .multiply(0.00341802).add(149).subtract(273.15)
).setDefaultProjection(proj_ref)

# 4. Cálculo das Médias por Setor (Método Robusto via Map)
print(f"📊 Processando {len(teresina_setores)} setores no servidor Google... (Aguarde)")
caminho_csv = os.path.join(diretorio_script, "ranking_setores_calor_teresina.csv")

try:
    # Função interna para o Earth Engine calcular a média por setor
    def calcular_media(feature):
        media = lst_celsius.reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=feature.geometry(),
            scale=30,
            maxPixels=1e9
        )
        return feature.set(media)

    # Executa o cálculo no servidor
    setores_com_temp = teresina_ee.map(calcular_media)

    # Baixa os resultados convertendo para DataFrame
    print("📥 Baixando resultados finais...")
    df_final = geemap.ee_to_df(setores_com_temp)

    if not df_final.empty:
        # Renomeia a coluna de temperatura (ST_B10 é o nome padrão da banda)
        if 'ST_B10' in df_final.columns:
            df_final = df_final.rename(columns={'ST_B10': 'Temp_Celsius'})
        
        # Filtra colunas importantes (ajuste conforme o que vier no seu SHP)
        colunas_final = ['CD_SETOR', 'NM_BAIRRO', 'Temp_Celsius']
        df_csv = df_final[[c for c in colunas_final if c in df_final.columns]]
        
        # Salva o CSV
        df_csv.to_csv(caminho_csv, index=False)
        print(f"💾 SUCESSO! Tabela gerada em: {caminho_csv}")
        print("\n--- SETORES MAIS QUENTES (TOP 10) ---")
        print(df_csv.sort_values(by='Temp_Celsius', ascending=False).head(10))
    else:
        print("❌ O servidor retornou uma tabela vazia.")

except Exception as e:
    print(f"❌ Erro no processamento: {e}")

# 5. Salvar Mapa Visual
caminho_html = os.path.join(diretorio_script, "mapa_setores_calor.html")
Map = geemap.Map(center=[-5.09, -42.80], zoom=12)
Map.addLayer(lst_celsius, {'min': 30, 'max': 48, 'palette': ['blue', 'yellow', 'red']}, 'Calor LST')
Map.save(caminho_html)
print(f"🌐 Mapa visual salvo em: {caminho_html}")