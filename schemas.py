from pydantic import BaseModel, Field
from typing import Optional, List, Any

class IdentifyRequest(BaseModel):
    email: Optional[str] = None
    phoneNumber: Optional[Any] = None # can come as int or string, we will convert to string in logic

class ContactResponse(BaseModel):
    primaryContatctId: int
    emails: List[str]
    phoneNumbers: List[str]
    secondaryContactIds: List[int]

class IdentifyResponse(BaseModel):
    contact: ContactResponse
