# CA2 – Security Pipeline

## Project Overview

This project implements an automated security testing pipeline for the Meridian Expenses application using Python, Flask and GitHub Actions.

The purpose is to identify potential security weaknesses during development through automated security checks and application-specific tests.

## Technologies and Tools

- **Python and Flask** – Application development.
- **GitHub Actions** – Continuous integration and automated pipeline execution.
- **Bandit** – Static Application Security Testing (SAST).
- **pip-audit** – Python dependency vulnerability scanning.
- **Gitleaks** – Secret detection.
- **pytest** – Custom application security tests.

## Project Structure

```text
CA2-Security-Pipeline/
│
├── app/
│   ├── app.py
│   ├── seed.py
│   ├── templates/
│   └── receipts/
│
├── tests/
│   └── test_access_control.py
│
├── .github/
│   └── workflows/
│       └── security.yml
│
├── results/
├── requirements.txt
├── gitleaks.toml
└── README.md
```

## Security Tests

The project includes five custom pytest tests covering:

1. Horizontal access control (IDOR).
2. Vertical access control.
3. Unauthenticated access to expense claims.
4. Unauthenticated access to administrative functions.
5. Unauthenticated claim creation.

## Automated Security Pipeline

The GitHub Actions workflow runs the following checks:

| Tool | Purpose |
|---|---|
| Bandit | Identifies potentially insecure Python coding patterns. |
| pip-audit | Checks dependencies for known vulnerabilities. |
| pytest | Runs custom application security tests. |
| Gitleaks | Searches project files for potential exposed secrets. |

## Running the Tests Locally

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
python -m pip install bandit pip-audit pytest
```

Run the custom security tests:

```powershell
python -m pytest -v
```

Run Bandit:

```powershell
python -m bandit -r app -ll
```

Run pip-audit:

```powershell
python -m pip_audit -r requirements.txt
```

## Evidence and Results

The `results/` directory contains supporting security-testing evidence, including reports from the vulnerability demonstrations and dependency scanning.

## Limitations

- Bandit findings require manual review.
- pip-audit checks against available vulnerability advisory data.
- Gitleaks currently scans the project directory rather than the complete Git history.
- Custom tests focus mainly on application access control.
- The pipeline does not guarantee that the application is completely secure.

## Important Notice

This application is a deliberately vulnerable educational project developed for security testing and academic purposes. It should not be deployed in a production environment.

## Repository

https://github.com/mnimilli/CA2-Security-Pipeline
