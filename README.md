# 📊 Projeto de Análise de Viagens a Serviço (Portal da Transparência 2025)

Este repositório contém o pipeline completo de Engenharia e Análise de Dados para extração, tratamento e análise dos gastos com viagens a serviço do Governo Federal brasileiro em 2025.

---

## 🏗️ Arquitetura do Pipeline de Dados

O projeto adota a **Arquitetura Medalhão** para garantir a qualidade, integridade e governança dos dados:

* **🥉 Bronze (Raw):** Ingestão automatizada dos arquivos brutos baixados do Portal da Transparência (`1_extrair.py`).
* **🥈 Silver (Trusted):** Limpeza, tipagem e modelagem relacional no banco PostgreSQL (`2_transformar.py`).
* **🥇 Gold (Analytics):** Consultas SQL analíticas e geração de visualizações gráficas (`3_analise.ipynb`).

---

## 💡 Principais Insights e Descobertas do Negócio (Camada Gold)

Abaixo estão as conclusões extraídas a partir do notebook de análise:

1. **Top Órgãos com Maior Gasto:** Concentração dos maiores orçamentos em ministérios de grande porte operacional e segurança pública (ex: Ministério da Justiça, Defesa e Educação).
2. **Distribuição dos Gastos:** A maior fatia dos recursos é destinada a **Diárias** (hospedagem e alimentação) e **Passagens**, representando a quase totalidade das despesas.
3. **Evolução Temporal:** Constância na realização de viagens ao longo dos meses, refletindo continuidade nas rotinas operacionais federais.
4. **Status das Viagens:** Mais de **95%** das propostas registradas foram efetivamente **Realizadas**.

---

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3.13
* **Banco de Dados:** PostgreSQL / pgAdmin 4
* **Bibliotecas Python:** `pandas`, `sqlalchemy`, `psycopg2-binary`, `matplotlib`, `seaborn`, `python-dotenv`
* **Versionamento:** Git & GitHub (aplicando a metodologia *Feature Branch Workflow*)

---

## 🚀 Como Executar o Projeto

1. **Clonar o repositório:**
   ```bash
   git clone [https://github.com/EveraldoFS/projeto-viagens-servico.git](https://github.com/EveraldoFS/projeto-viagens-servico.git)
   cd projeto-viagens-servico