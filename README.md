# Shipping Box Packing API

## 1. Project Overview

The Shipping Box Packing API is a Python-based REST API built using FastAPI. It calculates the number of shipping boxes required to pack a given list of packages using a predefined box catalogue.

The application considers:
- Package dimensions (width, height, and length).
- Package weight.
- Available box dimensions.
- Maximum weight capacity of each box.
- Package rotation to improve packing possibilities.
- Whether multiple packages can safely fit inside the same box.

The API returns the total number of boxes required.

## 2. Technologies Used

- Python 3.11
- FastAPI
- Pydantic
- Uvicorn
- Pytest
- HTTPX

## 3. Available Box Catalogue

The application uses the following predefined shipping boxes:

| Box | Width | Height | Length | Maximum Weight |
|---|---:|---:|---:|---:|
| Box A | 150 | 150 | 150 | 1000 |
| Box B | 100 | 200 | 100 | 1000 |
| Box C | 300 | 400 | 300 | 3000 |

Dimensions and weights use the same units as the input package data.

## 4. Project Structure

```text
shipping-box-packing/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── box_catalog.py
│   └── packing.py
│
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   └── test_packing.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

### File Description

- `main.py` – Defines the FastAPI application and API endpoints.
- `models.py` – Defines and validates package input using Pydantic.
- `box_catalog.py` – Contains the predefined shipping box configurations.
- `packing.py` – Implements the package placement and box selection algorithm.
- `test_api.py` – Contains API-level tests.
- `test_packing.py` – Contains unit tests for the packing logic.

## 5. Installation and Setup

### Prerequisites

- Python 3.11 or later
- pip

### Step 1: Clone the repository

```bash
git clone https://github.com/padmavathigunti/shipping-box-packing.git
cd shipping-box-packing
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Activate the virtual environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

## 6. Run the Application

Start the FastAPI application using:

```bash
uvicorn app.main:app --reload
```

The application will run at:

```text
http://127.0.0.1:8000
```

### API Documentation

FastAPI provides interactive Swagger documentation at:

```text
http://127.0.0.1:8000/docs
```

You can use Swagger UI to test the API.

## 7. API Endpoint

### Calculate Required Shipping Boxes

**Endpoint:**

```http
POST /api/v1/packing/calculate
```

**Request Content-Type:**

```text
application/json
```

### Sample Request

```json
[
  {
    "id": 1,
    "width": 100,
    "height": 100,
    "length": 100,
    "weight": 100
  },
  {
    "id": 2,
    "width": 100,
    "height": 100,
    "length": 100,
    "weight": 100
  }
]
```

### Successful Response

```json
{
  "total_boxes": 1
}
```

The two packages can fit inside one available shipping box.

### Empty Input

Request:

```json
[]
```

Response:

```json
{
  "total_boxes": 0
}
```

### Invalid Package Example

If a package exceeds the dimensions or weight capacity of every available box, the API returns HTTP 422 with a descriptive error message.

Invalid input fields are also rejected through Pydantic validation.

## 8. Packing Algorithm

The application uses a heuristic-based three-dimensional packing approach.

The algorithm follows these steps:

1. Sort packages by descending volume and weight.
2. Try placing each package into an already opened box.
3. If it cannot fit, simulate packing the pending packages into each available box type.
4. Check all unique axis-aligned package orientations.
5. Check box boundaries to ensure packages do not exceed box dimensions.
6. Check package positions to prevent overlapping.
7. Check the remaining weight capacity of each box.
8. Select the candidate box that accommodates the most pending packages. If candidates accommodate the same number, prefer the smaller box.
9. Continue until all packages are packed or an unpackable package is found.

### Package Rotation

Packages can be rotated along their three axes.

The algorithm considers unique permutations of the package's width, height, and length to find a valid orientation.

### Collision Detection

The application uses three-dimensional bounding-box checks to ensure that two packages do not overlap.

Packages may touch each other at their boundaries.

### Weight Validation

The total weight of packages placed inside a box must not exceed that box's maximum weight capacity.

## 9. Input Validation and Error Handling

The API validates the following conditions:

- Package ID must be a positive integer.
- Package dimensions must be greater than zero.
- Package weight must be zero or greater.
- Package IDs must be unique within a request.
- Required fields must be provided.
- Unexpected additional fields are rejected.
- Invalid dimensions, weights, or unpackable packages return HTTP 422.

An empty package list is treated as a valid request and returns zero boxes.

## 10. Running Tests

Run the complete test suite from the project root:

```bash
python -m pytest -v
```

The tests cover:

- Empty package lists.
- Single-package packing.
- Multiple packages sharing one box.
- Package rotation.
- Box dimension constraints.
- Maximum weight constraints.
- Unpackable packages.
- Package overlap detection.
- Boundary-touching packages.
- API input validation.
- Duplicate package IDs.
- Missing and unexpected fields.

### Test Results

Current local test result:

```text
21 passed
```
