# Bitespeed Identity Reconciliation API

This repository contains the backend service for FluxKart's identity reconciliation platform, powered by Bitespeed.
The API correlates customer identities across various purchases with differing contact information, grouping them into unified primary and secondary contacts.

## Tech Stack
- **Framework**: FastAPI (Python)
- **Database**: SQLite (local development)
- **ORM**: SQLAlchemy

## Setup and Installation

1. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the development server:
   ```bash
   uvicorn main:app --reload
   ```

## Running Tests

Run the following command to execute the test suite:
```bash
pytest test_api.py -v
```

## API Specification

**Endpoint**: `POST /identify`

**Request Body**:
```json
{
  "email": "mcfly@hillvalley.edu",
  "phoneNumber": "123456"
}
```

**Response Body**:
```json
{
  "contact": {
    "primaryContatctId": 1,
    "emails": ["lorraine@hillvalley.edu", "mcfly@hillvalley.edu"],
    "phoneNumbers": ["123456"],
    "secondaryContactIds": [23]
  }
}
```
