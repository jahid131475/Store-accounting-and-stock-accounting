@echo off
title Django Stock Server
cd /d F:\website\production\production
python manage.py runserver 0.0.0.0:8000
pause
