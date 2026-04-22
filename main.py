from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from jose import jwt
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

app = FastAPI()

security = HTTPBearer()

users = []
SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"


class User(BaseModel):
    username: str
    password: str


@app.get("/")
def home():
    return {"message": "API is running"}


@app.post("/signup")
def signup(user: User):
    users.append(user)
    return {"message": "User created", "user": user}


#def login(user: User):
    #for u in users:
        #if u.username==user.username and u.password==user.password:
           # return {"message": "Login successful"}
        # raise HTTPException(status_code=401,detail="Invalid credentails")


# ✅ FIX: Only ONE decorator attached to function
@app.post("/login")
def login(user: User):
    for u in users:
        if u.username == user.username and u.password == user.password:
            token = jwt.encode(
                {"username": u.username},
                SECRET_KEY,
                algorithm=ALGORITHM
            )
            print("TOKEN GENERATED:", token)
            return {"access_token": token}

    raise HTTPException(status_code=401, detail="Invalid credentials")


@app.get("/protected")
def protected_route(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    print("TOKEN RECEIVED:", token)

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return {"message": f"Welcome {payload['username']}"}
    except Exception as e:
        print("DECODE ERROR:", str(e))
        raise HTTPException(status_code=401, detail="Invalid token")
posts = []
class Post(BaseModel):
    content: str
@app.post("/create-post")
def create_post(
    post: Post,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        new_post = {
            "username": payload["username"],
            "content": post.content
        }

        posts.append(new_post)

        return {"message": "Post created", "post": new_post}

    except:
        raise HTTPException(status_code=401, detail="Invalid token")
@app.get("/posts")
def get_posts():
    return {"posts": posts}