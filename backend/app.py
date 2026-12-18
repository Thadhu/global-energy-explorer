from flask import Flask, jsonify
from flask_cors import CORS
import os


app = Flask(__name__)

CORS(app, origins=["http://localhost:5173"])

DATA_FILE = "data/owid_energy.csv"

@app.route("/")
def home():
 return jsonify({
"message": "Global Energy Explorer API",
"status": "running"
})

@app.route("/api/health")
def health():
 return jsonify({
"status": "healthy"
})

@app.route("/api/data-status")
def data_status():

 available = os.path.exists(DATA_FILE)

 return jsonify({
"dataset_available": available,
"dataset": "Our World in Data - Energy",
"message": (
"Dataset is available"
if available
else "Dataset is not available"
)
})

if __name__ == "__main__":
 app.run(
debug=True,
port=5000
)