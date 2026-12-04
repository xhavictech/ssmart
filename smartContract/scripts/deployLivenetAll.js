import "dotenv/config";
import { ethers } from "../node_modules/ethers/lib.esm/index.js";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const PRIVATE_KEY = process.env.PRIVATE_KEY;
if (!PRIVATE_KEY) {
  throw new Error("Missing PRIVATE_KEY in smartContract/.env");
}

const ADMIN_WALLET =
  process.env.ADMIN_WALLET || "0xa86d2526df2c06c8821b96f9adfda5386fed46b7";
const TREASURY_WALLET =
  process.env.TREASURY_WALLET || "0x857ca65694c6a720526d8d0708285b95f72539ac";
const RELAYER_WALLET =
  process.env.RELAYER_WALLET || "0xcdAFb3E6E8Ba4d4bc78687C637fC39893973BF8b";

const XHAVIC_CONFIG = {
  network: "Xhavic",
  chainId: 6921,
  rpc: process.env.XHAVIC_RPC_URL || "https://rpc.xhaviscan.com",
  explorer: "https://xhaviscan.com",
};

const SOURCE_NETWORKS = [
  {
    chainId: 56,
    name: "BNB Smart Chain (USDT)",
    rpc: process.env.BSC_RPC_URL || "https://bsc-rpc.publicnode.com",
    explorer: "https://bscscan.com",
    token: "0x55d398326f99059fF775485246999027B3197955",
    decimals: 18,
    confirmations: 5,
  },
  {
    chainId: 137,
    name: "Polygon Mainnet (USDT)",
    rpc: process.env.POLYGON_RPC_URL || "https://polygon.drpc.org",
    explorer: "https://polygonscan.com",
    token: "0xc2132D05D31c914a87C6611C10748AEb04B58e8F",
    decimals: 6,
    confirmations: 5,
  },
  {
    chainId: 1,
    name: "Ethereum Mainnet (USDT)",
    rpc: process.env.ETH_RPC_URL || "https://ethereum-rpc.publicnode.com",
    explorer: "https://etherscan.io",
    token: "0xdAC17F958D2ee523a2206206994597C13D831ec7",
    decimals: 6,
    confirmations: 2,
  },
];

function loadArtifact(relativePath) {
  const fullPath = path.resolve(__dirname, "../artifacts/contracts", relativePath);
  return JSON.parse(fs.readFileSync(fullPath, "utf-8"));
}

async function deploySourceAdapter(source, wrapperAddress, adapterArtifact) {
  const provider = new ethers.JsonRpcProvider(
    source.rpc,
    source.chainId,
    { staticNetwork: true }
  );
  const wallet = new ethers.Wallet(PRIVATE_KEY, provider);
  const balance = await provider.getBalance(wallet.address);
  const startBlock = await provider.getBlockNumber();

  console.log(`\n[${source.name}] Deployer ${wallet.address} | Balance: ${ethers.formatEther(balance)} | Block: ${startBlock}`);

  const min6 = 100_000_000n;     // 100 USDT (6-decimal normalized)
  const max6 = 100_000_000_000n; // 100,000 USDT (6-decimal normalized)

  const factory = new ethers.ContractFactory(
    adapterArtifact.abi,
    adapterArtifact.bytecode,
    wallet
  );
  const adapter = await factory.deploy(
    source.token,
    TREASURY_WALLET,
    ADMIN_WALLET,
    XHAVIC_CONFIG.chainId,
    wrapperAddress,
    min6,
    max6
  );
  await adapter.waitForDeployment();
  const adapterAddress = await adapter.getAddress();
  console.log(`  ✓ SourceDepositAdapter deployed at: ${adapterAddress}`);

  return {
    chainId: source.chainId,
    name: source.name,
    adapter: adapterAddress,
    token: source.token,
    treasury: TREASURY_WALLET,
    rpc: source.rpc,
    explorer: source.explorer,
    confirmations: source.confirmations,
    startBlock,
  };
}

async function main() {
  const xhavicProvider = new ethers.JsonRpcProvider(
    XHAVIC_CONFIG.rpc,
    XHAVIC_CONFIG.chainId,
    { staticNetwork: true }
  );
  const xhavicWallet = new ethers.Wallet(PRIVATE_KEY, xhavicProvider);
  const xhavicBalance = await xhavicProvider.getBalance(xhavicWallet.address);

  console.log("==================================================");
  console.log("SWIZ PROTOCOL 4-NETWORK LIVENET DEPLOYMENT");
  console.log("Deployer: ", xhavicWallet.address);
  console.log("Admin:    ", ADMIN_WALLET);
  console.log("Treasury: ", TREASURY_WALLET);
  console.log("Relayer:  ", RELAYER_WALLET);
  console.log("Xhavic Balance:", ethers.formatEther(xhavicBalance), "XHAV");
  console.log("==================================================");

  const wrapperArtifact = loadArtifact("USDTcWrapper.sol/USDTcWrapper.json");
  const etArtifact = loadArtifact("EcosystemToken.sol/EcosystemToken.json");
  const szArtifact = loadArtifact("SZToken.sol/SZToken.json");
  const adapterArtifact = loadArtifact("SourceDepositAdapter.sol/SourceDepositAdapter.json");

  // 1. Deploy USDTcWrapper (Xhavic USD / USDT.x)
  console.log("\n[1/4] Deploying USDTcWrapper (Xhavic USD / USDT.x) on Xhavic...");
  const wrapperFactory = new ethers.ContractFactory(
    wrapperArtifact.abi,
    wrapperArtifact.bytecode,
    xhavicWallet
  );
  const wrapper = await wrapperFactory.deploy(ADMIN_WALLET, RELAYER_WALLET);
  await wrapper.waitForDeployment();
  const wrapperAddress = await wrapper.getAddress();
  console.log(`  ✓ USDTcWrapper deployed at: ${wrapperAddress}`);

  // 2. Deploy EcosystemToken (Zevn Token / zvn, uncapped)
  console.log("\n[2/4] Deploying EcosystemToken (Zevn Token / zvn) on Xhavic...");
  const etFactory = new ethers.ContractFactory(
    etArtifact.abi,
    etArtifact.bytecode,
    xhavicWallet
  );
  const et = await etFactory.deploy(xhavicWallet.address, 0);
  await et.waitForDeployment();
  const etAddress = await et.getAddress();
  console.log(`  ✓ EcosystemToken deployed at: ${etAddress}`);

  // 3. Deploy SZToken (Swiz Token / Swiz, 1B supply, 365-day tranches, 100–100k USDT limits)
  console.log("\n[3/4] Deploying SZToken (Swiz Token / Swiz) on Xhavic...");
  const initialSupply = 1_000_000_000n * 1_000_000n; // 1,000,000,000 Swiz (6 decimals)
  const collateralAddress = process.env.XHAVIC_COLLATERAL_ADDRESS || wrapperAddress;
  const szFactory = new ethers.ContractFactory(
    szArtifact.abi,
    szArtifact.bytecode,
    xhavicWallet
  );
  const sz = await szFactory.deploy(
    collateralAddress,
    etAddress,
    TREASURY_WALLET,
    ADMIN_WALLET,
    initialSupply
  );
  await sz.waitForDeployment();
  const szAddress = await sz.getAddress();
  console.log(`  ✓ SZToken deployed at: ${szAddress}`);

  // 4. Bind EcosystemToken minter to SZToken (and renounce ownership)
  console.log("\n[4/4] Binding EcosystemToken minter to SZToken...");
  const bindTx = await et.bindMinter(szAddress);
  await bindTx.wait(1);
  console.log("  ✓ ET minter bound to SZToken (ownership renounced)");

  // 5. Deploy SourceDepositAdapters on BSC (56), Polygon (137), and Ethereum (1)
  const sources = [];
  const failedSources = [];
  for (const source of SOURCE_NETWORKS) {
    try {
      sources.push(await deploySourceAdapter(source, wrapperAddress, adapterArtifact));
    } catch (err) {
      const msg = err?.shortMessage || err?.message || String(err);
      console.error(`  ❌ [${source.name}] Deployment failed: ${msg}`);
      failedSources.push({ chainId: source.chainId, name: source.name, error: msg });
    }
  }

  // 6. Write deployment manifests
  const manifest = {
    network: XHAVIC_CONFIG.network,
    chainId: XHAVIC_CONFIG.chainId,
    rpc: XHAVIC_CONFIG.rpc,
    explorer: XHAVIC_CONFIG.explorer,
    nativeCurrency: { name: "Xhavic", symbol: "XHAV", decimals: 18 },
    timing: "365-Day Annual Tranche Duration",
    secondsPerYear: 31536000,
    contracts: {
      sz: szAddress,
      et: etAddress,
      usdt: collateralAddress,
      wrapper: wrapperAddress,
    },
    roles: {
      admin: ADMIN_WALLET,
      treasury: TREASURY_WALLET,
      relayer: RELAYER_WALLET,
      deployer: xhavicWallet.address,
    },
    tokens: {
      sz: { name: "Swiz Token", symbol: "Swiz", decimals: 6, address: szAddress },
      et: { name: "Zevn Token", symbol: "zvn", decimals: 6, address: etAddress },
      usdt: { name: "Xhavic USD", symbol: "USDT.x", decimals: 6, address: collateralAddress },
      wrapper: { name: "Xhavic USD", symbol: "USDT.x", decimals: 6, address: wrapperAddress },
    },
    sources,
    deployedAt: new Date().toISOString(),
  };

  for (const target of ["../../config/deployment.json", "../../config/xhavic-mainnet-deployment.json"]) {
    const outPath = path.resolve(__dirname, target);
    fs.writeFileSync(outPath, JSON.stringify(manifest, null, 2));
    console.log(`✓ Saved manifest: ${outPath}`);
  }

  if (failedSources.length > 0) {
    console.log("\n⚠ Some source adapters could not be deployed:");
    for (const f of failedSources) {
      console.log(`  - ${f.name} (${f.chainId}): ${f.error}`);
    }
  }

  if (xhavicWallet.address.toLowerCase() !== ADMIN_WALLET.toLowerCase()) {
    console.log("\n⚠ ACTION REQUIRED FROM ADMIN WALLET (" + ADMIN_WALLET + "):");
    console.log("  Call wrapper.configureSource(chainId, adapterAddress) on " + wrapperAddress + " for each source:");
    for (const s of sources) {
      console.log(`    configureSource(${s.chainId}, "${s.adapter}")`);
    }
  }
}

main().catch((err) => {
  console.error("\n❌ Deployment failed:", err);
  process.exit(1);
});
