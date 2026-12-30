# pasalkhata
PasalKhata: A Digital Credit Ledger System for Local Shops


# PasalKhata: A Digital Credit Ledger System for Local Shops

PasalKhata is a web-based digital credit (*udharo*) and payment ledger system for local shops to record customer credit, track payments, and automatically calculate remaining balances.

## Features
- **Shopkeeper Authentication:** Secure register and login with hashed passwords
- **Customer Management (CRUD):** Add, view, edit, delete, and search customers
- **Credit & Payment Tracking:** Record *udharo* (credit) and *payment* entries with automatic remaining balance calculation
- **Filter & Monthly Reports:** Filter transactions by date and view monthly summaries
- **Validation & Responsive Design:** Input validation and mobile-friendly interface

## Tech Stack
- **Frontend (`client/`):** React, Vite, Tailwind CSS
- **Backend (`server/`):** Python, FastAPI, Uvicorn
- **Database:** Microsoft SQL Server (MSSQL via Docker)

## Project Structure
```text
PasalKhata/
├── client/          # React + Tailwind CSS frontend
├── server/          # Python FastAPI backend
└── README.md        # Project documentation and setup guide
```

## Run the backend
From the project root:

```bash
python3 -m pip install -r server/requirements.txt
python3 -m uvicorn server.main:app --reload