from __future__ import annotations #This helps in accessing future defined classes and functions, like how Post was accessed before its definition in the codebase
from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

class User(Base):
    __tablename__="users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    image_file: Mapped[str | None] = mapped_column( #None bcz a user might not have a profile picture and we can put the default profile_pic in it's place
        String(200),   #Storing only the filename, not the path of img_file cause later on if we would want to change the file structure, we could do without worrying about the database
        nullable=True, #that is a good way to seperate concerns 
        default=None
    )
   
    posts: Mapped[list[Post]] = relationship(back_populates="author") #The relationship function allows us to connect two different python ORMs without writing SQL joins
    #The above line basically connects the "author" object to a list of Post objects
     
    @property #Generally, we can use the property decorator for functions containing read-only attributes(or to treat function names as class attributes)
    def img_path(self) -> str:
        if self.image_file:
            return f"/media/profile_pics/{self.image_file}"
        return "/static/profile_pics/default.jpg"


class Post(Base):
    __tablename__="posts"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullabe=False)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True 
    )
    
    date_posted: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )
    
    author: Mapped[User] = relationship(back_populates="posts") 
              
