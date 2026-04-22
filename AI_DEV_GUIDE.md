# 🧠 Promify AI CRM - Development Guide

## 🎯 Project Vision
Promify is an AI-powered B2B outreach system that:
- Collects companies
- Analyzes websites using AI
- Generates business insights
- Creates personalized cold emails
- Helps acquire clients automatically

---

## 🏗️ Architecture

### Backend (FastAPI)
- `/leads` → company management
- `/ai/process-lead` → AI analysis engine
- `/email` → email generation & sending

### Frontend (Streamlit)
- Dashboard (analytics)
- Companies table (CRM)
- AI Analyzer (manual trigger)

---

## 🧠 AI Behavior Rules

The AI must:
- act as a B2B sales consultant
- analyze websites for business opportunities
- avoid generic answers
- focus on ROI and conversion improvements
- generate human-like cold emails

---

## 📊 Data Model

Company:
- name
- website
- email
- status (new / analyzed / contacted)

---

## 🚀 Development Rules

- Keep backend modular (services / routes / models)
- AI logic must be isolated in `services/ai_service.py`
- No UI logic in backend
- Streamlit only consumes API
- Always return structured JSON from API

---

## 🔥 Future Features

- [ ] Click company → AI auto analysis
- [ ] CRM pipeline (New → Contacted → Won)
- [ ] Email automation system
- [ ] Login system (multi-user SaaS)
- [ ] React dashboard upgrade
- [ ] Background AI processing (queues)

---

## 🧠 AI Dev Instructions

When modifying this project, always:
1. Keep API backward compatible
2. Do not break existing endpoints
3. Improve AI prompts before changing logic
4. Maintain separation between UI / API / AI logic

---

## ⚠️ Important Notes

- OpenAI API is required for AI features
- Streamlit is temporary UI (MVP only)
- System is designed to evolve into SaaS

---