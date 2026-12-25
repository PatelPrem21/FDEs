from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/prem")
async def prem():
    return {"message": "Hello Prem"}
