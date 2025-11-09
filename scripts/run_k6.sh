#!/bin/sh
# Robust wrapper to ensure services are ready before running k6 test

echo "Waiting for API to be ready..."
max_attempts=30
attempt=0
while [ $attempt -lt $max_attempts ]; do
  if wget --spider --quiet http://api:3000/items 2>/dev/null; then
    echo "API is ready!"
    break
  fi
  attempt=$((attempt + 1))
  echo "Attempt $attempt/$max_attempts: API not ready yet, waiting..."
  sleep 2
done

echo "Waiting for gRPC server to be ready..."
attempt=0
while [ $attempt -lt $max_attempts ]; do
  if nc -z grpc 50051 2>/dev/null; then
    echo "gRPC server is ready!"
    break
  fi
  attempt=$((attempt + 1))
  echo "Attempt $attempt/$max_attempts: gRPC not ready yet, waiting..."
  sleep 2
done

# Give services a moment to stabilize
sleep 2

echo "Starting k6 test..."
k6 run /scripts/tests/k6_rest_vs_grpc.js --summary-export=/results/summary.json
