from flask import Blueprint, jsonify, request
from app.utils.db import get_session
from app.models.models import Document

docs_bp = Blueprint('documents', __name__)

@docs_bp.route('/documents', methods=['GET'])
def list_documents():
    session = get_session()
    try:
        docs = session.query(Document)\
            .order_by(Document.created_at.desc()).all()
        return jsonify([{
            "id":          d.id,
            "filename":    d.filename,
            "page_count":  d.page_count,
            "case_number": d.case_number,
            "doc_type":    d.doc_type,
            "status":      d.status,
            "created_at":  d.created_at.isoformat()
        } for d in docs])
    finally:
        session.close() 
