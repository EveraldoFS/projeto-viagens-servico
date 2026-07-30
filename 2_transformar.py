import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# 1. Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "db_viagens_transparencia")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")

if not DB_PASSWORD:
    print("❌ ERRO: Senha do banco não definida no .env!")
    exit(1)

# Cria a conexão com o banco
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

def converter_para_data(coluna):
    """Converte datas no formato DD/MM/AAAA para o padrão DATE (AAAA-MM-DD) do Postgres"""
    return pd.to_datetime(coluna, format='%d/%m/%Y', errors='coerce').dt.date

def converter_para_decimal(coluna):
    """Garante a conversão de valores numéricos brasileiros (com vírgula) para float/decimal"""
    col_str = coluna.astype(str).str.replace('.', '', regex=False).str.replace(',', '.', regex=False)
    return pd.to_numeric(col_str, errors='coerce').fillna(0.0)

def transformar_e_carregar_silver():
    print("🧹 Iniciando o processo de Transformação (Camada Silver)...")
    
    # ----------------------------------------------------
    # 1. PROCESSANDO E CARREGANDO: silver_viagem
    # ----------------------------------------------------
    print("\n🔄 Transformando dados para silver_viagem...")
    df_raw_viagem = pd.read_sql("SELECT * FROM raw_viagens", con=engine)
    
    df_silver_viagem = pd.DataFrame()
    
    # Mapeamento sincronizado
    df_silver_viagem['id_viagem'] = df_raw_viagem['identificador_processo_viagem'].astype(str).str.strip()
    df_silver_viagem['num_proposta'] = df_raw_viagem['numero_da_proposta_pcdp']
    df_silver_viagem['situacao'] = df_raw_viagem['situacão']
    df_silver_viagem['viagem_urgente'] = df_raw_viagem['viagem_urgente']
    df_silver_viagem['cod_orgao_superior'] = df_raw_viagem['codigo_do_orgão_superior']
    df_silver_viagem['nome_orgao_superior'] = df_raw_viagem['nome_do_orgão_superior'].fillna("NÃO INFORMADO")
    df_silver_viagem['nome_viajante'] = df_raw_viagem['nome']
    df_silver_viagem['cargo'] = df_raw_viagem['cargo'].fillna("NÃO INFORMADO")
    
    df_silver_viagem['data_inicio'] = converter_para_data(df_raw_viagem['periodo_-_data_de_inicio'])
    df_silver_viagem['data_fim'] = converter_para_data(df_raw_viagem['periodo_-_data_de_fim'])
    
    df_silver_viagem['destinos'] = df_raw_viagem['destinos']
    df_silver_viagem['motivo'] = df_raw_viagem['motivo']
    
    df_silver_viagem['valor_diarias'] = converter_para_decimal(df_raw_viagem['valor_diarias'])
    df_silver_viagem['valor_passagens'] = converter_para_decimal(df_raw_viagem['valor_passagens'])
    df_silver_viagem['valor_devolucao'] = converter_para_decimal(df_raw_viagem['valor_devolucão'])
    df_silver_viagem['valor_outros_gastos'] = converter_para_decimal(df_raw_viagem['valor_outros_gastos'])
    
    # Colunas Calculadas
    df_silver_viagem['valor_total'] = (
        df_silver_viagem['valor_diarias'] + 
        df_silver_viagem['valor_passagens'] + 
        df_silver_viagem['valor_outros_gastos']
    )
    
    df_silver_viagem['duracao_dias'] = (
        pd.to_datetime(df_silver_viagem['data_fim']) - pd.to_datetime(df_silver_viagem['data_inicio'])
    ).dt.days.fillna(0).astype(int)
    
    df_silver_viagem = df_silver_viagem.drop_duplicates(subset=['id_viagem'])
    
    df_silver_viagem.to_sql('silver_viagem', con=engine, if_exists='append', index=False)
    print(f"✔️ {len(df_silver_viagem)} registros salvos em silver_viagem.")

    # Lista de IDs válidos para manter a Integridade Referencial
    ids_viagens_validos = set(df_silver_viagem['id_viagem'])

    # ----------------------------------------------------
    # 2. PROCESSANDO E CARREGANDO: silver_pagamento
    # ----------------------------------------------------
    print("\n🔄 Transformando dados para silver_pagamento...")
    df_raw_pag = pd.read_sql("SELECT * FROM raw_pagamentos", con=engine)
    
    df_silver_pag = pd.DataFrame()
    df_silver_pag['id_viagem'] = df_raw_pag['identificador_processo_viagem'].astype(str).str.strip()
    df_silver_pag['num_proposta'] = df_raw_pag['numero_da_proposta_pcdp']
    df_silver_pag['nome_orgao_pagador'] = df_raw_pag['nome_do_orgao_pagador']
    df_silver_pag['nome_ug_pagadora'] = df_raw_pag['nome_da_unidade_gestora_pagadora']
    df_silver_pag['tipo_pagamento'] = df_raw_pag['tipo_de_pagamento'].fillna("NÃO ESPECIFICADO")
    df_silver_pag['valor'] = converter_para_decimal(df_raw_pag['valor'])
    
    df_silver_pag = df_silver_pag[df_silver_pag['id_viagem'].isin(ids_viagens_validos)]
    
    df_silver_pag.to_sql('silver_pagamento', con=engine, if_exists='append', index=False)
    print(f"✔️ {len(df_silver_pag)} registros salvos em silver_pagamento.")

    # ----------------------------------------------------
    # 3. PROCESSANDO E CARREGANDO: silver_passagem
    # ----------------------------------------------------
    print("\n🔄 Transformando dados para silver_passagem...")
    df_raw_pas = pd.read_sql("SELECT * FROM raw_passagens", con=engine)
    
    df_silver_pas = pd.DataFrame()
    df_silver_pas['id_viagem'] = df_raw_pas['identificador_processo_viagem'].astype(str).str.strip()
    df_silver_pas['meio_transporte'] = df_raw_pas['meio_de_transporte']
    df_silver_pas['pais_origem_ida'] = df_raw_pas['pais_-_origem_ida'].fillna("Brasil")
    df_silver_pas['uf_origem_ida'] = df_raw_pas['uf_-_origem_ida']
    df_silver_pas['cidade_origem_ida'] = df_raw_pas['cidade_-_origem_ida']
    df_silver_pas['pais_destino_ida'] = df_raw_pas['pais_-_destino_ida'].fillna("Brasil")
    df_silver_pas['uf_destino_ida'] = df_raw_pas['uf_-_destino_ida']
    df_silver_pas['cidade_destino_ida'] = df_raw_pas['cidade_-_destino_ida']
    df_silver_pas['valor_passagem'] = converter_para_decimal(df_raw_pas['valor_da_passagem'])
    df_silver_pas['taxa_servico'] = converter_para_decimal(df_raw_pas['taxa_de_servico'])
    df_silver_pas['data_emissao'] = converter_para_data(df_raw_pas['data_da_emissão_compra'])
    
    df_silver_pas = df_silver_pas[df_silver_pas['id_viagem'].isin(ids_viagens_validos)]
    
    df_silver_pas.to_sql('silver_passagem', con=engine, if_exists='append', index=False)
    print(f"✔️ {len(df_silver_pas)} registros salvos em silver_passagem.")

    # ----------------------------------------------------
    # 4. PROCESSANDO E CARREGANDO: silver_trecho
    # ----------------------------------------------------
    print("\n🔄 Transformando dados para silver_trecho...")
    df_raw_trecho = pd.read_sql("SELECT * FROM raw_trechos", con=engine)
    
    df_silver_trecho = pd.DataFrame()
    df_silver_trecho['id_viagem'] = df_raw_trecho['identificador_processo_viagem'].astype(str).str.strip()
    df_silver_trecho['sequencia_trecho'] = pd.to_numeric(df_raw_trecho['sequência_trecho'], errors='coerce').fillna(1).astype(int)
    df_silver_trecho['origem_data'] = converter_para_data(df_raw_trecho['origem_-_data'])
    df_silver_trecho['origem_uf'] = df_raw_trecho['origem_-_uf']
    df_silver_trecho['origem_cidade'] = df_raw_trecho['origem_-_cidade']
    df_silver_trecho['destino_data'] = converter_para_data(df_raw_trecho['destino_-_data'])
    df_silver_trecho['destino_uf'] = df_raw_trecho['destino_-_uf']
    df_silver_trecho['destino_cidade'] = df_raw_trecho['destino_-_cidade']
    df_silver_trecho['meio_transporte'] = df_raw_trecho['meio_de_transporte']
    df_silver_trecho['numero_diarias'] = pd.to_numeric(df_raw_trecho['numero_diarias'], errors='coerce').fillna(0.0)
    
    df_silver_trecho = df_silver_trecho[df_silver_trecho['id_viagem'].isin(ids_viagens_validos)]
    df_silver_trecho = df_silver_trecho.drop_duplicates(subset=['id_viagem', 'sequencia_trecho'])
    
    df_silver_trecho.to_sql('silver_trecho', con=engine, if_exists='append', index=False)
    print(f"✔️ {len(df_silver_trecho)} registros salvos em silver_trecho.")

if __name__ == "__main__":
    try:
        # Limpa as tabelas com integridade referencial respeitada
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE silver_trecho, silver_passagem, silver_pagamento, silver_viagem CASCADE;"))
            print("🧹 Dados anteriores da camada Silver limpos para evitar duplicidade.")
            
        transformar_e_carregar_silver()
        print("\n🏆 Processo de ETL - Transformação (Camada Silver) concluído com sucesso!")
    except Exception as e:
        print(f"\n❌ Ocorreu um erro durante a transformação: {e}")