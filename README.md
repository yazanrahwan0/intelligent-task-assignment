
# Intelligent Task Assignment (ML + FastAPI + MongoDB + Streamlit)

AI-powered solution for automated data processing and decision-making.

## What’s inside
- **Machine Learning**: scikit-learn model for task priority classification.
- **API**: FastAPI service with `/predict`, `/train`, `/tasks` (CRUD + iterative queries), `/health`, `/metrics`.
- **Storage**: MongoDB for tasks, predictions, logs.
- **Validation**: Pydantic (request), Pandera (dataframe validation) for training data.
- **Monitoring**: Prometheus metrics + basic request logging to MongoDB.
- **Dashboard**: Streamlit app to upload data, trigger training, make predictions, and monitor metrics.
- **Docker**: One-command spin-up with `docker compose up --build`.

## Quickstart (Docker)
1. Make sure Docker Desktop is running.
2. In a terminal:  
   ```bash
   docker compose up --build
   ```
3. Services:
   - FastAPI: http://localhost:8000/docs
   - Streamlit Dashboard: http://localhost:8501
   - Prometheus metrics endpoint (from API): http://localhost:8000/metrics
   - MongoDB: mongodb://mongo:27017 (internal), or localhost:27017 (host)
4. Seed sample data (optional):
   ```bash
   docker exec -it api python -m app.seed
   ```

## Local (without Docker)
- Create and activate a virtualenv, then install:
  ```bash
  pip install -r backend/requirements.txt
  pip install -r dashboard/requirements.txt
  ```
- Start MongoDB locally, then:
  ```bash
  export MONGODB_URI="mongodb://localhost:27017"
  uvicorn app.main:app --reload --port 8000 --app-dir backend
  streamlit run dashboard/streamlit_app.py
  ```

## Project structure
```
backend/
  app/
    main.py           # FastAPI entrypoint + endpoints
    db.py             # Mongo client + collections
    schemas.py        # Pydantic models
    validation.py     # Pandera schema for training data
    monitoring.py     # Prometheus metrics and Mongo logging
    model.py          # Train/load/predict utilities
    seed.py           # Seed sample tasks into Mongo
    __init__.py
  Dockerfile
  requirements.txt
dashboard/
  streamlit_app.py
  Dockerfile
  requirements.txt
data/
  sample_tasks.csv
docker-compose.yml

```

## Iterative queries
The `/tasks/query` endpoint supports **filters + pagination** (`page`, `page_size`) so clients (like the dashboard) can iteratively refine/scroll through results without overfetching.

## Monitoring
The API exports Prometheus counters and histograms at `/metrics`. Basic request logs and model events are also written to the `logs` collection in MongoDB.

## Technologies
Python, Scikit-learn, Pandas, MongoDB, FastAPI, Streamlit, Docker, Git.
