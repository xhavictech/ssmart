import { network } from "hardhat";

async function main() {
  const { ethers } = await network.create();
  const [signer] = await ethers.getSigners();
  if (!signer) throw new Error("No signer configured");

  const newAdmin = "0xF401b88d8FaB89D6aB8D104E097d4c7e805bbf67";
  const szAddress = "0x04C24734048d85D0CdE947b84dc4D246b89A11fC";

  console.log("==================================================");
  console.log("GRANTING DEFAULT_ADMIN_ROLE TO NEW WALLET ON POLYGON MAINNET");
  console.log("Target Admin Address:", newAdmin);
  console.log("Signer / Deployer:   ", signer.address);

  const balance = await ethers.provider.getBalance(signer.address);
  console.log("Signer POL Balance:  ", ethers.formatEther(balance), "POL");
  console.log("SZToken Address:     ", szAddress);
  console.log("==================================================");

  const DEFAULT_ADMIN_ROLE = "0x0000000000000000000000000000000000000000000000000000000000000000";
  const ADMIN_ROLE = ethers.keccak256(ethers.toUtf8Bytes("ADMIN_ROLE"));

  const sz = await ethers.getContractAt("SZToken", szAddress, signer);

  // Check current role status
  let hasDefault = await sz.hasRole(DEFAULT_ADMIN_ROLE, newAdmin);
  let hasAdmin = await sz.hasRole(ADMIN_ROLE, newAdmin);
  console.log(`Current Status on SZToken for ${newAdmin}:`);
  console.log(`  DEFAULT_ADMIN_ROLE: ${hasDefault}`);
  console.log(`  ADMIN_ROLE:         ${hasAdmin}`);

  if (hasDefault) {
    console.log("✓ Target wallet already has DEFAULT_ADMIN_ROLE.");
    return;
  }

  const block = await ethers.provider.getBlock("latest");
  const baseFee = block?.baseFeePerGas || ethers.parseUnits("160", "gwei");
  const maxPriorityFeePerGas = ethers.parseUnits("25", "gwei");
  const maxFeePerGas = baseFee + ethers.parseUnits("10", "gwei");
  const gasLimit = 125_000n;

  const totalCost = gasLimit * maxFeePerGas;
  console.log(`\nBase fee: ${ethers.formatUnits(baseFee, "gwei")} gwei`);
  console.log(`maxFeePerGas: ${ethers.formatUnits(maxFeePerGas, "gwei")} gwei, priority: ${ethers.formatUnits(maxPriorityFeePerGas, "gwei")} gwei`);
  console.log(`Estimated tx cap: ${ethers.formatEther(totalCost)} POL (Available: ${ethers.formatEther(balance)} POL)`);

  if (balance < totalCost) {
    console.error("Insufficient balance even with tight gas limit. Need more POL.");
    return;
  }

  console.log(`\nGranting DEFAULT_ADMIN_ROLE to ${newAdmin}...`);
  const tx = await sz.grantRole(DEFAULT_ADMIN_ROLE, newAdmin, {
    maxFeePerGas,
    maxPriorityFeePerGas,
    gasLimit
  });

  console.log(`Tx submitted: ${tx.hash}`);
  console.log("Waiting for confirmation...");
  const receipt = await tx.wait(1);
  console.log(`✓ Confirmed in block ${receipt?.blockNumber} (Gas used: ${receipt?.gasUsed.toString()})`);

  // Final check
  hasDefault = await sz.hasRole(DEFAULT_ADMIN_ROLE, newAdmin);
  console.log("\n==================================================");
  console.log("ROLE STATUS AFTER TRANSACTION:");
  console.log(`Target:             ${newAdmin}`);
  console.log(`DEFAULT_ADMIN_ROLE: ${hasDefault}`);
  console.log("==================================================");
}

main().catch((err) => {
  console.error("Fatal error:", err);
  process.exit(1);
});
