import os
from fastapi import FastAPI
from search.main import search, SearchRequest
from fileupload.main import upload_file, UploadRequest
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from getfiles.main import getFiles

load_dotenv()

app = FastAPI()

# serve static files (css, js, images)
app.mount("/ui", StaticFiles(directory="ui"), name="ui")
app.mount("/files", StaticFiles(directory="files"), name="files")

@app.get("/", response_class=HTMLResponse)
def index():
    with open("./ui/index.html") as f:
        return f.read()
    
@app.get('/files')
def get_files():
    return getFiles()

# Search the web
@app.post("/search")
def search_route(request: SearchRequest):
    return search(request)

# Upload a file
@app.post("/upload")
def upload_route(request: UploadRequest):
    return upload_file(request)