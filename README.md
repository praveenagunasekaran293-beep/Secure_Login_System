# Secure_Login_System
A Flask-based Secure Login System with Two-Factor Authentication

# 🔐 Secure Login System with Two-Factor Authentication

## Project Overview

Secure Login System is a Python Flask-based web application designed to provide secure user authentication using password hashing and Time-Based One-Time Password (TOTP) authentication.

The project demonstrates essential web application security concepts, including password protection, session management, CSRF protection, and login rate limiting.

## Features

- User Registration and Login
- Bcrypt Password Hashing
- SQLite Database Integration
- Two-Factor Authentication (2FA)
- TOTP Verification
- QR Code Generation
- Google Authenticator Compatibility
- CSRF Protection
- Login Rate Limiting
- Session Management
- Secure Logout
- Parameterized SQL Queries

## Technologies Used

- Python
- Flask
- SQLite
- Flask-Bcrypt
- Flask-WTF
- Flask-Limiter
- PyOTP
- QRCode
- HTML
- CSS

## Project Structure

```text
Secure_Login_System/
│
├── app.py
├── database.py
├── requirements.txt
├── .env
├── .gitignore
│
├── static/
│   └── style.css
│
└── templates/
    ├── register.html
    ├── login.html
    ├── dashboard.html
    ├── setup_2fa.html
    └── verify_2fa.html
```

## Installation

1. Clone the repository.

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Navigate into the project folder.

```bash
cd Secure_Login_System
```

3. Create a virtual environment.

```bash
python -m venv venv
```

4. Activate the environment on Windows.

```powershell
venv\Scripts\Activate
```

5. Install dependencies.

```bash
pip install -r requirements.txt
```

6. Create a `.env` file and configure a secret key.

```env
SECRET_KEY=your-own-random-secret-key
```

7. Start the application.

```bash
python app.py
```

8. Open your browser.

```text
http://127.0.0.1:5000
```

## Authentication Workflow

1. Register a new account.
2. Login using username and password.
3. Configure Two-Factor Authentication.
4. Scan the QR code using an authenticator application.
5. Verify the generated OTP.
6. Login again using password and OTP.

## Security Concepts Demonstrated

- Password Hashing
- SQL Injection Prevention
- CSRF Protection
- Authentication and Authorization
- TOTP-Based Authentication
- Session Security
- Brute-Force Mitigation

## Disclaimer

This is an educational cybersecurity project developed for learning and demonstrating authentication security concepts. It has not been independently audited or certified for production use.