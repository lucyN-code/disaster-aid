#!/bin/bash

# Get current Git branch name
BRANCH=$(git branch --show-current)

# Sanitize branch name (replace / with _)
SAFE_BRANCH=${BRANCH//\//_}

# Choose a port number based on branch name hash (consistent per branch)
PORT=$(( ( ( $(echo -n "$SAFE_BRANCH" | cksum | cut -f1 -d" ") % 100 ) + 5500 ) ))

# Write .env file
echo "BRANCH_NAME=$SAFE_BRANCH" > .env
echo "POSTGRES_PORT=$PORT" >> .env

echo "✅ .env updated for branch: $SAFE_BRANCH (Port: $PORT)"

# Restart docker with new settings
docker-compose down
docker-compose up -d

