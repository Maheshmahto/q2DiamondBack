from fastapi import BackgroundTasks
from configparser import ConfigParser
from fastapi import APIRouter, Depends, HTTPException, status
from pymysql import IntegrityError
from sqlalchemy.orm import Session
from api.models.contact_model import UserContact
from api.schemas.contact_schema import UserContactCreate, UserContactResponse
from db.session import SessionLocal, get_db
from validators import validate_email, validate_phone_number
from mail_config import get_email_template, send_email

config = ConfigParser()
config.read("settings.config")

router = APIRouter()

@router.post("/user-contact/", response_model=UserContactResponse)
def create_user_contact(
    contact: UserContactCreate, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    try:
        validated_phone = validate_phone_number(contact.phone_number)
        validated_email = validate_email(contact.email)
        existing_email = db.query(UserContact).filter(
            UserContact.email.ilike(validated_email)  
        ).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This email address is already registered. Please use a different email."
            )
    
        existing_phone = db.query(UserContact).filter(
            UserContact.phone_number == validated_phone  # Use validated phone
        ).first()
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This phone number is already registered. Please use a different number."
            )
            
        
        db_contact = UserContact(
            name=contact.name.strip(),  
            email=validated_email,     
            phone_number=validated_phone, 
            message=contact.message.strip() if contact.message else None
        )
        
        db.add(db_contact)
        db.commit()
        db.refresh(db_contact)

        subject = get_email_template("CONTACT_FORM_SUBJECT")
        body = get_email_template("CONTACT_FORM_BODY", {
            "name": contact.name,
            "email": validated_email,
            "phone_number": validated_phone,
            "message": contact.message or "No message provided."
        })

        admin_email = config.get("EMAIL_TEMPLATES", "ADMIN_EMAIL", fallback="bhagatdoraemon@gmail.com")
        background_tasks.add_task(send_email, subject, admin_email, body)

        return db_contact
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="This email or phone number is already registered. Please use different credentials."
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="An unexpected error occurred. Please try again later."
        )


@router.get("/user-contact/", response_model=list[UserContactResponse])
def get_all_user_contacts(db: Session = Depends(get_db)):
    contacts = db.query(UserContact).all()
    return contacts