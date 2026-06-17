from flask import Blueprint, request, jsonify
from app.services.pdf_service import extract_text_from_pdf, chunk_text
from app.services.embedding_service import embed_texts
from app.models.models import Document, DocumentChunk
from app.utils.db import get_session
import os, uuid

upload_bp = Blueprint('upload', __name__)

@upload_bp.route('/upload', methods=['POST'])
def upload_document():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if not file.filename.endswith('.pdf'):
        return jsonify({"error": "Only PDF files accepted"}), 400
    
    # Save file
    upload_dir = os.getenv("UPLOAD_FOLDER", "/tmp/uploads")
    os.makedirs(upload_dir, exist_ok=True)
    safe_name = f"{uuid.uuid4()}_{file.filename}"
    file_path  = os.path.join(upload_dir, safe_name)
    file.save(file_path)
    
    session = get_session()
    try:
        # 1. Extract text
        pdf_data = extract_text_from_pdf(file_path)
        
        # 2. Create document record
        doc = Document(
            filename   = file.filename,
            file_path  = file_path,
            file_size  = os.path.getsize(file_path),
            page_count = pdf_data["page_count"],
            case_number= request.form.get("case_number"),
            doc_type   = request.form.get("doc_type", "general"),
            status     = "processing"
        )
        session.add(doc)
        session.flush()   # get doc.id
        
        # 3. Chunk text
        chunks = chunk_text(
            pdf_data["pages"],
            chunk_size=int(os.getenv("CHUNK_SIZE", 512)),
            overlap=int(os.getenv("CHUNK_OVERLAP", 64))
        )
        
        # 4. Generate embeddings in batch
        texts = [c["text"] for c in chunks]
        embeddings = embed_texts(texts)
        
        # 5. Store chunks + embeddings
        for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
            db_chunk = DocumentChunk(
                document_id = doc.id,
                chunk_index = i,
                chunk_text  = chunk["text"],
                embedding   = emb.tolist(),
                page_number = chunk["page_number"]
            )
            session.add(db_chunk)
        
        doc.status = "ready"
        session.commit()
        
        return jsonify({
            "document_id": doc.id,
            "filename":    doc.filename,
            "page_count":  doc.page_count,
            "chunks":      len(chunks),
            "status":      "ready"
        }), 201
    
    except Exception as e:
        session.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        session.close() 

