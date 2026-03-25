1. Infraestrutura e Conexão
Google Earth Engine (GEE): Autenticamos seu projeto dengue-x-calor e conectamos o Python aos supercomputadores do Google.

Ambiente Local: Configuramos os caminhos no seu Linux para ler arquivos espaciais (.shp) e salvar resultados (.csv e .html).

2. Processamento de Satélite (O "Motor")
Dados: Utilizamos o Landsat 8 (C02 T1_L2), o satélite mais confiável para estudos urbanos.

Filtro Temporal: Focamos no B-R-O Bró de 2023 (setembro a dezembro), o período mais crítico para Teresina.

Física do Clima: Aplicamos os fatores de escala oficiais para converter radiância em LST (Land Surface Temperature), chegando ao valor real em graus Celsius.

3. Refinamento Geográfico (A Grande Evolução)
Escala Municipal: Começamos vendo Teresina como um todo (média de 42,3°C).

Escala Micro (Setores): Evoluímos para a Malha Censitária do IBGE 2022, dividindo a cidade em 1.531 setores. Isso permitiu identificar que áreas como o Parque Brasil chegam a picos de quase 53°C, enquanto outras áreas são bem "menos quentes".

4. Tratamento de Dados (Data Science)
Resolução de Erros: Superamos o erro técnico de "input raster" usando processamento direto no servidor (map e reduceRegion).

Limpeza: Padronizamos os nomes dos bairros em maiúsculas, removemos valores nulos e arredondamos as temperaturas.
