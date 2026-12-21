
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
# from app.ingestion.parser import LayoutParser


@asynccontextmanager
async def lifespan(app: FastAPI):

   
    app.state.parser = None

    try:
        print("Initializing Docling parser...")

      #  app.state.parser = LayoutParser()

        print("Docling parser initialized successfully")

        yield

    finally:
        # Application shutdown
        app.state.parser = None

        print("RAG API shutting down...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

#app.add_middleware(
 #   CORSMiddleware,
  #  allow_origins=[settings.FRONTEND_URL],
   # allow_credentials=True,
    # allow_headers=["Authorization", "Content-Type"],
#)

app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to RAG Chatbot API",
        "version": settings.VERSION
    }
