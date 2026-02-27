from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
import models
import schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.post("/identify", response_model=schemas.IdentifyResponse)
def identify_contact(request: schemas.IdentifyRequest, db: Session = Depends(get_db)):
    req_email = request.email if request.email else None
    req_phone = str(request.phoneNumber) if request.phoneNumber is not None else None

    if not req_email and not req_phone:
        raise HTTPException(status_code=400, detail="Either email or phoneNumber must be provided")

    conditions = []
    if req_email:
        conditions.append(models.Contact.email == req_email)
    if req_phone:
        conditions.append(models.Contact.phoneNumber == req_phone)

    matched_contacts = db.query(models.Contact).filter(or_(*conditions)).all()

    if not matched_contacts:
        # Create a new primary contact
        new_contact = models.Contact(
            email=req_email,
            phoneNumber=req_phone,
            linkPrecedence="primary"
        )
        db.add(new_contact)
        db.commit()
        db.refresh(new_contact)
        return {
            "contact": {
                "primaryContatctId": new_contact.id,
                "emails": [new_contact.email] if new_contact.email else [],
                "phoneNumbers": [new_contact.phoneNumber] if new_contact.phoneNumber else [],
                "secondaryContactIds": []
            }
        }

    # Trace to primary contacts
    primary_ids = set()
    for contact in matched_contacts:
        if contact.linkedId is not None:
            primary_ids.add(contact.linkedId)
        else:
            primary_ids.add(contact.id)

    # Fetch entire cluster
    all_contacts = db.query(models.Contact).filter(
        (models.Contact.id.in_(primary_ids)) |
        (models.Contact.linkedId.in_(primary_ids))
    ).all()

    # Sort to find the oldest primary
    all_contacts.sort(key=lambda c: c.createdAt)
    oldest_primary = all_contacts[0]

    # Check for new information
    emails_in_db = set(c.email for c in all_contacts if c.email)
    phones_in_db = set(c.phoneNumber for c in all_contacts if c.phoneNumber)

    is_new = False
    if req_email and req_email not in emails_in_db:
        is_new = True
    if req_phone and req_phone not in phones_in_db:
        is_new = True

    # Consolidate references to the oldest primary
    for contact in all_contacts[1:]:
        if contact.linkedId != oldest_primary.id or contact.linkPrecedence != "secondary":
            contact.linkedId = oldest_primary.id
            contact.linkPrecedence = "secondary"
    db.commit()

    # Create new secondary if needed
    if is_new:
        new_contact = models.Contact(
            email=req_email,
            phoneNumber=req_phone,
            linkedId=oldest_primary.id,
            linkPrecedence="secondary"
        )
        db.add(new_contact)
        db.commit()
        db.refresh(new_contact)
        all_contacts.append(new_contact)

    # Format response
    emails = []
    phone_numbers = []
    secondary_ids = []

    if oldest_primary.email:
        emails.append(oldest_primary.email)
    if oldest_primary.phoneNumber:
        phone_numbers.append(oldest_primary.phoneNumber)

    for c in all_contacts[1:]:
        secondary_ids.append(c.id)
        if c.email and c.email not in emails:
            emails.append(c.email)
        if c.phoneNumber and c.phoneNumber not in phone_numbers:
            phone_numbers.append(c.phoneNumber)

    return {
        "contact": {
            "primaryContatctId": oldest_primary.id,
            "emails": emails,
            "phoneNumbers": phone_numbers,
            "secondaryContactIds": secondary_ids
        }
    }
