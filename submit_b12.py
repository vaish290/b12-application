import os
import json
import hmac
import hashlib
import urllib.request
import urllib.error
from datetime import datetime, timezone

url = "https://b12.io/apply/submission"

payload = {
    "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
    "name": os.environ["APPLICANT_NAME"],
    "email": os.environ["APPLICANT_EMAIL"],
    "resume_link": os.environ["RESUME_LINK"],
    "repository_link": f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}",
    "action_run_link": f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}",
}

body_string = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
body = body_string.encode("utf-8")

secret = os.environ["B12_SIGNING_SECRET"].strip().encode("utf-8")
digest = hmac.new(secret, body, hashlib.sha256).hexdigest()

print("Payload:", body_string)
print("Signature:", f"sha256={digest}")

request = urllib.request.Request(
    url,
    data=body,
    method="POST",
    headers={
        "Content-Type": "application/json",
        "X-Signature-256": f"sha256={digest}",
    },
)

try:
    with urllib.request.urlopen(request) as response:
        response_body = response.read().decode("utf-8")
        print(response_body)
        result = json.loads(response_body)
        print("Receipt:", result["receipt"])

except urllib.error.HTTPError as e:
    print("HTTP Error:", e.code, e.reason)
    print("Response body:", e.read().decode("utf-8"))
    raise
