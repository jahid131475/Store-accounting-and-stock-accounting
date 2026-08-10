Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "cmd /c cd /d F:\website\production\production && python manage.py runserver 0.0.0.0:8000", 0, False
