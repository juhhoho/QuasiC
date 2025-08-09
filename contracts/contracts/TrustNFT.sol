// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Counters.sol";
import "@openzeppelin/contracts/utils/Strings.sol";

/**
 * @title TrustNFT
 * @dev 신한 자체 신뢰 점수 기반 Soulbound Token (SBT)
 * @notice 전송이 불가능한 NFT로 신용 점수를 블록체인에 기록
 */
contract TrustNFT is ERC721, Ownable {
    using Counters for Counters.Counter;
    using Strings for uint256;

    Counters.Counter private _tokenIds;

    // NFT 메타데이터 구조
    struct TrustData {
        string username;
        uint8 stiScore;
        string metadataURI;
        uint256 issuedAt;
        bool isActive;
    }

    // 토큰 ID -> TrustData 매핑
    mapping(uint256 => TrustData) public trustData;
    
    // 사용자 이름 -> 토큰 ID 매핑 (중복 발행 방지)
    mapping(string => uint256) public usernameToTokenId;
    
    // 지갑 주소 -> 토큰 ID 매핑
    mapping(address => uint256) public walletToTokenId;

    // 이벤트
    event TrustNFTMinted(
        uint256 indexed tokenId,
        address indexed owner,
        string username,
        uint8 stiScore,
        string metadataURI
    );

    event TrustNFTDeactivated(uint256 indexed tokenId, string reason);

    // 에러
    error UserAlreadyHasNFT(string username);
    error WalletAlreadyHasNFT(address wallet);
    error InvalidSTIScore(uint8 score);
    error NFTNotActive(uint256 tokenId);
    error TransferNotAllowed();

    /**
     * @dev 컨트랙트 초기화
     */
    constructor() ERC721("Quasic TrustPoint NFT", "QTN") {
        _tokenIds.increment(); // 0번 토큰은 사용하지 않음
    }

    /**
     * @dev Trust NFT 민팅 (소유자만 호출 가능)
     * @param to NFT를 받을 주소
     * @param username 사용자 이름
     * @param stiScore STI 점수 (0-100)
     * @param metadataURI 메타데이터 URI
     */
    function mintTrustNFT(
        address to,
        string memory username,
        uint8 stiScore,
        string memory metadataURI
    ) external onlyOwner {
        // STI 점수 검증 (0-100)
        if (stiScore > 100) {
            revert InvalidSTIScore(stiScore);
        }

        // 사용자 중복 발행 방지
        if (usernameToTokenId[username] != 0) {
            revert UserAlreadyHasNFT(username);
        }

        // 지갑 중복 발행 방지
        if (walletToTokenId[to] != 0) {
            revert WalletAlreadyHasNFT(to);
        }

        uint256 newTokenId = _tokenIds.current();
        _tokenIds.increment();

        // NFT 민팅
        _safeMint(to, newTokenId);

        // TrustData 저장
        trustData[newTokenId] = TrustData({
            username: username,
            stiScore: stiScore,
            metadataURI: metadataURI,
            issuedAt: block.timestamp,
            isActive: true
        });

        // 매핑 업데이트
        usernameToTokenId[username] = newTokenId;
        walletToTokenId[to] = newTokenId;

        emit TrustNFTMinted(newTokenId, to, username, stiScore, metadataURI);
    }

    /**
     * @dev NFT 비활성화 (소유자만 호출 가능)
     * @param tokenId 토큰 ID
     * @param reason 비활성화 사유
     */
    function deactivateNFT(uint256 tokenId, string memory reason) external onlyOwner {
        if (!trustData[tokenId].isActive) {
            revert NFTNotActive(tokenId);
        }

        trustData[tokenId].isActive = false;
        emit TrustNFTDeactivated(tokenId, reason);
    }

    /**
     * @dev NFT 재활성화 (소유자만 호출 가능)
     * @param tokenId 토큰 ID
     */
    function reactivateNFT(uint256 tokenId) external onlyOwner {
        trustData[tokenId].isActive = true;
    }

    /**
     * @dev STI 점수 업데이트 (소유자만 호출 가능)
     * @param tokenId 토큰 ID
     * @param newScore 새로운 STI 점수
     */
    function updateSTIScore(uint256 tokenId, uint8 newScore) external onlyOwner {
        if (!trustData[tokenId].isActive) {
            revert NFTNotActive(tokenId);
        }

        if (newScore > 100) {
            revert InvalidSTIScore(newScore);
        }

        trustData[tokenId].stiScore = newScore;
    }

    /**
     * @dev 사용자 이름으로 NFT 조회
     * @param username 사용자 이름
     * @return tokenId 토큰 ID
     * @return nftData NFT 데이터
     */
    function getNFTByUsername(string memory username) 
        external 
        view 
        returns (uint256 tokenId, TrustData memory nftData) 
    {
        tokenId = usernameToTokenId[username];
        if (tokenId == 0) {
            return (0, TrustData("", 0, "", 0, false));
        }
        return (tokenId, trustData[tokenId]);
    }

    /**
     * @dev 지갑 주소로 NFT 조회
     * @param wallet 지갑 주소
     * @return tokenId 토큰 ID
     * @return nftData NFT 데이터
     */
    function getNFTByWallet(address wallet) 
        external 
        view 
        returns (uint256 tokenId, TrustData memory nftData) 
    {
        tokenId = walletToTokenId[wallet];
        if (tokenId == 0) {
            return (0, TrustData("", 0, "", 0, false));
        }
        return (tokenId, trustData[tokenId]);
    }

    /**
     * @dev 토큰 URI 반환
     * @param tokenId 토큰 ID
     * @return 메타데이터 URI
     */
    function tokenURI(uint256 tokenId) 
        public 
        view 
        virtual 
        override 
        returns (string memory) 
    {
        if (!_exists(tokenId)) {
            revert("ERC721: URI query for nonexistent token");
        }

        if (!trustData[tokenId].isActive) {
            revert NFTNotActive(tokenId);
        }

        return trustData[tokenId].metadataURI;
    }

    /**
     * @dev 전송 방지 (Soulbound Token)
     */
    function _beforeTokenTransfer(
        address from,
        address to,
        uint256 firstTokenId,
        uint256 batchSize
    ) internal virtual override {
        super._beforeTokenTransfer(from, to, firstTokenId, batchSize);
        
        // 민팅만 허용, 전송은 불가
        if (from != address(0) && to != address(0)) {
            revert TransferNotAllowed();
        }
    }

    /**
     * @dev 전송 방지 (Soulbound Token)
     */
    function transferFrom(
        address from,
        address to,
        uint256 tokenId
    ) public virtual override {
        revert TransferNotAllowed();
    }

    /**
     * @dev 전송 방지 (Soulbound Token)
     */
    function safeTransferFrom(
        address from,
        address to,
        uint256 tokenId
    ) public virtual override {
        revert TransferNotAllowed();
    }

    /**
     * @dev 전송 방지 (Soulbound Token)
     */
    function safeTransferFrom(
        address from,
        address to,
        uint256 tokenId,
        bytes memory data
    ) public virtual override {
        revert TransferNotAllowed();
    }

    /**
     * @dev 승인 방지 (Soulbound Token)
     */
    function approve(address to, uint256 tokenId) public virtual override {
        revert TransferNotAllowed();
    }

    /**
     * @dev 승인 방지 (Soulbound Token)
     */
    function setApprovalForAll(address operator, bool approved) public virtual override {
        revert TransferNotAllowed();
    }

    /**
     * @dev 총 발행된 NFT 수 조회
     */
    function totalSupply() external view returns (uint256) {
        return _tokenIds.current() - 1; // 0번 토큰 제외
    }

    /**
     * @dev 활성 NFT 수 조회
     */
    function activeNFTCount() external view returns (uint256) {
        uint256 count = 0;
        for (uint256 i = 1; i < _tokenIds.current(); i++) {
            if (trustData[i].isActive) {
                count++;
            }
        }
        return count;
    }
} 