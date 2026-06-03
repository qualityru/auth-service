from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from api.routes import api_router
from infrastructure.db.database import Base, engine
from infrastructure.db.init_data import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    await seed_database()
    yield


app = FastAPI(lifespan=lifespan)

api_app = FastAPI(title="Auth Service")
api_app.include_router(api_router)
app.mount("/api", api_app)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
