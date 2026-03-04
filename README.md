# House Price Prediction API

Predict California median house prices using a Linear Regression model. The project is built with **FastAPI**, **Docker**, and **PostgreSQL**.

## Features

- **Train a Model**: Train a Scikit-Learn Linear Regression model on the California Housing dataset.
- **FastAPI Backend**: Serve predictions using a REST API.
- **PostgreSQL Database**: Persist all prediction requests and results to a database.
- **Dockerized**: Easily spin up the API and the Database using Docker Compose.

## Project Structure

- `app/`: Contains the FastAPI application (routers, services, database models).
- `docker/`: Contains the `Dockerfile` and `docker-compose.yml` for containerization.
- `train_model.py`: Script to train the ML model and save it as `app/model.pkl`.
- `requirements.txt`: Python dependencies.

## Setup Instructions

1. **Train the Model**
   Before running the API, you must train the model so that `app/model.pkl` is generated.
   ```bash
   pip install -r requirements.txt
   python train_model.py
   ```

2. **Run with Docker Compose**
   Start the Postgres database and the FastAPI server. Note that `docker-compose.yml` expects the `.env` file to be in the parent directory.
   ```bash
   cd docker
   docker-compose up -d
   ```

## API Endpoints

The API runs on `http://localhost:8000`. You can also view the interactive Swagger documentation at `http://localhost:8000/docs`.

### 1. `GET /health`
Simple liveness / readiness probe.

### 2. `POST /predict`
Accept a text string of comma-separated house features (8 total), predict the median house price (in $100k), and persist the result in PostgreSQL.

**Features in expected order:**  
`MedInc, HouseAge, AveRooms, AveBedrms, Population, AveOccup, Latitude, Longitude`

**Example Request payload:**
```json
{
  "text": "8.3252, 41.0, 6.984126, 1.023809, 322.0, 2.555555, 37.88, -122.23"
}
```

### 3. `GET /predictions`
Returns a list of all saved predictions from the database.
