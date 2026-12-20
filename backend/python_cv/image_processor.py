import base64
import os
import cv2
import numpy as np
from flask import Flask, jsonify, request
from flask_cors import CORS
from ultralytics import YOLO

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "best.pt")

if os.path.exists(MODEL_PATH):
    model = YOLO(MODEL_PATH)
else:
    print(f"Warning: {MODEL_PATH} not found. Falling back to yolov8n.pt")
    model = YOLO("yolov8n.pt")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "model_path": MODEL_PATH,
        "using_custom_weights": os.path.exists(MODEL_PATH),
    })


@app.route("/predict", methods=["POST"])
def predict():
    try:
        image_bytes = None

        if "image" in request.files:
            image_bytes = request.files["image"].read()
        elif "file" in request.files:
            image_bytes = request.files["file"].read()
        else:
            payload = request.get_json(silent=True) or {}
            if "image" in payload and isinstance(payload["image"], str):
                b64_str = payload["image"]
                if "," in b64_str:
                    b64_str = b64_str.split(",", 1)[1]
                image_bytes = base64.b64decode(b64_str)

        if not image_bytes:
            return jsonify({"success": False, "error": "No image provided"}), 400

        np_arr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if img is None:
            return jsonify({"success": False, "error": "Invalid image data"}), 400

        results = model(img, conf=0.25)
        result = results[0]
        names = result.names

        predictions = []
        if result.boxes is not None:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                label = names.get(cls_id, str(cls_id)) if isinstance(names, dict) else names[cls_id]
                confidence = round(float(box.conf[0]), 4)
                bbox = [round(float(coord), 2) for coord in box.xyxy[0].tolist()]
                predictions.append({
                    "label": label,
                    "class": label,
                    "confidence": confidence,
                    "bbox": bbox,
                })

        if predictions:
            summary = ", ".join(
                f"{p['label']} ({p['confidence'] * 100:.1f}%)" for p in predictions
            )
            description = f"Detected: {summary}"
        else:
            description = "No recognizable items detected."

        annotated_img = result.plot()
        ok, buffer = cv2.imencode(".jpg", annotated_img)
        if not ok:
            return jsonify({"success": False, "error": "Failed to encode output image"}), 500

        img_base64 = base64.b64encode(buffer).decode("utf-8")

        return jsonify({
            "success": True,
            "image": f"data:image/jpeg;base64,{img_base64}",
            "predictions": predictions,
            "description": description,
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)
