import "dotenv/config";
import { ethers } from "../node_modules/ethers/lib.esm/index.js";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PRIVATE_KEY = process.env.PRIVATE_KEY;
if (!PRIVATE_KEY) throw new Error("Missing PRIVATE_KEY in smartContract/.env");

const ADMIN_WALLET =
  process.env.ADMIN_WALLET || "0xa86d2526df2c06c8821b96f9adfda5386fed46b7";
const TREASURY_WALLET =
  process.env.TREASURY_WALLET || "0x857ca65694c6a720526d8d0708285b95f72539ac";

const manifestPath = path.resolve(__dirname, "../../config/deployment.json");
const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf-8"));
const WRAPPER_ADDRESS = manifest.contracts.wrapper;
const DEST_CHAIN_ID = manifest.chainId; // 6921

const SOURCE_NETWORKS = [
  {
    chainId: 56,
    name: "BNB Smart Chain (USDT)",
    rpcs: [
      process.env.BSC_RPC_URL,
      "https://bsc-dataseed.binance.org",
      "https://bsc-dataseed1.defibit.io",
      "https://bsc-rpc.publicnode.com",
    ].filter(Boolean),
    explorer: "https://bscscan.com",
    token: "0x55d398326f99059fF775485246999027B3197955",
    confirmations: 5,
  },
  {
    chainId: 137,
    name: "Polygon Mainnet (USDT)",
    rpcs: [
      process.env.POLYGON_RPC_URL,
      "https://polygon-bor-rpc.publicnode.com",
      "https://polygon.drpc.org",
    ].filter(Boolean),
    explorer: "https://polygonscan.com",
    token: "0xc2132D05D31c914a87C6611C10748AEb04B58e8F",
    confirmations: 5,
  },
  {
    chainId: 1,
    name: "Ethereum Mainnet (USDT)",
    rpcs: [
      process.env.ETH_RPC_URL,
      "https://ethereum-rpc.publicnode.com",
      "https://eth.drpc.org",
    ].filter(Boolean),
    explorer: "https://etherscan.io",
    token: "0xdAC17F958D2ee523a2206206994597C13D831ec7",
    confirmations: 2,
  },
];

const adapterArtifact = JSON.parse(
  fs.readFileSync(
    path.resolve(__dirname, "../artifacts/contracts/SourceDepositAdapter.sol/SourceDepositAdapter.json"),
    "utf-8"
  )
);

async function deployOnSource(src) {
  let lastErr;
  for (const rpc of src.rpcs) {
    try {
      const provider = new ethers.JsonRpcProvider(rpc, src.chainId, { staticNetwork: true });
      const wallet = new ethers.Wallet(PRIVATE_KEY, provider);
      const balance = await provider.getBalance(wallet.address);
      const startBlock = await provider.getBlockNumber();
      console.log(`\n[${src.name}] RPC: ${rpc} | Balance: ${ethers.formatEther(balance)} | Block: ${startBlock}`);

      const factory = new ethers.ContractFactory(
        adapterArtifact.abi,
        adapterArtifact.bytecode,
        wallet
      );
      const adapter = await factory.deploy(
        src.token,
        TREASURY_WALLET,
        ADMIN_WALLET,
        DEST_CHAIN_ID,
        WRAPPER_ADDRESS,
        100_000_000n,     // 100 USDT (6-dec normalized)
        100_000_000_000n  // 100,000 USDT (6-dec normalized)
      );
      await adapter.waitForDeployment();
      const adapterAddress = await adapter.getAddress();
      console.log(`  ✓ SourceDepositAdapter deployed at: ${adapterAddress}`);
      return {
        chainId: src.chainId,
        name: src.name,
        adapter: adapterAddress,
        token: src.token,
        treasury: TREASURY_WALLET,
        rpc,
        explorer: src.explorer,
        confirmations: src.confirmations,
        startBlock,
      };
    } catch (err) {
      lastErr = err;
      console.warn(`  ⚠ RPC ${rpc} failed: ${err?.shortMessage || err?.message || err}`);
    }
  }
  throw lastErr;
}

async function main() {
  console.log("Deploying SourceDepositAdapters pointing to Wrapper:", WRAPPER_ADDRESS, "on Chain:", DEST_CHAIN_ID);
  const sources = [];
  const failed = [];
  for (const src of SOURCE_NETWORKS) {
    try {
      sources.push(await deployOnSource(src));
    } catch (err) {
      failed.push({ chainId: src.chainId, name: src.name, error: err?.shortMessage || err?.message || String(err) });
    }
  }

  if (sources.length > 0) {
    manifest.sources = sources;
    manifest.deployedAt = new Date().toISOString();
    for (const target of ["../../config/deployment.json", "../../config/xhavic-mainnet-deployment.json"]) {
      const outPath = path.resolve(__dirname, target);
      fs.writeFileSync(outPath, JSON.stringify(manifest, null, 2));
      console.log(`✓ Updated ${outPath}`);
    }
  }

  if (failed.length > 0) {
    console.log("\n⚠ Failed deployments:");
    for (const f of failed) console.log(`  - ${f.name} (${f.chainId}): ${f.error}`);
    process.exitCode = 1;
  }

  console.log("\n⚠ ACTION REQUIRED FROM ADMIN WALLET (" + ADMIN_WALLET + "):");
  for (const s of sources) {
    console.log(`  wrapper.configureSource(${s.chainId}, "${s.adapter}")`);
  }
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
