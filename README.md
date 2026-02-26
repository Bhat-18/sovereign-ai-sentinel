# 🛡️ Sovereign AI Sentinel: Zero-Trust Enterprise Data & AI Pipeline

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![Apache Kafka](https://img.shields.io/badge/Apache_Kafka-Aiven-black.svg)](https://aiven.io/)
[![Databricks](https://img.shields.io/badge/Databricks-Delta_Lake-orange.svg)](https://databricks.com/)
[![LangChain](https://img.shields.io/badge/LangChain-SQL_Agent-green.svg)](https://langchain.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web_App-red.svg)](https://streamlit.io/)

## 📖 Project Overview

As enterprises rapidly adopt Large Language Models (LLMs), a critical bottleneck has emerged: **Data Privacy**. Sending raw, unmasked customer databases to third-party AI APIs violates strict data sovereignty and compliance laws (such as the Australian Privacy Act).

**Sovereign AI Sentinel** is a proof-of-concept Zero-Trust Data & AI architecture. It demonstrates how to safely leverage GenAI for enterprise analytics by intercepting and masking Personally Identifiable Information (PII) at the streaming layer *before* it reaches the database or the AI agent.

### 🎯 Core Business Value

* **Real-time PII Sanitization:** Automatically redacts highly sensitive data (Tax File Numbers, Medicare numbers) from live data streams.
* **Agentic Analytics:** Empowers security and business analysts to query massive datasets using natural language without writing SQL.
* **Zero-Trust AI:** Ensures the LLM mathematically cannot leak PII, as the sensitive data is destroyed prior to entering the secure Delta Lake environment.

---

## 🏗️ System Architecture

```mermaid
graph LR
    A[Python Faker] -->|JSON Chat Logs| B(Aiven Kafka)
    B -->|Real-time Stream| C{Databricks Spark}
    C -->|Regex Masking| C
    C -->|Sanitized Rows| D[(Delta Lake)]
    E[Streamlit UI] <-->|Natural Language| F((LangChain Agent))
    F <-->|Generates SQL| D
    F <-->|Reasoning| G([OpenAI GPT-4o])
```

### The Pipeline Flow

1. **Ingestion:** A Python script generates simulated customer service chat logs, randomly injecting "HIGH RISK" messages containing PII. This data is streamed securely into **Aiven for Apache Kafka**.

2. **Stream Processing:** A Databricks Serverless compute cluster running **Apache Spark Structured Streaming** subscribes to the Kafka topic.

3. **Data Masking:** As micro-batches arrive, a custom Spark transformation inspects the payloads, redacts the PII, and replaces it with `[REDACTED_PII]`.

4. **Storage:** The sanitized data is appended to a **Delta Lake** table.

5. **AI Interface:** A Streamlit front-end connects to a **LangChain SQL Agent**. The agent securely queries the Databricks SQL Warehouse locally, translating the user's English questions into optimized PySpark/SQL to perform aggregations and threat hunting.

---

## 💻 Tech Stack

| Layer | Technologies |
|-------|-------------|
| **Data Engineering** | Apache Kafka (Aiven), Apache Spark, Databricks Delta Lake, PySpark |
| **AI & App** | LangChain, OpenAI API (GPT-4o), Streamlit, Python 3.13 |
| **Libraries** | `databricks-sqlalchemy`, `pandas`, `faker` |

---

## 🚀 Key Features Demonstrated

* **Streaming Data Ingestion:** Managing secure SSL connections to cloud-managed Kafka topics.
* **Data Warehouse Security:** Implementing read-only SQL warehouse constraints for AI agents.
* **Autonomous AI Reasoning:** Utilizing ReAct (Reasoning and Acting) frameworks to allow an LLM to self-correct SQL syntax errors and perform complex aggregations (`GROUP BY`, `JOIN`, `HAVING`).

---

## 🛠️ How to Run Locally

### 1. Clone the Repository

```bash
git clone https://github.com/Bhat-18/sovereign-ai-sentinel.git
cd sovereign-ai-sentinel
```

### 2. Install Dependencies

```bash
pip install streamlit langchain langchain-openai databricks-sql-connector databricks-sqlalchemy pandas SQLAlchemy faker kafka-python python-dotenv watchdog
```

### 3. Environment Variables

Create a `.env` file in the root directory and add your secure keys:

```env
DATABRICKS_SERVER_HOSTNAME="your_workspace_hostname"
DATABRICKS_HTTP_PATH="your_warehouse_http_path"
DATABRICKS_TOKEN="your_dapi_token"
OPENAI_API_KEY="sk-proj-your_openai_key"
```

> **Note:** Ensure your Kafka SSL certificates are placed in the `kafka_certs/` folder.

### 4. Launch the AI Agent Interface

```bash
streamlit run app.py
```

Navigate to [http://localhost:8501](http://localhost:8501) in your browser to interact with the Sovereign AI Sentinel!

---

*Built to showcase secure, production-grade AI and Data Engineering standards.*
