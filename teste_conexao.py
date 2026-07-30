import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "db_viagens_transparencia")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

tabelas = ['raw_pagamentos', 'raw_passagens', 'raw_trechos']

try:
    with engine.connect() as conn:
        print("✅ Conectado com sucesso ao banco!")
        for tabela in tabelas:
            query = text(f"""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = '{tabela}'
                ORDER BY ordinal_position;
            """)
            colunas = conn.execute(query).fetchall()
            print(f"\n📋 Colunas encontradas na tabela '{tabela}':")
            for col in colunas:
                print(f" - {col[0]}")
except Exception as e:
    print(f"❌ Erro: {e}")