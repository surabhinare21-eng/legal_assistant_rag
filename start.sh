#!/bin/bash
cd ~/legal_case_management
source venv/bin/activate
gunicorn run:app \
  --workers 2 \
  --threads 2 \
  --bind 127.0.0.1:5000 \
  --timeout 300 \
  --log-level info \
  --access-logfile logs/access.log \
  --error-logfile logs/error.log 

