import { network } from "hardhat";
import fs from "node:fs";
import path from "node:path";

async function main() {
  const { ethers } = await network.create();
  const [deployer] = await ethers.getSigners();
  if (!deployer) throw Error("Configure deployer private key in .env");

  console.log("==================================================");
  console.log("POLYGON LIVE MAINNET: DEPLOYING WRAPPER & ROLES");
  console.log(`Deployer Address: ${deployer.address}`);
  const balance = await ethers.provider.getBalance(deployer.address);
  console.log(`Current Balance:  ${ethers.formatEther(balance)} POL`);
  console.log("==================================================");

  const usdtAddress = "0x58424C794E4E17A01e445F77e5Cee8A5fe28543E";
  const etAddress = "0x383f2d3607E78cfC92C33aAB40A140E17968ce98";
  const szAddress = "0x04C24734048d85D0CdE947b84dc4D246b89A11fC";
  const treasuryAddress = "0x1Eb5FDFa920aE1E8341288e4F69c698698FC5926";

  const targetAdmins = [
    "0x743B5509Cc84415a9E1E20951E2fD94d05E423e9",
    "0x32D716c34A94010D8a8f5e8b3e29C210Ed16349F"
  ];

  if (balance < ethers.parseEther("0.35")) {
    console.error(`\n❌ INSUFFICIENT POL BALANCE FOR WRAPPER & ROLES:`);
    console.error(`Current Balance: ${ethers.formatEther(balance)} POL`);
    console.error(`Required:        At least ~0.40 - 0.50 POL to deploy USDTcWrapper (1.6M gas) and grant admin roles.`);
    process.exit(1);
  }

  const block = await ethers.provider.getBlock("latest");
  const baseFee = block?.baseFeePerGas || ethers.parseUnits("250", "gwei");
  const maxPriorityFeePerGas = ethers.parseUnits("30", "gwei");
  // Keep maxFeePerGas moderate so upfront gasLimit * maxFeePerGas doesn't exceed current balance
  const maxFeePerGas = baseFee + ethers.parseUnits("25", "gwei");

  console.log(`Base fee: ${ethers.formatUnits(baseFee, "gwei")} gwei, maxFeePerGas: ${ethers.formatUnits(maxFeePerGas, "gwei")} gwei\n`);

  // 1. Deploy USDTcWrapper (admin, relayer)
  // targetAdmins[0] is set as admin (gets DEFAULT_ADMIN_ROLE + ADMIN_ROLE)
  // targetAdmins[1] is set as relayer (gets BRIDGE_RELAYER_ROLE)
  console.log("[1/2] Deploying USDTcWrapper (1:1 Wrapped Receipt)...");
  const wrapperFactory = await ethers.getContractFactory("USDTcWrapper", deployer);
  const wrapper = await wrapperFactory.deploy(
    targetAdmins[0],
    targetAdmins[1],
    { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 1_700_000 }
  );
  await wrapper.waitForDeployment();
  const wrapperAddress = await wrapper.getAddress();
  console.log(`✓ USDTcWrapper deployed at: ${wrapperAddress}`);

  // 2. Grant Roles to targetAdmins on SZToken
  console.log(`\n[2/2] Granting Administrator Roles on SZToken...`);
  const sz = await ethers.getContractAt("SZToken", szAddress, deployer);
  const DEFAULT_ADMIN_ROLE = "0x0000000000000000000000000000000000000000000000000000000000000000";
  const ADMIN_ROLE = ethers.keccak256(ethers.toUtf8Bytes("ADMIN_ROLE"));

  for (const adm of targetAdmins) {
    console.log(`Configuring roles for ${adm}...`);
    // Dynamic fee refresh for each role grant to avoid underpriced tx errors
    const curBlock = await ethers.provider.getBlock("latest");
    const curBase = curBlock?.baseFeePerGas || ethers.parseUnits("250", "gwei");
    const roleMaxFee = curBase + ethers.parseUnits("25", "gwei");
    const roleOverrides = { maxFeePerGas: roleMaxFee, maxPriorityFeePerGas, gasLimit: 75_000 };

    const hasAdmin = await sz.hasRole(ADMIN_ROLE, adm);
    if (!hasAdmin) {
      const grantTx1 = await sz.grantRole(ADMIN_ROLE, adm, roleOverrides);
      await grantTx1.wait(1);
      console.log(`  ✓ Granted ADMIN_ROLE`);
    } else {
      console.log(`  ✓ ADMIN_ROLE already active`);
    }

    const hasDefault = await sz.hasRole(DEFAULT_ADMIN_ROLE, adm);
    if (!hasDefault) {
      const grantTx2 = await sz.grantRole(DEFAULT_ADMIN_ROLE, adm, roleOverrides);
      await grantTx2.wait(1);
      console.log(`  ✓ Granted DEFAULT_ADMIN_ROLE`);
    } else {
      console.log(`  ✓ DEFAULT_ADMIN_ROLE already active`);
    }

    console.log(`✓ Roles confirmed for ${adm}`);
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

  // Also update config/deployment.json if relevant or sync to frontEnd
  console.log("\n==================================================");
  console.log("POLYGON LIVE MAINNET DEPLOYMENT COMPLETE!");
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
