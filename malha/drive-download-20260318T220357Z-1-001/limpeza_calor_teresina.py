import pandas as pd
import os

# 1. Caminhos
diretorio_script = os.path.dirname(os.path.abspath(__file__))
arquivo_entrada = os.path.join(diretorio_script, "ranking_setores_calor_teresina.csv")
arquivo_limpo = os.path.join(diretorio_script, "calor_teresina_LIMPO.csv")

# 2. Carregar os dados
df = pd.read_csv(arquivo_entrada)
print(f"📊 Dados originais: {len(df)} linhas.")

# --- INÍCIO DA LIMPEZA ---

# A. Remover linhas onde a Temperatura é nula (NaN)
df = df.dropna(subset=['Temp_Celsius'])

# B. Tratar nomes de Bairros vazios
# Substitui NaN na coluna NM_BAIRRO por 'Nao Informado'
if 'NM_BAIRRO' in df.columns:
    df['NM_BAIRRO'] = df['NM_BAIRRO'].fillna('Zona Rural/Expansao')
    
    # Padronização: Tudo em MAIÚSCULO e sem espaços extras nas pontas
    df['NM_BAIRRO'] = df['NM_BAIRRO'].str.upper().str.strip()

# C. Remover Outliers (Temperaturas irreais)
# Vamos manter apenas o que está entre 15°C e 60°C (ajuste se necessário)
df = df[(df['Temp_Celsius'] > 15) & (df['Temp_Celsius'] < 60)]

# D. Formatação
# Arredondar a temperatura para 2 casas decimais para o artigo ficar elegante
df['Temp_Celsius'] = df['Temp_Celsius'].round(2)

# --- FIM DA LIMPEZA ---

# 3. Salvar e Mostrar Resultados
df.to_csv(arquivo_limpo, index=False)

print(f"✅ Limpeza concluída! {len(df)} linhas restantes.")
print(f"💾 Arquivo limpo salvo em: {arquivo_limpo}")

# Mostrar como ficou o novo Top 5
print("\n--- Visualização dos Dados Limpos ---")
print(df.sort_values(by='Temp_Celsius', ascending=False).head())