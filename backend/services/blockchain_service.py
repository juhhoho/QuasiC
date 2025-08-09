import json
import os
from typing import Dict, Any, Optional
from web3 import Web3
from web3.middleware import geth_poa_middleware

class BlockchainService:
    """실제 블록체인 네트워크와 연동하는 서비스"""
    
    def __init__(self):
        # Hardhat 로컬 네트워크 연결
        self.web3 = Web3(Web3.HTTPProvider('http://localhost:8545'))
        
        # POA 네트워크 미들웨어 추가 (Hardhat 호환성)
        self.web3.middleware_onion.inject(geth_poa_middleware, layer=0)
        
        # 컨트랙트 설정 로드
        self.contract_address = "0x5FbDB2315678afecb367f032d93F642f64180aa3"
        self.contract_abi = self._load_contract_abi()
        
        # 컨트랙트 인스턴스 생성
        self.contract = self.web3.eth.contract(
            address=self.contract_address,
            abi=self.contract_abi
        )
        
        # 기본 계정 설정 (Hardhat 첫 번째 계정 사용)
        self.owner_account = self.web3.eth.accounts[0]
        
    def _load_contract_abi(self) -> list:
        """컨트랙트 ABI를 로드합니다."""
        abi_path = os.path.join(
            os.path.dirname(__file__), 
            '..', '..', 'contracts', 'artifacts', 'contracts', 'TrustNFT.sol', 'TrustNFT.json'
        )
        
        try:
            with open(abi_path, 'r', encoding='utf-8') as f:
                contract_data = json.load(f)
                return contract_data['abi']
        except FileNotFoundError:
            raise FileNotFoundError(f"컨트랙트 ABI 파일을 찾을 수 없습니다: {abi_path}")
        except KeyError:
            raise ValueError("ABI 데이터를 찾을 수 없습니다.")
    
    def check_connection(self) -> Dict[str, Any]:
        """블록체인 연결 상태를 확인합니다."""
        try:
            is_connected = self.web3.is_connected()
            latest_block = self.web3.eth.block_number if is_connected else None
            
            return {
                'connected': is_connected,
                'network': 'Hardhat Local Network',
                'chain_id': self.web3.eth.chain_id if is_connected else None,
                'latest_block': latest_block,
                'contract_address': self.contract_address,
                'owner_account': self.owner_account
            }
        except Exception as e:
            return {
                'connected': False,
                'error': str(e)
            }
    
    def mint_trust_nft(
        self, 
        to_address: str, 
        username: str, 
        sti_score: int, 
        metadata_uri: str
    ) -> Dict[str, Any]:
        """
        실제 Trust NFT를 민팅합니다.
        
        Args:
            to_address (str): NFT를 받을 지갑 주소
            username (str): 사용자명
            sti_score (int): STI 점수 (0-100)
            metadata_uri (str): 메타데이터 URI
            
        Returns:
            dict: 트랜잭션 결과
        """
        try:
            # 연결 확인
            if not self.web3.is_connected():
                raise Exception("블록체인 네트워크에 연결할 수 없습니다.")
            
            # 주소 유효성 검사
            if not self.web3.is_address(to_address):
                raise ValueError(f"유효하지 않은 지갑 주소: {to_address}")
            
            # 체크섬 주소로 변환
            to_address = self.web3.to_checksum_address(to_address)
            
            # 가스 추정
            gas_estimate = self.contract.functions.mintTrustNFT(
                to_address, username, sti_score, metadata_uri
            ).estimate_gas({'from': self.owner_account})
            
            # 트랜잭션 빌드
            transaction = self.contract.functions.mintTrustNFT(
                to_address, username, sti_score, metadata_uri
            ).build_transaction({
                'from': self.owner_account,
                'gas': gas_estimate + 10000,  # 여유분 추가
                'gasPrice': self.web3.to_wei('20', 'gwei'),
                'nonce': self.web3.eth.get_transaction_count(self.owner_account)
            })
            
            # 트랜잭션 전송 (로컬 네트워크에서는 서명 불필요)
            tx_hash = self.web3.eth.send_transaction(transaction)
            
            # 트랜잭션 영수증 대기
            receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash, timeout=60)
            
            # 토큰 ID 조회 (트랜잭션 완료 후 컨트랙트에서 직접 조회)
            token_id = None
            try:
                # 트랜잭션이 완료된 후 컨트랙트에서 토큰 ID 조회
                token_id = self.contract.functions.usernameToTokenId(username).call()
                print(f"토큰 ID 조회 성공: {token_id}")
            except Exception as e:
                print(f"토큰 ID 조회 실패: {e}")
                
            # 이벤트 로그도 시도해보기
            mint_event = None
            if receipt.logs:
                try:
                    mint_events = self.contract.events.TrustNFTMinted().process_receipt(receipt)
                    if mint_events:
                        mint_event = mint_events[0]
                        event_token_id = mint_event['args']['tokenId']
                        print(f"이벤트에서 토큰 ID: {event_token_id}")
                        if token_id is None:
                            token_id = event_token_id
                except Exception as e:
                    print(f"이벤트 파싱 실패: {e}")
            
            return {
                'success': True,
                'transaction_hash': tx_hash.hex(),
                'block_number': receipt.blockNumber,
                'gas_used': receipt.gasUsed,
                'token_id': token_id,
                'to_address': to_address,
                'username': username,
                'sti_score': sti_score,
                'metadata_uri': metadata_uri
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }
    
    def get_nft_data(self, token_id: int) -> Optional[Dict[str, Any]]:
        """
        토큰 ID로 NFT 데이터를 조회합니다.
        
        Args:
            token_id (int): 토큰 ID
            
        Returns:
            dict: NFT 데이터 또는 None
        """
        try:
            # 토큰 존재 확인
            owner = self.contract.functions.ownerOf(token_id).call()
            trust_data = self.contract.functions.trustData(token_id).call()
            
            return {
                'token_id': token_id,
                'owner': owner,
                'username': trust_data[0],
                'sti_score': trust_data[1],
                'metadata_uri': trust_data[2],
                'issued_at': trust_data[3],
                'is_active': trust_data[4]
            }
            
        except Exception:
            return None
    
    def get_nft_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """
        사용자명으로 NFT 데이터를 조회합니다.
        
        Args:
            username (str): 사용자명
            
        Returns:
            dict: NFT 데이터 또는 None
        """
        try:
            token_id = self.contract.functions.usernameToTokenId(username).call()
            print(f"사용자 {username}의 토큰 ID: {token_id}")
            
            # 토큰 ID가 유효한지 확인 (존재하는 토큰인지)
            try:
                owner = self.contract.functions.ownerOf(token_id).call()
                print(f"토큰 {token_id}의 소유자: {owner}")
                return self.get_nft_data(token_id)
            except Exception as e:
                print(f"토큰 {token_id} 조회 실패: {e}")
                return None
            
        except Exception as e:
            print(f"사용자명으로 토큰 조회 실패: {e}")
            return None
    
    def get_total_supply(self) -> int:
        """전체 NFT 발행량을 조회합니다."""
        try:
            return self.contract.functions.totalSupply().call()
        except Exception:
            return 0