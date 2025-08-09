from flask import Blueprint, request, jsonify
from services.user_service import UserService
from services.score_service import ScoreService
from services.nft_service import NFTService

nft_bp = Blueprint('nft', __name__)

# 서비스 인스턴스 초기화
user_service = UserService()
score_service = ScoreService()
nft_service = NFTService()

@nft_bp.route('/create', methods=['POST'])
def create_nft():
    """
    사용자의 Trust NFT를 발행합니다.
    
    요청 예시:
    {
        "username": "kimjunho",
        "wallet_address": "0x1234abcd...ef56"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': '요청 데이터가 없습니다.'
            }), 400
        
        username = data.get('username')
        wallet_address = data.get('wallet_address')
        
        if not username:
            return jsonify({
                'status': 'error',
                'message': '사용자 이름이 필요합니다.'
            }), 400
        
        if not wallet_address:
            return jsonify({
                'status': 'error',
                'message': '지갑 주소가 필요합니다.'
            }), 400
        
        # 사용자 데이터 로딩
        user_data = user_service.load_user_data(username)
        if not user_data:
            return jsonify({
                'status': 'error',
                'message': f'사용자 "{username}"을 찾을 수 없습니다.'
            }), 404
        
        # STI 점수 계산
        sti_score = score_service.calculate_sti_score(user_data)
        
        # 실제 블록체인에서 NFT 민팅
        mint_result = nft_service.mint_nft_on_blockchain(user_data, sti_score, wallet_address)
        
        if not mint_result['success']:
            return jsonify({
                'status': 'error',
                'message': f'NFT 민팅 실패: {mint_result["error"]}',
                'error_type': mint_result.get('error_type', 'Unknown')
            }), 500
        
        return jsonify({
            'status': 'success',
            'message': 'NFT가 성공적으로 발행되었습니다.',
            'nft': {
                'username': username,
                'sti_score': sti_score,
                'platforms': ['SOL Bank', '땡겨요'],
                'token_id': mint_result['token_id'],
                'transaction_hash': mint_result['transaction_hash'],
                'block_number': mint_result['block_number'],
                'gas_used': mint_result['gas_used'],
                'wallet_address': wallet_address,
                'metadata': mint_result['metadata'],
                'metadata_uri': mint_result['metadata_uri']
            }
        }), 201
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'서버 오류가 발생했습니다: {str(e)}'
        }), 500

@nft_bp.route('/view/<username>', methods=['GET'])
def view_nft(username):
    """
    사용자의 Trust NFT 메타데이터를 조회합니다.
    
    Args:
        username (str): 사용자 이름
    """
    try:
        # NFT 데이터 조회
        nft_data = nft_service.get_nft_data(username)
        
        if not nft_data:
            return jsonify({
                'status': 'error',
                'message': f'사용자 "{username}"의 NFT를 찾을 수 없습니다.'
            }), 404
        
        return jsonify({
            'status': 'success',
            'nft': {
                'username': nft_data['username'],
                'sti_score': nft_data['sti_score'],
                'nft_id': nft_data['token_id'],  # quasic-frontend 호환성을 위해 nft_id로 매핑
                'token_id': nft_data['token_id'],  # 기존 호환성 유지
                'owner': nft_data['owner'],
                'issued_at': nft_data['issued_at'],
                'is_active': nft_data['is_active'],
                'platforms': ['SOL Bank', '땡겨요'],
                'metadata_uri': nft_data['metadata_uri'],
                'metadata': nft_data['metadata']
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'서버 오류가 발생했습니다: {str(e)}'
        }), 500

@nft_bp.route('/score/<username>', methods=['GET'])
def get_score_breakdown(username):
    """
    사용자의 STI 점수 세부 내역을 조회합니다.
    
    Args:
        username (str): 사용자 이름
    """
    try:
        # 사용자 데이터 로딩
        user_data = user_service.load_user_data(username)
        if not user_data:
            return jsonify({
                'status': 'error',
                'message': f'사용자 "{username}"을 찾을 수 없습니다.'
            }), 404
        
        # 점수 세부 내역 계산
        score_breakdown = score_service.get_score_breakdown(user_data)
        
        return jsonify({
            'status': 'success',
            'username': username,
            'score_breakdown': score_breakdown
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'서버 오류가 발생했습니다: {str(e)}'
        }), 500

@nft_bp.route('/users', methods=['GET'])
def get_all_users():
    """모든 사용자 목록을 반환합니다."""
    try:
        # quasic-frontend 호환성을 위해 단순한 사용자명 배열 반환
        users_data = user_service.get_all_users_data()
        users_list = [user.username for user in users_data]
        
        return jsonify({
            'status': 'success',
            'users': users_list,
            'count': len(users_list)
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'서버 오류가 발생했습니다: {str(e)}'
        }), 500

@nft_bp.route('/blockchain/status', methods=['GET'])
def get_blockchain_status():
    """블록체인 연결 상태를 확인합니다."""
    try:
        status = nft_service.blockchain_service.check_connection()
        
        return jsonify({
            'status': 'success',
            'blockchain': status
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'블록체인 상태 확인 실패: {str(e)}'
        }), 500

@nft_bp.route('/debug/<username>', methods=['GET'])
def debug_nft(username):
    """NFT 디버깅 정보를 조회합니다."""
    try:
        blockchain_service = nft_service.blockchain_service
        ipfs_service = nft_service.ipfs_service
        
        # 1. 사용자명으로 토큰 ID 조회
        try:
            token_id = blockchain_service.contract.functions.usernameToTokenId(username).call()
        except Exception as e:
            token_id = f"조회 실패: {e}"
        
        # 2. 전체 공급량 조회
        try:
            total_supply = blockchain_service.contract.functions.totalSupply().call()
        except Exception as e:
            total_supply = f"조회 실패: {e}"
        
        # 3. IPFS 상태 조회
        ipfs_status = ipfs_service.get_status()
        
        # 4. 컨트랙트 정보
        debug_info = {
            'username': username,
            'token_id_from_mapping': token_id,
            'total_supply': total_supply,
            'contract_address': blockchain_service.contract_address,
            'blockchain_connected': blockchain_service.web3.is_connected(),
            'ipfs_status': ipfs_status
        }
        
        return jsonify({
            'status': 'success',
            'debug_info': debug_info
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'디버깅 실패: {str(e)}'
        }), 500 