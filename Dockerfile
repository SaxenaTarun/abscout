# AbScout web app as a container for a shared server at a research center.
#   docker build -t abscout .
#   docker run --rm -p 127.0.0.1:8765:8765 -e ANTHROPIC_API_KEY abscout
# Without ANTHROPIC_API_KEY the page runs in offline mode (same evidence, scoring and guardrails).
# Put the institution's reverse proxy (HTTPS + single sign-on) in front of port 8765; the app has no login of its own.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src
WORKDIR /app

RUN pip install --no-cache-dir "anthropic>=2.0" \
 && useradd --create-home --uid 10001 abscout

COPY --chown=abscout:abscout . /app
USER abscout

# Fail the build if the evidence store has a dangling citation.
RUN python -m abtriage --check

EXPOSE 8765
# Binds 0.0.0.0 inside the container only; the port mapping above decides who can reach it.
# Mount a site config with: -v /path/site.toml:/app/config/site.toml:ro  and add  --config config/site.toml
ENTRYPOINT ["python", "-m", "abtriage.web", "--host", "0.0.0.0", "--port", "8765"]
