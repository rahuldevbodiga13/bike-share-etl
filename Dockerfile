# Merge demo: use the station totals example.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
RUN useradd --system --user-group etl && install -d -o etl -g etl /data

COPY --chown=etl:etl bike_etl/ bike_etl/
COPY --chown=etl:etl data/ data/

USER etl
ENTRYPOINT ["python", "-m", "bike_etl"]
CMD ["--database", "/data/bike_share.sqlite3"]
