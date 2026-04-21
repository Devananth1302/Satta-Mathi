# 👥 **TEAM MEMBER SETUP CARDS**

## **For Each Teammate - Copy & Share**

---

## 💻 **QUICK SETUP - 5 MINUTES**

### **For Frontend Developer**

```bash
# 1. Clone
git clone https://github.com/[username]/sattamathi.git
cd sattamathi

# 2. Backend needs to run (ask backend dev)
# They should run: uvicorn app.main:app --reload

# 3. Open frontend
# Open sattamathi_frontend.html in your browser

# 4. Start making changes!
# - Edit CSS colors in <style> section
# - Edit HTML in <body> section
# - Add new features in <script> section
```

**Tasks:**
- [ ] Improve UI/UX
- [ ] Add dark mode
- [ ] Make it mobile responsive
- [ ] Add PDF export
- [ ] Build React version

---

### **For Backend Developer**

```bash
# 1. Clone
git clone https://github.com/[username]/sattamathi.git
cd sattamathi

# 2. Setup Python environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup environment
cp .env.example .env
# Edit .env - ADD YOUR GROQ API KEY
# Get it from: https://console.groq.com

# 5. Start backend
uvicorn app.main:app --reload

# 6. Test API
# Open: http://127.0.0.1:8000/docs
# This shows interactive API documentation
```

**Tasks:**
- [ ] Add more legal documents
- [ ] Optimize RAG search
- [ ] Add caching
- [ ] Improve error handling
- [ ] Add new LLM providers

---

### **For DevOps/Cloud Developer**

```bash
# 1. Clone
git clone https://github.com/[username]/sattamathi.git
cd sattamathi

# 2. Setup environment
python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

# 3. Containerize (Docker)
# Create Dockerfile:

cat > Dockerfile << 'EOF'
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
EOF

# 4. Build and run
docker build -t sattamathi .
docker run -p 8000:8000 --env-file .env sattamathi

# 5. Deploy to cloud
# Options: Heroku, Railway, Render, AWS, Google Cloud
```

**Tasks:**
- [ ] Docker containerization
- [ ] Cloud deployment
- [ ] CI/CD pipeline
- [ ] Monitoring setup
- [ ] Database backups

---

### **For QA/Testing**

```bash
# 1. Clone and setup (same as backend)
git clone https://github.com/[username]/sattamathi.git
cd sattamathi

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Add GROQ API KEY

# 2. Start backend
uvicorn app.main:app --reload

# 3. Open frontend
# Open sattamathi_frontend.html in browser

# 4. Run tests
# See TEST_QUESTIONS.md for 30+ test cases
```

**Tasks:**
- [ ] Test all endpoints
- [ ] Test with various queries
- [ ] Check performance
- [ ] Security testing
- [ ] Documentation review

---

## 🔑 **GET YOUR API KEY - 2 MINUTES**

1. Go to: **https://console.groq.com**
2. Sign up (free account)
3. Create API key
4. Add to your `.env` file:
   ```
   GROQ_API_KEY=your_key_here
   ```

---

## 📚 **IMPORTANT FILES**

| File | What It Does |
|------|-------------|
| `app/main.py` | FastAPI server setup |
| `app/routes/api.py` | API endpoints |
| `app/services/rag_service.py` | Search in 352 documents |
| `app/services/llm_service.py` | AI analysis with GROQ |
| `sattamathi_frontend.html` | Web interface |
| `.env` | Your API keys (DON'T SHARE) |
| `requirements.txt` | Python dependencies |

---

## 🧪 **TEST IT IMMEDIATELY**

```bash
# Make sure backend is running:
uvicorn app.main:app --reload

# In another terminal, test API:
curl -X POST "http://127.0.0.1:8000/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is theft under BNS?"}'

# You should get JSON response with IRAC analysis
```

---

## 💬 **COMMUNICATION TIPS**

**For bugs/issues:** Create GitHub Issue
```
Title: [BUG] Feature X not working
Description: What happened, expected behavior, steps to reproduce
```

**For improvements:** Create GitHub Discussion
```
Title: [FEATURE] Add dark mode
Description: Why it's useful, how it should work
```

**For code changes:** Create Pull Request
```
1. Create branch: git checkout -b feature/your-name
2. Make changes
3. Test locally
4. Commit: git commit -m "Description"
5. Push: git push origin feature/your-name
6. Create Pull Request on GitHub
7. Discuss and merge
```

---

## 📋 **TEAM CHECKLIST**

- [ ] Clone repository
- [ ] Create virtual environment
- [ ] Install dependencies
- [ ] Get GROQ API key
- [ ] Setup .env file
- [ ] Test backend
- [ ] Test frontend
- [ ] Ask questions if stuck
- [ ] Share progress with team

---

## ❓ **COMMON ISSUES**

### **"ModuleNotFoundError: No module named 'fastapi'"**
```bash
pip install -r requirements.txt
```

### **"GROQ_API_KEY not found"**
- Check .env file exists
- Add your GROQ API key
- Restart backend

### **"Cannot connect to API"**
- Is backend running? (Check terminal)
- Is it on port 8000?
- Check .env has GROQ key

### **"Port 8000 already in use"**
```bash
uvicorn app.main:app --reload --port 8001
```

### **"ChromaDB not loading"**
- Check data/chroma/ directory exists
- Verify 352 documents loaded
- Check logs for errors

---

## 🎯 **FIRST TASK**

1. Clone repository
2. Setup environment
3. Get API key
4. Test with: "What is theft under BNS?"
5. Report if it works ✅

---

## 📞 **HELP?**

- Check **README.md** in repo
- See **TEAM_SHARING_GUIDE.md**
- Check **TEST_QUESTIONS.md** for examples
- Ask in team chat

---

## 🚀 **YOU'RE READY!**

Welcome to the team! Let's build something amazing together! 💪

**Questions?** Just ask! 👋
