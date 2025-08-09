from models.user import UserData

class ScoreService:
    def __init__(self):
        pass
    
    def calculate_sti_score(self, user_data: UserData) -> int:
        """
        사용자 데이터를 기반으로 STI 점수를 계산합니다 (100점 만점).
        
        Args:
            user_data (UserData): 사용자 데이터
            
        Returns:
            int: STI 점수 (0-100)
        """
        delivery_score = self._calculate_delivery_score(user_data.delivery)
        solbank_score = self._calculate_solbank_score(user_data.solbank)
        
        total_score = delivery_score + solbank_score
        
        # 최대 100점으로 제한
        return min(total_score, 100)
    
    def _calculate_delivery_score(self, delivery_data) -> int:
        """배달 데이터 기반 점수 계산 (50점 만점)"""
        score = 0
        
        # 배달 횟수 점수 (25점)
        if delivery_data.orders >= 20:
            score += 25
        elif delivery_data.orders >= 10:
            score += 15
        elif delivery_data.orders >= 5:
            score += 10
        else:
            score += 5
        
        # 평균 평점 점수 (15점)
        if delivery_data.avg_rating >= 4.8:
            score += 15
        elif delivery_data.avg_rating >= 4.5:
            score += 10
        elif delivery_data.avg_rating >= 4.0:
            score += 5
        # 4.0 미만은 0점
        
        # 리뷰 수 점수 (10점)
        if delivery_data.reviews >= 20:
            score += 10
        elif delivery_data.reviews >= 10:
            score += 7
        elif delivery_data.reviews >= 5:
            score += 5
        else:
            score += 2
        
        return score
    
    def _calculate_solbank_score(self, solbank_data) -> int:
        """SOL 뱅크 데이터 기반 점수 계산 (50점 만점)"""
        score = 0
        
        # 이체 횟수 점수 (20점)
        if solbank_data.transfer_count >= 50:
            score += 20
        elif solbank_data.transfer_count >= 30:
            score += 15
        elif solbank_data.transfer_count >= 20:
            score += 10
        else:
            score += 5
        
        # 적금 상품 가입 점수 (15점)
        if solbank_data.savings_accounts >= 3:
            score += 15
        elif solbank_data.savings_accounts == 2:
            score += 10
        elif solbank_data.savings_accounts == 1:
            score += 5
        # 0개는 0점
        
        # 계좌 유지기간 점수 (15점)
        if solbank_data.account_age_months >= 24:
            score += 15
        elif solbank_data.account_age_months >= 12:
            score += 10
        elif solbank_data.account_age_months >= 6:
            score += 5
        # 6개월 미만은 0점
        
        return score
    
    def get_score_breakdown(self, user_data: UserData) -> dict:
        """
        점수 계산 세부 내역을 반환합니다.
        
        Args:
            user_data (UserData): 사용자 데이터
            
        Returns:
            dict: 점수 세부 내역
        """
        delivery_score = self._calculate_delivery_score(user_data.delivery)
        solbank_score = self._calculate_solbank_score(user_data.solbank)
        total_score = min(delivery_score + solbank_score, 100)
        
        return {
            'total_score': total_score,
            'delivery_score': delivery_score,
            'solbank_score': solbank_score,
            'breakdown': {
                'delivery': {
                    'orders_score': self._get_orders_score(user_data.delivery.orders),
                    'rating_score': self._get_rating_score(user_data.delivery.avg_rating),
                    'reviews_score': self._get_reviews_score(user_data.delivery.reviews)
                },
                'solbank': {
                    'transfer_score': self._get_transfer_score(user_data.solbank.transfer_count),
                    'savings_score': self._get_savings_score(user_data.solbank.savings_accounts),
                    'account_age_score': self._get_account_age_score(user_data.solbank.account_age_months)
                }
            }
        }
    
    def _get_orders_score(self, orders: int) -> int:
        if orders >= 20: return 25
        elif orders >= 10: return 15
        elif orders >= 5: return 10
        else: return 5
    
    def _get_rating_score(self, rating: float) -> int:
        if rating >= 4.8: return 15
        elif rating >= 4.5: return 10
        elif rating >= 4.0: return 5
        else: return 0
    
    def _get_reviews_score(self, reviews: int) -> int:
        if reviews >= 20: return 10
        elif reviews >= 10: return 7
        elif reviews >= 5: return 5
        else: return 2
    
    def _get_transfer_score(self, transfers: int) -> int:
        if transfers >= 50: return 20
        elif transfers >= 30: return 15
        elif transfers >= 20: return 10
        else: return 5
    
    def _get_savings_score(self, savings: int) -> int:
        if savings >= 3: return 15
        elif savings == 2: return 10
        elif savings == 1: return 5
        else: return 0
    
    def _get_account_age_score(self, months: int) -> int:
        if months >= 24: return 15
        elif months >= 12: return 10
        elif months >= 6: return 5
        else: return 0 