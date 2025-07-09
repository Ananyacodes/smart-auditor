from flask import Flask, request, jsonify
from analysis import run_analysis

app = Flask(__name__)

@app.route('/')
def home():
    return 'Smart Contract Audit Engine is running.'

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    code = data.get("code")
    if not code:
        return jsonify({"error": "No Solidity code provided"}), 400

    try:
        result = run_analysis(code)
        return jsonify({"analysis": result}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000)
