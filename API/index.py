"""Entry point for both the FastAPI POST API and interactive CLI testing."""

import os
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from Dictionaries.MainDictionary import (
    getArithmeticsData,
    getFinanceNewsData,
    getGeneralNewsData,
    getLanguageData,
    getLocationsData,
    getPoliticalNewsData,
    getResponse,
    getSportsNewsData,
    getTouristData,
    getWeatherData,
)


def process_input(user_input: str, client_ip: str | None = None) -> str:
    """Send input to MainDictionary.getResponse and return the formed sentence."""
    return getResponse(user_input, client_ip=client_ip)


def _extract_client_ip(request) -> str | None:
    """Extract caller IP from proxy headers or socket address."""
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        first_ip = forwarded.split(",")[0].strip()
        if first_ip:
            return first_ip
    real_ip = request.headers.get("x-real-ip", "").strip()
    if real_ip:
        return real_ip
    return request.client.host if request.client else None


def create_app():
    """Build and return the FastAPI application instance."""
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.middleware.cors import CORSMiddleware
    from pydantic import BaseModel, Field

    class AskRequest(BaseModel):
        message: str = Field(
            ...,
            min_length=1,
            description="English text, dictionary query, or arithmetic expression.",
            examples=["what is 12 * 8"],
        )

    class AskResponse(BaseModel):
        input: str
        response: str

    api = FastAPI(
        title="PythonAPI Dictionary Service",
        description="English language and arithmetic assistant powered by MainDictionary.",
        version="1.0.0",
    )

    raw_origins = os.getenv("ALLOWED_ORIGINS", "*").strip()
    allowed_origins = (
        ["*"]
        if raw_origins == "*"
        else [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
    )

    api.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=raw_origins != "*",
        allow_methods=["POST", "OPTIONS"],
        allow_headers=["*"],
    )

    @api.post("/ask", response_model=AskResponse)
    def ask(payload: AskRequest, request: Request) -> AskResponse:
        """Process user input through MainDictionary and return the response."""
        message = payload.message.strip()
        if not message:
            raise HTTPException(status_code=400, detail="message must not be empty.")
        client_ip = _extract_client_ip(request)
        return AskResponse(
            input=message,
            response=process_input(message, client_ip=client_ip),
        )

    return api


try:
    app = create_app()
except ImportError:
    app = None


def main() -> None:
    """Run an interactive prompt sending user input to MainDictionary."""
    print("English & Arithmetic Dictionary Assistant (type 'exit' or 'quit' to stop)")
    while True:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print(f"\nBot: {process_input('bye')}")
            break

        response = process_input(user_input)
        print(f"Bot: {response}")

        if user_input.strip().lower() in {"exit", "quit", "bye", "goodbye"}:
            break


if __name__ == "__main__":
    main()
