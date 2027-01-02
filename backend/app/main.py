from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from core.config import CORS_ORIGINS,SECRET_KEY, COOKIE_SECURE, COOKIE_SAMESITE
from db.database import engine

from routes.auth import router as auth_router
from routes.workspaces import router as workspaces_router
from routes.datasets import router as datasets_router
from routes.notebook import router as notebook_router

from starlette.middleware.sessions import SessionMiddleware

from db.base import Base
from models import user, workspace, dataset, notebook  # noqa: F401


Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    https_only=COOKIE_SECURE,
    same_site=COOKIE_SAMESITE,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(workspaces_router)
app.include_router(datasets_router)
app.include_router(notebook_router)
