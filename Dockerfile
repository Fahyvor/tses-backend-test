FROM python:3.14

# Use /app to match the volume mount in docker-compose and common conventions
WORKDIR /app

COPY requirements.txt .
# Ensure pip, setuptools and wheel are up-to-date to avoid build issues
RUN pip install --upgrade pip setuptools wheel && pip install -r requirements.txt

COPY . .
# Fix typo in WSGI module name (was 'wsig')
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]