import os
import urllib.request
import json
import threading
import time
import rasterio
from rasterio.env import Env
from fastapi import FastAPI
from titiler.core.factory import TilerFactory

_gcs_token = {"value": None, "expires_at": 0}
_token_lock = threading.Lock()

def get_gcs_token():
    """Fetch and cache GCS OAuth2 token from metadata server."""
    now = time.time()
    with _token_lock:
        if _gcs_token["value"] is None or now >= _gcs_token["expires_at"] - 60:
            try:
                req = urllib.request.Request(
                    "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token",
                    headers={"Metadata-Flavor": "Google"}
                )
                with urllib.request.urlopen(req, timeout=5) as resp:
                    data = json.loads(resp.read())
                    _gcs_token["value"] = data["access_token"]
                    _gcs_token["expires_at"] = now + data["expires_in"]
            except Exception as e:
                print(f"Warning: Could not fetch GCS token: {e}")
                return None
    return _gcs_token["value"]

# Set GDAL env at startup
token = get_gcs_token()
if token:
    os.environ["GS_OAUTH2_TOKEN"] = token

# Initialize your core FastAPI container
app = FastAPI(
    title="Terraprisma TiTiler Server",
    description="Optimized Serverless Raster Tile Engine",
    version="2.0.2",
    docs_url="/docs",           # Force documentation layout here
    openapi_url="/openapi.json" # Force schema registration here
)

# Instantiate the standard Cloud-Optimized GeoTIFF factory router
cog = TilerFactory()

# Include the raster router directly at the root level prefix
app.include_router(cog.router, tags=["Cloud-Optimized GeoTIFF"])

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8080"))
    uvicorn.run("app:app", host="0.0.0.0", port=port, proxy_headers=True)