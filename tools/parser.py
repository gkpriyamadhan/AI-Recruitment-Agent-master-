import re
import os

# Safe optional imports
pdfplumber = None
try:
    import pdfplumber
except ImportError:
    pdfplumber = None

docx2txt = None
try:
    import docx2txt
except ImportError:
    docx2txt = None

def extract_text_from_pdf_raw_stream(pdf_path: str) -> str:
    """Fallback plain text stream extractor for PDF files when pdfplumber is unavailable."""
    try:
        with open(pdf_path, "rb") as f:
            content = f.read()
        
        # Search for text objects in PDF streams: BT ... ET
        text_blocks = re.findall(rb'BT[\s\S]*?ET', content)
        extracted = []
        for block in text_blocks:
            # Extract strings inside ( ... ) or Tj / TJ operators
            strings = re.findall(rb'\((.*?)\)', block)
            for s in strings:
                try:
                    decoded = s.decode('utf-8', errors='ignore')
                    if len(decoded.strip()) > 0:
                        extracted.append(decoded.strip())
                except Exception:
                    pass
        
        if extracted:
            return " ".join(extracted)
        
        # General string extraction fallback
        ascii_strings = re.findall(rb'[\x20-\x7E]{4,}', content)
        filtered = [s.decode('ascii', errors='ignore') for s in ascii_strings if not s.startswith(b'/') and not s.startswith(b'%')]
        return "\n".join(filtered)
    except Exception as e:
        print(f"Fallback PDF parsing error: {e}")
        return ""

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from a PDF resume."""
    if not os.path.exists(pdf_path):
        return ""
    
    text = ""
    if pdfplumber is not None:
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"Error extracting PDF text with pdfplumber: {e}")

    if not text.strip():
        text = extract_text_from_pdf_raw_stream(pdf_path)

    return text.strip()

def extract_text_from_docx(docx_path: str) -> str:
    """Extract text from a DOCX resume."""
    if not os.path.exists(docx_path):
        return ""
    if docx2txt is not None:
        try:
            return docx2txt.process(docx_path).strip()
        except Exception as e:
            print(f"Error extracting DOCX text with docx2txt: {e}")
    
    try:
        import zipfile
        import xml.etree.ElementTree as ET
        with zipfile.ZipFile(docx_path) as z:
            xml_content = z.read('word/document.xml')
        tree = ET.fromstring(xml_content)
        texts = [node.text for node in tree.iter() if node.text]
        return " ".join(texts)
    except Exception:
        return ""

def read_text_from_file(file_path: str) -> str:
    """Read text from a plain text or Markdown file."""
    if not os.path.exists(file_path):
        return ""
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            return file.read().strip()
    except Exception as e:
        print(f"Error reading file {file_path}: {e}")
        return ""

def extract_resume_text(file_path: str) -> str:
    """Generic resume text extractor based on file extension."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext in [".docx", ".doc"]:
        return extract_text_from_docx(file_path)
    else:
        return read_text_from_file(file_path)

def extract_candidate_metadata(text: str) -> dict:
    """Extract candidate email, phone number, and probable candidate name from resume text."""
    if not text:
        return {"candidate_name": "Unknown Candidate", "email": "N/A", "phone_number": "N/A"}

    # Email regex pattern
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    emails = re.findall(email_pattern, text)
    email = emails[0] if emails else "N/A"

    # Phone regex pattern
    phone_pattern = r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
    phones = re.findall(phone_pattern, text)
    phone = phones[0].strip() if phones else "N/A"
    if not phone or phone == "N/A":
        phone_matches = re.findall(r'\+?\d[\d\s\-\(\)]{8,}\d', text)
        phone = phone_matches[0].strip() if phone_matches else "N/A"

    # Name heuristic: First non-empty header line
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    candidate_name = "Unknown Candidate"
    if lines:
        for line in lines[:5]:
            words = line.split()
            if 1 < len(words) <= 4 and all(w.isalpha() or w.startswith('.') for w in words):
                candidate_name = line
                break
        if candidate_name == "Unknown Candidate" and lines:
            candidate_name = lines[0]

    return {
        "candidate_name": candidate_name,
        "email": email,
        "phone_number": phone
    }

if __name__ == "__main__":
    sample_text = "John Doe\nSoftware Engineer\nEmail: john.doe@example.com\nPhone: +1 (555) 234-5678\nPython, Django, AWS"
    print(extract_candidate_metadata(sample_text))
