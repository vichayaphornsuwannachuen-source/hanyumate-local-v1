#!/usr/bin/env bash
set -e

# 1) start Ollama server in background
/opt/ollama/bin/ollama serve &

# 2) wait until Ollama is ready
echo "Waiting for Ollama..."
until curl -s http://127.0.0.1:11434/api/tags >/dev/null; do
  sleep 1
done
echo "Ollama is up."

# 3) pull model if not exists (MODEL env: default phi3)
if ! /opt/ollama/bin/ollama list | grep -q "$MODEL"; then
  echo "Pulling model: $MODEL"
  /opt/ollama/bin/ollama pull "$MODEL"
fi

# 4) run Streamlit
exec streamlit run app_local_v1.py --server.port ${PORT} --server.address 0.0.0.0
