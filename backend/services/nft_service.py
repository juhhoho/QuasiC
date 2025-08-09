import json
import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from models.user import UserData
from .blockchain_service import BlockchainService
from .ipfs_service import IPFSService

class NFTService:
    def __init__(self):
        # 블록체인 서비스 초기화
        self.blockchain_service = BlockchainService()
        
        # IPFS 서비스 초기화
        self.ipfs_service = IPFSService()
        
        # 메타데이터 백업 저장소 (IPFS 연결 실패 시 사용)
        self.metadata_storage = {}
    
    def create_nft_metadata(self, user_data: UserData, sti_score: int, wallet_address: str) -> Dict[str, Any]:
        """
        NFT 메타데이터를 생성합니다.
        
        Args:
            user_data (UserData): 사용자 데이터
            sti_score (int): STI 점수
            wallet_address (str): 지갑 주소
            
        Returns:
            dict: NFT 메타데이터
        """
        metadata = {
            "name": "Quasic TrustPoint NFT",
            "description": f"신한 자체 신뢰 점수 기반 NFT - {user_data.username}",
            "image": f"https://ipfs.io/ipfs/Qm.../{user_data.username}_trust.png",  # 실제 IPFS 해시로 대체
            "attributes": [
                {
                    "trait_type": "STI Score",
                    "value": sti_score,
                    "max_value": 100
                },
                {
                    "trait_type": "Username",
                    "value": user_data.username
                },
                {
                    "trait_type": "Platforms",
                    "value": ["SOL Bank", "땡겨요"]
                },
                {
                    "trait_type": "Delivery Orders",
                    "value": user_data.delivery.orders
                },
                {
                    "trait_type": "Average Rating",
                    "value": user_data.delivery.avg_rating
                },
                {
                    "trait_type": "Transfer Count",
                    "value": user_data.solbank.transfer_count
                },
                {
                    "trait_type": "Savings Accounts",
                    "value": user_data.solbank.savings_accounts
                }
            ],
            "external_url": f"https://quasic.com/nft/{user_data.username}",
            "background_color": "000000",
            "animation_url": ""
        }
        
        return metadata
    

    
    def get_nft_data(self, username: str) -> Optional[Dict[str, Any]]:
        """
        사용자의 NFT 데이터를 블록체인에서 조회합니다.
        
        Args:
            username (str): 사용자 이름
            
        Returns:
            dict: NFT 데이터 또는 None
        """
        try:
            # 블록체인에서 NFT 조회
            nft_data = self.blockchain_service.get_nft_by_username(username)
            
            if not nft_data:
                return None
            
            # 메타데이터 조회 (IPFS 우선, 로컬 저장소 백업)
            metadata = None
            metadata_id = nft_data['metadata_uri'].replace('ipfs://', '') if nft_data['metadata_uri'] else None
            
            if metadata_id:
                # 1. IPFS에서 조회 시도
                metadata = self.ipfs_service.get_metadata(metadata_id)
                
                # 2. IPFS 실패 시 로컬 저장소에서 조회
                if metadata is None and metadata_id in self.metadata_storage:
                    metadata = self.metadata_storage[metadata_id]['metadata']
                    print(f"IPFS 조회 실패, 로컬 저장소에서 메타데이터 조회: {metadata_id}")
            
            return {
                'token_id': nft_data['token_id'],
                'username': nft_data['username'],
                'sti_score': nft_data['sti_score'],
                'owner': nft_data['owner'],
                'metadata_uri': nft_data['metadata_uri'],
                'issued_at': nft_data['issued_at'],
                'is_active': nft_data['is_active'],
                'metadata': metadata
            }
            
        except Exception as e:
            print(f"NFT 조회 중 오류 발생: {e}")
            return None
    

    
    def mint_nft_on_blockchain(self, user_data: UserData, sti_score: int, wallet_address: str) -> Dict[str, Any]:
        """
        실제 블록체인에서 NFT를 민팅합니다.
        
        Args:
            user_data (UserData): 사용자 데이터
            sti_score (int): STI 점수
            wallet_address (str): 지갑 주소
            
        Returns:
            dict: 민팅 결과
        """
        try:
            # 1. 메타데이터 생성
            metadata = self.create_nft_metadata(user_data, sti_score, wallet_address)
            
            # 2. 메타데이터 저장 (임시로 로컬 저장, 실제로는 IPFS 업로드)
            metadata_id = self.store_metadata(user_data.username, metadata)
            metadata_uri = f"ipfs://{metadata_id}"  # 실제로는 IPFS 해시
            
            # 3. 블록체인에서 NFT 민팅
            mint_result = self.blockchain_service.mint_trust_nft(
                to_address=wallet_address,
                username=user_data.username,
                sti_score=sti_score,
                metadata_uri=metadata_uri
            )
            
            if mint_result['success']:
                return {
                    'success': True,
                    'transaction_hash': mint_result['transaction_hash'],
                    'token_id': mint_result['token_id'],
                    'block_number': mint_result['block_number'],
                    'gas_used': mint_result['gas_used'],
                    'metadata': metadata,
                    'metadata_uri': metadata_uri
                }
            else:
                return {
                    'success': False,
                    'error': mint_result['error'],
                    'error_type': mint_result.get('error_type', 'Unknown')
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }
    
    def store_metadata(self, username: str, metadata: Dict[str, Any]) -> str:
        """
        메타데이터를 IPFS에 저장하고 해시를 반환합니다.
        IPFS 연결 실패 시 로컬 저장소 사용.
        
        Args:
            username (str): 사용자명
            metadata (dict): 메타데이터
            
        Returns:
            str: IPFS 해시 또는 가짜 해시
        """
        # IPFS에 업로드 시도
        ipfs_hash = self.ipfs_service.upload_metadata(username, metadata)
        
        # 로컬 저장소에도 백업 (IPFS 실패 시 대비)
        self.metadata_storage[ipfs_hash] = {
            'username': username,
            'metadata': metadata,
            'created_at': datetime.now().isoformat(),
            'ipfs_hash': ipfs_hash,
            'is_real_ipfs': self.ipfs_service.is_connected()
        }
        
        return ipfs_hash 