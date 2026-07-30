-- ============================================================
-- PROJETO VIAGENS A SERVIÇO - CAMADA SILVER (PostgreSQL)
-- Arquivo: 0_criar_banco.sql
-- Objetivo: Criar as tabelas relacionais com PKs, FKs e Constraints
-- ============================================================

-- 1. Tabela Dimensão: Órgão
CREATE TABLE IF NOT EXISTS silver_orgao (
    id_orgao SERIAL PRIMARY KEY,
    codigo_orgao VARCHAR(20) NOT NULL UNIQUE,          -- Constraint 1 & 2: NOT NULL + UNIQUE
    nome_orgao VARCHAR(255) NOT NULL,                  -- Constraint 3: NOT NULL
    data_criacao_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP -- Constraint 4: DEFAULT
);

-- 2. Tabela Dimensão: Viajante
CREATE TABLE IF NOT EXISTS silver_viajante (
    id_viajante SERIAL PRIMARY KEY,
    cpf_mascarado VARCHAR(14) NOT NULL UNIQUE,         -- Constraint: NOT NULL + UNIQUE
    nome_viajante VARCHAR(255) NOT NULL,
    cargo_funcao VARCHAR(150) DEFAULT 'NAO INFORMADO'  -- Constraint: DEFAULT
);

-- 3. Tabela Fato: Viagens
CREATE TABLE IF NOT EXISTS silver_viagem (
    id_viagem SERIAL PRIMARY KEY,
    codigo_viagem VARCHAR(50) NOT NULL UNIQUE,         -- Constraint: UNIQUE
    id_orgao INTEGER NOT NULL,
    id_viajante INTEGER NOT NULL,
    data_inicio DATE NOT NULL,
    data_fim DATE NOT NULL,
    situacao VARCHAR(50) DEFAULT 'REALIZADA',          -- Constraint: DEFAULT
    motivo_viagem TEXT,
    
    -- Foreign Keys (Chaves Estrangeiras)
    CONSTRAINT fk_viagem_orgao FOREIGN KEY (id_orgao) 
        REFERENCES silver_orgao(id_orgao) ON DELETE RESTRICT,
    CONSTRAINT fk_viagem_viajante FOREIGN KEY (id_viajante) 
        REFERENCES silver_viajante(id_viajante) ON DELETE RESTRICT,
        
    -- Constraints de Validação (CHECK)
    CONSTRAINT chk_datas_validas CHECK (data_fim >= data_inicio),               -- Constraint 5: CHECK de Datas
    CONSTRAINT chk_situacao_valida CHECK (situacao IN ('REALIZADA', 'CANCELADA', 'EM_ANDAMENTO')) -- Constraint 6: CHECK de Status
);

-- 4. Tabela Fato: Despesas / Pagamentos
CREATE TABLE IF NOT EXISTS silver_despesa (
    id_despesa SERIAL PRIMARY KEY,
    id_viagem INTEGER NOT NULL,
    valor_diarias NUMERIC(10, 2) NOT NULL DEFAULT 0.00,  -- Constraint: DEFAULT
    valor_passagens NUMERIC(10, 2) NOT NULL DEFAULT 0.00,
    valor_outros NUMERIC(10, 2) NOT NULL DEFAULT 0.00,
    valor_total NUMERIC(10, 2) NOT NULL,
    
    -- Foreign Key
    CONSTRAINT fk_despesa_viagem FOREIGN KEY (id_viagem) 
        REFERENCES silver_viagem(id_viagem) ON DELETE CASCADE,
        
    -- Constraints de Validação financeiras (CHECK)
    CONSTRAINT chk_valor_diarias_positivo CHECK (valor_diarias >= 0),   -- Constraint 7: CHECK >= 0
    CONSTRAINT chk_valor_passagens_positivo CHECK (valor_passagens >= 0),
    CONSTRAINT chk_valor_outros_positivo CHECK (valor_outros >= 0),
    CONSTRAINT chk_valor_total_positivo CHECK (valor_total >= 0)        -- Constraint 8: CHECK >= 0
);
