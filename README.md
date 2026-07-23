# 🐾 Starring — Full-Stack Pet Adoption & Recommendation Portal

A full-stack, data-driven Web Application designed to connect prospective pet adopters with rescue animals. The portal features a Machine Learning-driven matching engine to recommend pets based on user lifestyle, active Gmail OTP email verification, secure JWT-based authentication, and full application management tracking.

---

## 🌟 Key Features

* **🧠 ML-Powered Recommendation Engine:** Uses Nearest Neighbors algorithms (`scikit-learn`) and custom feature-mapping logic to evaluate candidate vectors against user lifestyle, environment, noise preference, and activity level.
* **🔐 Secure Authentication & JWT Sessions:** Fully protected endpoints leveraging JSON Web Tokens (`PyJWT`) with password hashing (`Werkzeug`).
* **📧 Live Gmail OTP Verification:** Multi-factor registration security utilizing SMTP-based 6-digit authorization codes for user email verification.
* **🐶 Interactive Pet Inventory:** Filterable, paginated pet catalog supporting dynamic searches by breed, species, and characteristics.
* **📋 Adoption Application Portal:** End-to-end inquiry workflow allowing registered users to submit and track their adoption applications in real-time.

---

## 🛠️ Tech Stack

### **Backend**
* **Language:** Python 3.13
* **Framework:** Flask, Flask-CORS
* **Machine Learning / Data Processing:** `scikit-learn`, `pandas`, `numpy`, `joblib`
* **Database:** SQLite3
* **Authentication & Security:** `PyJWT`, `werkzeug.security`
* **Email Service:** `smtplib`, `email.mime`

### **Frontend**
* **Core:** HTML5, CSS3, JavaScript (ES6+ Native Fetch API)
* **Styling:** Custom CSS with responsive layouts & UI alerts

---

## 📂 Project Structure

```text
├── backend/
│   ├── app.py                   # Main Flask API Server & Endpoints
│   ├── recommendation.py        # ML Feature Mapping & KNN Model Logic
│   ├── train_model.py           # ML Model Pipeline & Pickle Artifact Generator
│   ├── seed_pets.py             # Database Initializer & Pet Catalog Seeder
│   └── model.pkl                # Trained Nearest Neighbors Model (Generated)
├── database/
│   └── users.db                 # SQLite Database (Users & Adoptions)
├── data/
│   └── pets.csv                 # Raw Pet Dataset
├── css/                         # Application Stylesheets
├── js/                          # Frontend JS Controllers (quiz.js, app.js, etc.)
├── index.html                   # Landing Page
├── quiz.html                    # Pet Matching Quiz Interface
├── pets.html                    # Dynamic Pet Inventory Page
├── login.html                   # Authentication & Signup Portal
├── dashboard.html               # User Profile & Application Tracking
└── .env.example                 # Environment Variable Blueprint
