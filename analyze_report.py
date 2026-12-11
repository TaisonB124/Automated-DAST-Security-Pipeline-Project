import json
import sys
from collections import Counter
from pathlib import Path

REPORT = Path ("reports/zap-report.json")

# Initial policy: fail on High-risk findings.
# Tune this policy after reviewing scanner results. 
FAIL_LEVELS = ("high",)

def main():
    if not REPORT.exists():
        print(f"ERROR: Report not found: {REPORT}")
        return 2

    try: 
        data = json.loads(REPORT.read_text(encoding="utf-8"))

    except (json.JSONDecodeError, OSError) as exc:
        print(f"ERROR: Could not read report: {exc}")
        return 2
    

    findings = []

    for site in data.get("site", []):
        for alert in site.get("alerts", []):
             risk = alert.get("riskdesc", "Unknown").split() [0] .lower()
             instances = alert.get("instances", [])
             urls = sorted({i.get("uri", "") for i in instances if i.get("uri")})

            findings.append({
                "risk": risk,
                "name": alert.get("name", "Unamed finding"),
                "urls": urls,
                "description": alert.get("desc", ""),
                "solution": alert.get("solution", ""),
            })

    counts = Counter(item["risk"] for item in findings)

    print("\n=== ZAP Security Summary ===")
    print(f"Total findings: {len(findings)}")

    for risk in ("high", "medium", "low", "informational", "unknown"):
        print(f"{risk.title()}: {counts[risk]}")

    for item in findings:
        print(f"\n[{item['risk'].upper()}] {item['name']}")
        print(f"URLs: {', '.join(item['urls'][:5]) or 'Unknown'}")
        print(f"Description: {item['description']}")
        print(f"Remediation: {item['solution']}")

    blockers = [
        item for item in findings
            if item["risk"] in FAIL_LEVELS
    ]

    print(f"\nPolicy blockers: {len(blockers)}")

    if blockers:
        print("Security GATE: FAIL")
        return 1

    print("Security GATE: PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())
