FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        bash \
        ca-certificates \
        git \
        nodejs \
        procps \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /fixture
COPY run.sh /fixture/run.sh
RUN chmod +x /fixture/run.sh

ENV CONTENT_CONTEXT_FIXTURE_INSIDE=1
ENTRYPOINT ["/fixture/run.sh"]
