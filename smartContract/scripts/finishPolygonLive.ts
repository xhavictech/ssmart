import { network } from "hardhat";
import fs from "node:fs";
import path from "node:path";

async function main() {
  const { ethers } = await network.create();
  const [deployer] = await ethers.getSigners();
  if (!deployer) throw Error("Configure deployer private key in .env");

  console.log("==================================================");
  console.log("POLYGON LIVE MAINNET: RESUMING DEPLOYMENT (Chain 137)");
  console.log(`Deployer Address: ${deployer.address}`);
  const balance = await ethers.provider.getBalance(deployer.address);
  console.log(`Current Balance:  ${ethers.formatEther(balance)} POL`);
  console.log("==================================================");

  // Already deployed contracts on Polygon Mainnet
  const usdtAddress = "0x58424C794E4E17A01e445F77e5Cee8A5fe28543E";
  const etAddress = "0x383f2d3607E78cfC92C33aAB40A140E17968ce98";
  const treasuryAddress = "0x1Eb5FDFa920aE1E8341288e4F69c698698FC5926";

  const targetAdmins = [
    "0x743B5509Cc84415a9E1E20951E2fD94d05E423e9",
    "0x32D716c34A94010D8a8f5e8b3e29C210Ed16349F"
  ];

  console.log(`Existing Mock USDT: ${usdtAddress}`);
  console.log(`Existing ET:        ${etAddress}`);
  console.log(`Treasury Address:   ${treasuryAddress}`);

  // Check balance threshold (~1.0 POL needed for SZToken + Wrapper + binding)
  if (balance < ethers.parseEther("0.9")) {
    console.error(`\n❌ INSUFFICIENT POL BALANCE:`);
    console.error(`Current Balance: ${ethers.formatEther(balance)} POL`);
    console.error(`Required:        ~1.2 to 1.5 POL to deploy SZToken (4.3M gas), Wrapper, and bind roles.`);
    console.error(`Please send ~1.2 POL to ${deployer.address} on Polygon Mainnet (Chain ID 137).`);
    process.exit(1);
  }

  const block = await ethers.provider.getBlock("latest");
  const baseFee = block?.baseFeePerGas || ethers.parseUnits("250", "gwei");
  const maxPriorityFeePerGas = ethers.parseUnits("35", "gwei");
  const maxFeePerGas = baseFee + ethers.parseUnits("40", "gwei");

  console.log(`\nBase fee: ${ethers.formatUnits(baseFee, "gwei")} gwei`);
  console.log(`Fee parameters: maxFeePerGas: ${ethers.formatUnits(maxFeePerGas, "gwei")} gwei, priority: 35 gwei\n`);

  // 1. Deploy SZToken
  console.log("[1/3] Deploying SZToken (Fixed 1B Supply, 20-Year Vault)...");
  const szSupply = 1_000_000_000n * 10n ** 6n;
  const szFactory = await ethers.getContractFactory("SZToken", deployer);
  const sz = await szFactory.deploy(
    usdtAddress,
    etAddress,
    treasuryAddress,
    deployer.address,
    szSupply,
    { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 4_350_000 }
  );
  await sz.waitForDeployment();
  const szAddress = await sz.getAddress();
  console.log(`✓ SZToken deployed at: ${szAddress}`);

  // 2. Bind EcosystemToken minter to SZToken
  console.log("\n[2/3] Binding ET minter permanently to SZToken...");
  const et = await ethers.getContractAt("EcosystemToken", etAddress, deployer);
  const bindTx = await et.bindMinter(szAddress, { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 100_000 });
  await bindTx.wait(1);
  console.log("✓ ET minter permanently bound to SZToken");

  // 3. Deploy USDTcWrapper
  console.log("\n[3/3] Deploying USDTcWrapper...");
  const wrapperFactory = await ethers.getContractFactory("USDTcWrapper", deployer);
  const wrapper = await wrapperFactory.deploy(deployer.address, { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 1_200_000 });
  await wrapper.waitForDeployment();
  const wrapperAddress = await wrapper.getAddress();
  console.log(`✓ USDTcWrapper deployed at: ${wrapperAddress}`);

  // Grant Roles to targetAdmins
  console.log(`\nGranting Administrator Roles to target admins...`);
  const DEFAULT_ADMIN_ROLE = "0x0000000000000000000000000000000000000000000000000000000000000000";
  const ADMIN_ROLE = ethers.keccak256(ethers.toUtf8Bytes("ADMIN_ROLE"));

  for (const adm of targetAdmins) {
    const grantTx1 = await sz.grantRole(ADMIN_ROLE, adm, { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 80_000 });
    await grantTx1.wait(1);
    const grantTx2 = await sz.grantRole(DEFAULT_ADMIN_ROLE, adm, { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 80_000 });
    await grantTx2.wait(1);
    const grantTx3 = await wrapper.grantRole(ADMIN_ROLE, adm, { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 80_000 });
    await grantTx3.wait(1);
    const grantTx4 = await wrapper.grantRole(DEFAULT_ADMIN_ROLE, adm, { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 80_000 });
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
    admins: targetAdmins,
    startBlock,
    deployedAt: new Date().toISOString()
  };

  const outPath = path.resolve("./polygon-mainnet-deployment.json");
  fs.writeFileSync(outPath, JSON.stringify(mainnetConfig, null, 2) + "\n");
  console.log(`\n✓ Saved deployment configuration to ${outPath}`);

  console.log("\n==================================================");
  console.log("POLYGON LIVE MAINNET DEPLOYMENT COMPLETE:");
  console.log(`SZToken (SZ):    ${szAddress}`);
  console.log(`Ecosystem (ET):  ${etAddress}`);
  console.log(`Mock USDT:       ${usdtAddress}`);
  console.log(`USDT.c Wrapper:  ${wrapperAddress}`);
  console.log(`Admin Wallets:   ${targetAdmins.join(", ")}`);
  console.log(`Treasury Wallet: ${treasuryAddress}`);
  console.log(`Start Block:     ${startBlock}`);
  console.log("==================================================");
}

main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
