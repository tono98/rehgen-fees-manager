# regen-fees-manager

Backend for managing special regime energy fees (régimen especial). Built to automate the manual process of reviewing open transactions from an ERP export, detecting unpaid invoices and unmatched payments, and generating AI-powered collection emails.

## What it does

- Imports ERP transaction exports (vertical Excel format) via API endpoint
- Normalizes raw data: detects clients, transactions, and applies business rules automatically
- Classifies each transaction by type (invoice, payment, transfer) and status (pending, overdue, unmatched payment, review)
- Deduplicates on import — re-importing the same file skips existing records
- Stores all data in MySQL for querying and analysis
- Exposes a REST API built with router architecture for frontend consumption
- Generates collection and payment detail request emails using Groq AI (in progress)

## Tech stack

- **Python 3.13**
- **FastAPI** — REST API framework with router architecture
- **MySQL** — relational database
- **Pandas** — ERP data processing and normalization
- **Groq** — AI email generation (llama-3.3-70b-versatile)
- **Pydantic** — data validation
- **python-dotenv** — environment variable management

## Project structure

```
honorarios_re/
├── backend/
│   ├── main.py             # FastAPI app initialization and middleware
│   ├── database.py         # MySQL connection
│   ├── models.py           # Pydantic models
│   ├── normalize.py        # ERP Excel normalization logic
│   └── routers/
│       ├── __init__.py
│       ├── honorarios.py   # Honorarios endpoints (list + import)
│       ├── dashboard.py    # Dashboard KPI endpoints
│       ├── clientes.py     # Client endpoints with grouped honorarios
│       └── contactos.py    # Contact CRUD endpoints
├── frontend/
│   └── index.html          # Single page frontend (in progress)
├── data/
│   ├── raw/                # Input ERP exports (gitignored)
│   └── output/             # Normalized output files (gitignored)
├── .env                    # Environment variables (gitignored)
└── requirements.txt
```

## Setup

```bash
# Clone and create virtual environment
git clone https://github.com/tono98/rehgen-fees-manager.git
cd rehgen-fees-manager
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your MySQL credentials and Groq API key

# Start the server
cd backend
uvicorn main:app --reload
```

## Environment variables

```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=honorarios_re
GROQ_API_KEY=your_groq_api_key
```

## API endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| GET | `/honorarios` | List all transactions |
| POST | `/honorarios/importar` | Import ERP Excel export with deduplication |
| GET | `/clientes` | List all clients |
| GET | `/clientes/{cuenta_cliente}` | Get client by account code |
| GET | `/clientes/honorarios` | Clients with grouped honorarios totals |
| GET | `/contactos` | List all contacts |
| GET | `/contactos/buscar/{nombre_cliente}` | Search contacts by client name |
| POST | `/contactos` | Create new contact |
| GET | `/dashboard/resumen` | KPIs: total pending, overdue, unmatched payments |
| GET | `/dashboard/honorarios/distribucion` | Distribution by client and status |

## Business rules

Transaction status is assigned automatically on import:

- **Pendiente** — positive balance, future due date
- **Vencido** — positive balance, past due date
- **Cobro sin liquidar** — negative balance from payment (AMEXCO, ARXCO prefix)
- **Revisar** — negative balance from journal entries (AMEDGN prefix)
- **Desconocida** — missing amount or due date

Transaction type is detected from the account entry (asiento) prefix:

| Prefix | Type |
|--------|------|
| AMEREH | Factura de Honorarios |
| AMEXCO | Cobro |
| AMEDGN | Diario General/Traspaso |
| AMEFS | Factura de servicios |
| ARXCO | Cobro antiguo |
| Other | Saldo antiguo |

## Import response

```json
{
  "message": "Importación completada",
  "insertados": 203,
  "duplicados_omitidos": 0,
  "total_procesados": 203
}
```

## Roadmap

- [x] ERP Excel normalization engine
- [x] Automatic type and status classification
- [x] Import endpoint with deduplication
- [x] Router architecture
- [x] Dashboard KPI endpoints
- [x] Client grouped view endpoints
- [x] Contact CRUD endpoints
- [ ] HTML/JS frontend (Figma design completed)
- [ ] AI email generation endpoint (Groq)
- [ ] Docker packaging for deployment