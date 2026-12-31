#!/usr/bin/env python3
"""Fail on the findings in a skill-scanner report, except the reviewed ones listed here.

Usage: check_scan.py report.json

The scanner can only make an exception for a whole rule. That would also hide a new request
that sends the user's DANDI_API_KEY somewhere else, so each request is listed instead.
"""

import json
import sys

SCRIPT = "scripts/dandiset_metadata.py"
REQUEST = "DATA_EXFIL_NETWORK_REQUESTS"

# Requests that were read and found harmless. A new or changed one is reported until it is
# reviewed and listed here. The key only goes to the DANDI API, in the first and last request.
REVIEWED = {
    (REQUEST, SCRIPT, "r = requests.get(url, params=params, headers=hdrs, timeout=30)"),
    (REQUEST, SCRIPT, 'r = requests.get(f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/",'),
    (REQUEST, SCRIPT, 'r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=60)'),
    (REQUEST, SCRIPT, 'r = requests.put(f"{API[args.instance]}/dandisets/{args.id}/versions/draft/",'),
    ("CORRELATED_SENSITIVE_NETWORK_FLOW", SCRIPT, None),  # the last request, sending the key
}

with open(sys.argv[1]) as file:
    report = json.load(file)

new = [
    finding
    for result in report["results"]
    for finding in result["findings"]
    if finding["severity"] in ("MEDIUM", "HIGH", "CRITICAL")
    and (finding["rule_id"], finding["file_path"], finding["snippet"]) not in REVIEWED
]
for finding in new:
    print(f"{finding['severity']} {finding['rule_id']} {finding['file_path']}:{finding['line_number']}")
    print(f"  {finding['title']}: {finding['snippet'] or finding['description']}")

if not report["results"] or report["summary"].get("skills_skipped"):
    sys.exit("Some skills were not scanned.")
sys.exit(f"Findings to review: {len(new)}" if new else 0)
