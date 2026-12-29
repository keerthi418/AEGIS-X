## 🚀 Installation & Execution Guide

Follow the steps below to set up the AEGIS-X development environment on Windows or Linux.

> **Note:** AEGIS-X is currently under development. The following instructions describe the planned setup workflow. Commands and dependencies may change as modules are implemented.

### 📋 Prerequisites

Install the following tools before starting:

| Tool | Purpose |
|---|---|
| Python 3.11+ | Backend and endpoint agent |
| Node.js 20+ | React frontend |
| npm | Frontend package management |
| PostgreSQL | Database |
| Git | Version control |
| VS Code | Development environment |

### 🪟 Running on Windows

**Step 1: Clone the repository**

Open PowerShell:

```powershell
git clone https://github.com/keerthi418/AEGIS-X.git
cd AEGIS-X
```

**Step 2: Set up the Python virtual environment**

```powershell
cd backend

python -m venv venv

.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, use this temporary setting for the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

**Step 3: Install backend dependencies**

```powershell
pip install -r requirements.txt
```

**Step 4: Start the backend server**

After the FastAPI application and its dependencies have been implemented:

```powershell
uvicorn main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

**Step 5: Set up the frontend**

Open another PowerShell terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend URL:

`http://localhost:5173`

### 🐧 Running on Linux

**Step 1: Clone the repository**

Open the Linux terminal:

```bash
git clone https://github.com/keerthi418/AEGIS-X.git
cd AEGIS-X
```

**Step 2: Set up the Python virtual environment**

```bash
cd backend

python3 -m venv venv

source venv/bin/activate
```

**Step 3: Install backend dependencies**

```bash
pip install -r requirements.txt
```

**Step 4: Start the backend server**

After the FastAPI application has been implemented:

```bash
uvicorn main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

**Step 5: Set up the frontend**

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

Frontend URL:

`http://localhost:5173`

### 🗄️ Database Configuration

AEGIS-X uses PostgreSQL for storing security events, endpoint information, alerts, and investigation records.

General setup:

1. Install PostgreSQL.
2. Create an AEGIS-X database.
3. Configure the database connection using environment variables.
4. Run the database initialization or migration process once implemented.

Example environment configuration:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/aegis_x
```

**Security note:** Do not commit actual database passwords, API keys, or other secrets to GitHub. Store them in a local `.env` file and add `.env` to `.gitignore`.

### 🖥️ Endpoint Agent Execution

The endpoint agent is intended to collect authorized security events from Windows and Linux systems.

**Windows Agent (planned)**

```powershell
cd endpoint-agent/windows

python agent.py
```

**Linux Agent (planned)**

```bash
cd endpoint-agent/linux

python3 agent.py
```

These commands will become usable after the respective agent scripts and configurations are implemented.

### 🔄 Application Execution Workflow

The intended application startup sequence is:

1. Start PostgreSQL.
2. Start the FastAPI backend.
3. Start the React frontend.
4. Run the endpoint monitoring agent on an authorized endpoint.
5. Verify event collection and detection.
6. Review alerts and investigations through the dashboard.

### 🧪 Testing

The planned testing framework uses Pytest.

```bash
pytest
```

Run tests from the project root after test cases and dependencies have been implemented.

### 🛠️ Troubleshooting

| Problem | Suggested solution |
|---|---|
| Python command not found | Install Python and configure PATH |
| npm command not found | Install Node.js |
| Virtual environment activation blocked | Use the PowerShell process-scoped execution policy command above |
| PostgreSQL connection failed | Verify database service and connection settings |
| Port already in use | Stop the conflicting process or configure another port |
| Missing Python module | Activate the virtual environment and install requirements |

---

## 📌 Current Development Status

AEGIS-X is being developed module by module.

The installation and execution commands above are intended setup instructions, not confirmation that every module is currently implemented.

As development progresses, this guide will be updated with verified installation steps, screenshots, API examples, and working demonstrations.
