from flask import Flask, render_template, request, jsonify
import numpy as np
import cv2
import base64
import os
import time

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
app = Flask(__name__)

TFLITE_PATH = "digit_model.tflite"
H5_PATH = "digit_model.h5"

interpreter = None
input_details = None
output_details = None
model_h5 = None
model_engine = None

# Initialize model
try:
    if os.path.exists(TFLITE_PATH):
        try:
            import tflite_runtime.interpreter as tflite
        except ImportError:
            try:
                import tensorflow.lite as tflite
            except ImportError:
                import tensorflow.lite.interpreter as tflite
        
        interpreter = tflite.Interpreter(model_path=TFLITE_PATH)
        interpreter.allocate_tensors()
        input_details = interpreter.get_input_details()
        output_details = interpreter.get_output_details()
        model_engine = "TFLite"
        print("Loaded TFLite model successfully!")
    else:
        raise FileNotFoundError("TFLite model not found.")
except Exception as e:
    print(f"TFLite model loading failed or skipped: {e}. Falling back to Keras H5 model...")
    try:
        import tensorflow as tf
        model_h5 = tf.keras.models.load_model(H5_PATH, compile=False)
        model_engine = "Keras H5"
        print("Loaded Keras H5 model successfully!")
    except Exception as ex:
        print(f"Critical Error: Failed to load Keras model: {ex}")
        model_engine = "None"

def preprocess_canvas_image(image):
    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Resize to 28x28
    gray = cv2.resize(gray, (28, 28))
    
    # Normalize to [0.0, 1.0]
    gray = gray.astype("float32") / 255.0
    
    # Reshape for CNN model input: (1, 28, 28, 1)
    gray = gray.reshape(1, 28, 28, 1)
    
    return gray

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    start_time = time.time()
    try:
        if model_engine == "None":
            return jsonify({"error": "No model is currently loaded on the server."}), 500

        data = request.json.get("image")
        if not data:
            return jsonify({"error": "No image data provided"}), 400

        # Extract base64 image data
        encoded = data.split(",")[1]
        decoded = base64.b64decode(encoded)
        np_data = np.frombuffer(decoded, np.uint8)
        image = cv2.imdecode(np_data, cv2.IMREAD_COLOR)

        if image is None:
            return jsonify({"error": "Failed to decode drawing canvas image."}), 400

        # Preprocess
        processed = preprocess_canvas_image(image)

        # Run Prediction based on available engine
        if model_engine == "TFLite":
            interpreter.set_tensor(input_details[0]['index'], processed)
            interpreter.invoke()
            prediction = interpreter.get_tensor(output_details[0]['index'])[0]
        else:
            prediction = model_h5.predict(processed, verbose=0)[0]

        # Calculate prediction details
        digit = int(np.argmax(prediction))
        confidence = float(prediction[digit])
        
        # Get Top-3 Predictions with confidence percentages for visual probability charts
        top_indices = np.argsort(prediction)[::-1][:3]
        top_predictions = [
            {"digit": int(idx), "probability": float(prediction[idx])}
            for idx in top_indices
        ]

        inference_time_ms = round((time.time() - start_time) * 1000, 2)

        return jsonify({
            "digit": digit,
            "confidence": confidence,
            "predictions": top_predictions,
            "engine": model_engine,
            "inference_time_ms": inference_time_ms
        })

    except Exception as e:
        print(f"Prediction error: {e}")
        return jsonify({"error": f"Inference failure: {str(e)}"}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)