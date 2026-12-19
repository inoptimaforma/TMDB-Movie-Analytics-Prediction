# AI Usage Log

## Project Information

- **Project:** TMDB Movie Analytics & Revenue Prediction
- **Course:** Introduction to Data Mining and Storage
- **Project Type:** Final Project
- **Team Size:** 2 students
- **AI Tool:** OpenAI ChatGPT

## 1. AI Usage

Our team used ChatGPT as a supplementary tool for
technical assistance, clarification of concepts,
code suggestions, and debugging during project
development.

AI suggestions were evaluated through code execution,
inspection of outputs, and comparison with the
project requirements.

The following table summarizes examples of AI usage
during our project.

| Task | AI Assistance | Team Contribution |
|---|---|---|
| Dataset selection | Discussed dataset suitability. | Compared available datasets and selected TMDB. |
| Data cleaning | Suggested data preprocessing methods. | Reviewed data quality and inspected cleaning results. |
| Database | Assisted with SQL syntax and database structure. | Created and inspected the database. |
| Data analysis | Provided visualization and analysis suggestions. | Examined charts and interpreted results. |
| Machine learning | Assisted with model implementation and evaluation methods. | Trained models and compared evaluation metrics. |
| Dashboard | Assisted with application code and troubleshooting. | Tested the application and reviewed its functionality. |

## 2. AI Errors and Corrections

### Error 1: DuckDB Database Connection

**AI suggestion:**

Connect to the DuckDB database from Python using
a read-only connection.

**Problem:**

The suggestion did not account for an existing
DBeaver connection holding a database file lock.
This resulted in an IOException.

**Correction:**

The DBeaver connection was closed before accessing
the database from Python.

**Lesson learned:**

We learned that database connections and file locks
must be managed properly.

### Error 2: Incorrect Terminal Command

**AI suggestion:**

    cd /d "C:/Users/user/Downloads/TMDB-Movie-Analytics"

**Problem:**

The command was intended for Windows Command Prompt,
but the active terminal was PowerShell.
This resulted in a ParameterBindingException.

**Correction:**

    cd "C:/Users/user/Downloads/TMDB-Movie-Analytics"

**Lesson learned:**

We learned that terminal commands must be compatible
with the active shell.

### Error 3: Unverified Streamlit Startup

**AI suggestion:**

Launch Streamlit using subprocess.Popen and
immediately display a success message.

**Problem:**

The success message appeared even though the
application was not accessible in the browser.

**Correction:**

Streamlit was launched directly from the terminal
using the appropriate Python environment.
The terminal output was used to verify startup.

**Lesson learned:**

We learned that successful application startup
must be verified rather than assumed.
