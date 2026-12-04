import { network } from "hardhat";
import fs from "node:fs";
import path from "node:path";

async function main() {
  const { ethers } = await network.create();
  const [deployer] = await ethers.getSigners();
  if (!deployer) throw Error("Configure deployer private key in .env");

  console.log("==================================================");
  console.log("POLYGON LIVE MAINNET: FINALIZING WRAPPER & ROLES");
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

  console.log(`Mock USDT: ${usdtAddress}`);
  console.log(`ET:        ${etAddress}`);
  console.log(`SZToken:   ${szAddress}`);

  const block = await ethers.provider.getBlock("latest");
  const baseFee = block?.baseFeePerGas || ethers.parseUnits("240", "gwei");
  const maxPriorityFeePerGas = ethers.parseUnits("35", "gwei");
  const maxFeePerGas = baseFee + ethers.parseUnits("35", "gwei");

  console.log(`Base fee: ${ethers.formatUnits(baseFee, "gwei")} gwei, maxFeePerGas: ${ethers.formatUnits(maxFeePerGas, "gwei")} gwei\n`);

  // 1. Deploy USDTcWrapper (admin, relayer)
  console.log("[1/2] Deploying USDTcWrapper...");
  const wrapperFactory = await ethers.getContractFactory("USDTcWrapper", deployer);
  const wrapper = await wrapperFactory.deploy(
    targetAdmins[0],
    deployer.address,
    { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 850_000 }
  );
  await wrapper.waitForDeployment();
  const wrapperAddress = await wrapper.getAddress();
  console.log(`✓ USDTcWrapper deployed at: ${wrapperAddress}`);

  // 2. Grant Roles to targetAdmins on SZToken & USDTcWrapper
  console.log(`\n[2/2] Granting Administrator Roles on SZToken and USDTcWrapper...`);
  const sz = await ethers.getContractAt("SZToken", szAddress, deployer);
  const DEFAULT_ADMIN_ROLE = "0x0000000000000000000000000000000000000000000000000000000000000000";
  const ADMIN_ROLE = ethers.keccak256(ethers.toUtf8Bytes("ADMIN_ROLE"));

  for (const adm of targetAdmins) {
    console.log(`Granting roles to ${adm}...`);
    const grantTx1 = await sz.grantRole(ADMIN_ROLE, adm, { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 60_000 });
    await grantTx1.wait(1);
    const grantTx2 = await sz.grantRole(DEFAULT_ADMIN_ROLE, adm, { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 60_000 });
    await grantTx2.wait(1);

    const grantTx3 = await wrapper.grantRole(ADMIN_ROLE, adm, { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 60_000 });
    await grantTx3.wait(1);
    if (adm.toLowerCase() !== targetAdmins[0].toLowerCase()) {
      const grantTx4 = await wrapper.grantRole(DEFAULT_ADMIN_ROLE, adm, { maxFeePerGas, maxPriorityFeePerGas, gasLimit: 60_000 });
      await grantTx4.wait(1);
    }
    console.log(`✓ Roles active for ${adm}`);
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
