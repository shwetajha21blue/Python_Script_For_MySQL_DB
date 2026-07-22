# MySQL Database Schema and Data Generator

A Python-based utility that automates the process of converting SQL schema definitions into JSON, generating synthetic data, and populating a MySQL database. This tool is designed to simplify database setup, testing, and development by eliminating the need to manually create schemas and insert sample data.

---

## Features

- Convert SQL schema files into a structured JSON representation.
- Create MySQL databases and tables from the generated JSON schema.
- Generate realistic synthetic data while preserving table relationships and constraints.
- Populate the generated data into a MySQL database.
- Supports Primary Keys, Foreign Keys, Unique Constraints, and NOT NULL constraints.
- Automatically resolves table dependency order before inserting data.

---

## Project Structure

```
Project/
│
├── Convert_SQL_to_JSON/
│   ├── *.sql
│   ├── *.json
│   └── ...
│
├── Database_Schema/
│   ├── schema.py
│   ├── connection.py
│   ├── schema_creator.py
│   ├── constraint_creator.py
│   └── ...
│
├── Data_Generation/
│   ├── generate.py
│   └── ...
│
├── Data_Population/
│   ├── populate.py
│   └── ...
│
├── config/
│   └── config.json
│
├── PYTEST_README.md
│
├── requirements.txt
│
├── .env
│
└── README.md
```

---

## Workflow

The project consists of four independent modules that work together.

```
SQL File
    │
    ▼
Convert SQL to JSON
    │
    ▼
Generate Database Schema
    │
    ▼
Generate Fake Data
    │
    ▼
Populate MySQL Database
```

---

## Task 1 - Convert SQL to JSON

This module parses SQL DDL statements and converts them into a structured JSON schema.

### Input

```
.sql
```

Example

```sql
CREATE TABLE users (
    user_id VARCHAR(50) PRIMARY KEY,
    first_name VARCHAR(100),
    email VARCHAR(255)
);
```

### Output

```
schema/users.json
```

Example

```json
{
    "table_name": "users",
    "columns": [
        {
            "name": "user_id",
            "type": "varchar",
            "primary_key": true
        },
        {
            "name": "first_name",
            "type": "string"
        }
    ]
}
```

---

## Task 2 - Generate Database Schema

This module reads the generated JSON schema and creates:

- Database
- Tables
- Columns
- Data Types
- Primary Keys
- Foreign Keys
- Unique Constraints
- NOT NULL Constraints

The database is automatically created if it does not already exist.

---

## Task 3 - Generate Synthetic Data

The data generation module reads the JSON schema and generates realistic sample data using Faker.

Supported features include:

- Random Names
- Email Addresses
- Phone Numbers
- Dates
- Boolean Values
- Decimal Values
- UUIDs
- JSON Fields
- Foreign Key Relationships

Generated files are stored as JSON.

Example

```
data/
│
├── users.json
├── domains.json
├── assessments.json
└── ...
```

---

## Task 4 - Populate MySQL Database

This module reads the generated JSON data files and inserts the records into the MySQL database.

Features:

- Bulk insertion
- Foreign key dependency handling
- Parent tables inserted before child tables
- Constraint validation
- Duplicate prevention

---

## Installation

Clone the repository

```bash
git clone <repository-url>
```

Move into the project

```bash
cd <project-folder>
```

Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment

### Windows

```bash
venv\Scripts\activate
```

### Linux/macOS

```bash
source venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## MySQL Configuration

Create a `.env` file

```text
MYSQL_PASSWORD=your_mysql_password
```

Configure `config/config.json`

```json
{
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "database_name": "project_database"
}
```

---

## Supported Data Types

| Generic Type | MySQL Type |
|--------------|------------|
| string | TEXT |
| varchar | VARCHAR |
| text | TEXT |
| char | CHAR |
| int | INT |
| integer | INT |
| bigint | BIGINT |
| smallint | SMALLINT |
| decimal | DECIMAL |
| numeric | DECIMAL |
| float | FLOAT |
| double | DOUBLE |
| boolean | BOOLEAN |
| date | DATE |
| timestamp | TIMESTAMP |
| datetime | DATETIME |
| json | JSON |
| uuid | CHAR(36) |

---

## Running the Project

### Step 1 - Convert SQL to JSON

```bash
python Convert_SQL_to_JSON/sql_to_json.py
```

---

### Step 2 - Generate Database Schema

```bash
python Database_Schema/schema.py
```

---

### Step 3 - Generate Data

```bash
python Data_Generator/generate_data.py
```

---

### Step 4 - Populate Database

```bash
python Database_Populator/populate.py
```

---

## Dependencies

- Python 3.10+
- MySQL Server 8.x
- MySQL Workbench
- PyMySQL
- Faker
- python-dotenv

---

## Technologies Used

- Python
- MySQL
- PyMySQL
- Faker
- JSON
- SQL
- MySQL Workbench

---

## Highlights

- SQL to JSON conversion
- Automatic MySQL database creation
- Automatic table generation
- Constraint creation
- Synthetic data generation
- Bulk data insertion
- Foreign key dependency resolution
- Modular project structure
- Configuration-driven execution

---
