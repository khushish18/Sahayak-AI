from flask import Flask, request, jsonify
import os
import base64
import cv2
import numpy as np
from datetime import datetime

from object_detect import detect_objects
from face_recognizer import recognize_face
from episodic_memory import (
    create_episode,
    query_memory,
    generate_response
)

app = Flask(__name__)

BASE_DIR = os.path.dirname(__file__)
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ----------------------------------------
# IMAGE UPLOAD ROUTE
# ----------------------------------------
@app.route("/upload", methods=["POST"])
def upload():

    try:
        data = request.json

        if not data:
            return jsonify({"error": "No JSON received"}), 400

        patient_id = data.get("patient_id", "P001")
        event_type = data.get("event_type", "manual")
        image_base64 = data.get("image")

        if not image_base64:
            return jsonify({"error": "No image received"}), 400

        # Decode image
        image_bytes = base64.b64decode(image_base64)
        image_array = np.frombuffer(image_bytes, dtype=np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        filename = os.path.join(
            UPLOAD_FOLDER,
            f"event_{datetime.now().timestamp()}.jpg"
        )

        cv2.imwrite(filename, image)

        # Object Detection
        objects = detect_objects(filename)

        # Face Recognition
        person_name = recognize_face(filename)

        # Remove generic person label if face recognized
        if person_name != "Unknown" and "person" in objects:
            objects.remove("person")

        # Store Memory
        create_episode(
            patient_id=patient_id,
            event_type=event_type,
            objects=objects,
            image_path=filename,
            person_name=person_name
        )

        return jsonify({
            "status": "success",
            "detected_objects": objects,
            "person": person_name
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ----------------------------------------
# SMART QUERY ROUTE
# ----------------------------------------
@app.route("/query", methods=["POST"])
def query():

    try:
        data = request.json

        if not data:
            return jsonify({"error": "No JSON received"}), 400

        object_name = data.get("object")
        person_name = data.get("person")

        if not object_name and not person_name:
            return jsonify({"error": "Provide object or person to query"}), 400

        result = query_memory(
            object_name=object_name,
            person_name=person_name
        )

        if result:
            response_text = generate_response(result)

            return jsonify({
                "status": "found",
                "response": response_text,
                "data": result
            })

        return jsonify({
            "status": "not_found",
            "response": "I could not find that in memory."
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ----------------------------------------
# HEALTH CHECK ROUTE
# ----------------------------------------
@app.route("/")
def home():
    return jsonify({"status": "Sahayak Cloud Running"})


# ----------------------------------------
# RUN SERVER
# ----------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)