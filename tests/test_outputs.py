import json
import os
import re
from collections import Counter

REPORT_PATH = "/app/report.json"
LOG_PATH = "/app/access.log"


def get_expected_metrics():
    """Calculates ground truth metrics directly from /app/access.log."""
    if not os.path.exists(LOG_PATH):
        return None

    total_requests = 0
    successful_requests = 0
    error_requests = 0
    path_counts = Counter()

    log_pattern = re.compile(
        r'^(\S+) \S+ \S+ \[([^\]]+)\] "(?:[A-Z]+ (\S+)[^"]*|[^"]*)" (\d{3}) (\S+)'
    )

    with open(LOG_PATH, "r", encoding="utf-8") as f:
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
    return {
        "total_requests": total_requests,
        "successful_requests": successful_requests,
        "error_requests": error_requests,
        "top_path": top_path,
    }


def test_criterion_1_and_6_file_exists_and_valid_json():
    """
    Criterion 1 & 6: Parses /app/access.log and saves resulting JSON report to /app/report.json as a single JSON object.
    Verifies that /app/report.json exists and contains all required top-level keys.
    """
    assert os.path.exists(REPORT_PATH), f"Report file missing at {REPORT_PATH}"
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert isinstance(data, dict), "report.json must be a JSON object"
    required_keys = {"total_requests", "successful_requests", "error_requests", "top_path"}
    assert required_keys.issubset(data.keys()), f"Missing keys in JSON: {required_keys - set(data.keys())}"


def test_criterion_2_total_requests():
    """
    Criterion 2: Count the total number of HTTP requests in the log file (total_requests).
    Verifies total_requests matches ground truth count from access.log.
    """
    expected = get_expected_metrics()
    assert expected is not None, "Log file /app/access.log must exist for verification"

    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["total_requests"] == expected["total_requests"], (
        f"Expected total_requests {expected['total_requests']}, got {data['total_requests']}"
    )


def test_criterion_3_successful_requests():
    """
    Criterion 3: Count total successful HTTP requests with status codes in 2xx range (successful_requests).
    Verifies successful_requests matches ground truth 2xx count.
    """
    expected = get_expected_metrics()
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["successful_requests"] == expected["successful_requests"], (
        f"Expected successful_requests {expected['successful_requests']}, got {data['successful_requests']}"
    )


def test_criterion_4_error_requests():
    """
    Criterion 4: Count total error HTTP requests with status codes in 4xx or 5xx range (error_requests).
    Verifies error_requests matches ground truth 4xx/5xx count.
    """
    expected = get_expected_metrics()
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["error_requests"] == expected["error_requests"], (
        f"Expected error_requests {expected['error_requests']}, got {data['error_requests']}"
    )


def test_criterion_5_top_path():
    """
    Criterion 5: Identify the most frequently requested URI path in the log file (top_path).
    Verifies top_path matches ground truth most frequent path.
    """
    expected = get_expected_metrics()
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["top_path"] == expected["top_path"], (
        f"Expected top_path '{expected['top_path']}', got '{data['top_path']}'"
    )