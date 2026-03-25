# 🏦 BCB Macroeconomic Data Lakehouse

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Apache Spark](https://img.shields.io/badge/apache_spark-E25A1C?style=for-the-badge&logo=apache-spark&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Apache_Airflow-017CEE?style=for-the-badge&logo=Apache-Airflow&logoColor=white)
![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)

## 📌 Visão Geral do Projeto
Este projeto é um pipeline de Engenharia de Dados *End-to-End* desenvolvido para extrair, processar e modelar indicadores macroeconômicos brasileiros (Taxa Selic e IPCA) a partir da API pública do Banco Central do Brasil (SGS - Sistema Gerenciador de Séries Temporais). 

O objetivo principal é demonstrar a construção de um **Data Lakehouse** utilizando a **Arquitetura Medallion** (Bronze, Silver e Gold), orquestrado de forma totalmente automatizada e conteinerizada, garantindo idempotência e escalabilidade.

## 🏛️ Arquitetura

O fluxo de dados foi desenhado para suportar processamento distribuído e reprocessamento histórico sem duplicidade de dados:

1. **Source:** API REST do Banco Central do Brasil (SGS).
2. **Orquestração:** Apache Airflow executando DAGs diárias (Batch D-1).
3. **Storage:** Sistema de arquivos local mapeado via Docker Volumes (simulando um Object Storage como AWS S3 ou Azure Data Lake).
4. **Processamento (PySpark):**
   * **🥉 Bronze:** Ingestão dos dados brutos em formato `JSON`, particionados por data de extração.
   * **🥈 Silver:** Limpeza, deduplicação e tipagem de dados. Armazenamento convertido para formato colunar `Parquet`.
   * **🥇 Gold:** Agregação de dados (Média, Máximo e Mínimo mensal) focada na regra de negócio. Armazenamento em `Parquet`.
5. **Output:** Dashboard gerado via terminal utilizando `Pandas` para leitura direta da camada Gold.

## ⚖️ Decisões Técnicas e Trade-offs

* **PySpark para Baixo Volume:** Embora o volume de dados da API do Bacen não exija computação distribuída (podendo ser resolvido nativamente com Python/Pandas), optou-se pelo uso do **Apache Spark** estritamente para demonstrar proficiência com ferramentas de Big Data. A lógica aplicada aqui escala naturalmente para cenários de Terabytes.
* **Formato Parquet:** Adotado nas camadas Silver e Gold pela sua alta taxa de compressão e eficiência em leituras analíticas (OLAP), reduzindo custos de I/O em ambientes de nuvem.
* **Idempotência:** A DAG do Airflow foi parametrizada utilizando a macro `{{ ds }}`. Em caso de falha, o reprocessamento de um dia específico sobrescreve apenas a partição correspondente, evitando dados duplicados na camada Silver.
* **Cloud-Ready:** O projeto foi encapsulado em Docker (`docker-compose`) para garantir a reprodutibilidade local. A estrutura de código foi modularizada para facilitar uma futura migração para serviços gerenciados (ex: AWS EMR/Glue, Databricks).
* **Resiliência:** O script de ingestão possui tratamento de exceções contornando as particularidades da API (ex: requisições de indicadores mensais feitas em dias não-úteis).

## 📂 Estrutura do Repositório

```text
bcb_data_lakehouse/
├── dags/
│   └── bcb_pipeline.py            # Orquestração (Airflow DAG)
├── scripts/
│   ├── extract_bcb.py             # Ingestão API -> Bronze (JSON)
│   ├── process_silver.py          # PySpark: Limpeza Bronze -> Silver (Parquet)
│   └── process_gold.py            # PySpark: Agregação Silver -> Gold (Parquet)
├── data/                          # Data Lake Local (Criado em tempo de execução)
├── dashboard.py                   # Script de visualização da camada Gold
├── requirements.txt               # Dependências do projeto
└── docker-compose.yml             # Configuração da infraestrutura (Postgres + Airflow local)