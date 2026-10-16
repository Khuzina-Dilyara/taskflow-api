import os

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg://taskflow:taskflow@localhost:5432/taskflow",
)

API_TITLE = "TaskFlow API"
API_VERSION = "1.0.0"
