# NEXBANK AI — HackWithHyderabad 4.0 Hackathon Demo

NEXBANK AI is a polished Streamlit MVP that demonstrates an AI-powered banking copilot using **synthetic data** and **NVIDIA NIM** for LLM responses.

## Features

- **Overview**: KPIs, income vs expenses, category breakdown, recent transactions
- **AI Banking Assistant**: grounded Q&A over synthetic transactions + general banking explanations
- **Transactions**: filter/search, CSV upload validation, export filtered results
- **Spending Insights**: calculated trends, recurring patterns, month-over-month changes, savings opportunities
- **Fraud & Anomaly Monitoring**: Isolation Forest educational anomaly demo
- **AI Financial Coach**: 50/30/20 snapshot + AI-generated coaching
- **Settings**: config visibility, demo data regeneration, deployment guidance

## Important Notes

- **Demo only**: all data is synthetic. No real bank connections.
- **No real payments/transfers** are executed.
- **Anomaly detection is educational**, not real fraud detection.
- Never share passwords, OTPs, PINs, or full card numbers with the assistant.

## Tech Stack

- Python 3.11+
- Streamlit
- Pandas / NumPy
- Plotly
- scikit-learn (IsolationForest)
- NVIDIA NIM API (OpenAI-compatible chat completions endpoint via `requests`)

## Project Structure

```text
admodel2/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── .streamlit/
│   └── config.toml
├── services/
│   ├── llm_service.py
│   ├── analytics_service.py
│   └── anomaly_service.py
├── database/
│   ├── db.py
│   └── seed_data.py
├── components/
│   ├── layout.py
│   ├── style.py
│   ├── sidebar.py
│   ├── charts.py
│   ├── metrics.py
│   └── chat_interface.py
├── pages/
│   ├── 1_Overview.py
│   ├── 2_AI_Assistant.py
│   ├── 3_Transactions.py
│   ├── 4_Spending_Insights.py
│   ├── 5_Anomaly_Monitoring.py
│   ├── 6_Financial_Coach.py
│   └── 7_Settings.py
├── utils/
│   ├── config.py
│   └── helpers.py
└── data/
    └── sample_transactions.csv (generated/seeded)
```

## Local Setup

### 1) Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Configure NVIDIA NIM

Copy `.env.example` to `.env` and set your key:

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

**macOS/Linux:**
```bash
cp .env.example .env
```

Edit `.env`:
```env
NVIDIA_API_KEY=your_nvidia_api_key_here
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
NVIDIA_MODEL=nvidia/nemotron-3.5-bolt-e4b
NEXBANK_DB_PATH=database/nexbank.db
```

> **Do not commit `.env` or expose your API key.**

### 4) Run the app

```bash
streamlit run app.py
```

Open the URL shown by Streamlit (typically `http://localhost:8501`).

## Streamlit Community Cloud Deployment

1. Push this repository to GitHub (ensure `.env` is not included).
2. In [Streamlit Community Cloud](https://share.streamlit.io/), create a new app pointing to `app.py`.
3. In **App → Settings → Secrets**, add:

```toml
NVIDIA_API_KEY = "your_nvidia_api_key_here"
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
NVIDIA_MODEL = "nvidia/nemotron-3.5-bolt-e4b"
```

4. Deploy. The app reads from Streamlit secrets first, then environment variables.

## Demo Flow for Judges

1. **Overview** - show dashboard KPIs and charts.
2. **AI Banking Assistant** - ask:
   - "How much did I spend on food?"
   - "Why did my spending increase this month?"
   - "Explain compound interest."
3. **Transactions** - filter, search, export CSV.
4. **Spending Insights** - calculated trends, recurring expenses, opportunities.
5. **Fraud & Anomaly Monitoring** - show flagged anomalies and explain educational disclaimer.
6. **Financial Coach** - generate AI coaching summary.

## Security & Reliability

- API keys loaded from env/secrets; never hardcoded, printed, or committed.
- CSV uploads validated (columns, types, size, values).
- No execution of uploaded files/arbitrary code.
- Graceful handling for empty data and LLM API failures/timeouts/rate limits.
- LLM receives compact summarized context, not unnecessary raw personal data.

## Limitations

- Synthetic demo data only; not connected to real banking systems.
- Anomaly detection is a lightweight demonstration (Isolation Forest), not production fraud detection.
- LLM responses depend on NVIDIA NIM availability and configured model.
