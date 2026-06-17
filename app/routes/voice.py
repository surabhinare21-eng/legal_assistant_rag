from flask import Blueprint, request, jsonify
from app.services.asr_service import transcribe_audio
from app.services.embedding_service import embed_texts
from app.services.llm_service import answer_question
from app.utils.db import get_session
from sqlalchemy import text
import tempfile, os

voice_bp = Blueprint('voice', __name__)

@voice_bp.route('/voice-query', methods=['POST'])
def voice_query():
    if 'audio' not in request.files:
        return jsonify({"error": "Audio file required"}), 400
    
    audio = request.files['audio']
    
    # Save temp audio file
    suffix = os.path.splitext(audio.filename)[1] or '.wav'
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        audio.save(tmp.name)
        tmp_path = tmp.name
    
    try:
        # 1. Transcribe
        asr_result  = transcribe_audio(tmp_path)
        transcribed = asr_result["text"]
        
        # 2. Run semantic search (same as /query)
        q_embedding = embed_texts([transcribed])[0].tolist()
        session = get_session()
        sql = text("""
            SELECT dc.chunk_text, dc.page_number, d.filename,
                   1 - (dc.embedding <=> CAST(:emb AS vector)) AS score
            FROM document_chunks dc
            JOIN documents d ON d.id = dc.document_id
            WHERE d.status = 'ready'
            ORDER BY dc.embedding <=> CAST(:emb AS vector)
            LIMIT 5
        """)
        rows = session.execute(sql, {"emb": str(q_embedding)}).fetchall()
        chunks = [{"text":r.chunk_text,"page":r.page_number,
                   "doc":r.filename,"score":float(r.score)} for r in rows]
        
        answer = answer_question(transcribed, chunks)
        
        return jsonify({
            "transcription": transcribed,
            "answer": answer,
            "sources": chunks
        })
    finally:
        os.unlink(tmp_path)
