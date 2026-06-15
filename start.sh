#!/bin/sh
# Fetch OAuth2 token from GCE metadata server
TOKEN=$(curl -s -H "Metadata-Flavor: Google" \
  "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token" \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

export GS_OAUTH2_TOKEN="$TOKEN"

exec uvicorn app:app --host 0.0.0.0 --port ${PORT} --proxy-headers
