
from fastapi import FastAPI, HTTPException

from app.models import Package
from app.packing import pack_packages


app = FastAPI(
    title="Shipping Box Packing API",
    description="Calculate the number of shipping boxes required for packages.",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "message": "Shipping Box Packing API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/api/v1/packing/calculate")
def calculate_packing(packages: list[Package]):
    """
    Accept a list of packages and calculate the required boxes.
    """

    # Check that package IDs are unique.
    package_ids = [package.id for package in packages]

    if len(package_ids) != len(set(package_ids)):
        raise HTTPException(
            status_code=422,
            detail="Package IDs must be unique.",
        )

    try:
        total_boxes = pack_packages(packages)

        return {
            "total_boxes": total_boxes
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc
