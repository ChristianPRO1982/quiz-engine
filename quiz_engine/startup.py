"""Run container startup checks before launching Uvicorn workers."""

import asyncio
import json
import logging
import os
import tempfile
from pathlib import Path


async def prepare(app) -> dict:
    """Finish the startup transaction before allowing workers to start."""
    async with app.router.lifespan_context(app):
        return app.state.preparation_registry.worker_manifest()


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    if os.getenv("QUIZ_ENGINE_STARTUP_MANIFEST"):
        raise RuntimeError("The startup manifest must be created by this container.")
    if not (os.getenv("DB_PASSWORD_FILE") or os.getenv("DB_PASSWORD_FILE_HOST")):
        raise RuntimeError("A PostgreSQL secret is required for container startup.")

    # Import after checking the environment: the module creates the application.
    from quiz_engine.app import app

    manifest = asyncio.run(prepare(app))
    fd, filename = tempfile.mkstemp(prefix="quiz-engine-startup-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(manifest, file)
        environment = os.environ.copy()
        environment["QUIZ_ENGINE_STARTUP_MANIFEST"] = filename
        os.execvpe(
            "uvicorn",
            [
                "uvicorn",
                "quiz_engine.app:app",
                "--host",
                "0.0.0.0",
                "--proxy-headers",
            ],
            environment,
        )
    finally:
        Path(filename).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
