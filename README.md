# 📚 Library Management System (Python + MySQL)

A modular and robust Library Management System developed using **Python** and **MySQL**, implementing complete **CRUD operations**, transactional book issuing/returning with automatic stock adjustments, search functionality, and analytical reports.

---

## 🚀 Features

### 1. 📖 Book Management (Full CRUD)
- **Create**: Add new books with title, author, category, and quantity.
- **Read**: View all books in catalog with total vs available copies.
- **Update**: Edit book title, author, category, or total quantity (ensures total copies cannot be reduced below currently borrowed count).
- **Delete**: Safely delete book records (prevented if copies are currently issued to members).

### 2. 👥 Member Management (Full CRUD)
- **Create**: Register new patrons with name, unique email, and phone number.
- **Read**: View all registered library members.
- **Update**: Modify patron contact details.
- **Delete**: Safely remove member records (prevented if member holds unreturned books).

### 3. 📤 Issue & 📥 Return Transactions
- **Issue Book**:
  - Validates member and book existence.
  - Checks real-time availability (`available_quantity > 0`).
  - Automatically decrements available quantity upon issue.
  - Prevents duplicate active issues of the same book to the same member.
- **Return Book**:
  - Updates transaction record with return date and marks status as `Returned`.
  - Automatically increments available book quantity on the shelf.
- **Active Issue Tracking**: View live list of patrons who currently have borrowed books.

### 4. 🔍 Search Catalog
- Search books by **Title**, **Author**, **Category**, or across all fields using SQL pattern matching (`LIKE`).
- Search registered members by Name, Email, or Phone.

### 5. 📊 Reports & Analytics
- Complete Inventory Stock Report (Total vs Issued vs Available).
- Member Borrowing Activity (Active loans & historical borrows).
- Currently Issued Books Report (with duration held in days).
- Comprehensive Library Dashboard Summary.

---

## 🗄️ Database Schema Design

The system runs on the `library_db` relational database:

1. **`books` Table**
   - `book_id` (INT, Primary Key, Auto Increment)
   - `title` (VARCHAR(255), Not Null)
   - `author` (VARCHAR(255), Not Null)
   - `category` (VARCHAR(100), Not Null)
   - `total_quantity` (INT, Not Null)
   - `available_quantity` (INT, Not Null)
   - `created_at` (TIMESTAMP)

2. **`members` Table**
   - `member_id` (INT, Primary Key, Auto Increment)
   - `name` (VARCHAR(150), Not Null)
   - `email` (VARCHAR(150), Unique, Not Null)
   - `phone` (VARCHAR(25), Not Null)
   - `membership_date` (DATE, Not Null)
   - `created_at` (TIMESTAMP)

3. **`issued_books` Table**
   - `issue_id` (INT, Primary Key, Auto Increment)
   - `book_id` (INT, Foreign Key referencing `books(book_id)`)
   - `member_id` (INT, Foreign Key referencing `members(member_id)`)
   - `issue_date` (DATE, Not Null)
   - `return_date` (DATE, Nullable)
   - `status` (ENUM('Issued', 'Returned'), Not Null)
   - `created_at` (TIMESTAMP)

---

## 🛠️ Project Structure

```
Library_Management_System/
│
├── database/
│   ├── __init__.py
│   ├── config.py              # Configuration manager for MySQL credentials
│   ├── db_connection.py       # Connection handling & schema initialization
│   └── schema.sql             # Database DDL statements & constraints
│
├── modules/
│   ├── __init__.py
│   ├── book_management.py     # Complete CRUD for Books
│   ├── member_management.py   # Complete CRUD for Members
│   ├── issue_return.py        # Issue, return, stock auto-update logic
│   ├── search.py              # Multi-attribute search
│   └── reports.py             # Formatted reports & library metrics
│
├── .gitignore                 # Excludes __pycache__, db_config.json, .env, etc.
├── db_config.example.json     # Template for local MySQL configuration
├── main.py                    # Interactive Console / CLI interface
├── requirements.txt           # Dependencies (pymysql, mysql-connector-python)
├── run.bat                    # Windows launcher script
└── README.md                  # Documentation
```

---

## 💻 How to Run

### 1. Prerequisites
Ensure you have Python 3.8+ and MySQL Server installed and running.

Install dependencies (if not already installed):
```bash
pip install -r requirements.txt
```

### 2. Configure Database Credentials
You have three ways to provide your MySQL credentials (personal credentials are kept local and ignored by Git via `.gitignore`):

1. **Interactive Setup (Recommended)**: Simply run `main.py` and enter your credentials when prompted—they are saved locally to `db_config.json` (which is gitignored).
2. **Config File**: Copy `db_config.example.json` to `db_config.json` and update it with your MySQL credentials.
3. **Environment Variables**:
   - **Windows (CMD)**:
     ```bat
     set MYSQL_HOST=localhost
     set MYSQL_PORT=3306
     set MYSQL_USER=root
     set MYSQL_PASSWORD=your_mysql_password
     set MYSQL_DATABASE=library_db
     ```
   - **Linux / macOS**:
     ```bash
     export MYSQL_HOST=localhost
     export MYSQL_PORT=3306
     export MYSQL_USER=root
     export MYSQL_PASSWORD=your_mysql_password
     export MYSQL_DATABASE=library_db
     ```

### 3. Launch the Application
```bash
python main.py
```
Or on Windows, double-click `run.bat` (or run `run.bat` from Command Prompt).

Upon starting, the application automatically:
1. Connects to MySQL.
2. Creates the `library_db` database and all required tables if they don't already exist.
3. Presents an interactive menu.

Option `[7] -> [4]` also allows you to populate sample books and members with one click for easy demonstration.
