from flask import Blueprint, request, jsonify
from app.services.embedding_service import embed_texts
from app.services.llm_service import answer_question
from app.utils.db import get_session
from app.models.models import DocumentChunk, Document
from sqlalchemy import text
import os

query_bp = Blueprint('query', __name__)

@query_bp.route('/query', methods=['POST'])
def query_documents():
    data = request.get_json()
    if not data or 'query' not in data:
        return jsonify({"error": "Query text required"}), 400
    
    user_query = data['query']
    top_k      = data.get('top_k', int(os.getenv("TOP_K_RESULTS", 5)))
    doc_id     = data.get('document_id')   
    
    session = get_session()
    try:
        
        q_embedding = embed_texts([user_query])[0].tolist()
        
        
        doc_filter = "AND dc.document_id = :doc_id" if doc_id else ""
        sql = text(f"""
            SELECT dc.chunk_text, dc.page_number, dc.document_id,
                   d.filename,
                   1 - (dc.embedding <=> CAST(:embedding AS vector)) AS score
            FROM document_chunks dc
            JOIN documents d ON d.id = dc.document_id
            WHERE d.status = 'ready' {doc_filter}
            ORDER BY dc.embedding <=> CAST(:embedding AS vector)
            LIMIT :top_k
        """)
        
        params = {"embedding": str(q_embedding), "top_k": top_k}
        if doc_id:
            params["doc_id"] = doc_id
        
        rows = session.execute(sql, params).fetchall()
        
        context_chunks = [
            {"text": r.chunk_text, "page": r.page_number,
             "doc": r.filename, "score": float(r.score)}
            for r in rows
        ]
        
        
        answer = answer_question(user_query, context_chunks)
        
        return jsonify({
            "query":   user_query,
            "answer":  answer,
            "sources": context_chunks
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        session.close()
