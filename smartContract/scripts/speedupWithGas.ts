import { ethers } from "ethers";
import * as dotenv from "dotenv";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
dotenv.config({ path: path.resolve(__dirname, "../.env") });

async function main() {
  const privateKey = process.env.POLYGON_AMOY_PRIVATE_KEY || process.env.PRIVATE_KEY;
  if (!privateKey) throw new Error("No private key configured");

  const rpcUrl = "https://polygon-mainnet.g.alchemy.com/v2/SkzrI3058h3g92BAFz9fU";
  const provider = new ethers.JsonRpcProvider(rpcUrl);
  const signer = new ethers.Wallet(privateKey, provider);

  const newAdmin = "0xF401b88d8FaB89D6aB8D104E097d4c7e805bbf67";
  const szAddress = "0x04C24734048d85D0CdE947b84dc4D246b89A11fC";
  const DEFAULT_ADMIN_ROLE = "0x0000000000000000000000000000000000000000000000000000000000000000";
  const ADMIN_ROLE = ethers.keccak256(ethers.toUtf8Bytes("ADMIN_ROLE"));

  const szAbi = [
    "function hasRole(bytes32 role, address account) view returns (bool)",
    "function grantRole(bytes32 role, address account) external"
  ];
  const sz = new ethers.Contract(szAddress, szAbi, signer);

  console.log("==================================================");
  console.log("AGGRESSIVE GAS SPEEDUP & ROLE GRANT");
  console.log("Deployer Address:    ", signer.address);
  console.log("Target Admin:        ", newAdmin);

  const bal = await provider.getBalance(signer.address);
  console.log("Deployer POL Balance:", ethers.formatEther(bal), "POL");

  const block = await provider.getBlock("latest");
  const baseFee = block?.baseFeePerGas || 200n * 10n ** 9n;
  console.log("Current Base Fee:    ", ethers.formatUnits(baseFee, "gwei"), "gwei");
  console.log("==================================================");

  // Check if role is already granted
  const hasDefault = await sz.hasRole(DEFAULT_ADMIN_ROLE, newAdmin);
  const hasAdmin = await sz.hasRole(ADMIN_ROLE, newAdmin);
  if (hasDefault && hasAdmin) {
    console.log("✓ Target wallet ALREADY has both DEFAULT_ADMIN_ROLE and ADMIN_ROLE!");
    return;
  }

  // Fast gas settings: baseFee * 1.5 + 40 gwei priority
  const maxPriorityFeePerGas = ethers.parseUnits("45", "gwei");
  const maxFeePerGas = (baseFee * 135n) / 100n + maxPriorityFeePerGas;
  const gasLimit = 135_000n;
  const requiredBalance = gasLimit * maxFeePerGas;

  console.log(`Desired Speedup Gas: maxFeePerGas=${ethers.formatUnits(maxFeePerGas, "gwei")} gwei, priority=${ethers.formatUnits(maxPriorityFeePerGas, "gwei")} gwei`);
  console.log(`Required POL for Tx:  ${ethers.formatEther(requiredBalance)} POL`);

  if (bal < requiredBalance) {
    console.log("\n⚠️ INSUFFICIENT POL TO BUMP GAS ON-CHAIN:");
    console.log(`Current Balance: ${ethers.formatEther(bal)} POL`);
    console.log(`Required:        ${ethers.formatEther(requiredBalance)} POL`);
    console.log(`Shortfall:       ${ethers.formatEther(requiredBalance - bal)} POL`);
    console.log(`\nTo execute immediately with aggressive gas, please send ~0.1 to 0.5 POL to:`);
    console.log(`👉 ${signer.address}`);
    return;
  }

  const nonce = await provider.getTransactionCount(signer.address);
  console.log(`Current Nonce: ${nonce}`);

  if (!hasDefault) {
    console.log(`\nSubmitting DEFAULT_ADMIN_ROLE with fast gas...`);
    const tx = await sz.grantRole(DEFAULT_ADMIN_ROLE, newAdmin, {
      nonce,
      gasLimit,
      maxPriorityFeePerGas,
      maxFeePerGas
    });
    console.log(`Tx submitted! Hash: ${tx.hash}`);
    console.log("Waiting for confirmation...");
    const rcpt = await tx.wait(1);
    console.log(`✓ Confirmed in block ${rcpt?.blockNumber} (Gas used: ${rcpt?.gasUsed.toString()})`);
  }

  // Check for ADMIN_ROLE grant
  const balAfter = await provider.getBalance(signer.address);
  if (!hasAdmin && balAfter >= requiredBalance) {
    const nextNonce = await provider.getTransactionCount(signer.address);
    console.log(`\nSubmitting ADMIN_ROLE with fast gas (Nonce: ${nextNonce})...`);
    const tx2 = await sz.grantRole(ADMIN_ROLE, newAdmin, {
      nonce: nextNonce,
      gasLimit,
      maxPriorityFeePerGas,
      maxFeePerGas
    });
    console.log(`Tx submitted! Hash: ${tx2.hash}`);
    console.log("Waiting for confirmation...");
    const rcpt2 = await tx2.wait(1);
    console.log(`✓ Confirmed in block ${rcpt2?.blockNumber}`);
  }

  console.log("\n==================================================");
  console.log("FINAL ON-CHAIN AUDIT FOR", newAdmin);
  console.log("DEFAULT_ADMIN_ROLE:", await sz.hasRole(DEFAULT_ADMIN_ROLE, newAdmin));
  console.log("ADMIN_ROLE:        ", await sz.hasRole(ADMIN_ROLE, newAdmin));
  console.log("==================================================");
}

main().catch(console.error);
