# Assignment Submission Portal

A small Flask web app where students submit their name, registration number, assignment title and a submission URL.
Every push is tested automatically with GitHub Actions, and the test report is sent to a receiver on my computer
which saves it as `test-report.json`.

## Project structure

| Path | Purpose |
|---|---|
| `app.py`, `templates/index.html` | The portal |
| `tests/test_submissions.py` | Automated tests (3 test cases) |
| `.github/workflows/ci.yml` | CI pipeline (tests, report delivery, email, Pages deploy) |
| `scripts/build_report.py` | Converts test results to `test-report.json` |
| `receiver/receiver.py` | Local HTTP receiver that saves the report |
| `docs/index.html` | Static demo published to GitHub Pages |

## 1. Run the application

```bash
python -m venv venv
venv\Scripts\activate          # Windows  (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000. Valid submissions are saved to `submissions.json`.

## 2. Run the tests

```bash
python -m pytest -v
```

## 3. Start the local report receiver

```bash
cd receiver
set REPORT_TOKEN=my-secret-token      # Windows CMD  (PowerShell: $env:REPORT_TOKEN="306e2656e809d2510d97a256b4e7fc0f")
python receiver.py
```
ngrok address
https://sneeze-handset-shine.ngrok-free.dev

The receiver listens on http://localhost:9000/report and writes every report it receives to
`receiver/test-report.json`. To reach it from GitHub Actions, expose it with a tunnel
(`ngrok http --url=<your-static-domain> 9000`) and store the public URL (ending in `/report`) in the
repository secret `REPORT_URL`; store the token in `REPORT_TOKEN`.

## Required GitHub secrets

`REPORT_URL`, `REPORT_TOKEN` (report delivery) and `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_TO` (email bonus).



Assignmet 03
# CSC418 DevOps Assignment 3 — Assignment Submission Portal (Jenkins CI)

A Flask-based Assignment Submission Portal integrated with a containerized Jenkins Controller-Agent CI pipeline, automated testing, and a local JSON test report receiver.

## Project Structure
- `app.py` — Assignment Submission Portal web application
- `tests/` — Automated test suite validating form inputs and URL formatting
- `receiver.py` — Local Flask report receiver listening on `0.0.0.0:5001`
- `Jenkinsfile` — Declarative Jenkins CI pipeline executed on the Jenkins Agent
- `requirements.txt` — Python dependencies

## Prerequisites
- Python 3.10+
- Docker Desktop (Windows 11 with WSL 2) or Docker Engine (Linux)
- Git & GitHub account

## Local Setup & Execution

### 1. Create Virtual Environment & Install Dependencies
```bash
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# Linux/WSL:
source venv/bin/activate

pip install -r requirements.txt


// add this line for test purpose