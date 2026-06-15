# Replace the top python-slim block with the official cloud-optimized TiTiler stack
FROM ghcr.io/developmentseed/titiler:0.19.1

# Allow statements and log messages to immediately appear in the Knative logs
ENV PYTHONUNBUFFERED True

# Set environment variables
ENV PORT 8080

# The official image already sets up the app directory and system bindings. 
# We just copy your custom app.py wrapper into its runtime space:
WORKDIR /app

# If you have custom dependencies beyond titiler core, install them here:
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . ./
COPY start.sh ./
RUN chmod +x start.sh
CMD ["sh", "-c", "./start.sh"]
