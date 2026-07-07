from flask import Flask, render_template, request, jsonify
from tensorflow.keras.models import load_model
from PIL import Image
import numpy as np
import os
import base64
from io import BytesIO

# Flask
from flask import Flask

app = Flask(__name__)

# 프로젝트 기본 경로
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 모델 경로
MODEL_PATH = os.path.join(BASE_DIR, "rps_model.keras")

# 업로드 폴더 경로
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

# 폴더가 없으면 자동 생성
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Flask 업로드 설정
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# 모델 불러오기
model = load_model(MODEL_PATH)

CLASS_NAMES = ["보", "바위", "가위"]

IMG_SIZE = (128, 128)

# 이미지 전처리
def preprocess_image(image):

    image = image.convert("RGB")

    image = image.resize(IMG_SIZE)

    image = np.array(image, dtype=np.float32)

    image /= 255.0

    image = np.expand_dims(image, axis=0)

    return image

# 메인 페이지
@app.route("/")
def index():
    return render_template("index.html")

# 파일 업로드
@app.route("/predict", methods=["POST"])
def predict():

    file = request.files["image"]

    save_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        file.filename
    )

    file.save(save_path)

    image = Image.open(save_path)

    image_input = preprocess_image(image)

    prediction = model.predict(image_input, verbose=0)[0]

    idx = np.argmax(prediction)

    result = CLASS_NAMES[idx]

    confidence = float(prediction[idx] * 100)

    probabilities = {
        CLASS_NAMES[i]: round(float(prediction[i] * 100), 2)
        for i in range(len(CLASS_NAMES))
    }

    return render_template(
        "index.html",
        image="uploads/" + file.filename,
        result=result,
        confidence=round(confidence, 2),
        probabilities=probabilities
    )

# 웹캠 촬영
@app.route("/camera_predict", methods=["POST"])
def camera_predict():

    data = request.json["image"]

    header, encoded = data.split(",")

    image = Image.open(
        BytesIO(base64.b64decode(encoded))
    )

    image_input = preprocess_image(image)

    prediction = model.predict(image_input, verbose=0)[0]

    idx = np.argmax(prediction)

    result = CLASS_NAMES[idx]

    confidence = float(prediction[idx] * 100)

    probabilities = {
        CLASS_NAMES[i]: round(float(prediction[i] * 100), 2)
        for i in range(len(CLASS_NAMES))
    }

    return jsonify({

        "result": result,

        "confidence": round(confidence, 2),

        "probabilities": probabilities

    })

# 실행
if __name__ == "__main__":
    app.run(debug=True)