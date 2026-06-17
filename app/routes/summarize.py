from flask import Blueprint, request, jsonify
from app.services.llm_service import summarize_document
from app.utils.db import get_session
from app.models.models import Document, DocumentChunk

summarize_bp = Blueprint('summarize', __name__)

@summarize_bp.route('/summarize', methods=['POST'])
def summarize():
    data = request.get_json()
    doc_id = data.get('document_id')
    if not doc_id:
        return jsonify({"error": "document_id required"}), 400
    
    session = get_session()
    try:
        chunks = session.query(DocumentChunk)\
            .filter_by(document_id=doc_id)\
            .order_by(DocumentChunk.chunk_index).all()
        
        if not chunks:
            return jsonify({"error": "Document not found or empty"}), 404
        
        full_text = " ".join(c.chunk_text for c in chunks)
        summary   = summarize_document(full_text)
        
        return jsonify({"document_id": doc_id, "summary": summary})
    finally:
        session.close()
