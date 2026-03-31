# 🍺 BrewFlow – Product Specification & User Stories

## 🧠 Overview

BrewFlow is a fermentation planning and optimization tool for homebrewers.

The system helps users:
- Import brewing recipes (e.g. from Brewfather)
- Plan fermentation across multiple chambers
- Optimize brewing schedules based on temperature constraints
- (Future) Manage inventory and generate shopping lists

### 🎯 Core Value

Instead of manually planning fermentation, BrewFlow:
> Automatically generates an optimal brewing and fermentation plan based on user constraints.

---

## 🏗️ System Components

- **Backend (FastAPI)**
  - Recipe handling
  - Planning engine
  - API endpoints

- **Planner Engine**
  - Core scheduling logic
  - Handles temperature constraints
  - (Future) optimization with movement

- **Frontend**
  - Input configuration
  - Visualization (timeline / Gantt)

- **Data Storage**
  - Recipes
  - Plans
  - (Future) Inventory

---

## 🧩 EPIC: Recipe Management

---

### 🧾 User Story: Import recipes from Brewfather

**As a user**  
I want to import my recipes from Brewfather  
So that I can use my existing data without re-entering it  

#### Acceptance Criteria:
- User can upload a Brewfather JSON export
- System parses and stores:
  - recipe name
  - batch size
  - fermentation profile
  - ingredients
- If fermentation profile is missing:
  - system applies a default profile
- Invalid files return a clear error message
- No data is lost during import

---

### 📖 User Story: View recipes

**As a user**  
I want to see a list of my recipes  
So that I can select which ones to plan  

#### Acceptance Criteria:
- User can see all imported recipes
- Each recipe shows:
  - name
  - yeast
  - estimated fermentation time
- User can open a recipe and see full details
- Response time < 500ms for up to 100 recipes

---

## ⚙️ EPIC: Fermentation Planning (MVP)

---

### 🧠 User Story: Generate fermentation plan

**As a user**  
I want the system to generate a fermentation schedule  
So that I know when to brew and where to place my batches  

#### Acceptance Criteria:
- User provides:
  - selected recipes
  - number of chambers
  - capacity per chamber
- System returns:
  - start day per batch
  - assigned chamber
  - fermentation duration
- No chamber exceeds capacity
- No temperature conflicts within a chamber
- Plan is deterministic (same input → same output)

---

### 📅 User Story: View schedule

**As a user**  
I want to see my fermentation schedule  
So that I understand my brewing timeline  

#### Acceptance Criteria:
- Schedule shows:
  - timeline (days)
  - chambers
  - batches
- Each batch shows:
  - recipe name
  - temperature
- Data matches backend output exactly
- UI updates within 1 second after generating plan

---

### 🔁 User Story: Recalculate plan

**As a user**  
I want to adjust inputs and regenerate the plan  
So that I can explore different scenarios  

#### Acceptance Criteria:
- User can change:
  - number of chambers
  - selected recipes
- New plan replaces old one
- No stale data remains
- System responds within 2 seconds

---

## 🧠 EPIC: Advanced Planning

---

### 🌡️ User Story: Handle temperature profiles

**As a user**  
I want the system to respect temperature changes over time  
So that my fermentation is accurate  

#### Acceptance Criteria:
- System supports multi-step temperature profiles
- Temperature conflicts are detected per day
- Planner either:
  - avoids conflict, OR
  - clearly reports it
- Cold crash is treated as a temperature step

---

### 🔀 User Story: Move fermenters between chambers

**As a user**  
I want the system to move batches between chambers  
So that I can optimize chamber usage  

#### Acceptance Criteria:
- Planner can create move events
- Move includes:
  - day
  - from chamber
  - to chamber
- Moves reduce temperature conflicts or increase throughput
- Moves are minimized unless necessary

---

### 🎯 User Story: Optimize plan

**As a user**  
I want the system to suggest the best plan  
So that I maximize output with minimal effort  

#### Acceptance Criteria:
- System evaluates multiple candidate schedules
- Uses scoring:
  - maximize number of batches
  - minimize moves
- Returns best scoring plan
- Score is included in response

---

## 🔐 EPIC: Security

---

### 🔑 User Story: Secure API access

**As a system owner**  
I want API endpoints to be protected  
So that unauthorized users cannot access data  

#### Acceptance Criteria:
- All endpoints require authentication (except health check)
- Uses token-based authentication (JWT or API key)
- Invalid tokens return HTTP 401
- Tokens expire

---

### 🛡️ User Story: Input validation

**As a system owner**  
I want all inputs validated  
So that malicious or broken data does not affect the system  

#### Acceptance Criteria:
- All API inputs validated via schema (Pydantic)
- Reject:
  - missing required fields
  - invalid types
- No unhandled exceptions from bad input
- Error messages do not expose internal details

---

### 🚫 User Story: Prevent injection attacks

**As a system owner**  
I want to prevent injection attacks  
So that the system is secure  

#### Acceptance Criteria:
- No raw SQL queries (use ORM only)
- All user input sanitized
- Logs do not expose unsafe raw input
- Security scan (e.g. Bandit) has no critical findings

---

## 🔐 EPIC: GDPR & Privacy

---

### 👤 User Story: Store minimal personal data

**As a user**  
I want my personal data minimized  
So that my privacy is protected  

#### Acceptance Criteria:
- System only stores necessary user data
- No unnecessary personal identifiers stored
- No tracking without purpose

---

### 📦 User Story: Data export

**As a user**  
I want to export my data  
So that I retain control over it  

#### Acceptance Criteria:
- User can export:
  - recipes
  - plans
- Export format: JSON
- Export includes all user-owned data

---

### ❌ User Story: Delete account and data

**As a user**  
I want to delete my account  
So that my data is removed from the system  

#### Acceptance Criteria:
- User can request deletion
- All user data is deleted
- No orphaned data remains
- Deletion is irreversible

---

### 🔍 User Story: Data transparency

**As a user**  
I want to know what data is stored  
So that I understand how my data is used  

#### Acceptance Criteria:
- User can view stored data
- Clear explanation of:
  - what is stored
  - why
- No hidden data collection

---

## 🤖 Future Feature (Not MVP)

---

### 🤖 User Story: Suggest next brew

**As a user**  
I want the system to suggest what to brew next  
So that I optimize my fermentation setup  

#### Acceptance Criteria:
- Based on current plan
- Suggests 1–3 recipes
- Provides reasoning (e.g. "fits temperature window")

---

## 🚀 MVP Scope Summary

### Included:
- Recipe import
- Basic planning
- Schedule visualization
- Input validation

### Excluded (for now):
- Inventory management
- Shopping list
- Advanced optimization
- AI suggestions

---

## 🧭 Design Principles

- Backend contains all logic
- Frontend is only for visualization
- Planner must be deterministic
- System must be extensible (inventory later)

---

## 🔥 Key Differentiator

BrewFlow is not just a planner.

> It is a decision engine that tells the user **what to brew and when**.
