# 🍽️ Twiggy Genie — AI-Powered Food Ordering Assistant

**Twiggy Genie** is an AI-powered food ordering platform that helps users discover restaurants, explore menus, manage shopping carts, and place food orders through natural-language conversations.

The project combines a **FastAPI backend, PostgreSQL database, and Model Context Protocol (MCP)** to provide an intelligent and interactive food-ordering experience.

🌐 **Live Demo:** https://mungandapradeepthi.github.io/twiggy-genie/  
📦 **GitHub Repository:** https://github.com/mungandapradeepthi/twiggy-genie

---

## 🚀 Project Overview

Traditional food-ordering applications require users to navigate multiple pages and manually apply filters.

Twiggy Genie simplifies this experience by allowing users to interact with an AI assistant using everyday language.

For example:

- "Find dosa restaurants in Hyderabad."
- "Show me vegetarian food under ₹300."
- "Add two masala dosas to my cart."
- "Show my cart."
- "Track my order."

The assistant helps users discover food, manage their orders, and review order details before confirming a purchase.

## ✨ Key Features

### 1. User Authentication
- User registration and login.
- Token-based authentication.
- User-specific profiles, carts, and orders.

### 2. Restaurant Discovery
- Search restaurants by city and cuisine.
- Filter restaurants by minimum rating.
- View restaurant details and menus.
- Check restaurant availability.

### 3. Smart Menu Search
- Search dishes by name.
- View dish prices and ratings.
- Explore vegetarian and non-vegetarian options.
- Check Jain-friendly options and allergen information.

### 4. Shopping Cart
- Add dishes to the cart.
- View cart items.
- Remove items.
- Review order totals before checkout.

### 5. Order Management
- Preview orders before confirmation.
- Confirm and place orders.
- Track order status.
- Cancel eligible orders.

### 6. MCP Integration
Twiggy Genie provides MCP tools for interacting with its food-ordering services.

Available tools:

| MCP Tool | Description |
|---|---|
| `search_restaurants` | Search restaurants using filters |
| `get_menu` | Retrieve a restaurant's menu |
| `add_to_cart` | Add dishes to the cart |
| `view_cart` | View current cart items |
| `preview_order` | Preview an order |
| `place_order` | Confirm and place an order |
| `track_order` | Track order status |
| `cancel_order` | Cancel an eligible order |

### 7. AI Safety and Guardrails
- Respect dietary preferences.
- Check allergen restrictions.
- Request additional confirmation for high-value orders.
- Require explicit user confirmation before placing orders.
- Treat restaurant-provided content as untrusted data.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| Authentication | Bearer Token |
| AI Integration | MCP |
| MCP Framework | FastMCP |
| API Documentation | Swagger / OpenAPI |
| Frontend | HTML, CSS, JavaScript |
| Version Control | Git and GitHub |
| Deployment | GitHub Pages (static frontend demo) |

---

## 🏗️ Project Architecture

```text
                 USER
                   |
                   v
          TWIGGY GENIE FRONTEND
             (HTML/CSS/JS)
                   |
                   v
          AI FOOD ORDERING AGENT
                   |
                   v
              MCP SERVER
          (Streamable HTTP)
                   |
          +--------+--------+
          |                 |
          v                 v
     MCP TOOLS          FASTAPI BACKEND
          |                 |
          +--------+--------+
                   |
                   v
              POSTGRESQL
                   |
                   v
          RESTAURANTS / DISHES
          CARTS / ORDERS / USERS
```

---

## 📁 Project Structure

```text
twiggy-genie/
│
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── database.py
│   │   ├── security.py
│   │   └── mcp_server.py
│   │
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
│
├── dataset/
│   ├── restaurants.json
│   ├── dishes.json
│   ├── intents.json
│   ├── restaurants.csv
│   ├── dishes.csv
│   └── README.md
│
├── index.html
├── ARCHITECTURE.md
└── README.md
```

---

## ⚙️ Local Installation and Setup

### Prerequisites

- Python 3.12+
- PostgreSQL
- Git
- Visual Studio Code (recommended)

### Step 1: Clone the repository

```bash
git clone https://github.com/mungandapradeepthi/twiggy-genie.git
cd twiggy-genie
```

### Step 2: Create a virtual environment

```bash
cd backend
python -m venv .venv
```

Activate the environment on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file inside the `backend` directory using `.env.example` as a reference.

Configure your local PostgreSQL database connection and application settings.

**Never commit your actual `.env` file or database credentials to GitHub.**

### Step 5: Start the FastAPI server

```bash
uvicorn main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 6: Start the MCP server

Open another terminal:

```bash
cd backend
.venv\Scripts\activate
python -m app.mcp_server
```

MCP endpoint:

```text
http://127.0.0.1:8001/mcp
```

---

## 📡 API Modules

| Module | Functionality |
|---|---|
| Authentication | User token generation |
| Profile | Retrieve user profile |
| Restaurants | Search and filter restaurants |
| Menu | Retrieve restaurant menus |
| Cart | Add, view, and remove cart items |
| Orders | Preview and place orders |
| Tracking | Track, simulate, and cancel orders |

Explore the available endpoints through the Swagger documentation at `/docs`.

---

## 📊 Dataset

The project includes sample datasets for restaurant and food discovery.

- `restaurants.json` — Restaurant information, locations, cuisine, and ratings.
- `dishes.json` — Dish information, prices, dietary details, and allergens.
- `intents.json` — Sample user intents for conversational testing.
- CSV files — Tabular versions of restaurant and dish data.

---

## 🔐 Security and Order Confirmation

Twiggy Genie incorporates safeguards into the ordering workflow:

1. Authenticated access to user-specific operations.
2. Dietary and allergen checks.
3. Order preview before checkout.
4. Explicit confirmation before placing orders.
5. Additional confirmation for orders exceeding ₹2,000.
6. Validation of restaurant availability.

---

## 🌐 Deployment

The frontend demo is published using **GitHub Pages**.

**Live Demo:** https://mungandapradeepthi.github.io/twiggy-genie/

> Note: GitHub Pages hosts the static frontend only. The FastAPI backend, PostgreSQL database, and MCP server require a separately running backend environment. The GitHub Pages demo should not be considered a live, end-to-end ordering service.

---

## 🎯 Project Objectives

- Build a conversational food-ordering experience.
- Integrate MCP with real backend operations.
- Demonstrate natural-language restaurant and dish discovery.
- Implement secure cart and order management.
- Apply AI safety and confirmation guardrails.
- Evaluate conversational ordering performance.

---

## 🔮 Future Enhancements

- Advanced natural-language understanding.
- Real-time restaurant availability.
- Payment gateway integration.
- Live delivery tracking.
- Personalized food recommendations.
- Expanded conversational evaluation.

---

## 👩‍💻 Author

**Munganda Pradeepthi**

B.Tech — Computer Science and Engineering (AI & ML)

GitHub: https://github.com/mungandapradeepthi

---

## 📄 License

This project is developed for educational and demonstration purposes. A formal open-source license can be added to the repository separately.





<img width="339" height="410" alt="image" src="https://github.com/user-attachments/assets/5eff1b22-6dad-40d3-9548-9ad729f31b72" />
