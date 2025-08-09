# TrustNFT 스마트 컨트랙트 문서

## 개요
TrustNFT는 신한 자체 신뢰 점수(STI Score)를 기반으로 한 Soulbound Token(SBT) 스마트 컨트랙트입니다. 이 컨트랙트는 ERC721 표준을 기반으로 하되, 전송이 불가능한 Soulbound Token으로 구현되었습니다.

## 컨트랙트 정보
- **이름**: Quasic TrustPoint NFT
- **심볼**: QTN
- **표준**: ERC721 (Soulbound Token)
- **네트워크**: Ethereum (테스트넷/메인넷)
- **컴파일러**: Solidity 0.8.19
- **최적화**: 활성화 (runs: 200)

## 주요 기능

### 1. NFT 민팅
```solidity
function mintTrustNFT(
    address to,
    string memory username,
    uint8 stiScore,
    string memory metadataURI
) external onlyOwner
```

**파라미터:**
- `to`: NFT를 받을 주소
- `username`: 사용자 이름
- `stiScore`: STI 점수 (0-100)
- `metadataURI`: 메타데이터 URI

**제한사항:**
- 소유자만 호출 가능
- 사용자당 1개의 NFT만 발행 가능
- 지갑당 1개의 NFT만 발행 가능
- STI 점수는 0-100 범위

### 2. NFT 조회
```solidity
function getNFTByUsername(string memory username) 
    external view returns (uint256 tokenId, TrustData memory nftData)

function getNFTByWallet(address wallet) 
    external view returns (uint256 tokenId, TrustData memory nftData)
```

### 3. NFT 관리
```solidity
function deactivateNFT(uint256 tokenId, string memory reason) external onlyOwner
function reactivateNFT(uint256 tokenId) external onlyOwner
function updateSTIScore(uint256 tokenId, uint8 newScore) external onlyOwner
```

## 데이터 구조

### TrustData
```solidity
struct TrustData {
    string username;        // 사용자 이름
    uint8 stiScore;         // STI 점수 (0-100)
    string metadataURI;     // 메타데이터 URI
    uint256 issuedAt;       // 발행 시간
    bool isActive;          // 활성 상태
}
```

## Soulbound Token 특성

### 전송 방지
- `transferFrom()`: 전송 불가
- `safeTransferFrom()`: 전송 불가
- `approve()`: 승인 불가
- `setApprovalForAll()`: 승인 불가

### 민팅만 허용
- 새로운 NFT 발행은 가능
- 기존 NFT의 전송은 불가능

## 이벤트

### TrustNFTMinted
```solidity
event TrustNFTMinted(
    uint256 indexed tokenId,
    address indexed owner,
    string username,
    uint8 stiScore,
    string metadataURI
);
```

### TrustNFTDeactivated
```solidity
event TrustNFTDeactivated(uint256 indexed tokenId, string reason);
```

## 에러 처리

### 사용자 정의 에러
```solidity
error UserAlreadyHasNFT(string username);
error WalletAlreadyHasNFT(address wallet);
error InvalidSTIScore(uint8 score);
error NFTNotActive(uint256 tokenId);
error TransferNotAllowed();
```

## 배포 및 사용

### 1. 컨트랙트 배포
```bash
cd contracts
npm install
npx hardhat compile
npx hardhat run scripts/deploy.js --network <network>
```

### 2. 컨트랙트 상호작용
```javascript
// 컨트랙트 인스턴스 생성
const TrustNFT = await ethers.getContractFactory("TrustNFT");
const trustNFT = await TrustNFT.deploy();

// NFT 민팅
await trustNFT.mintTrustNFT(
    userAddress,
    "kimjunho",
    84,
    "ipfs://Qm..."
);

// NFT 조회
const [tokenId, nftData] = await trustNFT.getNFTByUsername("kimjunho");
```

## 보안 고려사항

### 1. 접근 제어
- 민팅은 소유자만 가능
- 관리 기능은 소유자만 가능

### 2. 데이터 검증
- STI 점수 범위 검증 (0-100)
- 중복 발행 방지
- 활성 상태 확인

### 3. Soulbound 특성
- 전송 불가능
- 승인 불가능
- 민팅만 허용

## 가스 최적화

### 1. 컴파일러 최적화
- Solidity 0.8.19 사용
- 최적화 활성화 (runs: 200)

### 2. 스토리지 최적화
- 효율적인 매핑 구조 사용
- 불필요한 스토리지 접근 최소화

## 테스트

### 테스트 실행
```bash
# 단위 테스트
npx hardhat test

# 배포 테스트
cd test
python contract_deploy.py

# 통합 테스트
python integration_test.py
```

### 주요 테스트 케이스
1. NFT 민팅 테스트
2. 중복 발행 방지 테스트
3. 전송 방지 테스트
4. 점수 업데이트 테스트
5. 활성화/비활성화 테스트

## 네트워크 지원

### 로컬 개발
- Hardhat Network
- Localhost Network

### 테스트넷
- Sepolia Testnet

### 메인넷
- Ethereum Mainnet (준비 중)

## 환경별 주의사항

### Windows 환경
- Hardhat 네트워크 시작 시 포트 충돌 가능성
- web3.py 라이브러리 버전 호환성 문제
- 해결방법: `pip uninstall web3 eth-account -y && pip install -r requirements.txt`

### Linux/macOS 환경
- 일반적으로 문제없이 작동
- 표준 Unix 환경에서 정상 동작

## 라이센스
MIT License 