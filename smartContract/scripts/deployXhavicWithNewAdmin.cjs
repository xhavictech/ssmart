const { ethers } = require("../node_modules/ethers");
const fs = require("fs");
const path = require("path");

const PRIVATE_KEY = process.env.PRIVATE_KEY || "de2bdee2b66ca76a7469bd9d767ffc8d74e37bbb9657ff9309a87ee24b72bfd2";
const TARGET_ADMIN = "0xa86d2526df2c06c8821b96f9adfda5386fed46b7";
const TARGET_TREASURY = "0x857ca65694c6a720526d8d0708285b95f72539ac";
const XHAVIC_RPC = "https://rpc.xhaviscan.com";
const XHAVIC_CHAIN_ID = 6921;

const USDT_ADDRESS = "0x911c3065150E1B08A4b5916C592F8C4d1b17561d";
const WRAPPER_ADDRESS = "0xdb6816D56568E993237F138C59B06Eced31957B1";

function loadArtifact(relativePath) {
  const fullPath = path.resolve(__dirname, "../artifacts/contracts", relativePath);
  return JSON.parse(fs.readFileSync(fullPath, "utf-8"));
}

async function main() {
  console.log("==================================================");
  console.log("DEPLOYING NEW CONTRACTS ON XHAVIC FOR NEW WALLET");
  console.log("Target Admin / Treasury:", TARGET_ADMIN);
  console.log("Deployer Wallet:        ", new ethers.Wallet(PRIVATE_KEY).address);
  console.log("==================================================");

  const provider = new ethers.JsonRpcProvider(XHAVIC_RPC, XHAVIC_CHAIN_ID, { staticNetwork: true });
  const wallet = new ethers.Wallet(PRIVATE_KEY, provider);

  const balance = await provider.getBalance(wallet.address);
  console.log("Deployer XHAV Balance:", ethers.formatEther(balance), "XHAV");

  const etArtifact = loadArtifact("EcosystemToken.sol/EcosystemToken.json");
  const szArtifact = loadArtifact("SZToken.sol/SZToken.json");
  const adapterArtifact = loadArtifact("SourceDepositAdapter.sol/SourceDepositAdapter.json");
  const wrapperArtifact = loadArtifact("USDTcWrapper.sol/USDTcWrapper.json");

  // Step 1: Deploy EcosystemToken
  console.log("\n[1/4] Deploying new EcosystemToken (zvn)...");
  const etFactory = new ethers.ContractFactory(etArtifact.abi, etArtifact.bytecode, wallet);
  const et = await etFactory.deploy(wallet.address, 0);
  console.log("  Tx sent:", et.deploymentTransaction().hash);
  await et.waitForDeployment();
  const etAddress = await et.getAddress();
  console.log("  ✓ EcosystemToken deployed at:", etAddress);

  // Step 2: Deploy SZToken
  console.log("\n[2/4] Deploying new SZToken (Swiz) with 1,000,000,000 Swiz minted to", TARGET_TREASURY, "...");
  const initialSupply = 1_000_000_000n * 1_000_000n; // 1B Swiz (6 decimals)
  const szFactory = new ethers.ContractFactory(szArtifact.abi, szArtifact.bytecode, wallet);
  const sz = await szFactory.deploy(
    USDT_ADDRESS,
    etAddress,
    TARGET_TREASURY,
    TARGET_ADMIN,
    initialSupply
  );
  console.log("  Tx sent:", sz.deploymentTransaction().hash);
  await sz.waitForDeployment();
  const szAddress = await sz.getAddress();
  console.log("  ✓ SZToken deployed at:", szAddress);

  // Step 3: Bind EcosystemToken minter to new SZToken
  console.log("\n[3/4] Binding EcosystemToken minter to new SZToken...");
  const bindTx = await et.bindMinter(szAddress);
  console.log("  Tx sent:", bindTx.hash);
  await bindTx.wait(1);
  console.log("  ✓ ET minter bound to new SZToken (ET ownership renounced)!");

  // Step 4: Deploy Zhavic SourceDepositAdapter
  console.log("\n[4/4] Deploying Zhavic SourceDepositAdapter...");
  const adapterFactory = new ethers.ContractFactory(adapterArtifact.abi, adapterArtifact.bytecode, wallet);
  const adapter = await adapterFactory.deploy(
    USDT_ADDRESS,
    TARGET_TREASURY,
    TARGET_ADMIN,
    XHAVIC_CHAIN_ID,
    WRAPPER_ADDRESS,
    100_000_000n,     // 100 USDT min
    100_000_000_000n  // 100k USDT max
  );
  console.log("  Tx sent:", adapter.deploymentTransaction().hash);
  await adapter.waitForDeployment();
  const adapterAddress = await adapter.getAddress();
  console.log("  ✓ Zhavic SourceDepositAdapter deployed at:", adapterAddress);

  // Step 5: Configure adapter on USDTcWrapper
  console.log("\n[5/5] Configuring new Zhavic adapter on USDTcWrapper...");
  const wrapper = new ethers.Contract(WRAPPER_ADDRESS, wrapperArtifact.abi, wallet);
  const cfgTx = await wrapper.configureSource(XHAVIC_CHAIN_ID, adapterAddress);
  console.log("  Tx sent:", cfgTx.hash);
  await cfgTx.wait(1);
  console.log("  ✓ USDTcWrapper source configured!");

  // Verification
  console.log("\n==================================================");
  console.log("DEPLOYMENT COMPLETED SUCCESSFULLY!");
  console.log("Target Wallet:", TARGET_ADMIN);
  const szBalance = await sz.balanceOf(TARGET_ADMIN);
  console.log("Target SZ Balance:          ", ethers.formatUnits(szBalance, 6), "SZ");
  const DEFAULT_ADMIN = "0x0000000000000000000000000000000000000000000000000000000000000000";
  const ADMIN_ROLE = ethers.keccak256(ethers.toUtf8Bytes("ADMIN_ROLE"));
  console.log("Target DEFAULT_ADMIN on SZ: ", await sz.hasRole(DEFAULT_ADMIN, TARGET_ADMIN));
  console.log("Target ADMIN_ROLE on SZ:    ", await sz.hasRole(ADMIN_ROLE, TARGET_ADMIN));
  console.log("Zhavic Adapter Owner:       ", await adapter.owner());
  console.log("Zhavic Adapter Treasury:    ", await adapter.treasury());
  console.log("==================================================");

  // Return json summary
  const summary = {
    sz: szAddress,
    et: etAddress,
    adapter: adapterAddress,
    wrapper: WRAPPER_ADDRESS,
    usdt: USDT_ADDRESS,
    admin: TARGET_ADMIN,
    treasury: TARGET_TREASURY
  };
  fs.writeFileSync(path.resolve(__dirname, "../../config/xhavic-new-contracts.json"), JSON.stringify(summary, null, 2));
  console.log("Saved summary to config/xhavic-new-contracts.json");
}

main().catch((err) => {
  console.error("Fatal error:", err);
  process.exit(1);
});
