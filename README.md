# ⏱ TimeSense — AI-Tagged Employee Timesheet & Productivity Analytics System

> **Project 9** — Full-stack web app with NLP auto-tagging, Chart.js dashboards, MySQL database, and CSV/PDF export.

---

## 📋 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python Flask |
| Database | MySQL |
| NLP/AI | scikit-learn (TF-IDF + Logistic Regression) |
| Frontend | Bootstrap 5, Chart.js, Vanilla JS |
| PDF Export | ReportLab |
| Auth | Flask-Login + Werkzeug password hashing |

---

## 🚀 How to Run in VS Code (Step-by-Step)

### Step 1 — Prerequisites

Make sure you have installed:
- [Python 3.10+](https://www.python.org/downloads/)
- [MySQL Server](https://dev.mysql.com/downloads/mysql/) (Community Edition)
- [VS Code](https://code.visualstudio.com/)
- VS Code extensions: **Python** (Microsoft)

---

### Step 2 — Open Project in VS Code

1. Open VS Code
2. Go to **File → Open Folder**
3. Select the `timesense/` folder
4. Open the integrated terminal: **Terminal → New Terminal**

---

### Step 3 — Set Up MySQL Database

1. Open **MySQL Command Line** or **MySQL Workbench**
2. Run the schema file:

```sql
-- In MySQL CLI:
source C:/path/to/timesense/database/schema.sql

-- OR copy-paste the contents of database/schema.sql into MySQL Workbench and execute
```

This creates the `timesense_db` database with all tables and seed data.

---

### Step 4 — Configure Database Password

Open the `.env` file in the project root and update your MySQL password:

```env
MYSQL_PASSWORD=your_mysql_root_password_here
```

> **Important:** The default is `root`. Change this to match your MySQL installation.

---

### Step 5 — Create Virtual Environment

In the VS Code terminal:

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# You should see (venv) in your terminal prompt
```

---

### Step 6 — Install Dependencies

```bash
pip install -r requirements.txt
```

This installs Flask, SQLAlchemy, scikit-learn, ReportLab, and all other packages.

---

### Step 7 — Run the Application

```bash
python app.py
```

Expected output:
```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

---

### Step 8 — Open in Browser

Open: **http://127.0.0.1:5000**

---

## 🔑 First-Time Setup

1. Go to `/register` → Create a **Manager** account first
2. Go to `/register` → Create one or more **Employee** accounts
3. Log in as **Employee** → Go to **Log Task**
4. Type a task description → Watch the **AI auto-suggest** a category
5. Log in as **Manager** → View **Team Overview**, **Analytics**, and **Export Reports**

---

## 📁 Project Structure

```
timesense/
├── app.py                    ← Flask entry point (run this!)
├── config.py                 ← Database & secret key config
├── models.py                 ← SQLAlchemy ORM models
├── requirements.txt          ← Python dependencies
├── .env                      ← Environment variables (DB password here)
├── database/
│   └── schema.sql            ← MySQL schema + seed data
├── ml/
│   └── auto_tagger.py        ← NLP model (TF-IDF + Logistic Regression)
├── routes/
│   ├── auth.py               ← Register / Login / Logout
│   ├── timesheet.py          ← Dashboard, Log Task, AI API
│   ├── manager.py            ← Manager dashboard + Analytics
│   └── reports.py            ← CSV + PDF export
├── templates/
│   ├── base.html             ← Sidebar layout base
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html        ← Employee dashboard
│   ├── log_task.html         ← Timesheet entry + AI tagging
│   ├── manager_dashboard.html
│   ├── analytics.html
│   └── reports.html
└── static/
    ├── css/style.css         ← Dark theme + glassmorphism CSS
    └── js/main.js            ← Sidebar toggle, form utils
```

---

## 🤖 AI Auto-Tagging

The NLP engine (`ml/auto_tagger.py`) uses:
- **TF-IDF Vectorizer** — converts task descriptions to feature vectors
- **Logistic Regression** — classifies into 8 categories
- **~120 training samples** across: Development, Testing, Meeting, Design, Documentation, Deployment, Research, Management

When you type a task description in the Log Task form, the frontend calls `/api/auto-tag` in real time (after 600ms debounce) and shows:
- Predicted category with color badge
- Confidence score (%)
- Top-4 category probability bars
- "Accept" button to auto-select the category dropdown

---

## 📊 Features

| Feature | Description |
|---------|-------------|
| Timesheet Entry | Log tasks with date, project, hours, and description |
| AI Auto-Tagging | NLP suggests category from description text |
| Employee Dashboard | Personal stats (week/month hours), category pie chart |
| Manager Dashboard | Team-wide KPIs, project bar chart, employee hours, anomaly flags |
| Productivity Analytics | 30-day line chart, AI confidence histogram, anomaly detection |
| CSV Export | Full data export for payroll |
| PDF Export | Styled report for client billing |

---

## 🐛 Debugging in VS Code

1. Press **F5** to open Run & Debug
2. Choose **Python Debugger → Python File**
3. Select `app.py`
4. Breakpoints work normally — click on line numbers

Or create a `launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "TimeSense Flask",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/app.py",
      "env": {
        "FLASK_ENV": "development",
        "FLASK_DEBUG": "1"
      },
      "console": "integratedTerminal"
    }
  ]
}
```

---

## ⚠️ Common Issues

| Problem | Solution |
|---------|----------|
| `Access denied for user 'root'` | Update `MYSQL_PASSWORD` in `.env` |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` in activated venv |
| `Table doesn't exist` | Run `database/schema.sql` in MySQL |
| Port 5000 in use | Change port in `app.py`: `port=5001` |
| `venv\Scripts\activate` fails | Run: `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` |
