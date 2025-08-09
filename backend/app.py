import asyncio
import sys

# Windows에서 Web3.py asyncio 이슈 해결
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from flask import Flask
from flask_cors import CORS
from routes.nft_routes import nft_bp

def create_app():
    app = Flask(__name__)
    
    # CORS 설정
    CORS(app)
    
    # 블루프린트 등록
    app.register_blueprint(nft_bp, url_prefix='/nft')
    
    @app.route('/')
    def health_check():
        return {'status': 'success', 'message': 'Quasic API Server is running'}
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000) 