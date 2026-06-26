# Configuration Reference

All services are configured exclusively through environment variables. No credentials should be hardcoded or committed to the repository.

---

## Frontend

### Build-time variables

Set these in the shell (or CI pipeline) before running `yarn build`.

| Variable | Required | Description |
|----------|----------|-------------|
| `REACT_APP_CLIENTID` | ✅ | IBM AppID OAuth2 client ID |
| `REACT_APP_ENDPOINT` | ✅ | IBM AppID OIDC discovery endpoint URL |

### Runtime variables

Injected into the browser via [`frontend/build/config.js`](../frontend/build/config.js), which sets values on the `window` object before React boots.

| `window` property | Description |
|-------------------|-------------|
| `window.ORDERAPIURL` | Base URL for Order APIs (e.g. `https://orders.example.com`) |
| `window.MENUAPIURL` | Base URL for Menu APIs (e.g. `https://menu.example.com`) |

---

## Menu APIs (C# / ASP.NET Core)

| Env Var | Required | Description |
|---------|----------|-------------|
| `DB_HOST` | ✅ | MariaDB hostname |
| `DB_USER` | ✅ | MariaDB username |
| `DB_PASS` | ✅ | MariaDB password |
| `DB_DATABASE` | ✅ | Database / schema name |
| `ASPNETCORE_ENVIRONMENT` | *(optional)* | `Development` enables Swagger UI; defaults to `Production` |

---

## Order APIs (Node.js / Express)

| Env Var | Default | Description |
|---------|---------|-------------|
| `DATABASE_HOST` | `localhost` | MongoDB hostname |
| `DATABASE_PORT` | `27017` | MongoDB port |
| `DATABASE_NAME` | `orders` | MongoDB database name |
| `DATABASE_USER` | *(none)* | MongoDB username — omit if auth is not enabled |
| `DATABASE_PASSWORD` | *(none)* | MongoDB password — omit if auth is not enabled |
| `MENUAPIURL` | `http://localhost:8081/api/` | Base URL used to resolve menu item details |

> The default `MENUAPIURL` points at the legacy Menu Reader. In production, point this at the C# Menu APIs.

---

## Menu Reader *(deprecated)*

| Env Var | Default | Description |
|---------|---------|-------------|
| `DATABASE_USER` | `root` | MariaDB username |
| `DATABASE_PASSWORD` | `abc1234` | MariaDB password |
| `DATABASE_HOST` | `localhost` | MariaDB hostname |
| `DATABASE_NAME` | `menu` | Database / schema name |

---

## Menu Population (Python CLI)

| Env Var | Required | Description |
|---------|----------|-------------|
| `DATABASE_USER` | ✅ | MariaDB username |
| `DATABASE_PASSWORD` | ✅ | MariaDB password |
| `DATABASE_HOST` | ✅ | MariaDB hostname |
| `DATABASE_NAME` | ✅ | Database / schema name |
| `MENU_URL` | ✅ (or `--url` arg) | Full URL of the restaurant menu page to scrape |
| `LOG_LEVEL` | *(optional)* | Python logging level — `DEBUG`, `INFO`, `WARNING`, `ERROR` (default: `INFO`) |

---

## OpenShift / Kubernetes

In production all credentials are stored as **Kubernetes Secrets** and all non-sensitive settings as **ConfigMaps**. Each service's deployment manifest mounts these as environment variables.

Example secret for Menu Population:

```bash
oc create secret generic menu-population-secret \
  --from-literal=DATABASE_USER=root \
  --from-literal=DATABASE_PASSWORD=<password> \
  --from-literal=DATABASE_HOST=mariadb.default.svc \
  --from-literal=DATABASE_NAME=menu \
  --from-literal=MENU_URL=https://indiancity.co.uk/our-menu/
```
