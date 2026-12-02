#!/usr/bin/env bash
set -o errexit
set -o nounset
set -o pipefail

python -m pip install -r requirements.txt
if [ "${DJANGO_SETTINGS_MODULE:-}" = "homeward.production" ]; then
  python manage.py check --deploy --fail-level WARNING
else
  python manage.py check
fi
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py bootstrap_admin
