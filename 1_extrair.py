import os
import zipfile
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# 1. Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "db_viagens_transparencia")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Valida se a senha foi configurada
if not DB_PASSWORD:
    print("❌ ERRO: A senha do banco de dados (DB_PASSWORD) não foi definida no arquivo .env!")
    exit(1)

# 2. Cria a conexão com o PostgreSQL
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

# Caminho do arquivo zip e mapeamento dos CSVs para as tabelas
ZIP_PATH = os.path.join("data", "viagens_2025_6meses.zip")

# Dicionário mapeando o nome do arquivo CSV dentro do ZIP para a respectiva tabela RAW
MAPEAMENTO_TABELAS = {
    "2025_Viagem.csv": "raw_viagens",
    "2025_Passagem.csv": "raw_passagens",
    "2025_Trecho.csv": "raw_trechos",
    "2025_Pagamento.csv": "raw_pagamentos"
}

def extrair_e_carregar():
    # Levantar erro real se o arquivo ZIP não existir
    if not os.path.exists(ZIP_PATH):
        raise FileNotFoundError(
            f"O arquivo ZIP não foi encontrado em: '{ZIP_PATH}'. "
            f"Verifique se a pasta 'data' existe e se o arquivo 'viagens_2025_6meses.zip' está dentro dela!"
        )

    print("🚀 Iniciando o processo de extração e carga...")
    total_geral_inserido = 0
    
    # Abre o arquivo ZIP
    with zipfile.ZipFile(ZIP_PATH, 'r') as z:
        arquivos_no_zip = z.namelist()
        print(f"📦 Arquivos encontrados no zip: {arquivos_no_zip}")
        
        for csv_nome, tabela_destino in MAPEAMENTO_TABELAS.items():
            if csv_nome not in arquivos_no_zip:
                print(f"⚠️ Aviso: O arquivo '{csv_nome}' não foi encontrado no ZIP. Pulando...")
                continue
                
            print(f"\n📥 Extraindo e carregando {csv_nome} para a tabela {tabela_destino}...")
            
            # Abre o arquivo CSV de dentro do ZIP sem descompactar no disco (leitura em memória)
            with z.open(csv_nome) as f:
                # Lendo em "chunks" (blocos de 50.000 linhas) para poupar memória RAM
                chunk_iter = pd.read_csv(
                    f, 
                    sep=';', 
                    encoding='latin1', 
                    chunksize=50000, 
                    low_memory=False
                )
                
                total_linhas = 0
                primeiro_bloco = True
                
                for chunk in chunk_iter:
                    # Limpa os nomes das colunas para minúsculo e sem acentos
                    chunk.columns = [
                        col.strip()
                           .lower()
                           .replace(' ', '_')
                           .replace('/', '_')
                           .replace('(', '')
                           .replace(')', '')
                           .replace('ª', '')
                           .replace('º', '')
                           .replace('á', 'a')
                           .replace('é', 'e')
                           .replace('í', 'i')
                           .replace('ó', 'o')
                           .replace('ú', 'u')
                           .replace('ç', 'c')
                        for col in chunk.columns
                    ]
                    
                    # Dicionário dinâmico básico para unificar o ID da viagem entre as tabelas
                    correcoes_finais = {
                        'identificador_do_processo_de_viagem': 'identificador_processo_viagem'
                    }
                    chunk = chunk.rename(columns=correcoes_finais)
                    
                    # Trata colunas de valor que possam vir com vírgula decimal do padrão brasileiro
                    for col in chunk.columns:
                        if 'valor' in col or 'taxa' in col:
                            chunk[col] = chunk[col].astype(str).str.replace('.', '', regex=False)
                            chunk[col] = chunk[col].str.replace(',', '.', regex=False)
                            chunk[col] = pd.to_numeric(chunk[col], errors='coerce')
                    
                    # SALVAMENTO INTELIGENTE:
                    # Na primeira parte do arquivo, usamos 'replace' para criar/recriar a tabela com as colunas certas.
                    # Nas próximas partes (chunks) do mesmo arquivo, usamos 'append' para adicionar o resto dos dados.
                    if primeiro_bloco:
                        chunk.to_sql(tabela_destino, con=engine, if_exists='replace', index=False)
                        primeiro_bloco = False
                    else:
                        chunk.to_sql(tabela_destino, con=engine, if_exists='append', index=False)
                        
                    total_linhas += len(chunk)
                    total_geral_inserido += len(chunk)
                    print(f"✔️ {total_linhas} linhas processadas para {tabela_destino}...")
                    
            print(f"🎉 Concluído! Tabela {tabela_destino} carregada com sucesso.")
            
    # Se terminar o loop e nenhuma linha foi inserida, avisa!
    if total_geral_inserido == 0:
        raise ValueError("Nenhum dado foi inserido. Verifique se os nomes dos CSVs no seu arquivo ZIP batem com a lista mapeada!")

if __name__ == "__main__":
    try:
        extrair_e_carregar()
        print("\n🏆 Processo de ETL - Extração concluído com sucesso total!")
    except Exception as e:
        print(f"\n❌ Ocorreu um erro real durante a execução: \n👉 {e}")