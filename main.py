from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse
from PIL import Image, ImageOps, ImageDraw
import os
import uuid
import math
import shutil
from photogrammetry import run_pipeline
import threading
from pydantic import BaseModel


app = FastAPI()

class FinishUploadRequest(BaseModel):
    session_id: str

BASE_FOLDER = "uploads/sessions"


os.makedirs(
    BASE_FOLDER,
    exist_ok=True
)



def create_preview(images, output):

    thumbs = []

    for img_path in images:

        img = Image.open(img_path)

        img.thumbnail(
            (300,300)
        )

        canvas = Image.new(
            "RGB",
            (320,340),
            "white"
        )

        canvas.paste(
            img,
            (
                10,
                10
            )
        )


        draw = ImageDraw.Draw(canvas)

        draw.text(
            (10,315),
            os.path.basename(img_path),
            fill="black"
        )


        thumbs.append(canvas)



    cols = 4

    rows = math.ceil(
        len(thumbs) / cols
    )


    sheet = Image.new(
        "RGB",
        (
            cols*320,
            rows*340
        ),
        "gray"
    )


    for index,img in enumerate(thumbs):

        x = (
            index % cols
        ) * 320


        y = (
            index // cols
        ) * 340


        sheet.paste(
            img,
            (x,y)
        )


    sheet.save(
        output,
        quality=95
    )

@app.get("/")
async def root():
    return {"message": "Welcome to the Image Upload API!"}  

@app.post("/upload")
async def upload_images(
    session_id: str = Form(None),
    files: list[UploadFile] = File(...)
):
    if not session_id:
        session_id = str(uuid.uuid4())

    folder = os.path.join(BASE_FOLDER, session_id)
    os.makedirs(folder, exist_ok=True)

    existing = len([
        f for f in os.listdir(folder)
        if f.startswith("image_") and f.endswith(".jpg")
    ])

    saved = []

    for index, file in enumerate(files):
        path = os.path.join(folder, f"image_{existing + index}.jpg")

        with open(path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        saved.append(path)

    all_images = sorted([
        os.path.join(folder, f)
        for f in os.listdir(folder)
        if f.startswith("image_") and f.endswith(".jpg")
    ])

    preview = os.path.join(BASE_FOLDER, f"preview_{session_id}.jpg")
    create_preview(all_images, preview)


    return {
        "session": session_id,
        "images": len(all_images),
        "preview": f"/preview/{session_id}"
    }

@app.post("/upload/finish")
async def finish_upload(data: FinishUploadRequest):

    session_id = data.session_id

    threading.Thread(
        target=run_pipeline,
        args=(session_id,),
        daemon=True
    ).start()

    return {
        "status": "processing",
        "session_id": session_id
    }




@app.get("/preview/{session_id}")

async def preview(session_id:str):

    file = os.path.join(
        BASE_FOLDER,
        f"preview_{session_id}.jpg"
    )


    return FileResponse(
        file
    )