# 🚀 Promify CRM Deployment Guide

Complete guide to deploy your Promify CRM system to production.

## 📋 Architecture Overview

- **Frontend**: Streamlit (Python web framework)
- **Backend**: FastAPI (Python web framework)  
- **Database**: SQLite (development) → PostgreSQL (production recommended)
- **AI Integration**: OpenAI API (configurable for other providers)

## 🎯 Deployment Options

### Option 1: Free & Easy (Recommended for Starters)

**Frontend**: Streamlit Cloud (Free)
**Backend**: Render/Railway (Free tier)
**Database**: PostgreSQL (Free tier from Supabase/Railway)

### Option 2: Professional & Scalable

**Frontend**: Vercel/Netlify
**Backend**: Vercel/Railway/Heroku
**Database**: PostgreSQL (Supabase/Neon/Railway)

### Option 3: All-in-One Solution

**Full Stack**: Railway/Render (deploy both frontend and backend together)

---

## 🛠️ Option 1: Streamlit Cloud + Render (Recommended)

### Step 1: Prepare Your Project

#### 1.1 Create Production Requirements File

Create `requirements-prod.txt`:

```txt
fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
python-dotenv==1.0.0
openai==1.3.0
streamlit==1.28.1
requests==2.31.0
pandas==2.1.3
plotly==5.18.0
pydantic==2.5.0
email-validator==2.1.0
psycopg2-binary==2.9.9  # PostgreSQL adapter
gunicorn==21.2.0  # Production server
```

#### 1.2 Create Streamlit Configuration

Create `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#667eea"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"

[client]
showErrorDetails = false
maxUploadSize = 200

[logger]
level = "info"
```

#### 1.3 Update Environment Variables

Create `.env.production`:

```bash
# AI Configuration
LLM_PROVIDER=openai
OPENAI_API_KEY=your-production-api-key
OPENAI_MODEL=gpt-4o-mini

# Database Configuration (Production)
DATABASE_URL=postgresql://user:password@host:port/database

# Email Configuration
ENVIRONMENT=production
EMAIL_MODE=smtp
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=your-email@gmail.com

# Backend Configuration
BACKEND_URL=your-backend-url.com
API_KEY=your-secret-api-key
```

### Step 2: Deploy Backend to Render

#### 2.1 Create `render.yaml`:

```yaml
services:
  - type: web
    name: promify-backend
    env: python
    buildCommand: pip install -r requirements-prod.txt
    startCommand: gunicorn backend.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
    envVars:
      - key: DATABASE_URL
        fromDatabase:
          name: promify-db
          property: connectionString
      - key: OPENAI_API_KEY
        sync: false
      - key: ENVIRONMENT
        value: production

databases:
  - name: promify-db
    databaseName: promify
    user: promify_user
```

#### 2.2 Deploy to Render:

1. Go to [render.com](https://render.com)
2. Sign up/Login
3. Click "New +" → "Web Service"
4. Connect your GitHub repository
5. Configure:
   - **Build Command**: `pip install -r requirements-prod.txt`
   - **Start Command**: `gunicorn backend.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker`
   - **Environment Variables**: Add all from `.env.production`
6. Deploy!

### Step 3: Deploy Frontend to Streamlit Cloud

#### 3.1 Create `.streamlit/secrets.toml`:

```toml
# API Configuration
API_URL = "https://your-backend-url.onrender.com"

# Optional: Add any frontend-specific secrets
```

#### 3.2 Deploy to Streamlit Cloud:

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign up/Login with GitHub
3. Click "New app"
4. Select your repository
5. Configure:
   - **Main file path**: `frontend/app.py`
   - **Python version**: `3.11`
6. Deploy!

---

## 🌐 Option 2: Vercel Deployment (Full Stack)

### Step 1: Project Structure Setup

#### 1.1 Create Vercel Configuration

Create `vercel.json`:

```json
{
  "version": 2,
  "builds": [
    {
      "src": "backend/main.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/api/(.*)",
      "dest": "/backend/main.py"
    },
    {
      "src": "/(.*)",
      "dest": "/frontend/app.py"
    }
  ],
  "env": {
    "DATABASE_URL": "@database_url",
    "OPENAI_API_KEY": "@openai_api_key"
  }
}
```

#### 1.2 Create `api/index.py` (Vercel serverless function):

```python
from backend.main import app
from mangum import Mangum

handler = Mangum(app)
```

### Step 2: Deploy Backend with Vercel

1. Install Vercel CLI: `npm i -g vercel`
2. Run: `vercel`
3. Follow the prompts
4. Set environment variables in Vercel dashboard

### Step 3: Deploy Frontend Separately

Use Streamlit Cloud as described in Option 1, or create a separate Vercel project for the frontend.

---

## 🚀 Option 3: Railway (All-in-One)

### Step 1: Create Railway Configuration

Create `railway.toml`:

```toml
[build]
builder = "NIXPACKS"

[deploy]
startCommand = "sh start.sh"

[[services]]
name = "backend"
command = "gunicorn backend.main:app"

[[services]]
name = "frontend"
command = "streamlit run frontend/app.py --server.port=8501"
```

### Step 2: Create Start Script

Create `start.sh`:

```bash
#!/bin/bash
# Start backend in background
gunicorn backend.main:app &

# Start frontend
streamlit run frontend/app.py --server.port=8501
```

### Step 3: Deploy to Railway

1. Go to [railway.app](https://railway.app)
2. Create new project
3. Deploy from GitHub
4. Configure environment variables
5. Railway will automatically detect and deploy both services

---

## 🗄️ Database Setup for Production

### Option A: PostgreSQL (Recommended)

#### Using Supabase (Free):

1. Go to [supabase.com](https://supabase.com)
2. Create new project
3. Get connection string
4. Update `DATABASE_URL` in environment variables

#### Using Railway PostgreSQL:

1. Add PostgreSQL service in Railway
2. Railway provides `DATABASE_URL` automatically

### Option B: Upgrade from SQLite to PostgreSQL

#### Create Migration Script:

Create `scripts/migrate_to_postgres.py`:

```python
import sqlite3
import psycopg2
from sqlite3 import connect as sqlite_connect
from psycopg2 import connect as postgres_connect

def migrate_sqlite_to_postgres(sqlite_path, postgres_url):
    # Connect to SQLite
    sqlite_conn = sqlite_connect(sqlite_path)
    sqlite_cursor = sqlite_conn.cursor()
    
    # Connect to PostgreSQL
    postgres_conn = postgres_connect(postgres_url)
    postgres_cursor = postgres_conn.cursor()
    
    # Create tables
    postgres_cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id SERIAL PRIMARY KEY,
            name VARCHAR NOT NULL,
            website VARCHAR,
            email VARCHAR,
            contact_person VARCHAR,
            phone VARCHAR,
            industry VARCHAR,
            company_size VARCHAR,
            revenue_range VARCHAR,
            location VARCHAR,
            country VARCHAR,
            linkedin_url VARCHAR,
            twitter_url VARCHAR,
            lead_source VARCHAR DEFAULT 'manual',
            lead_score FLOAT DEFAULT 0.0,
            status VARCHAR DEFAULT 'new',
            notes TEXT,
            ai_analysis TEXT,
            ai_insights JSONB,
            custom_tags JSONB,
            last_contacted TIMESTAMP,
            follow_up_date TIMESTAMP,
            created_at TIMESTAMP,
            updated_at TIMESTAMP
        );
    """)
    
    # Migrate data
    sqlite_cursor.execute("SELECT * FROM leads")
    leads = sqlite_cursor.fetchall()
    
    for lead in leads:
        postgres_cursor.execute("""
            INSERT INTO leads (name, website, email, contact_person, phone, 
                             industry, company_size, revenue_range, location, 
                             country, linkedin_url, twitter_url, lead_source, 
                             lead_score, status, notes, ai_analysis, ai_insights, 
                             custom_tags, last_contacted, follow_up_date, 
                             created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, lead)
    
    postgres_conn.commit()
    postgres_conn.close()
    sqlite_conn.close()
    print("Migration completed successfully!")

if __name__ == "__main__":
    migrate_sqlite_to_postgres("app.db", "your-postgres-url")
```

---

## 🔐 Security Best Practices

### 1. Environment Variables Management

Never commit `.env` files! Use:

```bash
# Add to .gitignore
.env
.env.local
.env.*.local
```

### 2. API Key Security

- Use different API keys for development and production
- Rotate API keys regularly
- Monitor API usage and set limits

### 3. Database Security

- Use strong passwords
- Enable SSL connections
- Regular backups

### 4. Rate Limiting

Add rate limiting to your FastAPI backend:

```python
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(middleware=[
    Middleware(CORSMiddleware, allow_origins=["*"]),
])

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.get("/api/leads")
@limiter.limit("100/minute")
def get_leads():
    pass
```

---

## 📊 Monitoring & Analytics

### 1. Add Health Check Endpoint

Create `backend/routes/health.py`:

```python
from fastapi import APIRouter
from backend.core.database import SessionLocal

router = APIRouter()

@router.get("/health")
def health_check():
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }
```

### 2. Set Up Uptime Monitoring

- Use services like UptimeRobot, Pingdom
- Monitor your `/health` endpoint
- Set up alerts for downtime

---

## 🧪 Testing Before Production

### 1. Test API Endpoints

```bash
# Test backend health
curl https://your-backend-url.com/health

# Test leads endpoint
curl https://your-backend-url.com/leads
```

### 2. Test Frontend-Backend Connection

1. Access your Streamlit app
2. Try navigating to different pages
3. Test creating a new company
4. Test AI analysis
5. Test email sending

---

## 🔄 CI/CD Pipeline

### Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r requirements-prod.txt
      - name: Run tests
        run: |
          pytest

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to Render
        run: |
          # Add render deployment CLI commands
          curl https://api.render.com/deploy/your-service-id
```

---

## 📞 Troubleshooting

### Common Issues:

1. **Database Connection Errors**
   - Check DATABASE_URL is correct
   - Verify database is accessible
   - Check firewall settings

2. **API Rate Limits**
   - Implement caching
   - Add rate limiting
   - Upgrade API plan if needed

3. **Memory Issues**
   - Increase server resources
   - Optimize database queries
   - Implement pagination

4. **CORS Errors**
   - Configure CORS middleware properly
   - Add frontend URL to allowed origins

---

## 💰 Cost Optimization

### Free Tier Limits:

- **Streamlit Cloud**: Free forever
- **Render**: Free tier ($0/month)
- **Railway**: $5 free credit/month
- **Supabase**: 500MB database free

### Estimated Monthly Costs (Production):

- **Backend**: $7-25/month (Render/Railway)
- **Database**: $0-25/month (Supabase/Railway)
- **API Costs**: Varies by usage
- **Total**: $7-50/month for small projects

---

## 🎯 Next Steps

1. Choose your deployment option
2. Set up production database
3. Configure environment variables
4. Deploy backend
5. Deploy frontend
6. Test thoroughly
7. Set up monitoring
8. Configure backup strategy

Your Promify CRM is now ready for production deployment! 🚀