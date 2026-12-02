# SalesLens — Sales Intelligence & Consumer Analytics Platform

**A Full-Stack Business Intelligence Platform built with Python, Flask, React, and TiDB Cloud.**

[Live Demo](https://saleslens-frontend.vercel.app/) · [GitHub Repository](https://github.com/poojasahu032006-tech/SalesLens) · [Backend API](https://saleslens-api.onrender.com)

## Overview

SalesLens is a full-stack business intelligence platform designed to help businesses monitor sales performance, manage inventory, understand customer behavior, and make data-driven decisions.

It combines Python-based data analysis, REST APIs, customer segmentation, interactive visualizations, and automated business insights in one centralized dashboard.

## Key Features

- **Executive Dashboard:** Monitor revenue, orders, profit, customers, and business KPIs.
- **Sales Analytics:** Analyze sales trends and business performance using interactive charts.
- **Product Management:** Manage products, categories, pricing, and inventory.
- **Inventory Monitoring:** Identify low-stock products and monitor stock levels.
- **Order Management:** Track orders, payment methods, and fulfillment statuses.
- **Customer Analytics:** Understand customer purchasing patterns and retention.
- **RFM Segmentation:** Segment customers using Recency, Frequency, and Monetary analysis.
- **Business Insights:** Generate actionable recommendations from business data.
- **Automated Alerts:** Identify inventory issues, sales drops, and customer retention risks.
- **Role-Based Access:** Support Admin, Manager, and Viewer roles.
- **Authentication:** JWT-based authentication and protected API endpoints.

## Technology Stack

### Backend
- Python
- Flask
- REST API
- Pandas
- PyMySQL
- SQLAlchemy
- JWT Authentication

### Frontend
- React
- Vite
- Bootstrap
- Axios
- Recharts

### Database & Cloud
- TiDB Cloud (MySQL-compatible database)
- Render (Backend deployment)
- Vercel (Frontend deployment)

## System Architecture

```text
              User
               |
               v
       React + Vite Frontend
             (Vercel)
               |
               v
        Flask REST API
            (Render)
               |
       +-------+--------+
       |                |
       v                v
  Pandas Analytics   SQL Queries
       |                |
       +-------+--------+
               |
               v
        TiDB Cloud
      (MySQL Compatible)
```

## Live Deployment

| Component | Platform | Status |
|---|---|---|
| Frontend | Vercel | Live |
| Backend API | Render | Live |
| Database | TiDB Cloud | Connected |

- **Frontend:** https://saleslens-frontend.vercel.app/
- **Backend:** https://saleslens-api.onrender.com
- **Health Check:** https://saleslens-api.onrender.com/api/health

## Project Screenshots

### Executive Dashboard
![Executive Dashboard](screenshots/dashboard.png)

### Sales Analytics
![Sales Analytics](screenshots/sales-analytics.png)

### Customer Analytics
![Customer Analytics](screenshots/customer-analytics.png)

### Product Analytics
![Product Analytics](screenshots/product-analytics.png)

### Inventory Management
![Inventory Management](screenshots/inventory.png)

### Business Insights & Alerts
![Business Insights](screenshots/business-insights.png)

### Products Catalog
![Products Catalog](screenshots/products-catalog.png)

### Customers Directory
![Customers Directory](screenshots/customers-directory.png)

### Orders & Transactions
![Orders & Transactions](screenshots/orders-transactions.png)

## Project Structure

```text
SalesLens/
|
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |-- database/
|   |   |-- services/
|   |   |-- utils/
|   |
|   |-- tests/
|   |-- requirements.txt
|   |-- run.py
|
|-- frontend/
|
|-- screenshots/
|
|-- .gitignore
|-- README.md
```

## Getting Started

### Prerequisites

- Python
- Node.js and npm
- MySQL-compatible database (MySQL or TiDB)

### 1. Clone the Repository

```bash
git clone https://github.com/poojasahu032006-tech/SalesLens.git
cd SalesLens
```

### 2. Backend Setup

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Configure the required database connection settings and application secrets using environment variables. Never commit actual credentials or secret keys.

Start the backend:

```powershell
python run.py
```

Backend URL: `http://127.0.0.1:5000`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite.

## Main API Endpoints

| Endpoint | Purpose |
|---|---|
| `/api/health` | API and database health |
| `/api/analytics/summary` | Executive dashboard KPIs |
| `/api/analytics/sales-trends` | Sales trend analysis |
| `/api/analytics/rfm` | Customer segmentation |
| `/api/analytics/business-insights` | Business insights and alerts |

## Performance Optimization

The backend analytics services use shared database cursors to reduce repeated database connection overhead.

Optimized areas include:

- Analytics summary queries
- Sales trend calculations
- RFM customer segmentation
- Business insights generation
- Database query execution

The updated backend was deployed successfully and all five live API checks passed.

## Security

- JWT-based authentication
- Protected API endpoints
- Role-based access control
- Environment-based configuration
- Sensitive credentials excluded from source control

## Future Scope

- Advanced sales forecasting
- More detailed business intelligence reports
- Additional customer behavior analysis
- Enhanced inventory prediction
- Expanded analytics capabilities

## Project Objective

SalesLens demonstrates practical full-stack development by combining Python backend engineering, database management, REST API development, data analysis, and frontend visualization to solve real-world business intelligence problems.

---

**Developed as a Full-Stack Sales Intelligence & Analytics Portfolio Project.**