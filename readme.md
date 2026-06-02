# Inventory Management System

## Overview

This project is an end-to-end Inventory Management System built using PostgreSQL, Python, and Streamlit. The application helps manage inventory levels, suppliers, reorders, shipments, and stock transactions through an interactive user interface.

## Features

* Product inventory tracking
* Supplier management
* Reorder creation and monitoring
* Shipment tracking
* Stock entry and audit logging
* Inventory updates through PostgreSQL stored procedures
* Interactive dashboard built with Streamlit

## Tech Stack

* PostgreSQL
* Python
* Streamlit
* Pandas
* Psycopg2

## Project Structure

```text
app.py                  # Streamlit UI
db_functions.py         # Database access layer
inventory_management.sql # Database schema and procedures
inventory_project.ipynb # Development and testing notebook
data/                   # CSV datasets
screenshots/            # Application screenshots
```

## Database Workflow

1. Import CSV datasets into PostgreSQL.
2. Create database tables and procedures using the SQL script.
3. Execute database operations through Python functions.
4. Interact with the system using the Streamlit interface.

## Key Business Workflows

### Inventory Management

* Track stock levels
* Monitor inventory availability

### Reorder Management

* Create reorder requests
* Track reorder status

### Shipment Processing

* Receive shipments from suppliers
* Update inventory automatically

### Stock Audit Trail

* Record inventory movements
* Maintain stock entry history

## Installation

### Clone Repository

```bash
git clone <repository_url>
cd Inventory-Management-System
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Streamlit Application

```bash
streamlit run app.py
```

## Future Enhancements

* Authentication and user roles
* Inventory forecasting
* Automated reorder recommendations
* Advanced analytics dashboard

## Author

Nithisha
