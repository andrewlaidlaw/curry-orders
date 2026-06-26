# System Architecture

## Overview

Curry Orders is a **polyglot microservices application**. Five independently deployable components communicate over HTTP REST APIs. Two separate databases hold different concerns: restaurant menu data and user orders.

```
┌──────────────────────────────────────────────────────────────────────────┐
│                         IBM AppID (OAuth2)                               │
│                     Authentication Provider                              │
└──────────────────────────────┬───────────────────────────────────────────┘
                               │ JWT tokens
                               ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                        Frontend  (React 18)                              │
│                          Port 3000                                       │
│   Login · Browse Menu · Place Order · View Current Orders                │
└──────────────────┬───────────────────────────────┬───────────────────────┘
                   │                               │
        Menu API calls                     Order API calls
                   │                               │
       ┌───────────▼──────────────┐    ┌──────────▼────────────────┐
       │   Menu APIs (C# .NET 7)  │    │  Order APIs (Node/Express) │
       │   Port 5014 / 7106       │    │  Port 8080                 │
       │  /api/menu               │    │  /api/order/*              │
       │  /api/category           │◄───│  /api/fullorder/*          │
       └───────────┬──────────────┘    │  /api/allorders            │
                   │                   └──────────┬─────────────────┘
                   │                              │
                   ▼                              ▼
          ┌─────────────────┐           ┌──────────────────┐
          │    MariaDB      │           │    MongoDB        │
          │  (Menu data)    │           │  (Orders data)   │
          │  categories     │           │  orders          │
          │  menu items     │           │  collection      │
          └────────┬────────┘           └──────────────────┘
                   ▲
                   │ TRUNCATE + INSERT
       ┌───────────┴──────────────────────┐
       │  Menu Population (Python CLI)    │
       │  Scrapes restaurant website      │
       │  Runs as OpenShift Job / locally │
       └──────────────────────────────────┘
```

> **Note — Menu Reader (deprecated):** A legacy Python/Flask service (`menureader/`) also exposes menu data from MariaDB on port 8081. It is still functional but the C# Menu APIs are the preferred integration point for new work.

---

## Components at a Glance

| Component | Language | Framework | Port | Backing Store |
|-----------|----------|-----------|------|---------------|
| Frontend | JavaScript (JSX) | React 18 | 3000 | — |
| Menu APIs | C# | ASP.NET Core 7 | 5014 / 7106 | MariaDB |
| Order APIs | JavaScript | Express 4 | 8080 | MongoDB |
| Menu Reader *(deprecated)* | Python | Flask | 8081 | MariaDB |
| Menu Population | Python | CLI / K8s Job | — | MariaDB |

---

## Data Flow

### 1 — User Login

```
User clicks Login
      │
      ▼
Frontend calls AppID.signin()
      │
      ▼
IBM AppID OAuth2 portal (external)
      │  User authenticates
      ▼
AppID returns JWT (idToken)
      │
      ▼
Frontend extracts:
  tokens.idTokenPayload.name  → display name
  tokens.idTokenPayload.sub   → unique user ID (orderid)
```

### 2 — Browse Menu

```
Frontend loads
      │
      ▼
GET {MENUAPIURL}/api/menu
      │
      ▼
Menu APIs queries MariaDB
      │  JOIN menu → categories
      ▼
Returns JSON list of items with category
      │
      ▼
Frontend renders accordion grouped by category
```

### 3 — Add an Item to an Order

```
User clicks "Add" on a menu item
      │
      ▼
GET /api/order/:orderid/additem/:productid
      │
      ▼
Order APIs appends productid to MongoDB document
      │
      ▼
GET /api/fullorder/:orderid
      │
      ├── Order APIs fetches item details from Menu APIs
      │   (one request per item — current implementation)
      │
      └── Returns enriched order with prices + category grouping
```

### 4 — View All Current Orders

```
User navigates to /current
      │
      ▼
GET /api/order/currentorders
      │
      ▼
Order APIs fetches all MongoDB order documents
      │
      ├── For each order, fetches item details from Menu APIs
      │
      └── Returns grouped list: user → items → categories
            │
            ▼
      Frontend renders OrderTable
```

### 5 — Menu Import

```
Trigger: CLI command  OR  OpenShift Job
      │
      ▼
menu-population/main.py
      │
      ├── Reads MENU_URL env var (or --url CLI arg)
      │
      ▼
menu-population/scraper.py
      │  Fetches restaurant HTML page
      │  Parses with BeautifulSoup
      │  Handles complex price formats (Side/Main, per-person, "or" splits)
      ▼
Returns structured dict: { categories: [...], items: [...] }
      │
      ▼
menu-population/db.py
      │  TRUNCATE categories & menu tables
      │  INSERT categories (returns IDs)
      │  INSERT items with FK to category IDs
      ▼
MariaDB updated — Menu APIs immediately serve new data
```

---

## Authentication

Authentication is entirely delegated to **IBM AppID** (OAuth2 / OpenID Connect).

- The backend APIs do **not** validate JWTs — they trust the frontend to pass a valid `orderid` (the AppID `sub` claim).
- The `orderid` is the stable unique identifier for a user's order record in MongoDB.
- The display name (shown in orders) comes from the AppID `name` claim but can be changed by the user at any time.

---

## Deployment Topology

All services are designed to run in **OpenShift / Kubernetes** containers:

- Each service is independently containerised with its own Dockerfile.
- Credentials are injected via Kubernetes Secrets.
- Non-sensitive settings are provided via ConfigMaps or environment variables.
- The Menu Population component runs as a **one-shot Kubernetes Job** (or CronJob for scheduled imports).
- Health checks on `/healthz` are exposed by all long-running services.
