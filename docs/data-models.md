# Data Models

## MariaDB — Menu Database

Two tables store the restaurant menu. The `menu-population` tool writes to these tables; the Menu APIs and Menu Reader read from them.

### `categories` table

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `INT` | PK, AUTO_INCREMENT | Internal row ID |
| `categoryid` | `VARCHAR(255)` | | URL-safe slug, e.g. `starters` |
| `categoryname` | `VARCHAR(255)` | | Display name, e.g. `Starters` |

### `menu` table

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `INT` | PK, AUTO_INCREMENT | Internal row ID |
| `category` | `INT` | FK → `categories.id` | Category this item belongs to |
| `itemtitle` | `VARCHAR(255)` | | Menu item name |
| `itemdescription` | `VARCHAR(255)` | | Description / ingredients |
| `price` | `DOUBLE(6,2)` | | Price in GBP |

### Entity Relationship

```
categories
───────────────────────────
 id  │  categoryid  │  categoryname
  1  │  starters    │  Starters
  2  │  mains       │  Main Course

menu
───────────────────────────────────────────────────────────────────────────
 id  │  category  │  itemtitle              │  itemdescription  │  price
  1  │     1      │  Chicken Tikka          │  Tender chicken…  │   8.50
  2  │     1      │  Onion Bhaji            │  Crispy onion…    │   5.95
  3  │     2      │  Chicken Tikka Masala   │  Rich tomato…     │  12.50
```

---

## MongoDB — Orders Database

A single `orders` collection stores one document per user.

### Order Document

```json
{
  "_id":     "ObjectId (auto-generated)",
  "name":    "Alice",
  "orderid": "auth0|abc123",
  "items":   [1, 3, 1]
}
```

| Field | Type | Description |
|-------|------|-------------|
| `_id` | ObjectId | MongoDB auto-generated document ID |
| `name` | String | User's display name (from AppID, user-editable) |
| `orderid` | String | Stable unique user identifier — the AppID `sub` claim |
| `items` | Array of integers | Ordered list of menu item IDs (duplicates allowed) |

> Items are stored as raw IDs. The Order APIs resolve names and prices at read time by calling the Menu APIs.

---

## API Response Shapes

### Menu APIs

**`GET /api/menu`** — array of items

```json
[
  {
    "id": 1,
    "name": "Chicken Tikka",
    "description": "Tender chicken pieces marinated in yoghurt",
    "price": 8.50
  }
]
```

**`GET /api/category`** — array of categories

```json
[
  {
    "id": 1,
    "categoryId": "starters",
    "name": "Starters"
  }
]
```

---

### Order APIs

**`GET /api/order/:orderid`** — raw order document

```json
{
  "name": "Alice",
  "orderid": "auth0|abc123",
  "items": [1, 3, 1]
}
```

**`GET /api/fullorder/:orderid`** — enriched order (items resolved from Menu APIs)

```json
{
  "name": "Alice",
  "orderid": "auth0|abc123",
  "items": [1, 3, 1],
  "itemdetails": [
    { "itemid": 1, "itemname": "Chicken Tikka",         "itemprice": 8.50,  "category": "Starters" },
    { "itemid": 3, "itemname": "Chicken Tikka Masala",  "itemprice": 12.50, "category": "Main Course" },
    { "itemid": 1, "itemname": "Chicken Tikka",         "itemprice": 8.50,  "category": "Starters" }
  ],
  "pricetotal": 29.50
}
```

**`GET /api/order/currentorders`** — all users' orders (for the CurrentOrders page)

```json
[
  {
    "name": "Alice",
    "orderid": "auth0|abc123",
    "items": [
      { "itemid": 1, "itemname": "Chicken Tikka",  "itemprice": 8.50,  "category": "Starters" },
      { "itemid": 3, "itemname": "Chicken Tikka Masala", "itemprice": 12.50, "category": "Main Course" }
    ]
  },
  {
    "name": "Bob",
    "orderid": "auth0|def456",
    "items": [...]
  }
]
```
