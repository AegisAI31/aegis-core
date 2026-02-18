"""Main FastAPI application."""

import logging
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from src.api.trust_controller import router as trust_router
from src.middlewares.error_handler import (
    validation_exception_handler,
    generic_exception_handler
)


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

app = FastAPI(
    title="AegisAI Trust API",
    description="Five-Pillar Trust Evaluation Engine",
    version="0.1.0"
)

# Register exception handlers
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# Register routers
app.include_router(trust_router)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
