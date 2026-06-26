# Local Development — Windows with Podman

This guide covers running the full Curry Orders stack on **Windows** using **Podman Desktop** instead of Docker.

> For the original Docker / Linux / macOS guide see [local-development.md](./local-development.md).

---

## Prerequisites

Install the following tools before you begin. All are available as Windows installers.

| Tool | Version | Where to get it |
|------|---------|-----------------|
| Podman Desktop | latest | https://podman-desktop.io |
| .NET SDK | 7.0 | https://dotnet.microsoft.com/download/dotnet/7.0 |
| Node.js | 18+ | https://nodejs.org |
| Yarn | 1.x | `npm install -g yarn` (after Node.js) |
| Python | 3.9+ | https://python.org/downloads — tick **Add Python to PATH** |
| IBM AppID credentials | — | Cloud service — client ID and discovery endpoint URL required |

> **Podman machine:** Podman on Windows runs containers inside a Linux VM (the *Podman machine*). Podman Desktop starts and manages this for you automatically. Ensure the machine is **running** (green status in Podman Desktop) before proceeding.

---

## A note on PowerShell vs CMD

All commands below use **PowerShell**. The key difference from Bash is how environment variables are set — PowerShell uses `$env:NAME = "value"` rather than `export NAME=value`.

Open a PowerShell terminal for each step that needs one.

---

## Step 1 — Start the Databases

Run each database container with Podman. The commands mirror Docker exactly (Podman is CLI-compatible).

```powershell
# MariaDB — stores the restaurant menu
podman run -d `
  --name mariadb `
  -e MYSQL_ROOT_PASSWORD=abc1234 `
  -e MYSQL_DATABASE=menu `
  -p 3306:3306 `
  docker.io/library/mariadb:latest

# MongoDB — stores user orders
podman run -d `
  --name mongodb `
  -p 27017:27017 `
  docker.io/library/mongo:latest
```

Verify both containers are running:

```powershell
podman ps
```

You should see `mariadb` and `mongodb` with status `Up`.

> **Rootless containers and ports:** Podman on Windows runs rootless by default. Ports below 1024 can occasionally need extra configuration, but 3306 and 27017 are well above that threshold and work without changes.

---

## Step 2 — Import the Menu

Open a new PowerShell terminal in the repo root.

```powershell
cd menu-population
pip install -r requirements.txt

$env:DATABASE_USER     = "root"
$env:DATABASE_PASSWORD = "abc1234"
$env:DATABASE_HOST     = "localhost"
$env:DATABASE_NAME     = "menu"
$env:MENU_URL          = "https://indiancity.co.uk/our-menu/"

python main.py
```

You should see structured log output ending with confirmation that categories and items were inserted. The Menu APIs will immediately serve this data once started.

---

## Step 3 — Start the Menu APIs

Open a new PowerShell terminal.

```powershell
cd menu-apis

$env:DB_HOST     = "localhost"
$env:DB_USER     = "root"
$env:DB_PASS     = "abc1234"
$env:DB_DATABASE = "menu"

dotnet build
dotnet run
```

The service listens on:
- http://localhost:5014
- https://localhost:7106 *(self-signed cert — browser will warn)*
- Swagger UI: http://localhost:5014/swagger

> **HTTPS trust:** If you browse to the HTTPS port and see a certificate warning, either accept the risk in your browser or use the HTTP port for local development. To install the dev cert system-wide: `dotnet dev-certs https --trust`

---

## Step 4 — Start the Order APIs

Open a new PowerShell terminal.

```powershell
cd order-apis
npm install

$env:DATABASE_HOST = "localhost"
$env:DATABASE_PORT = "27017"
$env:DATABASE_NAME = "orders"
$env:MENUAPIURL    = "http://localhost:5014/api/"

npm start
```

The service listens on http://localhost:8080.

---

## Step 5 — Configure the Frontend API URLs

Before starting the frontend, edit [`frontend/build/config.js`](../frontend/build/config.js) to point at your local services. The file already contains the local URLs as commented-out lines — swap them with the production URLs:

```js
// frontend/build/config.js
window.ORDERAPIURL = "http://localhost:8080/api";
window.MENUAPIURL  = "http://localhost:5014/api/menu";
```

Save the file. React dev server picks this up automatically on next load.

---

## Step 6 — Start the Frontend

Open a new PowerShell terminal. You will need your IBM AppID credentials.

```powershell
cd frontend
yarn install

$env:REACT_APP_CLIENTID = "<your-appid-client-id>"
$env:REACT_APP_ENDPOINT = "<your-appid-discovery-url>"

yarn start
```

The browser opens http://localhost:3000 automatically.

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

The legacy Menu Reader is not required when the Order APIs are pointed at the C# Menu APIs (as configured in step 4 above). If you need it:

```powershell
cd menureader
pip install -r requirements.txt

$env:DATABASE_USER     = "root"
$env:DATABASE_PASSWORD = "abc1234"
$env:DATABASE_HOST     = "localhost"
$env:DATABASE_NAME     = "menu"

python -m flask run --host 0.0.0.0 --port 8081
```

---

## Verifying the Stack

Once all services are running:

1. Open http://localhost:3000
2. Click **Login** and authenticate through IBM AppID
3. The menu should load, grouped by category (Starters, Main Course, etc.)
4. Click **Add** next to a menu item — it should appear in the **Current Order** panel on the right
5. Navigate to **Current orders** — your order should appear in the table

### Health checks

Use `curl` (built into PowerShell 7 / Windows 10+) or `Invoke-WebRequest`:

```powershell
# curl-style (PowerShell 7+)
curl http://localhost:5014/healthz   # Menu APIs
curl http://localhost:8080/healthz   # Order APIs
curl http://localhost:8081/healthz   # Menu Reader (if running)

# or using Invoke-WebRequest
Invoke-WebRequest -Uri http://localhost:8080/healthz | Select-Object -ExpandProperty Content
```

---

## Stopping and Cleaning Up

Stop and remove the database containers when you are done:

```powershell
podman stop mariadb mongodb
podman rm   mariadb mongodb
```

To remove the downloaded images as well:

```powershell
podman rmi docker.io/library/mariadb:latest docker.io/library/mongo:latest
```

---

## Troubleshooting

### Podman machine is not running

If `podman ps` returns an error, the Podman machine has stopped. Start it via Podman Desktop, or from the terminal:

```powershell
podman machine start
```

### Port already in use

If a `podman run` command fails with a port-in-use error, find and stop the process occupying the port:

```powershell
# Find what is using port 3306
netstat -ano | findstr :3306

# Stop a process by PID (replace 1234 with the actual PID)
Stop-Process -Id 1234 -Force
```

### MariaDB connection refused from Python or .NET

The MariaDB container can take a few seconds to finish initialising after `podman run`. If the menu import or Menu APIs fail to connect immediately, wait 5–10 seconds and retry.

### `python` not found

On some Windows Python installs the executable is `py` rather than `python`. Use `py main.py` or `py -m flask run ...` if `python` is not recognised.

### `yarn` not found after installing via npm

Close and reopen your PowerShell terminal after running `npm install -g yarn` so that the updated `PATH` takes effect.
