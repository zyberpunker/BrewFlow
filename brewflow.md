Ah 👍 jag fattar – du vill ha det som en **ren, komplett `.md`-fil utan konstiga wrappers eller brutna block**, så du bara kan copy/paste eller lägga direkt i repo.

Här är en **ren version (redo att spara som `docs/product-spec.md`)**:

---

# 🍺 BrewFlow – Product Specification, Architecture & User Stories

---

# 🧠 Overview

BrewFlow is a fermentation planning and optimization tool for homebrewers.

The system allows users to:

* Import brewing recipes (e.g. from Brewfather)
* Plan fermentation across multiple chambers
* Optimize brewing schedules based on temperature constraints
* (Future) Manage inventory and generate shopping lists

---

## 🎯 Core Value

Instead of manually planning fermentation, BrewFlow:

> Automatically generates an optimal brewing and fermentation plan based on user constraints.

---

# 🏗️ Architecture

## 🔹 High-Level Architecture

```
Frontend (React)
        ↓
Backend API (FastAPI)
        ↓
Planner Engine (Pure Python)
        ↓
Data Layer (in-memory → DB later)
```

---

## 🔹 Design Principles

* Backend contains all business logic
* Frontend is only responsible for visualization
* Planner engine must be isolated and testable
* System must be deterministic (same input → same output)
* System must be extensible (inventory later)

---

# ⚙️ Technology Stack

## Backend

* Python 3.11+
* FastAPI
* Pydantic
* Uvicorn

## Planner Engine

* Pure Python (no framework dependencies)

## Frontend

* React
* TypeScript
* Vite

## Database

* MVP: in-memory
* Later: PostgreSQL + SQLAlchemy

## Infrastructure

* Docker
* GitHub (code + issues)

---

# 📦 Project Structure

```
brewflow/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── models/
│   │   ├── services/
│   │   └── planner/
│   └── tests/
│
├── frontend/
│   ├── src/
│   └── package.json
│
└── docs/
    └── product-spec.md
```

---

# 🧠 Planner Engine

## 🔹 Responsibilities

* Accept:

  * recipes
  * chambers
* Produce:

  * schedule
  * events (future)

---

## 🔹 Rules (IMPORTANT)

* Must be deterministic
* Must NOT depend on database
* Must NOT include API logic
* Must be pure input/output

---

## 🔹 Input Example

```json
{
  "recipes": [...],
  "chambers": [
    { "id": 1, "capacity": 2 }
  ]
}
```

---

## 🔹 Output Example

```json
{
  "schedule": [
    {
      "recipe": "IPA",
      "chamber": 1,
      "start_day": 0,
      "end_day": 10,
      "temperature": 18
    }
  ],
  "events": []
}
```

---

# 🧩 Data Model (Future-Proof)

## Recipe

```json
{
  "id": "uuid",
  "name": "IPA",
  "batch_size_l": 20,

  "fermentation": {
    "steps": [
      { "day_start": 0, "day_end": 5, "temperature": 18 }
    ]
  },

  "ingredients": {
    "malts": [],
    "hops": [],
    "yeasts": []
  }
}
```

---

## 🔑 Design Rules

* Fermentation and ingredients MUST be separated
* Ingredients MUST be stored even if unused
* Units MUST always be explicit

---

# 🔌 API Design

## POST /plan

### Input:

* recipes
* chambers

### Output:

* schedule
* events

---

## POST /recipes/import

### Input:

* Brewfather JSON

### Output:

* parsed recipes

---

# 🔐 Security

* Token-based authentication (JWT or API key)
* All endpoints protected (except health)
* Input validation via Pydantic
* No raw SQL queries

---

# 🔐 GDPR

* Store minimal personal data
* User owns all data
* Data export required
* Data deletion required
* No hidden tracking

---

# 🧩 User Stories

---

## 📦 EPIC: Recipe Management

### Import recipes

**As a user**
I want to import my recipes
So that I don’t need to re-enter them

#### Acceptance Criteria:

* Upload Brewfather JSON
* Recipes parsed correctly
* Missing fermentation handled with defaults
* Invalid input handled gracefully

---

### View recipes

**As a user**
I want to see my recipes
So that I can select them

#### Acceptance Criteria:

* List all recipes
* Show name, yeast, duration
* View full recipe details

---

## ⚙️ EPIC: Planning

### Generate plan

**As a user**
I want a fermentation schedule
So that I know what to brew and when

#### Acceptance Criteria:

* Input: recipes + chambers
* Output: schedule
* No temperature conflicts
* No capacity overflow
* Deterministic output

---

### View schedule

**As a user**
I want to see the schedule
So that I understand the timeline

#### Acceptance Criteria:

* Show chambers and time
* Show batches and temperatures
* Matches backend output

---

### Recalculate

**As a user**
I want to change inputs and regenerate
So that I can explore options

#### Acceptance Criteria:

* Inputs can be changed
* Plan updates correctly
* No stale data

---

## 🧠 EPIC: Advanced Planning

### Temperature profiles

**As a user**
I want temperature steps respected
So that fermentation is correct

#### Acceptance Criteria:

* Multi-step profiles supported
* Conflicts detected

---

### Move fermenters

**As a user**
I want batches to move between chambers
So that I can optimize usage

#### Acceptance Criteria:

* Move events created
* Moves reduce conflicts
* Moves minimized

---

### Optimization

**As a user**
I want the best possible plan
So that I maximize output

#### Acceptance Criteria:

* Multiple plans evaluated
* Scoring used
* Best plan returned

---

## 🔐 EPIC: Security

### API protection

* All endpoints require auth
* Invalid token → 401
* Tokens expire

---

### Input validation

* All inputs validated
* No crashes on bad input
* Safe error messages

---

### Injection protection

* No raw SQL
* Inputs sanitized
* Logs safe

---

## 🔐 EPIC: GDPR

### Data minimization

* Only necessary data stored

---

### Data export

* Export all user data as JSON

---

### Data deletion

* Delete all user data on request
* No leftovers

---

### Transparency

* User can see stored data
* Clear explanation of usage

---

# 🚀 Development Phases

## Phase 1 (MVP)

* Recipe import
* Basic planner
* API
* Simple UI

## Phase 2

* Temperature profiles
* Timeline UI

## Phase 3

* Movement
* Optimization

## Phase 4

* Inventory
* Shopping list

---

# 🔥 Key Differentiator

BrewFlow is not just a planner.

> It is a decision engine that tells the user **what to brew and when**.

---

## ✅ Tips

Spara denna som:

```
docs/product-spec.md
```

---


