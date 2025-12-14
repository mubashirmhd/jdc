import os
from sqlmodel import SQLModel, create_engine, Session

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "clinic.db")

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)

def init_db():
    # import models so tables are registered
    from modules.patient_record import models as pr_models
    from models import User
    SQLModel.metadata.create_all(engine)

def get_session():
    return Session(engine)
