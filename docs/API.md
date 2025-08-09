# Quasic API 문서

## 개요
Quasic은 준신용 데이터를 바탕으로 신한 자체 신뢰 점수(STI Score)를 산정하고 NFT(SBT)로 발행하는 Web3 기반 대안 신용 플랫폼입니다.

## 기본 정보
- **Base URL**: `http://localhost:5000`
- **Content-Type**: `application/json`

## 엔드포인트

### 1. NFT 발행
**POST** `/nft/create`

사용자의 Trust NFT를 발행합니다.

#### 요청 예시
```json
{
  "username": "kimjunho",
  "wallet_address": "0x1234abcd...ef56"
}
```

#### 응답 예시
```json
{
  "status": "success",
  "message": "NFT가 성공적으로 발행되었습니다.",
  "nft": {
    "username": "kimjunho",
    "sti_score": 84,
    "platforms": ["SOL Bank", "땡겨요"],
    "nft_id": "quasic_kimjunho_20250805101234_abcd1234",
    "nft_tx": "0x4567abcd...8900",
    "wallet_address": "0x1234abcd...ef56",
    "metadata": {
      "name": "Quasic TrustPoint NFT",
      "description": "신한 자체 신뢰 점수 기반 NFT - kimjunho",
      "attributes": [
        {
          "trait_type": "STI Score",
          "value": 84,
          "max_value": 100
        }
      ]
    }
  }
}
```

**상태 코드**: 201 Created (성공 시)

### 2. NFT 조회
**GET** `/nft/view/{username}`

사용자의 Trust NFT 메타데이터를 조회합니다.

#### 응답 예시
```json
{
  "status": "success",
  "nft": {
    "username": "kimjunho",
    "sti_score": 84,
    "issued_at": "2025-08-05T10:12:34.567Z",
    "platforms": ["SOL Bank", "땡겨요"],
    "nft_id": "quasic_kimjunho_20250805101234_abcd1234",
    "metadata": {
      "name": "Quasic TrustPoint NFT",
      "description": "신한 자체 신뢰 점수 기반 NFT - kimjunho"
    }
  }
}
```

### 3. 점수 세부 내역 조회
**GET** `/nft/score/{username}`

사용자의 STI 점수 세부 내역을 조회합니다.

#### 응답 예시
```json
{
  "status": "success",
  "username": "kimjunho",
  "score_breakdown": {
    "total_score": 84,
    "delivery_score": 42,
    "solbank_score": 42,
    "breakdown": {
      "delivery": {
        "orders_score": 15,
        "rating_score": 10,
        "reviews_score": 7
      },
      "solbank": {
        "transfer_score": 15,
        "savings_score": 10,
        "account_age_score": 10
      }
    }
  }
}
```

### 4. 사용자 목록 조회
**GET** `/nft/users`

모든 사용자 목록을 반환합니다.

#### 응답 예시
```json
{
  "status": "success",
  "users": ["kimjunho", "leesumin", "parkhyunjin", "choiseungmin", "kimyuna"],
  "count": 5
}
```

**참고**: 이 엔드포인트는 `quasic-frontend` 호환성을 위해 단순한 사용자명 배열을 반환합니다.

### 5. 헬스 체크
**GET** `/`

서버 상태를 확인합니다.

#### 응답 예시
```json
{
  "status": "success",
  "message": "Quasic API Server is running"
}
```

## STI 점수 산정 기준

### 배달 데이터 (땡겨요) - 50점
- **배달 횟수**: 20회 이상 (25점), 10-19회 (15점), 5-9회 (10점), 5회 미만 (5점)
- **평균 평점**: 4.8 이상 (15점), 4.5-4.7 (10점), 4.0-4.4 (5점), 4.0 미만 (0점)
- **리뷰 수**: 20건 이상 (10점), 10-19건 (7점), 5-9건 (5점), 5건 미만 (2점)

### 금융 데이터 (SOL 뱅크) - 50점
- **이체 횟수**: 50회 이상 (20점), 30-49회 (15점), 20-29회 (10점), 20회 미만 (5점)
- **적금 상품 가입**: 3개 이상 (15점), 2개 (10점), 1개 (5점), 0개 (0점)
- **계좌 유지기간**: 24개월 이상 (15점), 12-23개월 (10점), 6-11개월 (5점), 6개월 미만 (0점)

## 에러 코드

| 상태 코드 | 설명 |
|-----------|------|
| 400 | 잘못된 요청 (필수 파라미터 누락 등) |
| 404 | 리소스를 찾을 수 없음 |
| 409 | 중복 리소스 (이미 NFT가 발행된 사용자) |
| 422 | 유효하지 않은 데이터 (잘못된 지갑 주소 형식 등) |
| 500 | 서버 내부 오류 |

## 테스트용 사용자 데이터

다음 사용자들의 샘플 데이터가 제공됩니다:
- `kimjunho` - STI Score: 84
- `leesumin` - STI Score: 24
- `parkhyunjin` - STI Score: 95
- `choiseungmin` - STI Score: 52
- `kimyuna` - STI Score: 77

## 테스트 방법

### API 테스트
```bash
cd test
python api_test.py
```

### 간단한 통합 테스트 (API만)
```bash
cd test
python integration_test_simple.py
```

### 전체 통합 테스트 (API + Smart Contract)
```bash
cd test
python integration_test.py
```

## 환경별 주의사항

### Windows 환경
- web3 라이브러리 버전 호환성 문제가 있을 수 있습니다
- 문제 발생 시: `pip uninstall web3 eth-account -y && pip install -r requirements.txt`

### Linux/macOS 환경
- 일반적으로 문제없이 작동합니다 