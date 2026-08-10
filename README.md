# Store-accounting-and-stock-accounting

You can easily keep all the accounts of your shop using this system. It will keep all the accounts of how much money you have done business daily, what is in your account, how many customers you have and how much money you owe to whom. You can use this system to grow your business.


## 🚀 How to Install and Run Django Project

### Prerequisites
Make sure you have Python installed on your system.

### Step 1: Clone the repository
```bash
git clone https://github.com/jahid131475/Store-accounting-and-stock-accounting.git
cd Store-accounting-and-stock-accounting
```

### Step 2: Create and activate a Virtual Environment
* **Windows:**
  ```bash
  python -m venv venv
  venv\Scripts\activate
  ```
* **Linux / macOS:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### Step 3: Install Django and Dependencies
```bash
pip install django
```
*(Alternatively, if you have a requirements file: `pip install -r requirements.txt`)*

### Step 4: Apply Database Migrations
```bash
python manage.py migrate
```

### Step 5: Run the Development Server
```bash
python manage.py runserver
```

Now open your browser and go to `http://127.0.0.1:8000/` to view the application!
