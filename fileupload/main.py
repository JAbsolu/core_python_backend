from pydantic import BaseModel
import base64
import os
import io
from PIL import Image, ImageFilter
import json
import boto3


class UploadRequest(BaseModel):
    base64_string: str
    file_name: str
    file_type: str

# create s3 client
s3 = boto3.client("s3")
BUCKET_NAME = os.getenv("BUCKET_NAME") 

def add_image_filter(bytes, name, type):
    with Image.open(f"./files/{name}.{type}") as im:
        im = im.convert("RGB")
        
        kernel = ImageFilter.Kernel(
            size=(5, 5),
            kernel=[1 if col == 2 else 0 
                    for row in range(5) 
                    for col in range(5)],
            scale=5,
            offset=0
        )

        blurred = im

        for _ in range(20):  # increase iterations for stronger blur
            blurred = blurred.filter(kernel)

        blurred.save(f"./files/{name}_blur.{type}")

        # get the db json file
        with open("./db/db.json", "r") as db:
            db_json = json.load(db)
            files = db_json["files"]

            # save the file
            files.append({
                "file_name": name,
                "path": f"files/{name}_blur.{type}"
            })

            with open("./db/db.json", "w") as db:
                json.dump(db_json, db, indent=2)
        

def upload_file(request: UploadRequest):
    base64_str: base64 = request.base64_string
    file_name = request.file_name
    file_type = request.file_type

    if not all([base64_str, file_name, file_type]):
        return {"statusCode": 400, "message": "missing required attribute"}

    try:
        os.makedirs("./files", exist_ok=True)  # Create dir if it doesn't exist
        file_bytes = base64.b64decode(base64_str)

        s3.put_object(
            Body=file_bytes,
            Bucket=BUCKET_NAME,
            Key=f"{file_name}.{file_type}"
        )


        new_file_name = f"{file_name}.{file_type}"

        with open(f"./files/{new_file_name}", "wb") as file:
            file.write(file_bytes)
        
        # read bd
        with open("./db/db.json", "r") as db:
            db_json = json.load(db)
            files = db_json["files"]

            # save the file
            files.append({
                "file_name": file_name,
                "path": f"files/{file_name}.{file_type}"
            })

            with open("./db/db.json", "w") as db:
                json.dump(db_json, db, indent=2)

        # add filter if img
        try:
            if file_type in ["png", "jpg"]:
                add_image_filter(file_bytes, file_name, file_type)

        except Exception as e:
            return {
                "statusCode": 500,
                "message": f"error applying filter {e}"
            }

        return {
            "statusCode": 200,
            "message": "file uploaded!"
        }

    except Exception as error:
        return {
            "statusCode": 500,
            "message": f"error in uploading file {error}"
        }

