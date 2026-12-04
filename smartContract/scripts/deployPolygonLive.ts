import { network } from "hardhat";
import fs from "node:fs";
import path from "node:path";

async function main() {
  const { ethers } = await network.create();
  const [deployer] = await ethers.getSigners();
  if (!deployer) throw Error("Configure deployer private key in .env");

  console.log("==================================================");
  console.log("POLYGON LIVE MAINNET DEPLOYMENT (Chain ID: 137)");
  console.log(`Deployer Address: ${deployer.address}`);
  const balance = await ethers.provider.getBalance(deployer.address);
  console.log(`POL Balance:      ${ethers.formatEther(balance)} POL`);
  console.log("==================================================");

  // Configuration for Polygon Live Mainnet
  const targetAdmins = [
    "0x743B5509Cc84415a9E1E20951E2fD94d05E423e9",
    "0x32D716c34A94010D8a8f5e8b3e29C210Ed16349F"
  ];
  const treasuryAddress = process.env.TREASURY_WALLET || "0x1Eb5FDFa920aE1E8341288e4F69c698698FC5926";

  console.log(`Target Admins:    ${targetAdmins.join(", ")}`);
  console.log(`Treasury:         ${treasuryAddress}`);

  // Check gas balance threshold (need at least ~0.5 - 1.0 POL)
  if (balance < ethers.parseEther("0.4")) {
    console.error(`\n❌ INSUFFICIENT POL BALANCE FOR MAINNET DEPLOYMENT:`);
    console.error(`Current Balance: ${ethers.formatEther(balance)} POL`);
    console.error(`Required:        At least 0.5 - 1.0 POL on Polygon Mainnet to deploy all 4 contracts and bind roles.`);
    console.error(`Please fund deployer wallet ${deployer.address} on Polygon Mainnet (Chain ID 137) with POL and re-run.`);
    process.exit(1);
  }

  // Fetch live fee data
  const feeData = await ethers.provider.getFeeData();
  const maxPriorityFeePerGas = ethers.parseUnits("35", "gwei");
  const maxFeePerGas = feeData.maxFeePerGas ? (feeData.maxFeePerGas * 115n) / 100n : ethers.parseUnits("280", "gwei");
  const txOverrides = { maxFeePerGas, maxPriorityFeePerGas };
  console.log(`Using maxFeePerGas: ${ethers.formatUnits(maxFeePerGas, "gwei")} gwei, priority: ${ethers.formatUnits(maxPriorityFeePerGas, "gwei")} gwei\n`);

  // 1. Deploy Mock USDT (6 Decimals)
  console.log("[1/5] Deploying Mock USDT (6 Decimals)...");
  const usdt = await ethers.deployContract("MockUSDT", [], txOverrides);
  await usdt.waitForDeployment();
  const usdtAddress = await usdt.getAddress();
  console.log(`✓ Mock USDT deployed at: ${usdtAddress}`);

  // Mint initial test collateral to Deployer & Admins for live readiness
  const mintTx = await usdt.mint(deployer.address, 1_000_000n * 10n ** 6n, txOverrides);
  await mintTx.wait(1);
  for (const adm of targetAdmins) {
    if (adm.toLowerCase() !== deployer.address.toLowerCase()) {
      const mintTxAdmin = await usdt.mint(adm, 1_000_000n * 10n ** 6n, txOverrides);
      await mintTxAdmin.wait(1);
    }
  }
  console.log(`✓ Minted 1,000,000 USDT to Deployer & Admins`);

  // 2. Deploy EcosystemToken (ET)
  console.log("\n[2/5] Deploying EcosystemToken (ET)...");
  const et = await ethers.deployContract("EcosystemToken", [deployer.address, 0n], txOverrides);
  await et.waitForDeployment();
  const etAddress = await et.getAddress();
  console.log(`✓ EcosystemToken deployed at: ${etAddress}`);

  // 3. Deploy SZToken (1 Billion Fixed Supply)
  console.log("\n[3/5] Deploying SZToken (Fixed 1B Supply, 20-Year Vault)...");
  const szSupply = 1_000_000_000n * 10n ** 6n; // 1 Billion SZ
  const sz = await ethers.deployContract(
    "SZToken",
    [usdtAddress, etAddress, treasuryAddress, deployer.address, szSupply],
    txOverrides
  );
  await sz.waitForDeployment();
  const szAddress = await sz.getAddress();
  console.log(`✓ SZToken deployed at: ${szAddress}`);

  // 4. Bind EcosystemToken minter to SZToken
  console.log("\n[4/5] Binding ET minter permanently to SZToken...");
  const bindTx = await et.bindMinter(szAddress, txOverrides);
  await bindTx.wait(1);
  console.log("✓ ET minter permanently bound to SZToken");

  // 5. Deploy USDTcWrapper
  console.log("\n[5/5] Deploying USDTcWrapper...");
  const wrapper = await ethers.deployContract("USDTcWrapper", [deployer.address], txOverrides);
  await wrapper.waitForDeployment();
  const wrapperAddress = await wrapper.getAddress();
  console.log(`✓ USDTcWrapper deployed at: ${wrapperAddress}`);

  // Grant Roles to targetAdmins
  console.log(`\nGranting Administrator Roles to target admins...`);
  const DEFAULT_ADMIN_ROLE = "0x0000000000000000000000000000000000000000000000000000000000000000";
  const ADMIN_ROLE = ethers.keccak256(ethers.toUtf8Bytes("ADMIN_ROLE"));

  for (const adm of targetAdmins) {
    const grantTx1 = await sz.grantRole(ADMIN_ROLE, adm, txOverrides);
    await grantTx1.wait(1);
    const grantTx2 = await sz.grantRole(DEFAULT_ADMIN_ROLE, adm, txOverrides);
    await grantTx2.wait(1);
    const grantTx3 = await wrapper.grantRole(ADMIN_ROLE, adm, txOverrides);
    await grantTx3.wait(1);
    const grantTx4 = await wrapper.grantRole(DEFAULT_ADMIN_ROLE, adm, txOverrides);
    await grantTx4.wait(1);
    console.log(`✓ Granted ADMIN_ROLE & DEFAULT_ADMIN_ROLE to ${adm}`);
  }

  const startBlock = await ethers.provider.getBlockNumber();

  // Save polygon mainnet deployment config
  const mainnetConfig = {
    chainId: 137,
    network: "Polygon Mainnet",
    sz: szAddress,
    et: etAddress,
    usdt: usdtAddress,
    wrapper: wrapperAddress,
    treasury: treasuryAddress,
    admin: targetAdmin,
    startBlock,
    deployedAt: new Date().toISOString()
  };

  const outPath = path.resolve("./polygon-mainnet-deployment.json");
  fs.writeFileSync(outPath, JSON.stringify(mainnetConfig, null, 2) + "\n");
  console.log(`\n✓ Saved deployment configuration to ${outPath}`);

  console.log("\n==================================================");
  console.log("POLYGON MAINNET DEPLOYMENT COMPLETE:");
  console.log(`SZToken (SZ):    ${szAddress}`);
  console.log(`Ecosystem (ET):  ${etAddress}`);
  console.log(`USDT (Mock):     ${usdtAddress}`);
  console.log(`USDT.c Wrapper:  ${wrapperAddress}`);
  console.log(`Admin Wallet:    ${targetAdmin}`);
  console.log(`Treasury Wallet: ${treasuryAddress}`);
  console.log(`Start Block:     ${startBlock}`);
  console.log("==================================================");
}

main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
