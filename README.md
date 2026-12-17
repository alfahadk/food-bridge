<div align="center">

# 🍲 Food Bridge

### *"Don't waste food when someone is waiting for a meal."*

**Food Bridge connects surplus food with those who need it: people, community kitchens and animal feeders across Coimbatore.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.50%2B-FF4B4B?logo=streamlit&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)
![Status](https://img.shields.io/badge/status-prototype-E07A2F)

</div>

---

## 📖 Table of contents

- [About the project](#-about-the-project)
- [Features](#-features)
- [How it works](#-how-it-works)
- [Tech stack](#-tech-stack)
- [Architecture](#-architecture)
- [Database design](#-database-design)
- [Getting started](#-getting-started)
  - [Option A: Run on your computer (VS Code)](#option-a-run-on-your-computer-vs-code)
  - [Option B: Run in Google Colab (no install)](#option-b-run-in-google-colab-no-install)
  - [Option C: Put it online permanently](#option-c-put-it-online-permanently)
- [Configuration](#-configuration)
- [Project structure](#-project-structure)
- [Demo accounts](#-demo-accounts)
- [Food safety rules](#-food-safety-rules)
- [Future scope](#-future-scope)
- [Team](#-team)

---

## 🌱 About the project

Every day, hotels, wedding halls, canteens and stores end the day with food that is still good to eat, and much of it is thrown away. At the same time, people nearby go hungry and stray animals struggle to find food. The food and the need are in the same city; what's missing is the connection.

**Food Bridge** is a web application where:

- **Donors** list their surplus food with its name, quantity, best-before time and pickup location.
- **People and NGOs in need** find nearby food and request it.
- **Animal feeders** find food that is safe for stray dogs and other animals.

### Goals

| ♻️ Reduce food wastage | 🤝 Help needy people | 🐕 Support animal feeders |
|---|---|---|
| Stop surplus food from being thrown away. | Make available food reach underprivileged communities. | Get suitable surplus food to people who feed strays. |

---

## ✨ Features

| Area | What you can do |
|---|---|
| **Home** | See live impact numbers and try the app with **one-click demo sign-in** for each role. |
| **Find Food** | Filter by people or animals, category, area, veg or non-veg and urgency; sort by expiry, quantity or newest; switch between **cards** and a **live map of Coimbatore**. |
| **Request** | Request food in a **pop-up** with a quantity slider and pickup time. |
| **Donate** | Use **quick-fill templates**, see a **live preview** of the listing as you type, and publish once the **food safety checklist** is ticked. |
| **My Donations** | See a 🔔 count of waiting requests, then **Accept**, **Decline** or mark food **Collected**. |
| **My Requests** | Follow each request on a **Requested → Accepted → Collected** timeline; pickup address and donor phone appear once accepted. |
| **Impact** | Explore interactive charts: who received food, listing outcomes, food by category and a top-donor leaderboard. |

---

## 🔄 How it works

```mermaid
flowchart LR
    A["📝 List<br/>Donor posts food, quantity,<br/>best-before time and location"] --> B["🔎 Find<br/>Recipients browse food<br/>on cards or the map"]
    B --> C["🙋 Request<br/>Recipient asks for a quantity;<br/>donor accepts"]
    C --> D["📦 Collect<br/>Food is picked up;<br/>impact numbers update"]
```

---

## 🛠 Tech stack

| Technology | Role |
|---|---|
| **Python** | Application logic: validation, quantity left, expiry and impact numbers |
| **Streamlit** | Web interface: forms, filters, pop-ups, maps and charts |
| **MySQL** | Database: two linked tables, `listings` and `requests` |
| **PyMySQL** | Connects the Python code to MySQL |

Pandas and Altair (installed with Streamlit) are used for data handling and charts.

---

## 🏗 Architecture

```mermaid
flowchart LR
    U["👥 Users<br/>(browser on phone or laptop)"] --> S["🖥 Streamlit<br/>interface"]
    S --> P["🐍 Python<br/>logic"]
    P -- PyMySQL --> M[("🗄 MySQL<br/>listings · requests")]
```

---

## 🗄 Database design

```mermaid
erDiagram
    LISTINGS ||--o{ REQUESTS : "receives"
    LISTINGS {
        int id PK
        varchar donor_name
        varchar donor_phone
        varchar food_name
        varchar category
        varchar food_type
        varchar suitable_for
        double quantity
        varchar unit
        datetime prepared_at
        datetime best_before
        varchar area
        varchar address
        text notes
        varchar status
        datetime created_at
    }
    REQUESTS {
        int id PK
        int listing_id FK
        varchar requester_name
        varchar requester_phone
        varchar requester_role
        double quantity
        varchar pickup_time
        text message
        varchar status
        datetime created_at
    }
```

- **Listing status:** `Available` → `Collected` / `Expired` / `Closed`
- **Request status:** `Pending` → `Accepted` / `Declined` → `Collected`
- Deleting a listing also deletes its requests (`ON DELETE CASCADE`).
- Full SQL: [`database/schema.sql`](database/schema.sql). The app creates the tables automatically on first start.

---

## 🚀 Getting started

### Option A: Run on your computer (VS Code)

**1. Install (one time)**
- [Python 3.10+](https://www.python.org/downloads/). On Windows, tick **"Add Python to PATH"**.
- [VS Code](https://code.visualstudio.com/) with the **Python** extension.
- [MySQL Server 8](https://dev.mysql.com/downloads/installer/), or XAMPP's MySQL/MariaDB.

**2. Create the database (one time).** In MySQL Workbench, run [`database/setup.sql`](database/setup.sql), or from a terminal:

```bash
mysql -u root -p < database/setup.sql
```

This creates the `foodbridge` database and a `foodbridge` user (password `foodbridge123`) for local use.

**3. Get the code and install packages**

```bash
git clone https://github.com/<your-username>/food-bridge.git
cd food-bridge

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

**4. Run**

```bash
streamlit run app.py
```

Open **http://localhost:8501** and click **➕ Load demo data** in the sidebar.

<details>
<summary><b>Common problems</b></summary>

| Message | Fix |
|---|---|
| `Can't connect to the MySQL database` | MySQL isn't running. Start it from **Services** (Windows: "MySQL80") or the XAMPP control panel. |
| `Access denied for user 'foodbridge'` | Run `database/setup.sql` again, or set your own user and password (see [Configuration](#-configuration)). |
| `'streamlit' is not recognized` | Activate the virtual environment, or run `python -m streamlit run app.py`. |
| Port 8501 already in use | `streamlit run app.py --server.port 8502` |

</details>

### Option B: Run in Google Colab (no install)

1. Open [colab.research.google.com](https://colab.research.google.com) → **File → Upload notebook** → choose [`notebooks/Food_Bridge_Colab.ipynb`](notebooks/Food_Bridge_Colab.ipynb).
2. Run **Step 1** with **Shift + Enter**, then **Step 2**. Step 2 installs MySQL and takes 2–3 minutes.
3. Open the printed link `https://….trycloudflare.com` and click **➕ Load demo data**.

> The Colab link works only while the notebook is running and its tab is open. Each fresh start gives a new link, and the data resets.

### Option C: Put it online permanently

Deploy free on **Streamlit Community Cloud** with a **TiDB Cloud** (MySQL-compatible) database for a fixed link like `https://foodbridge.streamlit.app`. Step-by-step guide: [`docs/DEPLOY.md`](docs/DEPLOY.md).

---

## ⚙️ Configuration

The app reads its database settings from environment variables, so no code changes are needed:

| Variable | Default | Notes |
|---|---|---|
| `MYSQL_HOST` | `localhost` | |
| `MYSQL_PORT` | `3306` | TiDB Cloud uses `4000` |
| `MYSQL_USER` | `foodbridge` | |
| `MYSQL_PASSWORD` | `foodbridge123` | Local development default only |
| `MYSQL_DATABASE` | `foodbridge` | |
| `MYSQL_SSL` | `false` | Set to `true` for cloud databases that require SSL |

Example using your MySQL root account:

```powershell
# Windows PowerShell
$env:MYSQL_USER="root"; $env:MYSQL_PASSWORD="your-password"; streamlit run app.py
```

```bash
# macOS / Linux
MYSQL_USER=root MYSQL_PASSWORD='your-password' streamlit run app.py
```

On Streamlit Community Cloud, put these in **Secrets** (see [`.streamlit/secrets.toml.example`](.streamlit/secrets.toml.example)). Never commit real passwords.

---

## 📁 Project structure

```
food-bridge/
├── app.py                          # The Streamlit app (UI, logic and MySQL access)
├── requirements.txt                # Python packages
├── .streamlit/
│   ├── config.toml                 # Theme colours
│   └── secrets.toml.example        # Template for cloud database settings
├── database/
│   ├── setup.sql                   # Creates the database and app user (run once)
│   └── schema.sql                  # Table definitions (created automatically by the app)
├── notebooks/
│   └── Food_Bridge_Colab.ipynb     # Run everything in Google Colab
└── docs/
    └── DEPLOY.md                   # Free permanent hosting guide
```

---

## 👤 Demo accounts

Click a **"Try as…"** button on the home page, or sign in from the sidebar with any name and a 10-digit phone number.

| Role | Demo account |
|---|---|
| 🎁 Donor | Kovai Grand Hotel |
| 🤝 Person / NGO in need | Hope Shelter |
| 🐕 Animal Feeder | Street Paws |

Demo listings cover major Coimbatore areas: Gandhipuram, RS Puram, Peelamedu, Saibaba Colony, Race Course, Singanallur, Saravanampatti, Ukkadam and more.

> This is a prototype: sign-in uses only a name and phone number, without passwords or OTP.

---

## 🛡 Food safety rules

| Challenge | How Food Bridge handles it |
|---|---|
| Food safety | Donors must tick a safety checklist before publishing. |
| Spoilage | Listings are sorted by soonest expiry and marked expired automatically at their best-before time. |
| Transportation | Pickup address and donor phone are shared as soon as a request is accepted. |
| Donor participation | A quick listing form with templates, plus an impact page that shows the good done. |
| Fair sharing | Donors can't accept more than the quantity they have left. |
| Right food, right user | People can't request animal-only food, and feeders can't request food marked for people only. |

---

## 🔭 Future scope

- 🔐 OTP sign-in by SMS
- 📍 GPS pins and nearest-food-first sorting
- 💬 SMS and push alerts when food is listed nearby
- 🚚 Volunteer delivery role
- ✅ Verified donors: food photos, ratings and NGO verification
- 📱 Mobile app and coverage across Tamil Nadu

---

## 👥 Team

| Name | Role |
|---|---|
| **Arul Palanisamy** | Project Manager & Business Analyst |
| **Alfahad K** | UI/UX Designer & Frontend Developer |
| **Logesh K** | Backend Developer & Database Administrator |
| **Vipin B** | Quality Assurance Engineer & Deployment Specialist |

---

<div align="center">

**Food Bridge** · Built with Python, Streamlit and MySQL · Coimbatore

</div>
