
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./blog.db" #this is the db url stored in the current directory (./blog.db)
 
engine = create_engine(  #This creates the interface between our application and the database based on the parameters
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread":False}, #This is a sqlite-only parameter, as sqlite generally allows data to be accessed by the same thread that created the connection by default
)                                             #Since, fastapi uses multiple threads to execute a single large process, setting it False makes sqlite accept connections through different thread


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) #This creates a database session object mainly for a transaction whenever a transaction is called
                                                                            #autocommit,autofLush is set to False bcz we want to control when we want to commit changes to the database

class Base(DeclarativeBase): #This creates a Base class for the ORM. Whenever we create a table, we inherit from this Base class. This triggers a __init_subclass__() constructor inside the 
    pass                     #DeclarativeBase class and tells sqlalchemy to store the name&attributes of the child table class in its registry for future table creation in the sql database. 
                             

def get_db():
    with SessionLocal() as db:
        yield db
        
 