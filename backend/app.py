from flask import Flask, request, jsonify
from flask_cors import CORS
from keyword_engine import generate_keywords
from url_analyzer import extract_topic_from_url
import re

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return "API is running 🚀"

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    keyword = data.get('keyword', '').strip()

    if not keyword:
        return jsonify({"error": "Keyword or URL required"}), 400

    # Detect if it's a URL
    is_url = re.match(r'^https?://', keyword)
    
    if is_url:
        extracted_topic = extract_topic_from_url(keyword)
        if not extracted_topic:
            return jsonify({"error": "Could not analyze website. Please check the URL or enter a keyword manually."}), 400
        
        # Use extracted topic as the new seed keyword
        seed = extracted_topic
    else:
        seed = keyword

    results = generate_keywords(seed)
    
    # Return both the results and the detected/extracted seed for UI feedback
    return jsonify({
        "seed": seed,
        "is_url": bool(is_url),
        "data": results
    })

if __name__ == '__main__':
    app.run(debug=True)