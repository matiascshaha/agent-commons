"""Starts the app and connects each feature's routes."""

from fastapi import FastAPI

from chat import routes as chat_routes

app = FastAPI()
app.include_router(chat_routes.router)
