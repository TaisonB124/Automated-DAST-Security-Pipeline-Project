
# ZAP Security Pipeline

This is an automated Dynamic Application Security Testing (DAST) pipeline built with OWASP ZAP, Podman, Python and GitHub Actions on a self-hosted Ubuntu runner. It runs a baseline scan against a deliberately vulnerable web application (OWASP Juice Shop), generates HTML and JSON reports, and uses custom Python logic to summarize findings by risk level and enforce a configurable security gate.

I designed the workflow to make security testing repeatable within continuous integration and to show how developers can identify and remediate potential vulnerabilities earlier in the development lifecycle.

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
- Add more automation elements to the workflow to make it an official CI/CD pipeline
- Host the test environment on AWS

## Lessons Learned
- Dynamic application security testing: I ran OWASP ZAP baseline scans and learned how passive scanning differs from active attacks.
- Vulnerability triage: I learned how to interpret findings by risk level, reviewed remediation guidance and learned that a passing gate doesn't mean an application is secure.
- Web security fundamentals: Got a chance to research more into the findings related to security headers such as CSP, COEP and COOP, as well as CORS and caching behavior.
- Containerization: I used Podman to run the target and scanner, connect them over a container network, mount volumes and clean up afterward.
- CI with GitHub Actions: Learned how to write a YAML workflow with triggers, dependent jobs, conditional steps and report artifacts.
- Python automation: I wrote a Python script to parse JSON reports, count findings and enforce a security gate with exit codes.
- Linux and troubleshooting: I troubleshot shell commands, file permissions and pipeline behavior.

