import os
import shutil
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def run():
    print("0. Cleaning up old database...")
    db_file = BASE_DIR / "db.sqlite3"
    if db_file.exists():
        try:
            os.remove(db_file)
            print("   - Deleted old db.sqlite3")
        except Exception as e:
            print("\nWARNING: Could not delete db.sqlite3 file because it is locked.")
            print("PLEASE STOP the running server (Ctrl + C in the runserver terminal) and run this script again!\n")

    print("\n1. Running makemigrations...")
    subprocess.run([sys.executable, "manage.py", "makemigrations", "dashboard"])

    print("\n2. Running migrate...")
    subprocess.run([sys.executable, "manage.py", "migrate"])

    print("\n3. Populating database with sample data...")
    subprocess.run([sys.executable, "populate_db.py"])

    print("\n=======================================================")
    print("Setup completed successfully!")
    print("Start the Django server by running:")
    print("  python manage.py runserver")
    print("=======================================================")

if __name__ == '__main__':
    run()
