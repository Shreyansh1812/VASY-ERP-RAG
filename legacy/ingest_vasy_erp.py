"""
VASY-ERP Defensive Data Ingestion Pipeline
===========================================
Ingests messy multi-tenant CSV exports into a structured Neo4j knowledge graph.

Schema (5 nodes, 5 relationships):
  (:Customer)-[:PLACED]->(:Order)
  (:Customer)-[:BELONGS_TO]->(:Company)
  (:Order)-[:PROCESSED_BY]->(:Company)
  (:Order)-[:HAS_LINE_ITEM]->(:OrderItem)
  (:OrderItem)-[:IS_PRODUCT]->(:Product)
  (:Product)-[:BELONGS_TO]->(:Company)

Defense protocols:
  - NaN string scrubbing before Neo4j insertion
  - Walk-in POS null CustomerID handling
  - Schema typo mapping (ProductVarientID, BillingCompnyName)
  - Soft-delete flag (IsDeleted) preservation
  - Negative quantities for posreturn/creditnote
"""

import csv
import os
import logging
from pathlib import Path
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

# ==========================================
# LOGGING
# ==========================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("vasy_erp.ingest")

# ==========================================
# 1. CONFIGURATION
# ==========================================
URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
AUTH = (os.getenv("NEO4J_USERNAME", "neo4j"), os.getenv("NEO4J_PASSWORD"))
BASE_PATH = Path(__file__).resolve().parent  # Dynamic — works on any machine


def read_and_scrub_csv(filename):
    """Reads CSV and scrubs VasyERP 'NaN' traps before they hit the database."""
    filepath = BASE_PATH / filename
    data = []
    with open(filepath, mode='r', encoding='utf-8-sig') as file:
        reader = csv.DictReader(file)
        for row in reader:
            # Trap Defense: Convert "NaN" strings to Python None (Null)
            for key, value in row.items():
                if value == "NaN":
                    row[key] = None
            data.append(row)
    logger.info(f"  Loaded {len(data)} rows from {filename}")
    return data


# ==========================================
# 2. SCHEMA CONSTRAINTS & INDEXES
# ==========================================
def create_constraints(session):
    """Create unique constraints and indexes for fast MERGE and query performance."""
    constraints = [
        "CREATE CONSTRAINT IF NOT EXISTS FOR (c:Customer) REQUIRE c.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Product) REQUIRE p.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (o:Order) REQUIRE o.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (oi:OrderItem) REQUIRE oi.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (co:Company) REQUIRE co.id IS UNIQUE",
    ]
    indexes = [
        "CREATE INDEX IF NOT EXISTS FOR (o:Order) ON (o.status)",
        "CREATE INDEX IF NOT EXISTS FOR (o:Order) ON (o.is_deleted)",
        "CREATE INDEX IF NOT EXISTS FOR (c:Customer) ON (c.industry)",
        "CREATE INDEX IF NOT EXISTS FOR (c:Customer) ON (c.region)",
    ]
    for stmt in constraints + indexes:
        session.run(stmt)
    logger.info("  Constraints and indexes created.")


# ==========================================
# 3. COMPANY NODE INGESTION
# ==========================================
def ingest_companies(tx, company_ids):
    """Create first-class Company nodes from discovered CompanyIDs."""
    query = """
    UNWIND $batch AS cid
    MERGE (co:Company {id: cid})
    """
    tx.run(query, batch=company_ids)


# ==========================================
# 4. CUSTOMER INGESTION
# ==========================================
def ingest_customers(tx, data):
    """Create Customer nodes and [:BELONGS_TO] -> Company relationships."""
    query = """
    UNWIND $batch AS row
    WITH row WHERE row.CustomerID IS NOT NULL AND row.CustomerID <> ""

    MERGE (c:Customer {id: row.CustomerID})
    SET c.name = row.Name,
        c.industry = row.Industry,
        c.region = row.Region,
        c.gstin = row.GSTIN

    WITH c, row
    WHERE row.CompanyID IS NOT NULL AND row.CompanyID <> ""
    MATCH (co:Company {id: toInteger(row.CompanyID)})
    MERGE (c)-[:BELONGS_TO]->(co)
    """
    tx.run(query, batch=data)


# ==========================================
# 5. PRODUCT INGESTION
# ==========================================
def ingest_products(tx, data):
    """Create Product nodes and [:BELONGS_TO] -> Company relationships."""
    query = """
    UNWIND $batch AS row
    WITH row WHERE row.ProductID IS NOT NULL AND row.ProductID <> ""

    MERGE (p:Product {id: row.ProductID})
    SET p.name = row.ProductName,
        p.category = row.Category,
        p.price = toFloat(row.UnitPrice),
        p.stock = toInteger(row.StockQuantity)

    WITH p, row
    WHERE row.CompanyID IS NOT NULL AND row.CompanyID <> ""
    MATCH (co:Company {id: toInteger(row.CompanyID)})
    MERGE (p)-[:BELONGS_TO]->(co)
    """
    tx.run(query, batch=data)


# ==========================================
# 6. ORDER INGESTION
# ==========================================
def ingest_orders(tx, data):
    """
    Create Order nodes with:
      - [:PLACED] from Customer (skipped for walk-in POS with null CustomerID)
      - [:PROCESSED_BY] to Company
    """
    query = """
    UNWIND $batch AS row
    WITH row WHERE row.OrderID IS NOT NULL AND row.OrderID <> ""

    // Create the Order node
    MERGE (o:Order {id: row.OrderID})
    SET o.date = row.OrderDate,
        o.status = row.Status,
        o.type = row.OrderType,
        o.is_deleted = toInteger(row.IsDeleted),
        o.billing_company_name = row.BillingCompnyName

    // Link Order -> Company ([:PROCESSED_BY])
    WITH row, o
    WHERE row.CompanyID IS NOT NULL AND row.CompanyID <> ""
    MATCH (co:Company {id: toInteger(row.CompanyID)})
    MERGE (o)-[:PROCESSED_BY]->(co)

    // Link Customer -> Order ([:PLACED]) — Skip walk-in POS
    WITH row, o
    WHERE row.CustomerID IS NOT NULL AND row.CustomerID <> ""
    MATCH (c:Customer {id: row.CustomerID})
    MERGE (c)-[:PLACED]->(o)
    """
    tx.run(query, batch=data)


# ==========================================
# 7. ORDER ITEM INGESTION
# ==========================================
def ingest_order_items(tx, data):
    """
    Create OrderItem nodes with:
      - [:HAS_LINE_ITEM] from Order
      - [:IS_PRODUCT] to Product
    Maps the intentional ProductVarientID typo from VasyERP data.
    """
    query = """
    UNWIND $batch AS row
    WITH row WHERE row.OrderID IS NOT NULL AND row.ProductVarientID IS NOT NULL

    // Create OrderItem as a first-class node
    MERGE (oi:OrderItem {id: row.OrderItemID})
    SET oi.quantity = toInteger(row.Quantity),
        oi.lineTotal = toFloat(row.LineTotal),
        oi.productVarientID = row.ProductVarientID

    // Link Order -> OrderItem ([:HAS_LINE_ITEM])
    WITH row, oi
    MATCH (o:Order {id: row.OrderID})
    MERGE (o)-[:HAS_LINE_ITEM]->(oi)

    // Link OrderItem -> Product ([:IS_PRODUCT])
    WITH row, oi
    MATCH (p:Product {id: row.ProductVarientID})
    MERGE (oi)-[:IS_PRODUCT]->(p)
    """
    tx.run(query, batch=data)


# ==========================================
# 8. EXECUTION ENGINE
# ==========================================
if __name__ == "__main__":
    logger.info("Connecting to Neo4j...")
    driver = GraphDatabase.driver(URI, auth=AUTH)

    # Verify connectivity before proceeding
    driver.verify_connectivity()
    logger.info("Connected successfully.")

    with driver.session() as session:
        # Wipe database
        logger.info("Wiping existing database...")
        session.run("MATCH (n) DETACH DELETE n")

        # Create constraints and indexes FIRST (before MERGE operations)
        logger.info("Creating constraints and indexes...")
        create_constraints(session)

        # Load all CSV data
        logger.info("Loading CSV files...")
        customers_data = read_and_scrub_csv("customers.csv")
        products_data = read_and_scrub_csv("products.csv")
        orders_data = read_and_scrub_csv("orders.csv")
        items_data = read_and_scrub_csv("order_items.csv")

        # Extract all unique CompanyIDs from all files
        logger.info("Ingesting Company nodes...")
        company_ids = set()
        for row in customers_data:
            if row.get("CompanyID"):
                company_ids.add(int(row["CompanyID"]))
        for row in products_data:
            if row.get("CompanyID"):
                company_ids.add(int(row["CompanyID"]))
        for row in orders_data:
            if row.get("CompanyID"):
                company_ids.add(int(row["CompanyID"]))
        session.execute_write(ingest_companies, sorted(company_ids))

        logger.info("Ingesting Customers + [:BELONGS_TO] -> Company...")
        session.execute_write(ingest_customers, customers_data)

        logger.info("Ingesting Products + [:BELONGS_TO] -> Company...")
        session.execute_write(ingest_products, products_data)

        logger.info("Ingesting Orders + [:PLACED] + [:PROCESSED_BY]...")
        session.execute_write(ingest_orders, orders_data)

        logger.info("Ingesting OrderItems + [:HAS_LINE_ITEM] + [:IS_PRODUCT]...")
        session.execute_write(ingest_order_items, items_data)

    driver.close()
    logger.info("✅ Full VasyERP 5-Node Schema Ingestion Complete!")
    logger.info("   Nodes: Customer, Order, OrderItem, Product, Company")
    logger.info("   Relationships: PLACED, BELONGS_TO, PROCESSED_BY, HAS_LINE_ITEM, IS_PRODUCT")
