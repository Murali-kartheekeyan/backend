# file_handler.py
import os
import docx
import PyPDF2
from io import BytesIO

def _read_txt(file_stream):
    # Assuming the stream is text, decode it
    return file_stream.read().decode('utf-8')

def _read_docx(file_stream):
    try:
        doc = docx.Document(file_stream)
        full_text = [para.text for para in doc.paragraphs]
        return '\n'.join(full_text)
    except Exception as e:
        raise Exception(f"Error reading .docx file: {e}")

def _read_pdf(file_stream):
    text = ""
    try:
        # PyPDF2 can read from a file-like object directly
        pdf_reader = PyPDF2.PdfReader(file_stream)
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except Exception as e:
        raise Exception(f"Error reading .pdf file: {e}")

def extract_text_from_file(file_stream: BytesIO, filename: str):
    """
    Identifies the file type from its name and extracts text from a file stream.
    Supports .txt, .docx, and .pdf files.
    Returns a tuple (text, error_message).
    """
    _, file_extension = os.path.splitext(filename)
    file_extension = file_extension.lower()

    try:
        if file_extension == '.txt':
            return _read_txt(file_stream), None
        elif file_extension == '.docx':
            return _read_docx(file_stream), None
        elif file_extension == '.pdf':
            return _read_pdf(file_stream), None
        else:
            return None, f"Error: Unsupported file type '{file_extension}'. Please use .txt, .docx, or .pdf."
    except Exception as e:
        return None, f"An error occurred while processing the file: {e}"