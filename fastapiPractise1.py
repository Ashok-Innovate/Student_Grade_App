from fastapi import FastAPI
app = FastAPI() # Must be named 'app'
@app.get("/")
def first_example():
    return {"message": "Hello, FastAPI!"}