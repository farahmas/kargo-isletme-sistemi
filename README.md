# Kargo Business System — Cargo Load & Route Planning (Kocaeli → KOU Umuttepe)

**Team:** Farahnozkhon Dilovarovna Masumova & Hayrunisa Korkulu

A full-stack web application that manages cargo requests from Kocaeli district stations and performs vehicle loading + route planning to Kocaeli University (Umuttepe). The system supports Admin and User panels, JWT authentication, and map-based route visualization.

📄 Full documentation (PDF): **README.pdf**  
📄 Project report: **220201142_230201074.pdf**

---

## Features

### User Panel

- Create cargo requests (station, date, weight, count)
- Cancel requests before planning
- View **only** the assigned vehicle route (privacy protected)

### Admin Panel

- Manage stations (CRUD)
- Run planning for a selected day
- View all vehicle routes and cost summaries
- Re-run planning (each run stored as a separate “run”)

---

## Tech Stack

**Backend**

- Django + Django REST Framework
- JWT authentication (SimpleJWT)
- Modular apps: `stations`, `cargo`, `planning`, `routing`, `accounts`

**Frontend**

- React + Vite (SPA)
- Axios + React Router
- Leaflet map visualization

**Routing**

- Real road network routing using OpenStreetMap graph (`kocaeli_drive.graphml`)
- Shortest path with NetworkX (Dijkstra)
- Route segments stored as GeoJSON and rendered on Leaflet

---

## Planning Logic (Summary)

Modes:

- **FIXED:** 3 vehicles (500 / 750 / 1000 kg). If capacity is not enough → some cargos rejected.
- **UNLIMITED:** Adds rental vehicles when needed (500 kg each, fixed cost = 200 units).

Heuristic approach:

- Greedy cargo assignment to the best vehicle using estimated incremental cost
- Stop ordering using Nearest Neighbor heuristic
- Real route distance and geometry computed using shortest-path on the OSM graph

---

## How to Run (Development)

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
