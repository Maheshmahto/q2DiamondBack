import re


# def validate_phone_number(phone_number: str) -> str:
#     # Basic phone number validation (adjust regex as needed)
#     phone_regex = r'^[6-9]\d{9}$'
#     if not re.match(phone_regex, phone_number):
#         raise ValueError("Invalid phone number format")
#     return phone_number


import re
from fastapi import HTTPException, status

def validate_phone_number(phone_number: str) -> str:
    """
    Enhanced Indian phone number validation
    """
    if not phone_number or not isinstance(phone_number, str):
        raise ValueError("Phone number is required")
    
    cleaned_phone = phone_number.strip()
    if not cleaned_phone.isdigit():
        raise ValueError("Phone number must contain only digits")

    if len(cleaned_phone) != 10:
        raise ValueError("Phone number must be exactly 10 digits")
    
    if not re.match(r'^[6-9]', cleaned_phone):
        raise ValueError("Phone number must start with 6, 7, 8, or 9")
    
    if not cleaned_phone.isdigit():
        raise ValueError("Phone number must contain only digits")
    
    return cleaned_phone



def validate_email(email: str) -> str:
    """
    Validate email format
    """
    if not email or not isinstance(email, str):
        raise ValueError("Email is required")
    
    # Trim and lowercase
    cleaned_email = email.lower().strip()
    
    # Basic email format validation
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, cleaned_email):
        raise ValueError("Invalid email format. Please check your email.")
    
    return cleaned_email