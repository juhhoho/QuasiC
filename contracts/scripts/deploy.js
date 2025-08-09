const { ethers } = require("hardhat");

async function main() {
  console.log("TrustNFT 컨트랙트 배포를 시작합니다...");

  // TrustNFT 컨트랙트 팩토리 가져오기
  const TrustNFT = await ethers.getContractFactory("TrustNFT");
  
  // 컨트랙트 배포
  const trustNFT = await TrustNFT.deploy();
  
  // 배포 완료 대기
  await trustNFT.waitForDeployment();

  console.log("TrustNFT가 성공적으로 배포되었습니다!");
  console.log("컨트랙트 주소:", await trustNFT.getAddress());
  
  // 배포 정보 출력
  console.log("\n=== 배포 정보 ===");
  console.log("컨트랙트 주소:", await trustNFT.getAddress());
  
  // 배포자 정보 가져오기
  const [deployer] = await ethers.getSigners();
  console.log("배포자:", await deployer.getAddress());
  
  // 컨트랙트 정보 확인
  console.log("\n=== 컨트랙트 정보 ===");
  console.log("이름:", await trustNFT.name());
  console.log("심볼:", await trustNFT.symbol());
  console.log("소유자:", await trustNFT.owner());
  console.log("총 발행량:", (await trustNFT.totalSupply()).toString());
  console.log("활성 NFT 수:", (await trustNFT.activeNFTCount()).toString());
}

// 스크립트 실행
main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error("배포 중 오류가 발생했습니다:", error);
    process.exit(1);
  }); 