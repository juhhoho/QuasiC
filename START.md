# QuasiC 프로젝트 시작 가이드

> 💡 **이 가이드는 컴퓨터에 아무것도 설치되어 있지 않은 상태에서 시작한다고 가정합니다.**

## 📋 **사전 준비사항 설치**

### 1️⃣ **Node.js 설치**
```bash
# https://nodejs.org/en/ 에서 LTS 버전 다운로드 및 설치
# 설치 후 확인:
node --version  # v18.0.0 이상
npm --version   # 9.0.0 이상
```

### 2️⃣ **Python 설치**
```bash
# https://www.python.org/downloads/ 에서 Python 3.8+ 다운로드 및 설치
# 설치 후 확인:
python --version  # Python 3.8.0 이상
pip --version     # pip 21.0 이상
```

### 3️⃣ **Git 설치** (선택사항)
```bash
# https://git-scm.com/downloads 에서 다운로드 및 설치
git --version
```

## 🚀 **프로젝트 실행 방법**

### **Step 1: 프로젝트 다운로드**
```bash
# Git 사용하는 경우:
git clone <repository-url>
cd quasic

# 또는 ZIP 파일 다운로드 후 압축 해제
```

### **Step 2: Node.js 의존성 설치**
```bash
cd contracts
npm install
```

### **Step 3: Python 의존성 설치**
```bash
cd ../backend
pip install -r requirements.txt
```

### **Step 4: React 의존성 설치**
```bash
cd ../frontend
npm install
```

### **Step 5: IPFS 설치 및 실행** (선택사항)

#### **IPFS 설치**
1. **직접 다운로드 방법 (권장)**:
   - https://github.com/ipfs/kubo/releases/latest 접속
   - `kubo_v0.24.0_windows-amd64.zip` 다운로드
   - 압축 해제 후 `kubo` 폴더를 `C:\ipfs`로 이동
   - 환경변수 PATH에 `C:\ipfs` 추가
   - 새 터미널에서 `ipfs --version` 확인

#### **IPFS 초기화 및 실행**
```bash
# 초기화 (최초 1회만)
ipfs init

# IPFS 데몬 실행 (별도 터미널에서 계속 실행)
ipfs daemon
```

**참고**: IPFS 없이도 프로젝트는 정상 작동합니다. (자동으로 로컬 저장소 사용)

## 🎯 **서비스 실행**

### **터미널 1: Hardhat 블록체인 네트워크 시작**
```bash
cd contracts
npm run node
```
**중요**: 이 터미널은 계속 열어두어야 합니다.

### **터미널 2: 스마트 컨트랙트 배포**
```bash
cd contracts
npm run deploy:localhost
```

**배포 완료 후 나오는 컨트랙트 주소를 복사하세요!**
```
컨트랙트 주소: 0x5FbDB2315678afecb367f032d93F642f64180aa3
```

### **터미널 3: 컨트랙트 주소 업데이트**
`backend/services/blockchain_service.py` 파일을 열고 18번째 줄을 수정:
```python
self.contract_address = "새로운_컨트랙트_주소"
```

### **터미널 4: Flask API 서버 실행**
```bash
cd backend
python app.py
```

### **터미널 5: React 웹 애플리케이션 실행**
```bash
cd frontend
npm start
```
> ✅ **웹 애플리케이션이 http://localhost:3000 에서 자동으로 열립니다**

## 🧪 **테스트 및 확인**

### **1. 시스템 상태 확인**
```bash
# 블록체인 연결 상태
curl http://localhost:5000/nft/blockchain/status

# IPFS 포함 전체 상태 (IPFS 설치한 경우)
curl http://localhost:5000/nft/debug/test
```

### **2. NFT 민팅 테스트**
```bash
curl -X POST http://localhost:5000/nft/create \
  -H "Content-Type: application/json" \
  -d '{
    "username": "kimjunho",
    "wallet_address": "0x70997970C51812dc3A010C7d01b50e0d17dc79C8"
  }'
```

**성공 시 응답 예시**:
```json
{
  "status": "success",
  "nft": {
    "token_id": 1,
    "transaction_hash": "0x실제트랜잭션해시...",
    "block_number": 2,
    "sti_score": 77
  }
}
```

### **3. NFT 조회 테스트**
```bash
curl http://localhost:5000/nft/view/kimjunho
```

## 🖥️ **Frontend 실행 (선택사항)**

백엔드가 실행 중인 상태에서 웹 UI를 통해 QuasiC을 사용할 수 있습니다.

### **1. Frontend 디렉토리로 이동**
```bash
cd frontend
```

### **2. 의존성 설치**
```bash
npm i
```

### **3. 개발 서버 실행**
```bash
npm run dev
```

### **4. 브라우저에서 접속**
- **URL**: http://localhost:8080
- 사용자 목록 조회, NFT 생성, STI 점수 확인 등의 기능을 웹 UI로 이용할 수 있습니다.

## 🎮 **사용 가능한 테스트 사용자**

| 사용자명 | STI 점수 | 특징 |
|----------|----------|------|
| kimjunho | 77점 | 균형잡힌 사용자 |
| leesumin | 17점 | 신규 사용자 |
| parkhyunjin | 100점 | 최고 등급 사용자 |
| choiseungmin | 52점 | 중간 등급 사용자 |
| kimyuna | 85점 | 우수 사용자 |



## 🎯 **성공 확인 체크리스트**

### Backend 설정
- [ ] Node.js와 npm 설치 완료
- [ ] Python과 pip 설치 완료
- [ ] `npm install` 성공 (contracts 디렉토리)
- [ ] `pip install -r requirements.txt` 성공 (backend 디렉토리)
- [ ] Hardhat 네트워크 실행 중
- [ ] 스마트 컨트랙트 배포 성공
- [ ] 컨트랙트 주소 업데이트 완료
- [ ] Flask 서버 실행 중
- [ ] NFT 민팅 테스트 성공

### Frontend 설정 (선택사항)
- [ ] `frontend` 디렉토리로 이동
- [ ] `npm install` 성공 (frontend 디렉토리)
- [ ] `npm run dev` 실행 성공
- [ ] http://localhost:8080 접속 확인
- [ ] NFT 조회 테스트 성공

모든 체크리스트가 완료되면 QuasiC 프로젝트가 성공적으로 실행된 것입니다! 🎉

---