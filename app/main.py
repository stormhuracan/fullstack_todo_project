from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.todos import todos_router
from app.api.auth import auth_router
from app.core.lifespan import lifespan

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(router=todos_router, tags=["TODOS"])
app.include_router(router=auth_router, tags=["AUTH"])
