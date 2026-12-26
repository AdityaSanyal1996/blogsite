from fastapi import FastAPI, Depends, Request, HTTPException, status 
#from fastapi.responses import HTMLResponse #This class helps us create servers that return HTML(visual) content to the end user
from fastapi.exceptions import RequestValidationError #This helps with invalidating wrong data types in the urls
from fastapi.responses import JSONResponse #JSON response object to deal with json responses better
from fastapi.staticfiles import StaticFiles 
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException #Since, fastapi runs on Starlette, we shall be able to put both                                                                          #exceptions clearly

import models                                      
from sqlalchemy import select
from sqlalchemy.orm import Session                                   
from database import Base, engine, get_db
from schemas import PostCreate, PostResponse, UserCreate, UserResponse

from typing import Annotated

Base.metadata.create_all(bind=engine) #Idempotent line of code, i.e. it can executed multiple times without a problem


app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/media", StaticFiles(directory="media"), name="media")


templates = Jinja2Templates(directory='templates') #Templates help us with creating a server that sends both json response as well as the HTML docs


#response_class=HTMLResponse -> Helps us create API routes that return HTML content
#include_in_schema=False -> For removing non-JSON, visual routes from the "/docs" route because it won't be necessary, as we can already see that in webpages
@app.get("/", include_in_schema=False, name="home") #The app decorator in FastAPI is used to create routes in our web page
@app.get("/posts",include_in_schema=False, name="posts") #Stacking route decorators like this helps us return the same response on multiple routes 
# name= "home" and "posts" are explicit names given to the API routes to distinguish between similar routes
def home(request:Request):
    return templates.TemplateResponse(request,
                                      "home.html", 
                                      {"posts": posts,
                                       "title":"Home"})

@app.get("/posts/{post_id}", include_in_schema=False)
def post_page(request: Request, post_id: int):
    for post in posts:
        if post.get("id") == post_id:
            title = post['title'][:50]
            return templates.TemplateResponse(
                request, 
                "post.html",
                {"post": post, "title":title}
            )

@app.post(
    "/api/users",
    response_model = UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(user: UserCreate, db: Annotated[Session, Depends(get_db)]):
    

@app.get("/api/posts", response_model=list[PostResponse]) #we send a list of responses to fastapi based on our PostResponse schema, this way we only return those attributes mentioned in the                                                           
def get_posts():                                          #Response class, and filter out any other attributes presnt in the base class such as password,etc.
    return posts

@app.post(
    "/api/posts",
    response_model=PostResponse, #one PostResponse object, cause it's for a single post
    status_code=status.HTTP_201_CREATED
)
def create_post(post: PostCreate):
    new_id = max(p["id"] for p in posts) + 1 if posts else 1
    new_post = {
        "id": new_id, 
        "author": post.author,
        "title": post.title,
        "content": post.content,
        "date_posted": "April 23, 2025"
    }
    posts.append(new_post)
    return new_post
    

@app.post(
    "/api/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user():
    pass

@app.get("/api/posts/{post_id}")
def get_post(post_id: int):
    for post in posts:
        if(post.get("id") == post_id):
            return post
    #return {"error": "Post not found"} return statements are parsed as normal assertions and not exceptions by the server
    raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail="Post not found") #status module helps to explicitly signify the exception in the code itself 
    

@app.exception_handler(StarletteHTTPException)
def general_http_exception_handler(request: Request, exception: StarletteHTTPException):
    message = (
        exception.detail
        if exception.detail
        else "An error occurred, Please check your request and try again.."
    )    
    
    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=exception.status_code,
            content = {"detail": message}
        )
        
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": exception.status_code, 
            "title": exception.status_code,
            "message" : message
        },
        status_code=exception.status_code, #We are specifying a status code explicitly, bcz the templating engine doesn't know about the browser exception
                                           #status_code is a positional parameter that tells the browser and the server that the request is an exception
    ) 

@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exception: RequestValidationError):
    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, #no need of getting it from the exception, it is always 422
            content = {"detail": exception.errors()}
        )
    return templates.TemplateResponse(
        request, 
        "error.html",
        {
            "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT, 
            "title": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "message": "Invalid request. Please check your input and try again..",
        },
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )