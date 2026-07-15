FROM python:2.7-slim

RUN sed -i -e 's|deb.debian.org/debian|archive.debian.org/debian|g' \
           -e 's|security.debian.org|archive.debian.org|g' \
           -e '/buster-updates/d' /etc/apt/sources.list \
    && apt-get -o Acquire::Check-Valid-Until=false update \
    && apt-get install -y --no-install-recommends \
       build-essential libpq-dev libjpeg-dev zlib1g-dev libssl-dev libffi-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install pathlib==1.0.1 typing==3.6.6 && pip install -r requirements.txt \
    # ponytail: redis-cache and django-redis-cache both ship a `redis_cache` module;
    # whichever installs last wins. Settings use django-redis-cache's RedisCache, so
    # force it to install last here.
    && pip install --force-reinstall --no-deps django-redis-cache==1.7.1

COPY . .

EXPOSE 8000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "vvda.wsgi"]
