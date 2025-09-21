import logging
from transformers import pipeline, AutoTokenizer

def load_models():
    """Loads all required models and tokenizers from Hugging Face."""
    logging.info("Loading models... This may take a few minutes.")
    summarizer_model_name = "nsi319/legal-pegasus"
    qa_model_name = "deepset/roberta-base-squad2"
    
    try:
        summarizer = pipeline("summarization", model=summarizer_model_name)
        tokenizer = AutoTokenizer.from_pretrained(summarizer_model_name)
        question_answerer = pipeline("question-answering", model=qa_model_name)
        
        logging.info("Models and tokenizer loaded successfully!")
        return summarizer, question_answerer, tokenizer
        
    except Exception as e:
        logging.critical(f"Error loading models: {e}", exc_info=True)
        logging.critical("Please ensure you have a stable internet connection and necessary libraries installed.")
        return None, None, None