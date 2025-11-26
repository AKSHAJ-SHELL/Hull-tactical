# GreenSpend AI - Carbon Footprint Scoring + Blockchain Badge Verification

A full-stack application that calculates carbon footprint from transaction data and generates verifiable Green Score Badges using a simulated blockchain ledger.

## 🌟 Features

- **CSV Transaction Upload**: Upload and parse transaction CSV files
- **Carbon Footprint Calculation**: Automatic calculation based on transaction categories
- **Category Breakdown**: Detailed analysis by spending category
- **Visual Analytics**: Interactive charts showing footprint distribution
- **Green Score Badges**: Earn A/B/C badges based on carbon footprint percentiles
- **Blockchain Verification**: Simulated blockchain ledger for badge verification
- **Verification Links**: Shareable links to verify badge authenticity

## 🛠️ Tech Stack

### Frontend
- **Next.js 14** (App Router)
- **TypeScript**
- **TailwindCSS**
- **Recharts** (Data visualization)
- **PapaParse** (CSV parsing)

### Backend
- **FastAPI**
- **Python 3.8+**
- **Pydantic** (Data validation)
- **JSON-based ledger** (Blockchain simulation)

## 📁 Project Structure

```
greenspend/
├── frontend/              # Next.js frontend application
│   ├── app/
│   │   ├── upload/       # CSV upload page
│   │   ├── dashboard/    # Results dashboard
│   │   └── verify/       # Badge verification page
│   ├── components/       # React components
│   └── lib/              # Utilities and API client
├── backend/              # FastAPI backend
│   ├── main.py          # FastAPI app and routes
│   ├── models.py        # Pydantic models
│   ├── scoring.py       # Carbon footprint engine
│   └── ledger.py        # Blockchain simulation
├── data/
│   ├── sample_transactions.csv  # Sample data
│   └── ledger.json              # Badge ledger
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.8+
- **pip** (Python package manager)

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the FastAPI server:
```bash
uvicorn main:app --reload
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📊 CSV Format

Your transaction CSV file should have the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| `date` | Transaction date | `2024-01-15` |
| `amount` | Transaction amount (numeric) | `45.50` |
| `category` | Transaction category | `Food`, `Transport`, `Energy`, `Shopping`, `Entertainment`, `Other` |
| `description` | Transaction description | `Grocery shopping at Whole Foods` |

### Sample CSV

```csv
date,amount,category,description
2024-01-15,45.50,Food,Grocery shopping
2024-01-16,120.00,Transport,Gas station fill-up
2024-01-17,85.00,Energy,Electricity bill
```

A sample CSV file is available at `data/sample_transactions.csv`

## 🔌 API Endpoints

### POST `/api/score`

Calculate carbon footprint for transactions.

**Request Body:**
```json
{
  "transactions": [
    {
      "date": "2024-01-15",
      "amount": 45.50,
      "category": "Food",
      "description": "Grocery shopping"
    }
  ]
}
```

**Response:**
```json
{
  "total_footprint": 123.45,
  "total_amount": 5000.00,
  "category_breakdown": [
    {
      "category": "Food",
      "amount": 2000.00,
      "footprint": 50.00,
      "percentage": 40.5
    }
  ],
  "recommendations": [...]
}
```

### POST `/api/badge`

Generate a Green Score Badge.

**Request Body:**
```json
{
  "total_footprint": 123.45,
  "category_breakdown": [...]
}
```

**Response:**
```json
{
  "hash": "abc123...",
  "badge": "A",
  "timestamp": "2024-01-15T10:30:00",
  "verification_url": "/verify/abc123..."
}
```

### GET `/api/verify/{hash}`

Verify a badge by its hash.

**Response:**
```json
{
  "hash": "abc123...",
  "badge": "A",
  "timestamp": "2024-01-15T10:30:00",
  "footprint": 123.45,
  "data": {...},
  "verified": true
}
```

## 🌍 Carbon Footprint Calculation

The scoring engine uses category-based emission factors (kg CO₂ per $100 spent):

| Category | Emission Factor |
|----------|----------------|
| Food | 2.5 kg CO₂ |
| Transport | 5.0 kg CO₂ |
| Energy | 8.0 kg CO₂ |
| Shopping | 3.0 kg CO₂ |
| Entertainment | 1.5 kg CO₂ |
| Other | 2.0 kg CO₂ |

### Badge Grading

Badges are assigned based on total carbon footprint:

- **Grade A**: < 500 kg CO₂ (0-30th percentile)
- **Grade B**: 500-1500 kg CO₂ (30-70th percentile)
- **Grade C**: > 1500 kg CO₂ (70-100th percentile)

## 🔗 Blockchain Simulation

The application uses a JSON-based ledger to simulate blockchain verification:

- Each badge is hashed using SHA256
- Hash includes badge grade, timestamp, and footprint
- Badges are stored in `data/ledger.json`
- Verification links allow lookup by hash

## 🎨 Usage Flow

1. **Upload CSV**: Navigate to `/upload` and upload your transaction CSV
2. **View Dashboard**: See your carbon footprint breakdown and charts
3. **Generate Badge**: Click "Generate Green Score Badge" to create your badge
4. **Verify Badge**: Use the verification link to verify your badge authenticity

## 🧪 Testing

### Test Backend API

```bash
# Health check
curl http://localhost:8000/

# Score transactions
curl -X POST http://localhost:8000/api/score \
  -H "Content-Type: application/json" \
  -d '{"transactions": [{"date": "2024-01-15", "amount": 100, "category": "Food", "description": "Test"}]}'
```

## 📝 Development Notes

- The backend runs on port 8000 by default
- The frontend runs on port 3000 by default
- CORS is configured to allow requests from `localhost:3000`
- The ledger file is created automatically if it doesn't exist
- All data is stored locally (no external databases)

## 🐛 Troubleshooting

### Backend Issues

- **Import errors**: Make sure you're running `uvicorn` from the `backend` directory
- **Port already in use**: Change the port with `uvicorn main:app --reload --port 8001`

### Frontend Issues

- **API connection errors**: Ensure the backend is running on `http://localhost:8000`
- **Build errors**: Delete `node_modules` and `.next`, then run `npm install` again

## 📄 License

This project is open source and available for educational purposes.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

Built with ❤️ for sustainable living

