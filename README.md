\# SalesLens — Sales Intelligence \& Consumer Analytics Platform



SalesLens is a full-stack business intelligence platform designed to help businesses monitor sales performance, manage inventory, understand customer behavior, and make data-driven business decisions.



It brings sales analytics, product management, order tracking, customer insights, and business alerts together in a centralized dashboard.



\## Features



\- \*\*Sales Dashboard\*\* — Monitor revenue, orders, sales performance, and business KPIs.

\- \*\*Sales Analytics\*\* — Analyze sales trends and business performance through interactive visualizations.

\- \*\*Product Management\*\* — Manage products, pricing, categories, and inventory details.

\- \*\*Inventory Monitoring\*\* — Track stock levels, low-stock products, and reorder thresholds.

\- \*\*Orders \& Transactions\*\* — Manage orders, payment methods, fulfillment statuses, and transaction records.

\- \*\*Customer Analytics\*\* — Analyze customer information, purchasing patterns, and retention.

\- \*\*Business Insights \& Alerts\*\* — Identify low-stock items, unusual business patterns, and actionable opportunities.

\- \*\*Role-Based Access Control\*\* — Access management for Admin, Manager, and Viewer roles.

\- \*\*Authentication \& Security\*\* — JWT-based authentication and protected API endpoints.

\- \*\*Interactive Data Visualization\*\* — Visualize business data using charts and analytics dashboards.



\## Tech Stack



\### Backend

\- Python

\- Flask

\- REST API

\- MySQL

\- PyMySQL

\- SQLAlchemy

\- Pandas

\- JWT Authentication



\### Frontend

\- React

\- Vite

\- Bootstrap

\- Axios

\- Recharts



\### Database

\- MySQL



\## Project Structure



```text

SalesLens/

├── backend/

│   ├── app/

│   │   ├── api/

│   │   ├── database/

│   │   ├── services/

│   │   └── utils/

│   ├── tests/

│   ├── requirements.txt

│   ├── run.py

│   └── run\_db\_setup.py

├── frontend/

├── .gitignore

└── README.md

```



\## Getting Started



\### Prerequisites



\- Python

\- Node.js and npm

\- MySQL Server



\### 1. Clone the Repository



```bash

git clone https://github.com/poojasahu032006-tech/SalesLens.git

cd SalesLens

```



\### 2. Backend Setup



Navigate to the backend directory:



```bash

cd backend

```



Create and activate a virtual environment:



```bash

python -m venv venv

venv\\Scripts\\activate

```



Install dependencies:



```bash

pip install -r requirements.txt

```



Configure the database connection and environment variables according to the backend configuration.



Start the backend server:



```bash

python run.py

```



Backend runs locally at:



```text

http://127.0.0.1:5000

```



\### 3. Frontend Setup



Open another terminal and navigate to the frontend directory:



```bash

cd frontend

```



Install dependencies:



```bash

npm install

```



Start the frontend development server:



```bash

npm run dev

```



Open the local URL provided by Vite in your browser.



\## Security



\- JWT-based authentication.

\- Protected API endpoints.

\- Role-based access control.

\- Environment-based configuration for sensitive credentials.

\- Database credentials and secret keys should not be committed to GitHub.



\## Project Objective



SalesLens demonstrates how a full-stack application can combine backend development, database management, REST APIs, data analysis, and frontend visualization to support business decision-making.



\## Future Improvements



\- Cloud deployment and production optimization.

\- Advanced sales forecasting.

\- Improved customer segmentation.

\- Additional business intelligence reports.

\- Enhanced analytics and insights.



\---



Developed as a full-stack Sales Intelligence \& Analytics portfolio project.



## 📸 Project Screenshots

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

### Orders Page
![Orders Page](screenshots/orders-page.png)
