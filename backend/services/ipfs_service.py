import json
import os
from typing import Dict, Any, Optional
import ipfshttpclient
from datetime import datetime

class IPFSService:
    """IPFS 연동 서비스"""
    
    def __init__(self):
        # 로컬 IPFS 노드 연결 (기본: localhost:5001)
        self.ipfs_endpoint = os.getenv('IPFS_ENDPOINT', '/ip4/127.0.0.1/tcp/5001')
        self.client = None
        self._connect()
    
    def _connect(self):
        """IPFS 노드에 연결합니다."""
        try:
            self.client = ipfshttpclient.connect(self.ipfs_endpoint)
            # 연결 테스트
            version = self.client.version()
            print(f"IPFS 연결 성공: {version}")
        except Exception as e:
            print(f"IPFS 연결 실패: {e}")
            print("로컬 IPFS 노드가 실행 중인지 확인하세요: ipfs daemon")
            self.client = None
    
    def is_connected(self) -> bool:
        """IPFS 연결 상태를 확인합니다."""
        if not self.client:
            return False
        
        try:
            self.client.version()
            return True
        except Exception:
            return False
    
    def upload_json(self, data: Dict[str, Any]) -> Optional[str]:
        """
        JSON 데이터를 IPFS에 업로드합니다.
        
        Args:
            data (dict): 업로드할 JSON 데이터
            
        Returns:
            str: IPFS 해시 또는 None (실패 시)
        """
        if not self.is_connected():
            print("IPFS 연결이 없습니다. 로컬 저장소 사용")
            return None
        
        try:
            # JSON 데이터를 IPFS에 업로드
            result = self.client.add_json(data)
            print(f"IPFS 업로드 성공: {result}")
            return result
            
        except Exception as e:
            print(f"IPFS 업로드 실패: {e}")
            return None
    
    def download_json(self, ipfs_hash: str) -> Optional[Dict[str, Any]]:
        """
        IPFS 해시로 JSON 데이터를 다운로드합니다.
        
        Args:
            ipfs_hash (str): IPFS 해시
            
        Returns:
            dict: JSON 데이터 또는 None (실패 시)
        """
        if not self.is_connected():
            return None
        
        try:
            # IPFS에서 JSON 데이터 다운로드
            data = self.client.get_json(ipfs_hash)
            return data
            
        except Exception as e:
            print(f"IPFS 다운로드 실패: {e}")
            return None
    
    def upload_metadata(self, username: str, metadata: Dict[str, Any]) -> str:
        """
        NFT 메타데이터를 IPFS에 업로드합니다.
        
        Args:
            username (str): 사용자명
            metadata (dict): NFT 메타데이터
            
        Returns:
            str: IPFS 해시 또는 가짜 해시 (IPFS 연결 실패 시)
        """
        # 메타데이터에 타임스탬프 추가
        enhanced_metadata = {
            **metadata,
            "uploaded_at": datetime.now().isoformat(),
            "uploaded_by": "Quasic Backend Service"
        }
        
        # IPFS 업로드 시도
        ipfs_hash = self.upload_json(enhanced_metadata)
        
        if ipfs_hash:
            print(f"사용자 {username}의 메타데이터가 IPFS에 업로드됨: {ipfs_hash}")
            return ipfs_hash
        else:
            # IPFS 연결 실패 시 가짜 해시 생성 (기존 동작 유지)
            import uuid
            fake_hash = f"Qm{uuid.uuid4().hex[:40]}"
            print(f"IPFS 연결 실패, 가짜 해시 생성: {fake_hash}")
            return fake_hash
    
    def get_metadata(self, ipfs_hash: str) -> Optional[Dict[str, Any]]:
        """
        IPFS 해시로 메타데이터를 조회합니다.
        
        Args:
            ipfs_hash (str): IPFS 해시
            
        Returns:
            dict: 메타데이터 또는 None
        """
        # 가짜 해시인지 확인 (Qm + 40자리 hex)
        if ipfs_hash.startswith('Qm') and len(ipfs_hash) == 42:
            try:
                # UUID 형태인지 확인 (가짜 해시)
                uuid_part = ipfs_hash[2:]  # Qm 제거
                int(uuid_part, 16)  # hex 변환 시도
                if len(uuid_part) == 40:
                    print(f"가짜 IPFS 해시 감지: {ipfs_hash}")
                    return None
            except ValueError:
                pass  # 진짜 IPFS 해시일 수 있음
        
        # IPFS에서 다운로드 시도
        return self.download_json(ipfs_hash)
    
    def get_status(self) -> Dict[str, Any]:
        """IPFS 서비스 상태를 반환합니다."""
        if not self.is_connected():
            return {
                "connected": False,
                "endpoint": self.ipfs_endpoint,
                "error": "IPFS 노드에 연결할 수 없습니다"
            }
        
        try:
            version_info = self.client.version()
            peers = len(self.client.swarm.peers())
            
            return {
                "connected": True,
                "endpoint": self.ipfs_endpoint,
                "version": version_info.get('Version', 'Unknown'),
                "peers": peers,
                "status": "정상 작동"
            }
        except Exception as e:
            return {
                "connected": False,
                "endpoint": self.ipfs_endpoint,
                "error": str(e)
            }