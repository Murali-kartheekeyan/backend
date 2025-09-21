import os
import logging
from io import BytesIO
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
from model_loader import load_models
from file_handler import extract_text_from_file
from document_processor import summarize_text, answer_question

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

app = Flask(__name__)
CORS(app)

logging.info("Starting server and loading models...")
summarizer, question_answerer, tokenizer = load_models()
if not all([summarizer, question_answerer, tokenizer]):
    logging.critical("FATAL: Could not load models. The application will not work.")
@app.route('/')
def index():
    return "LegalEase AI Backend is running!"

@app.route('/analyze', methods=['POST'])
def analyze_document():
    if 'file' not in request.files:
        logging.warning("Analyze request rejected: No file part.")
        return jsonify({'error': 'No file part in the request'}), 400
    
    file = request.files['file']
    
    if not file or file.filename == '':
        logging.warning("Analyze request rejected: No file selected.")
        return jsonify({'error': 'No file selected'}), 400

    try:
        filename = secure_filename(file.filename)
        logging.info(f"Received file for analysis: {filename}")
        file_stream = BytesIO(file.read())
        
        document_text, error = extract_text_from_file(file_stream, filename)
        
        if error:
            logging.error(f"Error extracting text from {filename}: {error}")
            return jsonify({'error': error}), 422
            
        if not document_text or not document_text.strip():
            logging.warning(f"No text extracted from {filename}. It may be empty or an image-based PDF.")
            return jsonify({'error': 'Could not extract text from the document. It might be empty or a scanned image.'}), 400

        logging.info(f"Generating summary for {filename}...")
        summary = summarize_text(summarizer, tokenizer, document_text)
        
        logging.info(f"Successfully generated summary for {filename}.")
        return jsonify({
            'summary': summary,
            'full_text': document_text
        })

    except Exception as e:
        logging.critical(f"An unexpected error occurred during analysis: {e}", exc_info=True)
        return jsonify({'error': 'An internal server error occurred.'}), 500

@app.route('/ask', methods=['POST'])
def ask_question_endpoint():
    data = request.get_json()
    if not data or 'question' not in data or 'context' not in data:
        return jsonify({'error': 'Missing question or context in request body'}), 400

    question = data.get('question', '').strip()
    context = data.get('context')

    if not question:
        return jsonify({'error': 'Question cannot be empty'}), 400

    logging.info(f"Answering question: '{question}'")
    answer = answer_question(question_answerer, question, context)

    return jsonify({'answer': answer})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)