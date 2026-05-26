from flask import Flask, render_template, request, jsonify
import tensorflow as tf
import numpy as np
import cv2
import base64
import os

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
app = Flask(__name__)

model = tf.keras.models.load_model(
    "digit_model.h5",
    compile=False
)

def preprocess_canvas_image(image):

    # Convert to grayscale
    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # Resize
    gray = cv2.resize(gray, (28,28))

    # Normalize
    gray = gray.astype("float32") / 255.0

    # Reshape
    gray = gray.reshape(1,28,28,1)

    return gray


@app.route("/")
def home():

    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    data = request.json["image"]

    encoded = data.split(",")[1]

    decoded = base64.b64decode(encoded)

    np_data = np.frombuffer(decoded, np.uint8)

    image = cv2.imdecode(
        np_data,
        cv2.IMREAD_COLOR
    )

    processed = preprocess_canvas_image(image)

    prediction = model.predict(
        processed,
        verbose=0
    )

    digit = int(np.argmax(prediction))

    return jsonify({
        "digit": digit
    })


import os

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port
    )