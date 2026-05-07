from fastapi import FastAPI

from app.routers.chat_router import router as chat_router
from app.routers.health_router import router as health_router
from app.routers.location_router import router as location_router
from app.routers.regulation_router import router as regulation_router
from app.routers.weather_router import router as weather_router

app = FastAPI(title="Ontario Fishing Assistant Backend", version="0.1.0")

app.include_router(health_router)
app.include_router(location_router)
app.include_router(weather_router)
app.include_router(chat_router)
app.include_router(regulation_router)
