import textwrap
import logging

def _split_text_into_chunks(tokenizer, text, max_tokens=1024):
    """
    Splits text into chunks of a specified maximum token length using the model's tokenizer.
    """
    logging.info(f"Splitting text into chunks of max {max_tokens} tokens.")
    tokens = tokenizer.encode(text)
    
    chunks = []
    for i in range(0, len(tokens), max_tokens):
        chunk_tokens = tokens[i:i + max_tokens]
        chunk_text = tokenizer.decode(chunk_tokens, skip_special_tokens=True)
        chunks.append(chunk_text)
        
    logging.info(f"Split text into {len(chunks)} chunk(s).")
    return chunks

def summarize_text(summarizer, tokenizer, text, max_len=256, min_len=50):
    """
    Generates a summary for the given text, handling long documents by chunking
    based on the model's tokenizer.
    """
    model_max_tokens = 1024
    
    total_tokens = len(tokenizer.encode(text))
    
    if total_tokens < model_max_tokens:
        try:
            logging.info("Document is short. Generating summary directly.")
            summary_list = summarizer(text, max_length=max_len, min_length=min_len, do_sample=False)
            return textwrap.fill(summary_list[0]['summary_text'], width=80)
        except Exception as e:
            logging.error(f"Could not generate summary for short document: {e}")
            return f"Could not generate summary. Error: {e}"

    logging.info("Document is long. Splitting into chunks for summarization...")
    chunks = _split_text_into_chunks(tokenizer, text, max_tokens=model_max_tokens - 10)
    
    combined_summary = ""

    try:
        for i, chunk in enumerate(chunks):
            logging.info(f"Summarizing chunk {i+1}/{len(chunks)}...")
            chunk_summary_list = summarizer(chunk, max_length=150, min_length=30, do_sample=False)
            combined_summary += chunk_summary_list[0]['summary_text'] + " "
        
        return textwrap.fill(combined_summary.strip(), width=80)
    except Exception as e:
        logging.error(f"An error occurred during chunked summarization: {e}")
        return f"An error occurred during chunked summarization: {e}"

def answer_question(question_answerer, question, context):
    """Answers a question based on the provided context using the Q&A pipeline."""
    try:
        result = question_answerer(question=question, context=context)
        answer = result['answer']
        score = result['score']
        return f"{answer} (Confidence: {score:.4f})"
    except Exception as e:
        if "sequence length" in str(e).lower():
             logging.warning("Q&A failed due to sequence length error.")
             return "Could not find an answer. The document is too long for the Q&A model's context window."
        logging.error(f"Could not find an answer: {e}")
        return f"Could not find an answer. Error: {e}"