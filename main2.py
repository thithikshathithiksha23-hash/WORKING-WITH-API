# creating API  with database
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from jose import jwt
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# DB imports
from sqlalchemy import create_engine, Column, String, Integer
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI()

# 🔐 Security
security = HTTPBearer()

SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"

# 🧠 DATABASE SETUP
DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


# 🧩 DATABASE MODELS
class UserDB(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String)
    password = Column(String)


class PostDB(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String)
    content = Column(String)


# Create tables
Base.metadata.create_all(bind=engine)


# 🧩 REQUEST MODELS
class User(BaseModel):
    username: str
    password: str


class Post(BaseModel):
    content: str


# 🏠 HOME
@app.get("/")
def home():
    return {"message": "API is running"}


# 📝 SIGNUP
@app.post("/signup")
def signup(user: User):
    db = SessionLocal()

    new_user = UserDB(username=user.username, password=user.password)
    db.add(new_user)
    db.commit()

    return {"message": "User created"}


# 🔐 LOGIN
@app.post("/login")
def login(user: User):
    db = SessionLocal()

    db_user = db.query(UserDB).filter(UserDB.username == user.username).first()

    if db_user and db_user.password == user.password:
        token = jwt.encode(
            {"username": db_user.username},
            SECRET_KEY,
            algorithm=ALGORITHM
        )
        return {"access_token": token}

    raise HTTPException(status_code=401, detail="Invalid credentials")


# 🔒 PROTECTED ROUTE
@app.get("/protected")
def protected_route(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return {"message": f"Welcome {payload['username']}"}
    except:
        raise HTTPException(status_code=401, detail="Invalid token")


# 📝 CREATE POST
@app.post("/create-post")
def create_post(
    post: Post,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials
    db = SessionLocal()

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        new_post = PostDB(
            username=payload["username"],
            content=post.content
        )

        db.add(new_post)
        db.commit()

        return {"message": "Post created"}

    except:
        raise HTTPException(status_code=401, detail="Invalid token")


# 📄 GET POSTS (with pagination)
@app.get("/posts")
def get_posts(limit: int = 5):
    db = SessionLocal()

    all_posts = db.query(PostDB).limit(limit).all()

    return {"posts": all_posts}