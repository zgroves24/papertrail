import uvicorn

from .api import app  # noqa: F401


def main() -> None:
    uvicorn.run("src.api:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
