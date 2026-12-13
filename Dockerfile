# Eval runner image. Build from claimpilot-platform (Compose passes the agent repo as an extra context).
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DEEPEVAL_TELEMETRY_OPT_OUT=YES HOME=/tmp
COPY --from=agent . /src/claimpilot-agent
RUN pip install --no-cache-dir /src/claimpilot-agent
WORKDIR /work/claimpilot-evals
COPY . .
RUN pip install --no-cache-dir ".[dev]" && chmod -R a+rwX /work   # runs as your UID (reports owned by you)
CMD ["sh", "scripts/run-all.sh"]
