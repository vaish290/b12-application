import os
import json
import hmac
import hashlib
import urllib.request
import urllib.error
from datetime import datetime, timezone

URL = "https://b12.io/apply/submission"
SECRET = "hello-there-from-b12"

payload = {
    "action_run_link": f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}",
    "email": os.environ["APPLICANT_EMAIL"],
    "name": os.environ["APPLICANT_NAME"],
    "repository_link": f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}",
    "resume_link": os.environ["RESUME_LINK"],
    "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
}

canonical_body = json.dumps(
    payload,
    sort_keys=True,
    separators=(",", ":"),
).encode("utf-8")

signature = hmac.new(
    SECRET.encode("utf-8"),
    canonical_body,
    hashlib.sha256,
).hexdigest()

print("Canonical payload:")
print(canonical_body.decode("utf-8"))
print("Signature:")
print(f"sha256={signature}")

request = urllib.request.Request(
    URL,
    data=canonical_body,
    method="POST",
    headers={
        "Content-Type": "application/json; charset=utf-8",
        "X-Signature-256": f"sha256={signature}",
    },
)

try:
    with urllib.request.urlopen(request) as response:
        response_body = response.read().decode("utf-8")
        print(response_body)
        result = json.loads(response_body)
        print("Receipt:", result["receipt"])

except urllib.error.HTTPError as error:
    print("HTTP Error:", error.code, error.reason)
    print("Response body:", error.read().decode("utf-8"))
    raise
