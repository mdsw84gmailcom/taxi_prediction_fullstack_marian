# Taxi Prediction - Fullstack Application

This project is a fullstack application that predicts taxi trip prices using a machine learning model. The system is split into a backend API and a frontend UI that communicate via HTTP.

The user enters an origin and a destination (A -> B) within Sweden, and the application:
- Calculates the route
- Displays the route on an interactive map 
- Automatically derives distance and duration
- Predicts the taxi price using a machine learning model

---

## Features

- Route calculation based on origin and destination
- Interactive map visualization of the route
- Automatic distance and duration extraction
- Taxi price prediction via machine learning
- User-friendly error handling
- Minimal user input (only A -> B required)

---

## Structure Overview

- *Frontend* : Streamlit
- *Backend* : FastAPI
- *API communication*: REST (Json)
- *Mapping* : Folium + encoded polyline
- *Machine Learning* : Model trained offline and served via the backend

---

## Application Flow

1. The user enters an origin and destination
2. The frontend sends a request to the backend "/route" endpoint
3. The backend returns:
    - Encoded polyline
    - Distance (km)
    - Duration (minutes)
4. The frontend renders the route on a map 
5. Distance and duration are sent to the "/predict" endpoint
6. The backend returns a predicted taxi price
7. The result is displayed to the user

---

## Setup Instruction

This project uses *uv* for environment and dependency management.
Start the project (if not already done)
- uv init 
- uv add "package1, package2, ..."

Backend will be avaible at:
- http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs

Frontend will be avaible at:
- http://localhost:8501/

## Screenshots

### Main UI 

![Main UI](docs/images/main.png)
![Resultat](docs/images/resultat.png)
![Advanced](docs/images/advanced.png)

