# Local Development

This guide walks you through running the full Curry Orders stack on your local machine.

## Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Docker | any | Run MariaDB and MongoDB |
| .NET SDK | 7.0 | Menu APIs |
| Node.js | 18+ | Order APIs |
| Yarn | 1.x | Frontend |
| Python | 3.9+ | Menu Population / Menu Reader |
| IBM AppID | — | Authentication (cloud service — credentials needed) |

---

## Step 1 — Start the Databases

```bash
# MariaDB — stores the restaurant menu
docker run -d \
  --name mariadb \
  -e MYSQL_ROOT_PASSWORD=abc1234 \
  -e MYSQL_DATABASE=menu \
  -p 3306:3306 \
  mariadb:latest

# MongoDB — stores user orders
docker run -d \
  --name mongodb \
  -p 27017:27017 \
  mongo:latest
```

---

## Step 2 — Import the Menu

Populate MariaDB with the restaurant's menu by running the scraper:

```bash
cd menu-population
pip install -r requirements.txt

export DATABASE_USER=root
export DATABASE_PASSWORD=abc1234
export DATABASE_HOST=localhost
export DATABASE_NAME=menu
export MENU_URL=https://indiancity.co.uk/our-menu/

python main.py
```

You should see log output confirming categories and items were inserted. The Menu APIs will immediately serve this data.

---

## Step 3 — Start the Menu APIs

```bash
cd menu-apis

export DB_HOST=localhost
export DB_USER=root
export DB_PASS=abc1234
export DB_DATABASE=menu

dotnet build
dotnet run
# Listening on http://localhost:5014 and https://localhost:7106
# Swagger UI: http://localhost:5014/swagger
```

---

## Step 4 — Start the Order APIs

```bash
cd order-apis
npm install

export DATABASE_HOST=localhost
export DATABASE_PORT=27017
export DATABASE_NAME=orders
export MENUAPIURL=http://localhost:5014/api/

npm start
# Listening on http://localhost:8080
```

---

## Step 5 — Start the Frontend

You will need IBM AppID credentials (a client ID and discovery endpoint URL).

```bash
cd frontend
yarn install

REACT_APP_CLIENTID=<your-appid-client-id> \
REACT_APP_ENDPOINT=<your-appid-discovery-url> \
yarn start
# Opens http://localhost:3000 in your browser
```

> **API URL config:** In development, the frontend reads `window.ORDERAPIURL` and `window.MENUAPIURL` from [`frontend/build/config.js`](../frontend/build/config.js). Edit that file to point at your local services, or set them on the `window` object in the browser console.

---

## Quick-Reference: Ports

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Menu APIs | http://localhost:5014 |
| Menu APIs (Swagger) | http://localhost:5014/swagger |
| Order APIs | http://localhost:8080 |
| Menu Reader *(optional)* | http://localhost:8081 |
| MariaDB | localhost:3306 |
| MongoDB | localhost:27017 |

---

## Optional — Run the Menu Reader

The legacy Menu Reader is not required if you configure Order APIs to use the C# Menu APIs (step 4 above). If you need it:

```bash
cd menureader
pip install -r requirements.txt

export DATABASE_USER=root
export DATABASE_PASSWORD=abc1234
export DATABASE_HOST=localhost
export DATABASE_NAME=menu

flask run --host 0.0.0.0 --port 8081
```

---

## Verifying the Stack

Once all services are running:

1. Open http://localhost:3000
2. Click **Login** and authenticate through IBM AppID
3. The menu should load, grouped by category (Starters, Main Course, etc.)
4. Click **Add** next to a menu item — it should appear in the "Current Order" panel
5. Navigate to **Current orders** — your order should appear in the table

### Health checks

```bash
curl http://localhost:5014/healthz   # Menu APIs
curl http://localhost:8080/healthz   # Order APIs
curl http://localhost:8081/healthz   # Menu Reader (if running)
```
