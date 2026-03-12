from fastapi import FastAPI,Depends,HTTPException,status,Response
from sqlalchemy.orm import Session
from auth import models,schema,utils
from auth.auth_database import get_db
from jose import jwt

from datetime import datetime, timedelta,timezone



SECRET_KEY="ankitchaudhary"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30


#Helper functioin that takes user data
def create_access_token(data:dict):
    to_encode=data.copy()
    expire=datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({'exp':expire})
    encode_jwt=jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return encode_jwt
app=FastAPI()

@app.post("/signup")
def register_user(user:schema.UserCreate,db:Session=Depends(get_db)):
    #check user exists or not
    existing_user=db.query(models.User).filter(models.User.username==user.username).first()
    if existing_user:
        raise HTTPException(status_code=400,detail="username already exists")
    
    #Hash the password

    hashed_pass=utils.hash_password(user.password)
    #create new user instance

    new_user=models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_pass,
        role=user.role
    )
    #save user to database

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    #return the value(excluding password)
    return {"id":new_user.id,"username":new_user.username,"email":new_user.email,"role":new_user.role}


@app.post("/login")
def login(response:Response,form_data:schema.UserLogin,db:Session=Depends(get_db)):
    user=db.query(models.User).filter(models.User.username==form_data.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid username")
    if not utils.verify_password(form_data.password,user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid password")
    
    token_data={'sub':user.username,'role':user.role}
    token=create_access_token(token_data)
     # Set cookie
  
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True
    )
    return {"access_token":token,"token_type":"bearer"}







