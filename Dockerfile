FROM rocm/dev-ubuntu-22.04:6.0

WORKDIR /app

# Install Python
RUN apt-get update && apt-get install -y python3 python3-pip && \
    ln -sf /usr/bin/python3 /usr/bin/python

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY vulcan_crypt/ vulcan_crypt/
COPY configs/ configs/
COPY Makefile .

# Build HIP kernels
RUN make build-hip || echo "HIP build skipped (no GPU in build stage)"

EXPOSE 8080
ENTRYPOINT ["python", "-m", "vulcan_crypt.cli"]
