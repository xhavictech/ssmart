import { network } from "hardhat";
import fs from "node:fs";
import path from "node:path";
import dotenv from "dotenv";

dotenv.config();

async function main() {
  const { ethers } = await network.create();
  const [deployer] = await ethers.getSigners();
  const net = await ethers.provider.getNetwork();
  const chainId = Number(net.chainId);

  console.log("==================================================");
  console.log(`DEPLOYING SWIZ PROTOCOL ON XHAVIC NETWORK`);
  console.log(`Chain ID:         ${chainId} (${chainId === 7849 ? "Xhavic Mainnet" : chainId === 7850 ? "Xhavic Testnet" : "Custom"})`);
  console.log(`Deployer Address: ${deployer.address}`);
  const balance = await ethers.provider.getBalance(deployer.address);
  console.log(`Native Balance:   ${ethers.formatEther(balance)} XHAV`);
  console.log("==================================================");

  const adminAddress = process.env.ADMIN_WALLET || "0xa86d2526df2c06c8821b96f9adfda5386fed46b7";
  const treasuryAddress = process.env.TREASURY_WALLET || "0x857ca65694c6a720526d8d0708285b95f72539ac";
  const relayerAddress = process.env.RELAYER_WALLET || deployer.address;

  console.log("\nConfigured Protocol Roles:");
  console.log(`  Admin:    ${adminAddress}`);
  console.log(`  Treasury: ${treasuryAddress}`);
  console.log(`  Relayer:  ${relayerAddress}`);

  // 1. Deploy Mock USDT (6 Decimals, MOCK-USDT)
  console.log("\n[1/5] Deploying Mock USDT (6 Decimals, MOCK-USDT)...");
  const USDTFactory = await ethers.getContractFactory("MockUSDT");
  const usdt = await USDTFactory.deploy();
  await usdt.waitForDeployment();
  const usdtAddress = await usdt.getAddress();
  console.log(`  ✓ Mock USDT deployed at: ${usdtAddress}`);

  // Mint test collateral to Deployer & Admin/Treasury
  const mintAmount = 10_000_000n * 1_000_000n; // 10,000,000 USDT
  const mintTxDeployer = await usdt.mint(deployer.address, mintAmount);
  await mintTxDeployer.wait(1);
  if (adminAddress.toLowerCase() !== deployer.address.toLowerCase()) {
    const mintTxAdmin = await usdt.mint(adminAddress, mintAmount);
    await mintTxAdmin.wait(1);
  }
  console.log(`  ✓ Minted 10,000,000 USDT test collateral to Deployer and Admin`);

  // 2. Deploy USDTcWrapper (Xhavic USD / USDT.x)
  console.log("\n[2/5] Deploying USDTcWrapper (USDT.x)...");
  const WrapperFactory = await ethers.getContractFactory("USDTcWrapper");
  const wrapper = await WrapperFactory.deploy(adminAddress, relayerAddress);
  await wrapper.waitForDeployment();
  const wrapperAddress = await wrapper.getAddress();
  console.log(`  ✓ USDTcWrapper deployed at: ${wrapperAddress}`);

  // 3. Deploy Ecosystem Token (Zevn Token, zvn)
  console.log("\n[3/5] Deploying EcosystemToken (zvn)...");
  const ETFactory = await ethers.getContractFactory("EcosystemToken");
  // Set deployer as initial owner so deployer can bind minter and immediately renounce ownership
  const et = await ETFactory.deploy(deployer.address, 0);
  await et.waitForDeployment();
  const etAddress = await et.getAddress();
  console.log(`  ✓ EcosystemToken deployed at: ${etAddress}`);

  // 4. Deploy SZToken Core Contract (Swiz Token, Swiz)
  console.log("\n[4/5] Deploying SZToken (1,000,000,000 Initial Supply to Treasury)...");
  const initialSupplyBaseUnits = 1_000_000_000n * 1_000_000n; // 1B Swiz (6 decimals)
  const SZFactory = await ethers.getContractFactory("SZToken");
  const sz = await SZFactory.deploy(
    usdtAddress,
    etAddress,
    treasuryAddress,
    adminAddress,
    initialSupplyBaseUnits
  );
  await sz.waitForDeployment();
  const szAddress = await sz.getAddress();
  console.log(`  ✓ SZToken deployed at: ${szAddress}`);

  // 5. Bind ET Minter strictly to SZToken
  console.log("\n[5/5] Binding EcosystemToken minter to SZToken contract...");
  const bindTx = await et.connect(deployer).bindMinter(szAddress);
  await bindTx.wait(1);
  console.log(`  ✓ ET minter successfully bound to SZToken (ownership renounced)!`);

  // Record deployment JSON
  const isXhavicMainnet = chainId === 6921 || chainId === 7849;
  const isXhavicTestnet = chainId === 16585 || chainId === 7850;
  const deploymentInfo = {
    network: isXhavicMainnet ? "Xhavic Mainnet" : isXhavicTestnet ? "Xhavic Testnet" : `Xhavic (${chainId})`,
    chainId,
    rpc: "https://rpc.xhaviscan.com",
    explorer: "https://xhaviscan.com",
    contracts: {
      sz: szAddress,
      et: etAddress,
      usdt: usdtAddress,
      wrapper: wrapperAddress,
    },
    roles: {
      admin: adminAddress,
      treasury: treasuryAddress,
      relayer: relayerAddress,
      deployer: deployer.address,
    },
    deployedAt: new Date().toISOString(),
  };

  const outputPath = path.resolve(
    __dirname,
    `../../config/xhavic-${isXhavicMainnet ? "mainnet" : "testnet"}-deployment.json`
  );
  fs.writeFileSync(outputPath, JSON.stringify(deploymentInfo, null, 2));
  console.log(`\n✓ Deployment manifest saved to: ${outputPath}`);

  const activeDeploymentPath = path.resolve(__dirname, "../../config/deployment.json");
  fs.writeFileSync(activeDeploymentPath, JSON.stringify(deploymentInfo, null, 2));
  console.log(`✓ Active deployment manifest updated at: ${activeDeploymentPath}`);

  console.log("\n==================================================");
  console.log("XHAVIC DEPLOYMENT COMPLETE!");
  console.log("==================================================");
}

main().catch((error) => {
  console.error("Xhavic deployment failed:", error);
  process.exit(1);
});
