from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

def create_app():
    load_dotenv()
    app = Flask(__name__)
    CORS(app)
    
    from app.routes.upload    import upload_bp
    from app.routes.query     import query_bp
    from app.routes.summarize import summarize_bp
    from app.routes.voice     import voice_bp
    from app.routes.documents import docs_bp
    
    app.register_blueprint(upload_bp,    url_prefix='/api')
    app.register_blueprint(query_bp,     url_prefix='/api')
    app.register_blueprint(summarize_bp, url_prefix='/api')
    app.register_blueprint(voice_bp,     url_prefix='/api')
    app.register_blueprint(docs_bp,      url_prefix='/api')
    
    return app
