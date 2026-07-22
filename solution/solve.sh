#!/bin/bash
set -euo pipefail

python3 - << 'EOF'
import json
import re
from collections import Counter

log_path = "/app/access.log"
out_path = "/app/report.json"

total_requests = 0
successful_requests = 0
error_requests = 0
path_counts = Counter()

log_pattern = re.compile(
    r'^(\S+) \S+ \S+ \[([^\]]+)\] "(?:[A-Z]+ (\S+)[^"]*|[^"]*)" (\d{3}) (\S+)'
)

with open(log_path, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        match = log_pattern.match(line)
        if match:
            path = match.group(3) if match.group(3) else "/"
            status = int(match.group(4))
        else:
            parts = line.split()
            if len(parts) >= 9:
                path = parts[6]
                try:
                    status = int(parts[8])
                except ValueError:
                    continue
            else:
                continue

        total_requests += 1
        if 200 <= status <= 299:
            successful_requests += 1
        elif 400 <= status <= 599:
            error_requests += 1

        clean_path = path.split("?")[0]
        path_counts[clean_path] += 1

top_path = path_counts.most_common(1)[0][0] if path_counts else ""

report = {
    "total_requests": total_requests,
    "successful_requests": successful_requests,
    "error_requests": error_requests,
    "top_path": top_path
}

with open(out_path, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print(f"Report written successfully to {out_path}")
EOF