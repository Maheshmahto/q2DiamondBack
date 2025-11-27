from db.session import engine
from db.session import Base
from fastapi import FastAPI
from api.endpoints.user_contact import router as contact_router
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(contact_router, prefix="/api", tags=["Contact Router"])