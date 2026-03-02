import os
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
os.environ["NO_ALBUMENTATIONS_UPDATE"] = "1"

from fastapi import FastAPI
from contextlib import asynccontextmanager
from starlette.middleware.cors import CORSMiddleware

from core import config
from routes import total_router
from services.neo4j.neo4j_service import neo4j_service

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Checking Neo4j connection...")
    try:
        result = neo4j_service.test_connection()
        print(f"Neo4j connected successfully: {result}")
    except Exception as e:
        print("Neo4j connection failed!")
        print(e)
        raise e

    yield

    print("Closing Neo4j connection...")
    neo4j_service.close()

def get_application() -> FastAPI:
    application = FastAPI(lifespan=lifespan)
    application.add_middleware(
        CORSMiddleware,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    application.include_router(total_router)
    return application


app = get_application()
