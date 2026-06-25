# Superstore Sales Analytics

Superstore ecommerce dashboard built with Python, Flask, Plotly, SQLAlchemy, and MySQL.

## Run

From PowerShell or the VS Code terminal:

```powershell
.\run.ps1
```

Open `http://localhost:3001`.

The dashboard loads data in this order:

1. `data/superstore.csv`
2. MySQL table `superstore_analytics.superstore_sales`
3. Realistic Superstore demo data

To connect MySQL, run `database/schema.sql`, load your Superstore rows, and set:

```powershell
$env:MYSQL_URL="mysql+pymysql://root:password@localhost:3306/superstore_analytics"
.\run.ps1
```
