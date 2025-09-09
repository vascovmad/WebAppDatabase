# Updated main.py (Backend)
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from fastapi.responses import FileResponse
from sqlmodel import SQLModel, Field, Session, create_engine, select
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional, List
from enum import Enum
import os
from uuid import uuid4

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database
sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"
engine = create_engine(sqlite_url, echo=True)

# Upload directory
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Models
class Role(str, Enum):
    admin = "admin"
    designer = "designer"
    user = "user"

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str
    email: str
    hashed_password: str
    role: Role = Role.user

class Item(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: str
    quantity: int
    cad_file: str
    cam_file: str

# Auth helpers
SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def get_user_by_username(session: Session, username: str) -> Optional[User]:
    statement = select(User).where(User.username == username)
    return session.exec(statement).first()

def authenticate_user(session: Session, username: str, password: str):
    user = get_user_by_username(session, username)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        with Session(engine) as session:
            user = get_user_by_username(session, username)
            if not user:
                raise HTTPException(status_code=401, detail="User not found")
            return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# DB setup
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)
    create_dummy_user()

def create_dummy_user():
    with Session(engine) as session:
        user = session.exec(select(User)).first()
        if not user:
            dummy_user = User(
                username="admin",
                email="admin@example.com",
                hashed_password=get_password_hash("password123"),
                role=Role.admin
            )
            session.add(dummy_user)
            session.commit()

# Routes
@app.get("/")
def read_root():
    return {"message": "Backend is working!"}

@app.post("/token")
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    with Session(engine) as session:
        user = authenticate_user(session, form_data.username, form_data.password)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(data={"sub": user.username, "role": user.role}, expires_delta=access_token_expires)
        return {"access_token": access_token, "token_type": "bearer"}

@app.post("/items/", response_model=Item)
def create_item(
    name: str = Form(...),
    description: str = Form(...),
    quantity: int = Form(...),
    cad_file: UploadFile = File(...),
    cam_file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [Role.admin, Role.designer]:
        raise HTTPException(status_code=403, detail="Not authorized")

    def save_upload(file: UploadFile):
        filename = f"{uuid4()}_{file.filename}"
        path = os.path.join(UPLOAD_DIR, filename)
        with open(path, "wb") as buffer:
            buffer.write(file.file.read())
        return filename

    cad_filename = save_upload(cad_file)
    cam_filename = save_upload(cam_file)

    item = Item(name=name, description=description, quantity=quantity, cad_file=cad_filename, cam_file=cam_filename)

    with Session(engine) as session:
        session.add(item)
        session.commit()
        session.refresh(item)
        return item

@app.get("/items/", response_model=List[Item])
def read_items(current_user: User = Depends(get_current_user)):
    with Session(engine) as session:
        return session.exec(select(Item)).all()

@app.get("/items/{item_id}", response_model=Item)
def read_item(item_id: int):
    with Session(engine) as session:
        item = session.get(Item, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        return item

@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, updated_item: Item, current_user: User = Depends(get_current_user)):
    if current_user.role not in [Role.admin, Role.designer]:
        raise HTTPException(status_code=403, detail="Not authorized")

    with Session(engine) as session:
        item = session.get(Item, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        item.name = updated_item.name
        item.description = updated_item.description
        item.quantity = updated_item.quantity
        item.cad_file = updated_item.cad_file
        item.cam_file = updated_item.cam_file
        session.add(item)
        session.commit()
        session.refresh(item)
        return item

@app.delete("/items/{item_id}")
def delete_item(item_id: int, current_user: User = Depends(get_current_user)):
    if current_user.role not in [Role.admin, Role.designer]:
        raise HTTPException(status_code=403, detail="Not authorized")

    with Session(engine) as session:
        item = session.get(Item, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        session.delete(item)
        session.commit()
        return {"ok": True}
    
@app.get("/files/{filename}")
def get_file(filename: str):
    filepath = os.path.join("uploads", filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Ficheiro não encontrado.")
    return FileResponse(filepath, media_type="application/octet-stream", filename=filename)