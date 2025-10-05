# QueryPlanner

A comprehensive SQL query optimization and visualization tool that transforms SQL queries into Relational Algebra (RA) trees, applies industry-standard optimization techniques, and provides detailed cost analysis for database query performance tuning.

---

## Overview

QueryPlanner is an educational and analytical tool designed for database administrators, students, and developers to understand and optimize SQL query execution. The application visualizes query execution plans as Relational Algebra trees and applies optimization techniques including predicate pushdown and join reordering.

The tool uses the industry-standard TPC-H benchmark database schema, providing realistic scenarios for query optimization analysis.

![Application Interface](placeholder-interface.png)

---

## Features

### Core Functionality

- **Relational Algebra Visualization**: Convert SQL queries into interactive tree-based visual representations
- **Predicate Pushdown Optimization**: Automatically push selection operations closer to base relations
- **Join Order Optimization**: Apply cost-based join reordering using permutation analysis
- **Cost Analysis**: Compare execution costs between original and optimized query plans
- **Schema Visualization**: Interactive database schema diagrams with foreign key relationships

### User Interface

- **Modern Responsive Design**: Clean, professional interface built with Bootstrap 5
- **Dark Mode Support**: Toggle between light and dark themes for comfortable viewing
- **Interactive Visualizations**: Zoom and pan through complex query trees
- **Real-time Updates**: Live cost calculations based on actual table statistics

![Query Optimization](placeholder-optimization.png)

---

## System Architecture

The application follows a client-server architecture:

**Backend Layer:**
- **Node.js/Express**: REST API server handling HTTP requests
- **Python**: Query parsing, optimization logic, and cost estimation
- **PostgreSQL**: Database system with TPC-H schema and statistics

**Frontend Layer:**
- **HTML/CSS/JavaScript**: User interface and interactions
- **D3.js/Graphviz**: Dynamic graph rendering and visualization
- **Bootstrap**: Responsive layout and styling

---

## Prerequisites

Ensure the following software is installed on your system:

| Software | Minimum Version | Purpose |
|----------|----------------|---------|
| Python | 3.8+ | Backend optimization logic |
| Node.js | 14.x+ | API server |
| PostgreSQL | 12.x+ | Database management system |
| Graphviz | 2.40+ | Graph visualization library |
| Git | 2.x+ | Version control |

**Operating System**: Linux (Ubuntu/Debian recommended), macOS, or Windows with WSL2

---

## Installation Guide

### Step 1: Clone the Repository

Open your terminal and execute:

```bash
git clone https://github.com/arpitkumar0007/QueryPlanner.git
cd QueryPlanner
```
---

### Step 2: Install System Dependencies

#### Install Graphviz

Graphviz is required for rendering visual graphs.

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install graphviz graphviz-dev
```

**macOS (using Homebrew):**
```bash
brew install graphviz
```

**Windows:**
1. Download the installer from [Graphviz Downloads](https://graphviz.org/download/)
2. Run the installer and follow the setup wizard
3. Add Graphviz to your system PATH

**Verify Installation:**
```bash
dot -V
```
Expected output: `dot - graphviz version X.XX.X`

#### Install Build Tools (if needed)

**Ubuntu/Debian:**
```bash
sudo apt-get install build-essential python3-dev libpq-dev
```

**macOS:**
```bash
xcode-select --install
```

---

### Step 3: Configure Python Environment

#### Create Virtual Environment

```bash
python3 -m venv venv
```

#### Activate Virtual Environment

**Linux/macOS:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

You should see `(venv)` prefix in your terminal prompt.

#### Install Python Dependencies

```bash
pip install --upgrade pip
pip install sqlglot graphviz psycopg2-binary
```

**Package Details:**
- `sqlglot`: SQL parser and optimizer
- `graphviz`: Python interface for Graphviz
- `psycopg2-binary`: PostgreSQL database adapter

---

### Step 4: Install Node.js Dependencies

From the project root directory:

```bash
npm install
```

This will install:
- `express`: Web server framework
- `cors`: Cross-Origin Resource Sharing middleware
- `body-parser`: Request body parsing middleware

---

### Step 5: Configure PostgreSQL

#### Install PostgreSQL (if not already installed)

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
```

**macOS:**
```bash
brew install postgresql
brew services start postgresql
```

**Windows:**
Download and install from [PostgreSQL Downloads](https://www.postgresql.org/download/windows/)

#### Start PostgreSQL Service

**Linux:**
```bash
sudo systemctl start postgresql
sudo systemctl enable postgresql  # Enable on boot
```

**macOS:**
```bash
brew services start postgresql
```

#### Create PostgreSQL User

Switch to the PostgreSQL superuser:

```bash
sudo -u postgres psql
```

Inside the PostgreSQL prompt, execute:

```sql
CREATE USER arpit WITH PASSWORD 'arpit123';
ALTER USER arpit WITH SUPERUSER;
\q
```

**Important**: The username `arpit` and password `arpit123` are hardcoded in the application. If you wish to use different credentials, you must update them in `optimizer.py` (line 8-10).

#### Create TPC-H Database

```bash
createdb -U arpit tpch
```

Or from PostgreSQL prompt:

```bash
sudo -u postgres psql
```

```sql
CREATE DATABASE tpch OWNER arpit;
\q
```

**Verify Database Creation:**
```bash
psql -U arpit -d tpch -c "SELECT version();"
```

---

### Step 6: Set Up TPC-H Benchmark

The TPC-H benchmark provides a standardized schema for decision support systems.

#### Clone TPC-H Data Generator

```bash
cd ~
git clone https://github.com/electrum/tpch-dbgen.git
cd tpch-dbgen
```

#### Compile the Generator

```bash
make
```

If you encounter errors, ensure build tools are installed (see Step 2).

#### Generate TPC-H Data

Generate data with Scale Factor 1 (approximately 1GB):

```bash
./dbgen -s 1
```

**Scale Factor Options:**
- `-s 0.01`: ~10MB (testing)
- `-s 1`: ~1GB (default)
- `-s 10`: ~10GB (large datasets)

This generates eight `.tbl` files:
- `region.tbl`
- `nation.tbl`
- `customer.tbl`
- `supplier.tbl`
- `part.tbl`
- `partsupp.tbl`
- `orders.tbl`
- `lineitem.tbl`

**Important**: Note the full path to the `tpch-dbgen` directory. You will need this in the next step.

![TPC-H Setup](placeholder-tpch.png)

---

### Step 7: Initialize Database Schema

#### Update File Paths in init-tpch.txt

Open `init-tpch.txt` in your project directory with a text editor:

```bash
nano init-tpch.txt
```

Locate the `\copy` commands (lines 61-68) and update the paths:

**Before:**
```sql
\copy "region"     from '/home/arpit/tpch-dbgen/region.tbl'        DELIMITER '|' CSV;
```

**After:**
```sql
\copy "region"     from '/home/YOUR_USERNAME/tpch-dbgen/region.tbl'        DELIMITER '|' CSV;
```

Replace `/home/YOUR_USERNAME/` with your actual path from Step 6.

**Example for user 'john' on Ubuntu:**
```sql
\copy "region"     from '/home/john/tpch-dbgen/region.tbl'        DELIMITER '|' CSV;
\copy "nation"     from '/home/john/tpch-dbgen/nation.tbl'        DELIMITER '|' CSV;
\copy "customer"   from '/home/john/tpch-dbgen/customer.tbl'      DELIMITER '|' CSV;
\copy "supplier"   from '/home/john/tpch-dbgen/supplier.tbl'      DELIMITER '|' CSV;
\copy "part"       from '/home/john/tpch-dbgen/part.tbl'          DELIMITER '|' CSV;
\copy "partsupp"   from '/home/john/tpch-dbgen/partsupp.tbl'      DELIMITER '|' CSV;
\copy "orders"     from '/home/john/tpch-dbgen/orders.tbl'        DELIMITER '|' CSV;
\copy "lineitem"   from '/home/john/tpch-dbgen/lineitem.tbl'      DELIMITER '|' CSV;
```

Save and close the file (Ctrl+O, Enter, Ctrl+X in nano).

#### Execute Database Initialization

From your project root directory:

```bash
psql -U arpit -d tpch -h localhost -f init-tpch.txt
```

**Alternative method (if above fails):**
```bash
psql -U arpit -d tpch -f init-tpch.txt
```

This script will:
1. Drop existing tables (if any)
2. Create TPC-H schema tables
3. Load data from `.tbl` files
4. Set table ownership to user `arpit`

**Expected Output:**
```
DROP TABLE
DROP TABLE
...
CREATE TABLE
CREATE TABLE
...
COPY 5
COPY 25
COPY 150000
...
ALTER TABLE
```

**Verify Data Load:**
```bash
psql -U arpit -d tpch -c "SELECT COUNT(*) FROM nation;"
```
Expected output: `25`

```bash
psql -U arpit -d tpch -c "SELECT COUNT(*) FROM customer;"
```
Expected output: `150000`

---

### Step 8: Configure Application Paths

#### Update Python Path in server.js

Open `server.js` in your project root:

```bash
nano server.js
```

Locate line 16 and update the Python path:

**Before:**
```javascript
const pythonProcess = spawn('/home/arpit/Desktop/DBMSproj/venv/bin/python3', [scriptPath, ...args], { cwd: __dirname });
```

**After:**
```javascript
const pythonProcess = spawn('/path/to/your/project/venv/bin/python3', [scriptPath, ...args], { cwd: __dirname });
```

**To find your project path:**
```bash
pwd
```

**Example for user 'john' with project in home directory:**
```javascript
const pythonProcess = spawn('/home/john/queryplanner/venv/bin/python3', [scriptPath, ...args], { cwd: __dirname });
```

**Windows Users (WSL2):**
```javascript
const pythonProcess = spawn('/mnt/c/Users/YourUsername/queryplanner/venv/bin/python3', [scriptPath, ...args], { cwd: __dirname });
```

Save and close the file.

#### Create Required Directories

The following directories are excluded from Git but required at runtime:

```bash
mkdir -p __pycache__
```

The `node_modules/` directory is automatically created during `npm install` (Step 4).

---

## Running the Application

### Start the Server

Ensure your virtual environment is activated:

```bash
source venv/bin/activate  # Linux/macOS
```

Start the Node.js server:

```bash
node server.js
```

**Expected Output:**
```
Server is running on http://localhost:5000
```

### Access the Application

Open your web browser and navigate to:

```
http://localhost:5000
```

You should see the QueryPlanner interface with:
- SQL query input area
- Operation buttons (initially inactive)
- Empty visualization area

![Running Application](placeholder-running.png)

### Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

---

## Usage Guide

### 1. Generate Relational Algebra Tree

**Button**: "Generate RA Tree" (Blue button)

**Purpose**: Creates the initial visual representation of your SQL query as a Relational Algebra tree.

**When to Use**: 
- This is always your **first step** after entering a query
- Use this to understand the default query execution plan
- View how the database would naturally process your query

**What It Does**:
1. Parses your SQL query into components (SELECT, FROM, WHERE, JOIN)
2. Converts SQL operations into Relational Algebra operators
3. Builds a tree structure showing operation order
4. Calculates cost estimates based on live table statistics
5. Renders an interactive visual graph

**What You'll See**:
- **Node Types**:
  - 🔵 **Relation** (Blue): Base tables from your database
  - 🟡 **Selection** (Yellow): WHERE clause filters (σ symbol)
  - 🟢 **Projection** (Green): SELECT column list (π symbol)
  - 🔴 **Join** (Red): JOIN operations between tables
  - 🟣 **Subquery** (Purple): Nested queries with aliases

- **Cost Information**:
  - **Cost**: Estimated rows produced by this operation
  - **Cumulative Cost**: Total cost from this node to leaves

- **Tree Direction**: Bottom-to-top execution flow (leaves are data sources)

**Example Output**:
```
         [Projection: revenue]
                  ↑
         [Selection: date & nation filters]
                  ↑
            [Join: multiple]
                  ↑
        [Relations: 7 tables]
```

**Key Learning**: Unoptimized queries often show filters at the top and many sequential joins.

---

### 2. Apply Predicate Pushdown

**Button**: "Apply Predicate Pushdown" (White button, becomes active after generating tree)

**Purpose**: Optimizes queries by moving filter operations (WHERE clauses) as close as possible to the base tables.

**When to Use**:
- After generating an initial RA tree
- When your query has WHERE conditions
- When you want to reduce intermediate result sizes
- To understand how early filtering improves performance

**What It Does**:
1. Identifies all selection operations in the tree
2. Analyzes which tables each filter condition references
3. Splits compound conditions (connected by AND) into separate operations
4. Pushes each filter down to the lowest possible point in the tree
5. Ensures filters are applied before expensive join operations

**Optimization Rules**:
- **Single-table filters**: Push directly to the table relation
- **Join filters**: Keep at join level (needed for join condition)
- **Multi-column filters**: Split and push separately when possible

**Before Pushdown**:
```
[Selection: cn.n_name = 'FRANCE' AND sn.n_name = 'GERMANY' AND o.o_orderdate >= '1995-01-01']
                                    ↑
                            [Multiple Joins]
                                    ↑
                            [All Base Tables]
```

**After Pushdown**:
```
                    [Join]
                      ↑
        ┌─────────────┴─────────────┐
[Selection: cn.n_name='FRANCE']  [Selection: sn.n_name='GERMANY']
        ↑                              ↑
[Join: customer-nation]      [Join: supplier-nation]
        ↑                              ↑
[Selection: o.o_orderdate>='1995-01-01']
        ↑
    [orders]
```

**Benefits**:
- ✅ Processes fewer tuples in joins
- ✅ Reduces memory consumption
- ✅ Improves cache hit rates
- ✅ Decreases I/O operations
- ✅ Typical cost reduction: 50-90%

**Visual Clue**: Selection nodes (yellow) move down in the tree, closer to blue Relation nodes.

---

### 3. Apply Join Optimization

**Button**: "Apply Join Optimization" (White button, becomes active after generating tree)

**Purpose**: Reorders join operations to minimize cumulative cost using cost-based analysis.

**When to Use**:
- After generating an RA tree with multiple joins (2+ joins)
- When query involves large tables
- To see optimal join execution order
- To understand impact of join cardinality

**What It Does**:
1. Extracts all join operations and their conditions
2. Identifies which tables are involved in each join
3. Generates permutations of valid join orders
4. Calculates cumulative cost for each permutation
5. Selects the order with minimum total cost
6. Reconstructs the tree with optimized join sequence

**Join Ordering Strategy**:
- **Small tables first**: Start with tables having fewest rows
- **Filtered tables early**: Join tables with pushed-down selections first
- **Foreign key order**: Respect referential integrity paths
- **Avoid Cartesian products**: Ensure all joins are connected

**Cost Model**:
- Each join cost = `left_rows × right_rows × 0.01` (1% selectivity)
- Cumulative cost = Sum of all join costs in sequence
- Goal: Minimize peak intermediate result size

**Before Optimization** (Following SQL order):
```
Join order: customer(150K) → nation(25) → orders(1.5M) → ...
First join produces: 150K × 25 × 0.01 = 37,500 rows
```

**After Optimization** (Cost-based order):
```
Join order: nation(25) → customer(150K) → orders(1.5M) → ...
First join produces: 25 × 150K × 0.01 = 37,500 rows
BUT with pushed filters: 25 × 3K × 0.01 = 7.5 rows (much better!)
```

**Benefits**:
- ✅ Dramatically reduces intermediate results
- ✅ Minimizes memory requirements
- ✅ Enables better index usage
- ✅ Typical cost reduction: 80-99%+
- ✅ Critical for queries with 3+ joins

**Visual Clue**: Join operation order changes; smallest/filtered tables move to bottom of join tree.

---

### 4. Compare Costs

**Button**: "Compare Costs" (White button, becomes active after generating tree)

**Purpose**: Provides side-by-side analysis of original query plan versus fully optimized plan with both predicate pushdown and join optimization applied.

**When to Use**:
- To quantify optimization improvements
- To justify optimization decisions
- To understand cost differences
- For educational demonstrations
- Before and after performance tuning

**What It Does**:
1. Saves your original query plan
2. Applies predicate pushdown optimization
3. Applies join order optimization
4. Calculates costs for both trees
5. Displays both trees side-by-side
6. Shows cost comparison metrics

**Output Sections**:

**A. Cost Comparison Summary**:
```
┌─────────────────────────────────────────────┐
│  Cost Comparison                            │
│  Original Cumulative Cost: 1.50e+15         │
│  Current Cost: 1.20e+09                     │
│  ✅ The optimized tree has a lower cost!   │
└─────────────────────────────────────────────┘
```

**B. Visual Comparison**:
- **Left side**: Original RA tree with initial costs
- **Right side**: Optimized tree with reduced costs
- Both trees fully annotated with cost values

**Comparison Indicators**:
- 🟢 **Green**: Optimized cost is significantly lower (>0.1% improvement)
- 🔴 **Red**: Optimized cost is higher (rare, may indicate statistics issue)
- 🟡 **Yellow**: Costs are similar (within 0.1%)

**Metrics Explained**:
- **Original Cumulative Cost**: Total cost of naive query plan
- **Current Cost**: Total cost after both optimizations
- **Improvement Percentage**: `(Original - Optimized) / Original × 100`

**Typical Results**:
- Simple queries (1-2 joins): 40-70% improvement
- Medium queries (3-4 joins): 70-95% improvement
- Complex queries (5+ joins): 95-99.9%+ improvement

**Use Cases**:
- 📊 Performance tuning documentation
- 📚 Teaching query optimization concepts
- 🔍 Debugging slow queries
- ✅ Validating optimization strategies

**Visual Clue**: Two complete trees displayed; green banner for successful optimization.

---

### 5. View Database Schema

**Button**: "Show Database Schema" (Blue button, always active)

**Purpose**: Opens an interactive modal displaying the complete database schema with all tables, columns, data types, and relationships.

**When to Use**:
- Before writing queries (understand table structure)
- When joining unfamiliar tables
- To identify foreign key relationships
- To check column names and data types
- For learning the TPC-H benchmark schema

**What It Does**:
1. Queries PostgreSQL information schema
2. Retrieves all tables in the 'public' schema
3. Fetches column names and data types
4. Identifies foreign key relationships
5. Generates an interactive graph visualization

**Schema Display Features**:

**Table Nodes** (Yellow boxes):
- **Table name** (bold, uppercase)
- **Column list** with data types
- Example:
  ```
  ┌─────────────────────────┐
  │    CUSTOMER             │
  ├─────────────────────────┤
  │ c_custkey (INT)         │
  │ c_name (VARCHAR)        │
  │ c_nationkey (INT)       │
  │ ...                     │
  └─────────────────────────┘
  ```

**Relationship Arrows** (Blue):
- Direction: From foreign key → to primary key
- Label: Shows column mapping
- Example: `customer → nation [c_nationkey → n_nationkey]`

**TPC-H Schema Overview**:

**Core Tables** (8 total):
1. **region** (5 rows): Geographic regions
2. **nation** (25 rows): Countries within regions
3. **customer** (150K rows): Customer information
4. **supplier** (10K rows): Parts suppliers
5. **part** (200K rows): Available parts
6. **partsupp** (800K rows): Supplier-part relationships
7. **orders** (1.5M rows): Customer orders
8. **lineitem** (6M rows): Order line items

**Key Relationships**:
- `customer.c_nationkey` → `nation.n_nationkey`
- `nation.n_regionkey` → `region.r_regionkey`
- `orders.o_custkey` → `customer.c_custkey`
- `lineitem.l_orderkey` → `orders.o_orderkey`
- `lineitem.l_partkey, l_suppkey` → `partsupp.ps_partkey, ps_suppkey`
- `supplier.s_nationkey` → `nation.n_nationkey`

**Interactive Features**:
- ✨ Zoom in/out on complex schemas
- 🔍 Pan around to explore different areas
- 📋 Modal window for focused viewing
- 🔄 Refreshable from live database

**Benefits**:
- ✅ Quick reference while writing queries
- ✅ Understand table relationships visually
- ✅ Verify column names (avoid typos)
- ✅ Identify join paths between tables
- ✅ Learn database design patterns

**Visual Clue**: Large modal window opens with complete schema graph; close with X button or click outside.

---

### Button Interaction Flow

**Recommended Workflow**:

```
1. Enter SQL Query
        ↓
2. "Generate RA Tree" ← Start here
        ↓
3. [Choose optimization]
   ├→ "Apply Predicate Pushdown"
   ├→ "Apply Join Optimization"
   └→ "Compare Costs" (applies both)
        ↓
4. Analyze results
        ↓
5. "Show Database Schema" (optional, anytime)
```

**Button States**:
- 🔵 **Blue buttons**: Primary actions, always clickable
- ⚪ **White buttons**: Secondary actions, active after tree generation
- 🔒 **Inactive**: Grayed out until tree is generated

**Pro Tips**:
- 💡 Always start with "Generate RA Tree"
- 💡 Try optimizations one at a time to see individual impact
- 💡 Use "Compare Costs" to see combined optimization effect
- 💡 Keep schema open in second monitor/window while writing queries
- 💡 Test simple queries first to understand tool behavior

---

## Query Optimization Techniques

### Predicate Pushdown

**Algorithm:**
1. Identify selection operations in the query tree
2. Extract column references from selection conditions
3. Determine which tables each condition references
4. Push selections down to the lowest possible point in the tree
5. Split compound conditions (AND) into separate selections

**Benefits:**
- Reduces number of tuples processed by joins
- Minimizes memory usage for intermediate results
- Improves I/O performance

**Implementation**: See `pred_pushdown.py`

---

### Join Order Optimization

**Algorithm:**
1. Extract all join operations and conditions
2. Build a graph of table relationships
3. Generate permutations of possible join orders
4. Calculate cumulative cost for each valid permutation
5. Select the permutation with minimum cost

**Cost Model:**
- **Relation**: `row_count` (from database statistics)
- **Selection**: `child_cost × 0.1` (10% selectivity assumption)
- **Projection**: `child_cost` (no reduction)
- **Join**: `left_cost × right_cost × 0.01` (1% join selectivity)

**Validation**: Ensures join order is valid (no Cartesian products)

**Implementation**: See `join_optimization.py`



---

## Project Structure

```
queryplanner/
├── venv/                          # Python virtual environment (excluded from git)
├── node_modules/                  # Node.js dependencies (excluded from git)
├── __pycache__/                   # Python cache (excluded from git)
├── templates/                     # Frontend files
│   ├── index.html                # Main application interface
│   ├── script.js                 # Client-side JavaScript
│   └── style.css                 # Application styling
├── cost_estimator.py             # Cost calculation for RA operations
├── join_optimization.py          # Join reordering algorithms
├── optimizer.py                  # Main optimization orchestrator
├── parse.py                      # SQL parser and RA tree builder
├── pred_pushdown.py             # Predicate pushdown implementation
├── server.js                     # Express API server
├── init-tpch.txt                # TPC-H schema and data loading script
├── package.json                  # Node.js dependencies manifest
├── package-lock.json             # Node.js dependency lock file
├── .gitignore                   # Git ignore patterns
└── README.md                     # This file
```

---

## Example Query: Multi-table Join Analysis

This comprehensive example demonstrates QueryPlanner's optimization capabilities using a complex TPC-H query involving multiple joins and filters.

### Query: International Supplier Revenue Analysis

```sql
SELECT
    SUM(l_extendedprice * (1 - l_discount)) AS revenue
FROM
    customer c
    JOIN nation cn ON c.c_nationkey = cn.n_nationkey
    JOIN orders o ON c.c_custkey = o.c_custkey
    JOIN lineitem l ON o.o_orderkey = l.o_orderkey
    JOIN partsupp ps ON l.l_partkey = ps.ps_partkey AND l.l_suppkey = ps.ps_suppkey
    JOIN supplier s ON ps.ps_suppkey = s.s_suppkey
    JOIN nation sn ON s.s_nationkey = sn.n_nationkey
WHERE
    cn.n_name = 'FRANCE'
    AND sn.n_name = 'GERMANY'
    AND o.o_orderdate >= '1995-01-01'
    AND o.o_orderdate < '1996-01-01';
```

**Query Purpose**: Calculate total revenue from orders placed by French customers supplied by German vendors during 1995.

**Complexity**: 
- 7 table joins
- 4 WHERE conditions
- Aggregate function (SUM)
- Date range filtering

### Using QueryPlanner with This Query

#### Step 1: Generate Initial RA Tree

**Action**: Copy the query above, paste it into the SQL input area, and click **"Generate RA Tree"**

**What You'll See**:
- A complex tree with 6 join operations stacked vertically
- Selection node at the top containing all WHERE conditions
- Projection node showing the SUM calculation
- Base relation nodes at the bottom (customer, nation, orders, etc.)
- Cost annotations on each node

**Analysis**:
- Initial join order follows SQL query order
- All filters applied after all joins complete
- High cumulative cost due to large intermediate results

---

#### Step 2: Apply Predicate Pushdown

**Action**: Click **"Apply Predicate Pushdown"**

**What You'll See**:
- The compound WHERE clause split into individual selections
- `cn.n_name = 'FRANCE'` pushed down to the customer-nation join
- `sn.n_name = 'GERMANY'` pushed down to the supplier-nation join
- Date filters pushed down to orders table
- Selection nodes now appear closer to base relations

**Benefits Demonstrated**:
- **Reduced tuple count**: Filtering happens before joins
- **Lower intermediate costs**: Each selection reduces cardinality
- **Better cache utilization**: Smaller working sets

**Optimization Impact**:
```
Before: Filter 6M tuples after all joins
After:  Filter ~150K customers → ~3K French customers
        Filter ~10K suppliers → ~200 German suppliers
        Filter 1.5M orders → ~400K orders in 1995
```

---

#### Step 3: Apply Join Optimization

**Action**: Click **"Apply Join Optimization"**

**What You'll See**:
- Reordered join sequence
- Smaller tables joined first (nation tables)
- Date-filtered orders joined earlier in sequence
- Reduced cumulative cost throughout the tree

**Join Order Strategy**:

**Before Optimization** (left-to-right from SQL):
```
customer → nation(cn) → orders → lineitem → partsupp → supplier → nation(sn)
```

**After Optimization** (cost-based):
```
nation(cn) → customer → orders → nation(sn) → supplier → partsupp → lineitem
```

**Why This Order Is Better**:
1. **Start with nations** (25 rows) - filter to FRANCE and GERMANY early
2. **Join filtered customers** (~3K after filter)
3. **Add orders** with date filter (~400K rows)
4. **Join second nation** for supplier filtering
5. **Add suppliers** (~200 German suppliers)
6. **Late binding of large tables** (partsupp, lineitem)

**Cost Reduction**:
- Original: ~10^15 operations
- Optimized: ~10^9 operations
- **Improvement: 99.9999% reduction**

---

#### Step 4: Compare Costs

**Action**: Click **"Compare Costs"**

**What You'll See**:
- Side-by-side visualization of original vs. optimized trees
- Detailed cost metrics:
  - **Original Cumulative Cost**: Scientific notation (very large)
  - **Optimized Cumulative Cost**: Scientific notation (much smaller)
  - **Comparison Message**: "The optimized tree has a lower cumulative cost!"
- Color-coded indicator (green for improvement)

**Cost Breakdown**:

| Operation | Original Cost | Optimized Cost | Improvement |
|-----------|--------------|----------------|-------------|
| Initial Joins | 1.5e15 | 1.2e9 | 99.99992% |
| After Selections | 1.5e14 | 4.5e8 | 99.99970% |
| Final Aggregation | 1.5e13 | 1.2e8 | 99.99920% |

**Real-World Impact**:
- Query execution time: Minutes → Seconds
- Memory usage: GBs → MBs
- Disk I/O: Massive → Minimal

---

#### Step 5: View Database Schema

**Action**: Click **"Show Database Schema"**

**What You'll See**:
- All 8 TPC-H tables with column details
- Foreign key relationships as blue arrows
- Primary key columns highlighted
- Data types for each column

**Use This To**:
- Understand table relationships
- Verify join conditions
- Identify potential optimization opportunities
- Learn the TPC-H schema structure

**Key Relationships in Our Query**:
- `customer.c_nationkey` → `nation.n_nationkey`
- `customer.c_custkey` → `orders.o_custkey`
- `orders.o_orderkey` → `lineitem.l_orderkey`
- `lineitem.l_partkey, l_suppkey` → `partsupp.ps_partkey, ps_suppkey`
- `partsupp.ps_suppkey` → `supplier.s_suppkey`
- `supplier.s_nationkey` → `nation.n_nationkey`

---

### Additional Example Queries

#### Simple Selection (Learning Basics)
```sql
SELECT n_name, n_regionkey 
FROM nation 
WHERE n_regionkey = 1;
```

#### Two-Table Join (Understanding Pushdown)
```sql
SELECT c_name, o_orderdate 
FROM customer 
JOIN orders ON c_custkey = o_custkey 
WHERE c_nationkey = 5 AND o_orderdate > '1995-01-01';
```

#### Three-Table Join (Join Optimization)
```sql
SELECT s_name, n_name, r_name
FROM supplier
JOIN nation ON s_nationkey = n_nationkey
JOIN region ON n_regionkey = r_regionkey
WHERE r_name = 'ASIA';
```

#### Subquery Example
```sql
SELECT s_name, s_address
FROM supplier
WHERE s_suppkey IN (
  SELECT ps_suppkey
  FROM partsupp
  WHERE ps_availqty > 5000
);
```

---
