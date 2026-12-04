const { ethers } = require("ethers");
const fs = require("fs");
const path = require("path");
require("dotenv").config({ path: path.resolve(__dirname, "../.env") });

async function main() {
  const pk = process.env.DEPLOYER_PRIVATE_KEY || process.env.PRIVATE_KEY;
  if (!pk) throw new Error("No private key found in .env");

  const polygonRpc = "https://polygon-bor-rpc.publicnode.com";
  const zhavicRpc = "https://rpc.xhaviscan.com";

  const polygonProvider = new ethers.JsonRpcProvider(polygonRpc);
  const zhavicProvider = new ethers.JsonRpcProvider(zhavicRpc);

  const polygonDeployer = new ethers.Wallet(pk, polygonProvider);
  const zhavicDeployer = new ethers.Wallet(pk, zhavicProvider);

  console.log("Deployer Address:", polygonDeployer.address);
  const polBal = await polygonProvider.getBalance(polygonDeployer.address);
  console.log("Polygon POL Balance:", ethers.formatEther(polBal));

  const adminAddress = "0xF401b88d8FaB89D6aB8D104E097d4c7e805bbf67";
  const treasuryAddress = "0xF401b88d8FaB89D6aB8D104E097d4c7e805bbf67";
  const zhavicChainId = 6921;
  const wrapperAddress = "0xdb6816D56568E993237F138C59B06Eced31957B1";

  // Load ABIs and Bytecode
  const mockUsdtArtifact = JSON.parse(
    fs.readFileSync(
      path.resolve(__dirname, "../artifacts/contracts/mocks/MockUSDT.sol/MockUSDT.json"),
      "utf8"
    )
  );
  const adapterArtifact = JSON.parse(
    fs.readFileSync(
      path.resolve(
        __dirname,
        "../artifacts/contracts/SourceDepositAdapter.sol/SourceDepositAdapter.json"
      ),
      "utf8"
    )
  );
  const wrapperArtifact = JSON.parse(
    fs.readFileSync(
      path.resolve(__dirname, "../artifacts/contracts/USDTcWrapper.sol/USDTcWrapper.json"),
      "utf8"
    )
  );

  // 1. Deploy MockUSDT on Polygon
  console.log("\n[1/3] Deploying MockUSDT on Polygon Mainnet (137)...");
  const feeData = await polygonProvider.getFeeData();
  const gasPrice = (feeData.gasPrice * 120n) / 100n;
  console.log("Using gasPrice:", ethers.formatUnits(gasPrice, "gwei"), "gwei");

  const MockUSDTFactory = new ethers.ContractFactory(
    mockUsdtArtifact.abi,
    mockUsdtArtifact.bytecode,
    polygonDeployer
  );
  const mockUsdtContract = await MockUSDTFactory.deploy({ gasPrice });
  await mockUsdtContract.waitForDeployment();
  const mockUsdtAddress = await mockUsdtContract.getAddress();
  console.log("✓ Polygon MockUSDT deployed at:", mockUsdtAddress);

  // 2. Deploy SourceDepositAdapter on Polygon
  console.log("\n[2/3] Deploying SourceDepositAdapter on Polygon Mainnet (137)...");
  const AdapterFactory = new ethers.ContractFactory(
    adapterArtifact.abi,
    adapterArtifact.bytecode,
    polygonDeployer
  );
  const adapterContract = await AdapterFactory.deploy(
    mockUsdtAddress,
    treasuryAddress,
    adminAddress,
    zhavicChainId,
    wrapperAddress,
    10_000_000n, // 10 USDT
    1_000_000_000_000n, // 1,000,000 USDT
    { gasPrice }
  );
  await adapterContract.waitForDeployment();
  const adapterAddress = await adapterContract.getAddress();
  console.log("✓ Polygon SourceDepositAdapter deployed at:", adapterAddress);

  // 3. Allowlist adapter on Zhavic USDTcWrapper
  console.log("\n[3/3] Allowlisting new Polygon adapter on Zhavic Wrapper...");
  const wrapperContract = new ethers.Contract(
    wrapperAddress,
    wrapperArtifact.abi,
    zhavicDeployer
  );
  const txAllow = await wrapperContract.setAdapterAllowed(137, adapterAddress, true);
  await txAllow.wait(1);
  console.log("✓ Adapter allowlisted on Zhavic Wrapper in tx:", txAllow.hash);

  console.log("\n=== DEPLOYMENT COMPLETE ===");
  console.log("Polygon MockUSDT:", mockUsdtAddress);
  console.log("Polygon Adapter: ", adapterAddress);
}

main().catch(console.error);
