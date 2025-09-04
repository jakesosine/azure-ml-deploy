import os
import sys
import logging
from flask import Flask, request, jsonify
from scoring.score import run
from dotenv import load_dotenv
load_dotenv()



app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)

@app.route("/score", methods=["POST"])
def score():
    """Score data using the model by calling the run function from score.py"""    
    try:
        # Get the raw data from the request
        raw_data = request.get_json()
        if raw_data is None:
            raw_data = request.get_data(as_text=True)
        else:
            # Convert back to JSON string as expected by run function
            import json
            raw_data = json.dumps(raw_data)
            
        # Call the run function
        result = run(raw_data)
        
        return jsonify({
            "status": "success",
            "result": result
        })
    except Exception as e:
        logging.error(f"Scoring failed: {str(e)}")
        return jsonify({
            "status": "error",
            "message": f"Scoring failed: {str(e)}"
        }), 500

if __name__ == "__main__":
    print("Starting server...")
    app.run(debug=True, host='0.0.0.0', port=5001)
