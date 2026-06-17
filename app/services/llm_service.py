from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
import os

_qa_pipe = None
_sum_pipe = None

def get_qa_pipeline():
    global _qa_pipe
    if _qa_pipe is None:
        _qa_pipe = pipeline(
            "text2text-generation",
            model="google/flan-t5-large",
            max_new_tokens=512
        )
    return _qa_pipe

def get_summary_pipeline():
    global _sum_pipe
    if _sum_pipe is None:
        _sum_pipe = pipeline(
            "summarization",
            model="facebook/bart-large-cnn",
            max_length=300,
            min_length=80,
            do_sample=False
        )
    return _sum_pipe

def answer_question(query: str, context_chunks: list) -> str:
    context = "\n\n".join(c["text"] for c in context_chunks[:3])
    prompt = (
        f"You are a legal assistant. Answer based only on the provided context.\n\n"
        f"Context:\n{context[:2000]}\n\nQuestion: {query}\n\nAnswer:"
    )
    pipe = get_qa_pipeline()
    result = pipe(prompt, max_new_tokens=512)[0]["generated_text"]
    return result.strip()

def summarize_document(full_text: str) -> str:
    # BART has 1024 token limit — truncate
    text = full_text[:3000]
    pipe = get_summary_pipeline()
    result = pipe(text)[0]["summary_text"]
    return result.strip() 
