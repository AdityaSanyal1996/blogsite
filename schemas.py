from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

#BaseModel -> Base class from where all pydantic models inherit
#ConfigDict -> Modern way to configure models, especially for the model to accept config from non-dict elements
#Field -> Helps in adding constraints...for eg. min and max length

class UserBase(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    email: EmailStr = Field(max_length=120) #don't need a min_len for EmaiStr objects as EmailStr automatically invalidates an empty email

class UserCreate(UserBase):
    pass
    
class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    img_file: str | None
    img_path: str

class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1)

class PostCreate(PostBase):
    user_id: int #Temporarily. Later on when we add authentication, we will connect the post to the user authenticated user in that session 

class PostResponse(PostBase):
    model_config = ConfigDict(from_attributes=True) #from_attributes=True means it can accept config from non-dict objects(that have attributes) as well, such as Databases
    
    id: int
    user_id: int
    date_posted: datetime
    author: UserResponse #The post response will provide a nested json of all the info about the post and the author that created it.
    


