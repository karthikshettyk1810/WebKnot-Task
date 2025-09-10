#!/usr/bin/env bash
set -euo pipefail

FULL_ADMIN_REACT=false
for arg in "$@"; do
  if [[ "$arg" == "--full-admin-react" ]]; then
    FULL_ADMIN_REACT=true
  fi
done

python3 -m venv env
source env/bin/activate
pip install --disable-pip-version-check -r backend/requirements.txt || pip install django djangorestframework psycopg2-binary python-dotenv djangorestframework-simplejwt django-cors-headers

pushd backend >/dev/null
python manage.py migrate
python manage.py createsuperuser --username admin --email admin@example.com --no-input || true
python manage.py seed_sample_data || true
popd >/dev/null

if $FULL_ADMIN_REACT; then
  pushd admin_web >/dev/null
  if [[ ! -f package.json ]]; then
    npx create-react-app . --use-npm --yes
  fi
  popd >/dev/null
fi

pushd student_mobile >/dev/null
if [[ ! -f package.json ]]; then
  npx create-react-app . --use-npm --yes
  npm install axios react-router-dom
  cat > .env << EENV
REACT_APP_API_URL=http://localhost:8000
EENV
fi
popd >/dev/null

echo "Setup complete. Start backend: cd backend && source ../env/bin/activate && python manage.py runserver"
echo "Start student app: cd student_mobile && npm start"
