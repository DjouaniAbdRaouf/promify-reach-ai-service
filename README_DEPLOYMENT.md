# 🚀 Quick Start Deployment Guide

Get your Promify CRM deployed in minutes!

## ⚡ Fastest Deployment (Free)

### 1. Deploy Backend to Render
```bash
# Install Render CLI
npm install -g @render/render-cli

# Login to Render
render login

# Deploy backend
cd /path/to/promify-outreach-system
render deploy
```

### 2. Deploy Frontend to Streamlit Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Connect your GitHub repository
3. Select `frontend/app.py`
4. Click Deploy!

## 🔧 Manual Deployment Steps

### Prerequisites
- Python 3.11+
- PostgreSQL database (or use SQLite for development)
- OpenAI API key (or other LLM provider)
- Domain name (optional)

### Step 1: Clone Repository
```bash
git clone https://github.com/DjouaniAbdRaouf/promify-reach-ai-service.git
cd promify-reach-ai-service
```

### Step 2: Install Dependencies
```bash
pip install -r requirements-prod.txt
```

### Step 3: Configure Environment
```bash
cp .env.production.example .env.production
# Edit .env.production with your API keys and database URL
```

### Step 4: Run Migrations
```bash
python scripts/migrate_db.py
```

### Step 5: Start Servers
```bash
# Backend
gunicorn backend.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Frontend (in another terminal)
streamlit run frontend/app.py --server.port=8501
```

## 🐳 Docker Deployment

### Quick Start
```bash
# Build and start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🌐 Platform-Specific Guides

### Render (Recommended for Backend)
```bash
# Create render.yaml configuration
# Push to GitHub
# Deploy via Render dashboard
```

### Streamlit Cloud (Frontend)
```bash
# Create .streamlit/secrets.toml
# Deploy via Streamlit Cloud dashboard
```

### Vercel (Alternative)
```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel --prod
```

## 📊 Monitoring Your Deployment

### Health Check
```bash
curl https://your-backend-url.com/health
```

### View Logs
```bash
# Render logs via dashboard
# Streamlit logs via dashboard
# Docker logs: docker-compose logs -f
```

## 🔒 Security Checklist

- [ ] Set strong database passwords
- [ ] Use environment variables for API keys
- [ ] Enable HTTPS/SSL
- [ ] Set up rate limiting
- [ ] Configure CORS properly
- [ ] Enable database backups
- [ ] Monitor API usage
- [ ] Set up error tracking (Sentry)

## 💡 Troubleshooting

### Common Issues

**Database Connection Error**
```bash
# Check DATABASE_URL in environment variables
# Verify database is accessible
# Check firewall rules
```

**API Rate Limits**
```bash
# Monitor OpenAI usage
# Implement caching
# Consider upgrading API plan
```

**Memory Issues**
```bash
# Increase server resources
# Optimize database queries
# Implement pagination
```

## 📞 Support

For issues and questions:
- Check [DEPLOYMENT.md](DEPLOYMENT.md) for detailed guide
- Review logs for error messages
- Check platform-specific documentation

## 🎯 Next Steps

1. ✅ Choose deployment platform
2. ✅ Set up database
3. ✅ Configure environment variables
4. ✅ Deploy backend
5. ✅ Deploy frontend
6. ✅ Test functionality
7. ✅ Set up monitoring
8. ✅ Configure backups

Your Promify CRM is ready for production! 🚀