import pdfplumber
import os
from typing import List, Dict

def extract_text_from_pdf(file_path: str) -> Dict:
    """Extract text from PDF with page-level metadata."""
    pages = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text() or ""
                pages.append({
                    "page_number": i + 1,
                    "text": text.strip()
                })
    except Exception as e:
        raise ValueError(f"Failed to parse PDF: {e}")
    
    return {
        "page_count": len(pages),
        "pages": pages,
        "full_text": "\n\n".join(p["text"] for p in pages if p["text"])
    }

def chunk_text(pages: List[Dict], chunk_size=512, overlap=64) -> List[Dict]:
    """Sliding window chunker that preserves page attribution."""
    chunks = []
    for page in pages:
        words = page["text"].split()
        if not words:
            continue
        
        idx = 0
        chunk_num = 0
        while idx < len(words):
            chunk_words = words[idx: idx + chunk_size]
            chunk_text  = " ".join(chunk_words)
            chunks.append({
                "text":        chunk_text,
                "page_number": page["page_number"],
                "chunk_index": len(chunks)
            })
            idx += (chunk_size - overlap)
            if len(chunk_words) < chunk_size:
                break
    
    return chunks
