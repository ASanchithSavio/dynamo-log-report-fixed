Please parse the Web server access log located at `/app/access.log` and generate a summary report saved to `/app/report.json`.

1. Parse the Apache-style access log file at `/app/access.log`.
2. Count the total number of HTTP requests in the log file (`total_requests`).
3. Count the total number of successful HTTP requests with status codes in the 2xx range (`successful_requests`).
4. Count the total number of error HTTP requests with status codes in the 4xx or 5xx range (`error_requests`).
5. Identify the most frequently requested URI path in the log file (`top_path`).
6. Save the resulting JSON report to `/app/report.json` as a single JSON object containing the keys `total_requests` (integer), `successful_requests` (integer), `error_requests` (integer), and `top_path` (string).