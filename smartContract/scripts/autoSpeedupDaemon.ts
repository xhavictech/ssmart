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

  const sz = new ethers.Contract(
    szAddress,
    [
      "function hasRole(bytes32 role, address account) view returns (bool)",
      "function grantRole(bytes32 role, address account) external"
    ],
    signer
  );

  console.log("Listening for POL deposit or baseFee retreat on Polygon Mainnet...");
  console.log("Deployer:", signer.address);

  while (true) {
    try {
      const hasDefault = await sz.hasRole(DEFAULT_ADMIN_ROLE, newAdmin);
      const hasAdmin = await sz.hasRole(ADMIN_ROLE, newAdmin);
      if (hasDefault && hasAdmin) {
        console.log("🎉 SUCCESS: Target wallet already has all roles!");
        break;
      }

      const bal = await provider.getBalance(signer.address);
      const block = await provider.getBlock("latest");
      const baseFee = block?.baseFeePerGas || 200n * 10n ** 9n;
      const nonce = await provider.getTransactionCount(signer.address);

      const maxPriorityFeePerGas = ethers.parseUnits("40", "gwei");
      const maxFeePerGas = (baseFee * 125n) / 100n + maxPriorityFeePerGas;
      const gasLimit = 130_000n;
      const needed = gasLimit * maxFeePerGas;

      if (bal >= needed) {
        console.log(`\nBalance detected (${ethers.formatEther(bal)} POL)! Submitting with ${ethers.formatUnits(maxFeePerGas, "gwei")} gwei...`);
        const targetRole = !hasDefault ? DEFAULT_ADMIN_ROLE : ADMIN_ROLE;
        const roleName = !hasDefault ? "DEFAULT_ADMIN_ROLE" : "ADMIN_ROLE";
        const tx = await sz.grantRole(targetRole, newAdmin, {
          nonce,
          gasLimit,
          maxPriorityFeePerGas,
          maxFeePerGas
        });
        console.log(`Tx submitted for ${roleName}: ${tx.hash}`);
        const rcpt = await tx.wait(1);
        console.log(`✓ Confirmed in block ${rcpt?.blockNumber}!`);
      } else {
        process.stdout.write(`Waiting... Bal: ${ethers.formatEther(bal)} POL | BaseFee: ${ethers.formatUnits(baseFee, "gwei")} gwei\r`);
      }
    } catch (e: any) {
      console.error("\nLoop error:", e.message);
    }
    await new Promise((r) => setTimeout(r, 4000));
  }
}

main().catch(console.error);
