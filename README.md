# Automated-DAST-Security-Pipeline-Project


This is an automated Dynamic Application Security Testing pipeline using OWASP ZAP, Docker, Python, and GitHub actions to create a CI/CD pipeline. The pipeline scans a deliberately vulnerable web application, generates machine-readable security reports, and uses custom Python logic to prioritize findings and enforce configurable security policies.
I designed the workflow to make security testing repeatable and to help developers identify and remediate potential vulnerabilities earlier in the development lifecycle. 

# ZAP Security Pipeline

This is an automated dynamic application security testing (DAST) pipeline that scans a web application with OWASP ZAP, sorts the findings with Python and applies a pass/fail security gate. GitHub Actions orchestrates the run on a self-hosted Ubuntu runner using Podman.

The test target is [OWASP Juice Shop](https://owasp.org/www-project-juice-shop/), a deliberately vulnerable practice application.

> **Warning:** Only scan applications you own or have explicit authorization to test if you use this project as a base.

## Tools

| Tool | Role |
| --- | --- |
| OWASP ZAP | Crawls the application and identifies potential security weaknesses |
| Podman | Runs the test application and scanner in containers (Podman Desktop and Podman on Ubuntu) |
| Python | Processes the report, classifies findings and makes the gate decision |
| GitHub Actions | Orchestrates the scan on a self-hosted runner, triggered manually |

## How it works

The **OWASP ZAP Security Pipeline** is started manually from the repository's Actions tab (`workflow_dispatch`) and has two jobs.

**`zap_baseline`**

1. Creates a Podman network and starts Juice Shop.
2. Waits until the application responds.
3. Confirms the ZAP image is already on the runner.
4. Runs a baseline scan (crawling and passive analysis, no active attacks).
5. Uploads the JSON and HTML reports as artifacts, kept for 7 days.
6. Removes the container and network.

**`analyze_findings`**

1. Downloads the reports.
2. Runs the Python analyzer if a JSON report exists, otherwise skips the analysis.
3. Fails the job if the findings violate the security policy.

## Project structure

```text
zap-security-pipeline/
├── .github/workflows/security-scan.yml
├── analyze_report.py
└── README.md
```

## Runner requirements

- Ubuntu machine registered as a GitHub self-hosted runner
- Podman, accessible to the runner's user
- Python 3.11 or later
- ZAP image pulled in advance due to permission issues when running this workflow: `podman pull ghcr.io/zaproxy/zaproxy:stable`

Use a dedicated user for the runner, and do not let untrusted pull requests run on it.

<img width="1213" height="982" alt="Screenshot 2026-12-05 185315" src="https://github.com/user-attachments/assets/810264e6-5152-4758-8048-90b1ca093909" />


The pipeline fails on any **High** risk finding. Warnings are not proof of an exploitable vulnerability, so review the evidence and affected endpoint before drawing conclusions.

## Findings

**Scan date:**

| Risk level | Count |
| --- | --- |
| High | 0 |
| Medium | 2 |
| Low | 3 |
| Informational | 3 |
| **Total** | **8** |

**Security gate result:** PASS (0 policy blockers)

| Finding | Risk | Recommended action |
| --- | --- | --- |
| Content Security Policy header not set | Medium | Set a `Content-Security-Policy` header |
| Cross-domain (CORS) misconfiguration | Medium | Restrict `Access-Control-Allow-Origin` or remove unneeded CORS headers |
| Cross-Origin-Embedder-Policy missing or invalid | Low | Set the header to `require-corp` |
| Cross-Origin-Opener-Policy missing or invalid | Low | Set the header to `same-origin` |
| Dangerous JS functions | Low | Review the flagged usage in `main.js` and `chunk-ChpS9ZCw.js` |
| Modern web application | Informational | No change needed; consider the Client Spider for better coverage |
| Storable and cacheable content | Informational | Confirm `robots.txt` contains nothing sensitive |
| Storable but non-cacheable content | Informational | No remediation provided by ZAP |

### Observations

- A passing gate means no High risk findings were reported, not that the application is secure. Juice Shop is deliberately vulnerable, and a passive baseline scan does not test for most exploitable flaws.
- The findings have not been manually verified.

## Future improvements

- Handle accepted risks and false positives
- Compare new findings against existing ones
- Host the test environment on AWS

## Lessons Learned
- I learned how GitHub actions work and trouble-shooting the errors it gave. I eneded up running this 

