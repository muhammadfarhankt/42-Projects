# Python Module 08: Virtual Environments & Modern Packaging

Welcome to **Python Module 08** of the 42 Python curriculum. This module introduces Python virtual environments, dependency management, package specifications, and environment-based application configuration.

The exercises cover how to isolate project dependencies, inspect the active Python environment, manage third-party packages, and safely configure applications for development and production.

> **42 Campus Note:** The campus machines may not provide `sudo` access. All setup and package installation commands in this README use a project-level virtual environment and do not require administrator privileges.

## 🎯 Objectives

- Understand global Python installations and isolated environments (`sys.prefix` vs `sys.base_prefix`).
- Create, activate, and manage virtual environments using `python -m venv`.
- Install and manage project dependencies using `pip`.
- Understand modern dependency specifications using `pyproject.toml` and `requirements.txt`.
- Learn the basics of Poetry and modern Python packaging.
- Inspect installed packages and their versions.
- Configure application settings using environment variables and `.env` files.
- Understand the differences between development and production configurations.
- Keep application secrets out of source control.

---

## 🚀 Setup & Execution

### 1. Check Python Installation

Check that Python 3 is installed:

```bash
python3 --version
```

If `python3` is unavailable, check whether your campus machine uses `python` instead:

```bash
python --version
```

The commands below use `python3`. Replace it with `python` if that is the command available on your machine.

### 2. Create a Virtual Environment

Navigate to the project root:

```bash
cd python08
```

Create a virtual environment:

```bash
python3 -m venv matrix_env
```

This creates an isolated Python environment inside the project directory.

**Activate the environment on Linux/macOS:**

```bash
source matrix_env/bin/activate
```

### 3. Verify the Virtual Environment

Check which Python interpreter is being used:

```bash
which python
```

Expected Linux/macOS output:

```text
/path/to/python08/matrix_env/bin/python
```

Check the Python environment paths:

```bash
python -c "import sys; print('Python:', sys.executable); print('Prefix:', sys.prefix); print('Base Prefix:', sys.base_prefix)"
```

You can also run:

```bash
python -c "import sys; print('Virtual Environment:', sys.prefix != sys.base_prefix)"
```

Expected output:

```text
Virtual Environment: True
```

This confirms that Python is running inside the isolated virtual environment.

---

## 📦 Installing Dependencies on 42 Campus

Some 42 campus machines are configured to use a private Nexus PyPI repository. If pip asks for Nexus credentials that you do not have, you may be unable to install packages using the default repository.

You do not need `sudo` to install packages into your virtual environment.

If campus network policy permits access to public PyPI, you can explicitly use it for an installation:

```bash
python -m pip install --index-url https://pypi.org/simple -r ex1/requirements.txt
```

For Exercise 2:

```bash
python -m pip install --index-url https://pypi.org/simple -r ex2/requirements.txt
```

These commands install packages inside `matrix_env`, not globally.

**Important:**

- Do not modify `/etc/pip.conf`; it is a system-level configuration.
- Do not use `sudo pip install`.
- If public PyPI access is blocked, contact the 42 Tech Team for the approved package installation method.
- You can inspect your pip configuration using:

```bash
python -m pip config debug
```

---

## 🧪 Running the Exercises

### Exercise 0: Construct

```bash
python ex0/construct.py
```

### Exercise 1: Loading & Dependencies

```bash
python ex1/loading.py
```

This exerciseING: You're in the global environment! demonstrates:

- Importing and checking third-party dependencies.
- Displaying installed package versions.
- Generating data using NumPy.
- Processing data using pandas.
- Creating visualizations using Matplotlib.
- Handling missing dependencies.
- Understanding `requirements.txt` and `pyproject.toml`.

#### Understanding the dependency files

**requirements.txt**

Used by pip to install the project's dependencies:

```bash
python -m pip install -r ex1/requirements.txt
```

**pyproject.toml**

A modern Python project configuration file. It can define project metadata, dependencies, and build-system configuration. It is also used by Poetry.

If Poetry is available, you can install the dependencies using:

```bash
poetry install
```

And run the exercise through Poetry:

```bash
poetry run python loading.py
```

Run these commands from the `ex1/` directory.

### Exercise 2: The Oracle

Install the required dependency:

```bash
python -m pip install --index-url https://pypi.org/simple -r ex2/requirements.txt
```

Create your local development configuration:

```bash
cp ex2/.env.example ex2/.env
```

On Windows PowerShell:

```powershell
Copy-Item ex2/.env.example ex2/.env
```

Run the exercise:

```bash
cd ex2 && python oracle.py
```

This exercise demonstrates:

- Loading environment variables using `python-dotenv`.
- Reading configuration using `os.getenv()`.
- Handling missing configuration.
- Validating application settings.
- Separating development and production configurations.
- Avoiding hardcoded secrets.

---

## ⚙️ Environment Configuration

Exercise 2 uses environment variables to configure the application.

| Variable | Description |
|---|---|
| `MATRIX_MODE` | Application mode: development or production |
| `DATABASE_URL` | Database connection string |
| `API_KEY` | Secret key for external services |
| `LOG_LEVEL` | Logging verbosity |
| `ZION_ENDPOINT` | Endpoint URL for the Zion network |

### 1. Development Environment

Create `ex2/.env`:

```env
MATRIX_MODE=development
DATABASE_URL=postgresql://localhost:5432/matrix_db
API_KEY=your_development_api_key
LOG_LEVEL=DEBUG
ZION_ENDPOINT=https://zion.example.com/api
```

Development configuration is intended for local testing.

Typical settings:

- Local database.
- Development API credentials.
- `DEBUG` logging.
- Test or development service endpoints.

### 2. Production Environment

A production configuration example can be stored in `ex2/.env.production.example`:

```env
MATRIX_MODE=production
DATABASE_URL=postgresql://production-host:5432/matrix_db
API_KEY=your_production_api_key
LOG_LEVEL=WARNING
ZION_ENDPOINT=https://zion.example.com/api
```

Production configuration is intended for deployment.

Typical settings:

- Production database.
- Production API credentials.
- `WARNING` or `ERROR` logging.
- Production service endpoints.

The example values above are placeholders. They are not real database credentials, API keys, or working service endpoints.

**Security rule:** Never commit real production credentials to Git. In a real deployment, provide production environment variables through the hosting platform's secret manager or deployment configuration.

### 3. Testing Production Mode Locally

You can override the `.env` values temporarily from your terminal:

```bash
MATRIX_MODE=production LOG_LEVEL=WARNING python ex2/oracle.py
```

This is useful for testing production configuration without replacing your development `.env` file.

On Windows PowerShell:

```powershell
$env:MATRIX_MODE="production"
$env:LOG_LEVEL="WARNING"
python ex2/oracle.py
```

To return to development mode:

```powershell
Remove-Item Env:MATRIX_MODE
Remove-Item Env:LOG_LEVEL
```

---

## 🔐 Git & Secret Management

Create `ex2/.gitignore`:

```gitignore
.env
.env.production
__pycache__/
*.pyc
```

Keep example configuration files in Git:

```text
.env.example
.env.production.example
```

These files should contain placeholders, not real secrets.

Check your Git status:

```bash
git status --short
```

Make sure `.env` and any real production configuration files are not included in your commits.

---

## 🧹 Managing the Virtual Environment

**Deactivate the environment:**

```bash
deactivate
```

**Activate it again:**

```bash
source matrix_env/bin/activate
```

**List installed packages:**

```bash
python -m pip list
```

**Show details of a package:**

```bash
python -m pip show pandas
```

```bash
deactivate
rm -rf matrix_env
python3 -m venv matrix_env
source matrix_env/bin/activate
```