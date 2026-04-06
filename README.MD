\# regen-fees-manager



Backend for managing special regime energy fees (régimen especial). Built to automate the manual process of reviewing open transactions from an ERP export, detecting unpaid invoices and unmatched payments, and generating AI-powered collection emails.



\## What it does



\- Imports ERP transaction exports (vertical Excel format) via API endpoint

\- Normalizes raw data: detects clients, transactions, and applies business rules

\- Classifies each transaction by type (invoice, payment, transfer) and status (pending, overdue, unmatched payment, review)

\- Stores all data in MySQL for querying and analysis

\- Exposes a REST API for frontend consumption

\- Generates collection and payment detail request emails using Groq AI



\## Tech stack



\- \*\*Python 3.13\*\*

\- \*\*FastAPI\*\* — REST API framework

\- \*\*MySQL\*\* — relational database

\- \*\*Pandas\*\* — ERP data processing and normalization

\- \*\*Groq\*\* — AI email generation (llama-3.3-70b-versatile)

\- \*\*Pydantic\*\* — data validation

\- \*\*python-dotenv\*\* — environment variable management



\## Project structure



```

honorarios\_re/

├── backend/

│   ├── main.py          # FastAPI app and endpoints

│   ├── database.py      # MySQL connection

│   ├── models.py        # Pydantic models

│   └── normalize.py     # ERP Excel normalization logic

├── data/

│   ├── raw/             # Input ERP exports (gitignored)

│   └── output/          # Normalized output files (gitignored)

├── .env                 # Environment variables (gitignored)

└── requirements.txt

```



\## Setup



```bash

\# Clone and create virtual environment

git clone https://github.com/your-username/regen-fees-manager.git

cd regen-fees-manager

python -m venv venv

source venv/Scripts/activate  # Windows: .\\venv\\Scripts\\Activate.ps1



\# Install dependencies

pip install -r requirements.txt



\# Configure environment variables

cp .env.example .env

\# Edit .env with your MySQL credentials and Groq API key



\# Start the server

cd backend

uvicorn main:app --reload

```



\## Environment variables



```

DB\_HOST=localhost

DB\_USER=root

DB\_PASSWORD=your\_password

DB\_NAME=honorarios\_re

GROQ\_API\_KEY=your\_groq\_api\_key

```



\## API endpoints



| Method | Endpoint | Description |

|--------|----------|-------------|

| GET | `/` | Health check |

| GET | `/honorarios` | List all transactions |

| POST | `/honorarios/importar` | Import ERP Excel export |



\## Business rules



Transaction status is assigned automatically on import:



\- \*\*Pendiente\*\* — positive balance, future due date

\- \*\*Vencido\*\* — positive balance, past due date

\- \*\*Cobro sin liquidar\*\* — negative balance (payment received, not matched to invoice)

\- \*\*Revisar\*\* — negative balance from journal entries (AMEDGN prefix)

\- \*\*Saldo antiguo\*\* — unrecognized transaction prefix



Transaction type is detected from the account entry (asiento) prefix:



| Prefix | Type |

|--------|------|

| AMEREH | Factura de Honorarios |

| AMEXCO | Cobro |

| AMEDGN | Diario General/Traspaso |

| AMEFS | Factura de servicios |

| ARXCO | Cobro antiguo |

| Other | Saldo antiguo |



\## Roadmap



\- \[ ] Deduplication on import (UNIQUE constraint on asiento)

\- \[ ] Dashboard endpoints (KPIs, client summary)

\- \[ ] Client and contact management endpoints

\- \[ ] HTML/JS frontend

\- \[ ] AI email generation endpoint (Groq)

\- \[ ] Docker packaging for deployment

