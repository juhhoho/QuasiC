import json
import os
from typing import Optional, List
from models.user import UserData

class UserService:
    def __init__(self):
        self.data_file_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'users_data.json')
        self._load_data()
    
    def _load_data(self):
        """사용자 데이터 JSON 파일을 로드합니다."""
        try:
            with open(self.data_file_path, 'r', encoding='utf-8') as f:
                self.users_data = json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"사용자 데이터 파일을 찾을 수 없습니다: {self.data_file_path}")
        except json.JSONDecodeError:
            raise ValueError("사용자 데이터 JSON 파일 형식이 올바르지 않습니다.")
    
    def load_user_data(self, username: str) -> Optional[UserData]:
        """
        사용자 이름으로 사용자 데이터를 로드합니다.
        
        Args:
            username (str): 사용자 이름
            
        Returns:
            UserData: 사용자 데이터 객체 또는 None (사용자가 존재하지 않는 경우)
        """
        if username not in self.users_data:
            return None
        
        try:
            return UserData.from_dict(username, self.users_data[username])
        except KeyError as e:
            raise ValueError(f"사용자 데이터에서 필수 필드를 찾을 수 없습니다: {e}")
    
    def get_all_users(self) -> List[str]:
        """모든 사용자 이름 목록을 반환합니다."""
        return list(self.users_data.keys())
    
    def get_all_users_data(self) -> List[UserData]:
        """모든 사용자의 전체 데이터를 반환합니다."""
        users = []
        for username in self.users_data.keys():
            user_data = self.load_user_data(username)
            if user_data:
                users.append(user_data)
        return users
    
    def user_exists(self, username: str) -> bool:
        """사용자가 존재하는지 확인합니다."""
        return username in self.users_data 