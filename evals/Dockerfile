# The eval sandbox: Python and the task apps' tools (git, pytest, ruff).
# Inspect copies Claude Code in for the claude agent.
FROM python:3.12-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir pytest ruff
ENV PYTHONUNBUFFERED=1
# Claude Code refuses to skip permission prompts as root, so the agent runs as a user.
RUN useradd --create-home --uid 1000 agent && mkdir -p /work && chown agent /work
USER agent
WORKDIR /home/agent
CMD ["tail", "-f", "/dev/null"]
