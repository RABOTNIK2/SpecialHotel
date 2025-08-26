FROM python:3.12-slim

RUN apt-get update && apt-get install -y \
    build-essential \
    libpango1.0-dev \
    libgdk-pixbuf-xlib-2.0-0 \
    libffi-dev \
    shared-mime-info \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .

CMD python manage.py makemigrations \
    && python manage.py migrate \
    && python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.filter(email='admin@admin.ru').exists() or User.objects.create_superuser('admin@admin.ru', 'kloun', 'admin')" \
    && python manage.py runserver 0.0.0.0:8000