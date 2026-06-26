# Component Breakdown

## 1. Frontend

**Location:** [`frontend/`](../frontend/)  
**Technology:** React 18, React Router DOM 5, IBM Carbon Design System, IBM AppID JS  
**Runs on:** Port 3000 (dev) — static build for production

The frontend is a single-page React application. It handles authentication, menu browsing, order management, and order visualisation.

### Component Tree

```
App
├── CurryHeader          Navigation bar (links to pages, shows username)
│
├── LoginPage            Shown when no AppID session exists
│
├── OrderPage            Main ordering page (authenticated users only)
│   ├── FoodMenu         Accordion menu grouped by category
│   │   └── MenuItem     Individual menu row with "Add / Remove" button
│   └── CurrentOrder     Right-hand panel showing the user's current order
│                        (with subtotal and 10% tip calculation)
│
├── CurrentOrders        /current route — table of every user's order
│   └── OrderTable       Searchable, paginated table of all orders
│
└── ChangeName           /changename route — updates display name
```

### Key Files

| File | Purpose |
|------|---------|
| [`src/App.js`](../frontend/src/App.js) | Root component — routing, AppID initialisation, auth state |
| [`src/config.js`](../frontend/src/config.js) | Loads `window.ORDERAPIURL` and `window.MENUAPIURL` at runtime |
| [`src/content/LoginPage/LoginPage.js`](../frontend/src/content/LoginPage/LoginPage.js) | Login screen with IBM AppID button |
| [`src/content/OrderPage/OrderPage.js`](../frontend/src/content/OrderPage/OrderPage.js) | Layout for authenticated ordering view |
| [`src/content/CurrentOrders/CurrentOrders.js`](../frontend/src/content/CurrentOrders/CurrentOrders.js) | All-orders page |
| [`src/content/ChangeName/ChangeName.js`](../frontend/src/content/ChangeName/ChangeName.js) | Display name change form |
| [`src/components/FoodMenu/FoodMenu.js`](../frontend/src/components/FoodMenu/FoodMenu.js) | Menu accordion, category grouping |
| [`src/components/MenuItem/MenuItem.js`](../frontend/src/components/MenuItem/MenuItem.js) | Single menu item row |
| [`src/components/CurrentOrder/CurrentOrder.js`](../frontend/src/components/CurrentOrder/CurrentOrder.js) | User's live order summary panel |
| [`src/components/OrderTable/OrderTable.js`](../frontend/src/components/OrderTable/OrderTable.js) | Data table of all orders |
| [`src/components/CurryHeader/CurryHeader.js`](../frontend/src/components/CurryHeader/CurryHeader.js) | Top navigation bar |

### Configuration

| Variable | Where set | Purpose |
|----------|-----------|---------|
| `REACT_APP_CLIENTID` | Build-time env var | IBM AppID OAuth2 client ID |
| `REACT_APP_ENDPOINT` | Build-time env var | IBM AppID discovery endpoint URL |
| `window.ORDERAPIURL` | `build/config.js` at runtime | Base URL for Order APIs |
| `window.MENUAPIURL` | `build/config.js` at runtime | Base URL for Menu APIs |

---

## 2. Menu APIs

**Location:** [`menu-apis/`](../menu-apis/)  
**Technology:** C# / ASP.NET Core 7, MySqlConnector  
**Runs on:** Port 5014 (HTTP) / 7106 (HTTPS)

The Menu APIs service provides read-only REST endpoints for menu items and categories. It reads from MariaDB and is the primary menu data source for the frontend and Order APIs.

### Endpoints

| Method | Path | Returns |
|--------|------|---------|
| `GET` | `/api/menu` | All menu items |
| `GET` | `/api/menu/{id}` | Single menu item by ID |
| `GET` | `/api/category` | All categories |
| `GET` | `/api/category/{id}` | All items within a given category |

### Key Files

| File | Purpose |
|------|---------|
| [`Program.cs`](../menu-apis/Program.cs) | App startup, middleware, Swagger config |
| [`Controllers/MenuController.cs`](../menu-apis/Controllers/MenuController.cs) | Menu endpoints |
| [`Controllers/CategoryController.cs`](../menu-apis/Controllers/CategoryController.cs) | Category endpoints |
| [`Models/Items.cs`](../menu-apis/Models/Items.cs) | `Item`, `ShortItem`, `Category` model classes |
| [`openapi.yaml`](../menu-apis/openapi.yaml) | Full OpenAPI 3 specification |

### Data Models

```
Item
  id          : integer
  name        : string
  description : string  (nullable)
  price       : double

Category
  id         : integer
  categoryId : string   (URL slug, e.g. "starters")
  name       : string   (display name, e.g. "Starters")
```

### Configuration

| Env Var | Required | Description |
|---------|----------|-------------|
| `DB_HOST` | ✅ | MariaDB hostname |
| `DB_USER` | ✅ | MariaDB username |
| `DB_PASS` | ✅ | MariaDB password |
| `DB_DATABASE` | ✅ | Database name |

---

## 3. Order APIs

**Location:** [`order-apis/`](../order-apis/)  
**Technology:** Node.js, Express 4, MongoDB driver 3  
**Runs on:** Port 8080

The Order APIs service owns all order state. It stores orders in MongoDB and enriches them on read by calling the Menu APIs to resolve item names and prices.

### Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/api/order/neworder/:orderid/:name` | Create a new order for a user |
| `GET` | `/api/order/findorder/byid/:orderid` | Find an order by user ID |
| `GET` | `/api/order/findorder/byname/:name` | Find an order by display name |
| `GET` | `/api/order/:orderid/additem/:productid` | Add a menu item to an order |
| `GET` | `/api/order/:orderid/removeitem/:itemid` | Remove a menu item from an order |
| `GET` | `/api/order/:orderid/removeorder` | Delete an entire order |
| `GET` | `/api/order/:orderid/changename/:name` | Update a user's display name |
| `GET` | `/api/order/:orderid` | Retrieve an order (IDs only) |
| `GET` | `/api/fullorder/:orderid` | Order with item details and price total |
| `GET` | `/api/order/currentorders` | All orders grouped by user (enriched) |
| `GET` | `/api/allorders` | All order documents (raw) |
| `GET` | `/healthz` | Health check — returns `"ok"` |

### Key Files

| File | Purpose |
|------|---------|
| [`app.js`](../order-apis/app.js) | Entire application — routes, DB helpers, menu lookups |

### Configuration

| Env Var | Default | Description |
|---------|---------|-------------|
| `DATABASE_HOST` | `localhost` | MongoDB hostname |
| `DATABASE_PORT` | `27017` | MongoDB port |
| `DATABASE_NAME` | `orders` | MongoDB database name |
| `DATABASE_USER` | *(none)* | MongoDB username (optional) |
| `DATABASE_PASSWORD` | *(none)* | MongoDB password (optional) |
| `MENUAPIURL` | `http://localhost:8081/api/` | Base URL for menu item lookups |

---

## 4. Menu Reader *(deprecated)*

**Location:** [`menureader/`](../menureader/)  
**Technology:** Python 3, Flask, MariaDB connector  
**Runs on:** Port 8081

A legacy Flask service that also exposes menu and category data from MariaDB. It was the original menu API and the Order APIs still default to calling it. New work should target the C# Menu APIs instead.

### Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/api/menu` | Full menu with categories and items |
| `GET` | `/api/menu/{itemid}` | Single item details |
| `GET` | `/api/category` | All categories |
| `GET` | `/api/category/{catid}` | Items within a category |
| `GET` | `/healthz` | Health check |

---

## 5. Menu Population

**Location:** [`menu-population/`](../menu-population/)  
**Technology:** Python 3, BeautifulSoup4, MariaDB connector  
**Runs as:** CLI script or OpenShift / Kubernetes Job

A one-shot tool that scrapes the restaurant's website and imports the menu into MariaDB. It is not a long-running service — it runs, completes, and exits. The OpenShift Job manifest in [`openshift-job.yaml`](../menu-population/openshift-job.yaml) handles scheduled execution in production.

### Internal Workflow

```
main.py  (entry point)
   │
   ├── Reads MENU_URL + DB credentials from env vars
   │
   ▼
scraper.py  (HTML parsing)
   │  Fetches the target URL
   │  Parses HTML with BeautifulSoup
   │  Extracts categories and menu items
   │  Handles price formats:
   │    "£7.50"                     → single price
   │    "£12.95 per person"         → per-person price
   │    "Side £7.95 / Main £12.95"  → two items (Side, Main)
   │    "Chicken or Lamb Tikka"     → two items
   │
   └── Returns: { "categories": [...], "items": [...] }
   │
   ▼
db.py  (database operations)
   │  Opens MariaDB connection
   │  ensure_tables()  — CREATE TABLE IF NOT EXISTS
   │  reset_tables()   — TRUNCATE (safe, preserves schema)
   │  insert_category() per category
   │  insert_item() per item (FK to category)
   └── All queries use parameterised placeholders (%s)
```

### Key Files

| File | Purpose |
|------|---------|
| [`main.py`](../menu-population/main.py) | CLI entry point — orchestrates scrape and import |
| [`scraper.py`](../menu-population/scraper.py) | HTML scraper — returns structured menu data |
| [`db.py`](../menu-population/db.py) | Database helpers — connection, schema, inserts |
| [`openshift-job.yaml`](../menu-population/openshift-job.yaml) | Kubernetes Job / CronJob manifest |

### Configuration

| Env Var | Required | Description |
|---------|----------|-------------|
| `DATABASE_USER` | ✅ | MariaDB username |
| `DATABASE_PASSWORD` | ✅ | MariaDB password |
| `DATABASE_HOST` | ✅ | MariaDB hostname |
| `DATABASE_NAME` | ✅ | Database name |
| `MENU_URL` | ✅ (or `--url` flag) | Restaurant menu page URL |
| `LOG_LEVEL` | *(optional)* | Python log level — default `INFO` |
