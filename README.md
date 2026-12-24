# VASY-ERP-RAG

A local Graph RAG prototype for querying synthetic VasyERP business data stored in Neo4j using Ollama LLMs (`tomasonjo/llama3-text2cypher-demo` for Cypher generation and `qwen2.5:3b` for answer synthesis) via LangChain.

## Status

This repository is currently being restructured. The original prototype scripts have been moved under `legacy/` while the target architecture is planned in [docs/PLAN.md](docs/PLAN.md).

## Repository Layout

- `README.md` — Project overview and prototype usage
- `docs/PLAN.md` — Architecture and build plan for the next phase
- `legacy/augmented_data.py` — Generates synthetic `customers.csv`, `products.csv`, `orders.csv`, and `order_items.csv` in the current working directory
- `legacy/ingest_vasy_erp.py` — Loads those CSV files from `legacy/` into Neo4j
- `legacy/db_test.py` — Checks Neo4j connectivity and counts `Product` nodes
- `legacy/rag_pipeline.py` — Interactive CLI chatbot using `GraphCypherQAChain`
- `legacy/master_benchmark.py` — Runs 20 benchmark questions against `cypher_chain`
- `legacy/tests/check_posreturns.py` — Computes pandas ground-truth checks from the CSVs in `legacy/`

## Prototype Setup & Run Steps

1. **Configure environment variables**
   Copy `.env.example` to `.env` and fill in your Neo4j credentials:
   ```bash
   cp .env.example .env
   ```

2. **Ensure Neo4j and Ollama are running**
   - Start a local Neo4j instance (default `bolt://localhost:7687`).
   - Pull the default Ollama models:
     ```bash
     ollama pull tomasonjo/llama3-text2cypher-demo
     ollama pull qwen2.5:3b
     ```

3. **Generate synthetic CSV data inside `legacy/`**
   `legacy/augmented_data.py` writes CSVs to the current working directory, and `legacy/ingest_vasy_erp.py` reads them from `legacy/`:
   ```bash
   cd legacy
   python augmented_data.py
   cd ..
   ```

4. **Ingest data into Neo4j**
   ```bash
   python legacy/ingest_vasy_erp.py
   ```

5. **Verify connectivity (optional)**
   ```bash
   python legacy/db_test.py
   ```

6. **Run the interactive CLI**
   ```bash
   python legacy/rag_pipeline.py
   ```

7. **Run the benchmark or pandas checks (optional)**
   ```bash
   python legacy/master_benchmark.py
   python legacy/tests/check_posreturns.py
   ```

## Known Limitations

- **Ingestion schema does not match the query prompt:** `legacy/ingest_vasy_erp.py` creates lowercase/camelCase node properties (e.g., `Customer.industry`, `Customer.region`, `Order.status`, `Product.name`, `Company.id`), whereas `legacy/rag_pipeline.py` prompts the LLM with different/PascalCase names (`c.Industry`, `c.Region`, `o.Status`, `p.ProductName`, `co.companyId`). Because Neo4j property names are case-sensitive, queries generated from the prompt's rules can return empty results.
- **Destructive ingestion:** `legacy/ingest_vasy_erp.py` runs `MATCH (n) DETACH DELETE n` at the start of every run, wiping the database.
- **No automated benchmark grading:** `legacy/master_benchmark.py` prints query outputs and runtimes without comparing them against ground truth.
- **Prototype-only scope:** Hardcoded to the 4-file VasyERP CSV layout and CLI execution.

## Next Steps

See [docs/PLAN.md](docs/PLAN.md) for the planned architecture and roadmap.
