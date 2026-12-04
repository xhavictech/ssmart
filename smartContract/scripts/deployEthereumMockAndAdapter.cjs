const { ethers } = require("ethers");
const fs = require("fs");
const path = require("path");
require("dotenv").config({ path: path.resolve(__dirname, "../.env") });

async function main() {
  const pk = process.env.DEPLOYER_PRIVATE_KEY || process.env.PRIVATE_KEY;
  if (!pk) throw new Error("No private key found in .env");

  const ethRpc = "https://ethereum-rpc.publicnode.com";
  const zhavicRpc = "https://rpc.xhaviscan.com";

  const ethProvider = new ethers.JsonRpcProvider(ethRpc, undefined, { staticNetwork: true });
  const zhavicProvider = new ethers.JsonRpcProvider(zhavicRpc, undefined, { staticNetwork: true });

  const ethDeployer = new ethers.Wallet(pk, ethProvider);
  const zhavicDeployer = new ethers.Wallet(pk, zhavicProvider);

  console.log("==================================================");
  console.log("ETHEREUM MAINNET DEPLOYMENT (Chain ID: 1)");
  console.log("Deployer Address:", ethDeployer.address);
  const ethBal = await ethProvider.getBalance(ethDeployer.address);
  console.log("ETH Balance:     ", ethers.formatEther(ethBal), "ETH");
  console.log("==================================================");

  if (ethBal < ethers.parseEther("0.005")) {
    throw new Error(`Insufficient ETH balance for deployment: ${ethers.formatEther(ethBal)} ETH`);
  }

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

  // Fetch live fee data
  const feeData = await ethProvider.getFeeData();
  const maxPriorityFeePerGas = feeData.maxPriorityFeePerGas ? (feeData.maxPriorityFeePerGas * 120n) / 100n : ethers.parseUnits("0.1", "gwei");
  const maxFeePerGas = feeData.maxFeePerGas ? (feeData.maxFeePerGas * 130n) / 100n : ethers.parseUnits("2", "gwei");
  const txOverrides = { maxFeePerGas, maxPriorityFeePerGas };
  console.log(`Using maxFeePerGas: ${ethers.formatUnits(maxFeePerGas, "gwei")} gwei, maxPriorityFeePerGas: ${ethers.formatUnits(maxPriorityFeePerGas, "gwei")} gwei\n`);

  // 1. Deploy MockUSDT on Ethereum Mainnet
  console.log("[1/3] Deploying MockUSDT on Ethereum Mainnet (Chain ID: 1)...");
  const MockUSDTFactory = new ethers.ContractFactory(
    mockUsdtArtifact.abi,
    mockUsdtArtifact.bytecode,
    ethDeployer
  );
  const mockUsdtContract = await MockUSDTFactory.deploy(txOverrides);
  await mockUsdtContract.waitForDeployment();
  const mockUsdtAddress = await mockUsdtContract.getAddress();
  const mockUsdtTx = mockUsdtContract.deploymentTransaction();
  console.log("✓ Ethereum MockUSDT deployed at:", mockUsdtAddress);
  console.log("  Tx Hash:", mockUsdtTx ? mockUsdtTx.hash : "n/a");

  // 2. Deploy SourceDepositAdapter on Ethereum Mainnet
  console.log("\n[2/3] Deploying SourceDepositAdapter on Ethereum Mainnet (Chain ID: 1)...");
  const AdapterFactory = new ethers.ContractFactory(
    adapterArtifact.abi,
    adapterArtifact.bytecode,
    ethDeployer
  );
  const adapterContract = await AdapterFactory.deploy(
    mockUsdtAddress,
    treasuryAddress,
    adminAddress,
    zhavicChainId,
    wrapperAddress,
    10_000_000n, // 10 USDT
    1_000_000_000_000n, // 1,000,000 USDT
    txOverrides
  );
  await adapterContract.waitForDeployment();
  const adapterAddress = await adapterContract.getAddress();
  const adapterTx = adapterContract.deploymentTransaction();
  console.log("✓ Ethereum SourceDepositAdapter deployed at:", adapterAddress);
  console.log("  Tx Hash:", adapterTx ? adapterTx.hash : "n/a");

  // 3. Allowlist adapter on Zhavic USDTcWrapper
  console.log("\n[3/3] Allowlisting new Ethereum adapter on Zhavic Wrapper...");
  const wrapperContract = new ethers.Contract(
    wrapperAddress,
    wrapperArtifact.abi,
    zhavicDeployer
  );
  const txAllow = await wrapperContract.configureSource(1, adapterAddress);
  await txAllow.wait(1);
  console.log("✓ Ethereum Adapter allowlisted on Zhavic Wrapper in tx:", txAllow.hash);

  const allowed = await wrapperContract.isAdapterAllowed(1, adapterAddress);
  console.log("  isAdapterAllowed(1, " + adapterAddress + "):", allowed);

  const remainingEth = await ethProvider.getBalance(ethDeployer.address);
  console.log("\n=== ETHEREUM MAINNET DEPLOYMENT COMPLETE ===");
  console.log("Ethereum MockUSDT:        ", mockUsdtAddress);
  console.log("Ethereum Adapter:         ", adapterAddress);
  console.log("Remaining ETH Balance:    ", ethers.formatEther(remainingEth), "ETH");
  console.log("Total ETH Spent:          ", ethers.formatEther(ethBal - remainingEth), "ETH");
}

main().catch(console.error);
