import { ethers } from "../node_modules/ethers/lib.esm/index.js";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const RPC_URL = "https://rpc.xhaviscan.com";
const EXPLORER_API = "https://xhaviscan.com/api/v2";
const CHAIN_ID = 6921;

const DEPLOYER_PK = process.env.PRIVATE_KEY || "de2bdee2b66ca76a7469bd9d767ffc8d74e37bbb9657ff9309a87ee24b72bfd2";
const ADMIN_WALLET = process.env.ADMIN_WALLET || "0xa86d2526df2c06c8821b96f9adfda5386fed46b7";
const TREASURY_WALLET = process.env.TREASURY_WALLET || "0x857ca65694c6a720526d8d0708285b95f72539ac";

const provider = new ethers.JsonRpcProvider(RPC_URL, { chainId: CHAIN_ID, name: "xhavic" }, { staticNetwork: true });
const wallet = new ethers.Wallet(DEPLOYER_PK, provider);

function loadArtifact(relativePath) {
  const fullPath = path.resolve(__dirname, "../artifacts/contracts", relativePath);
  return JSON.parse(fs.readFileSync(fullPath, "utf-8"));
}

async function waitForTxConfirmation(txHash) {
  process.stdout.write(`  Waiting for confirmation on Xhavic explorer`);
  const maxAttempts = 30;
  for (let i = 0; i < maxAttempts; i++) {
    await new Promise((r) => setTimeout(r, 2000));
    process.stdout.write(".");
    try {
      const res = await fetch(`${EXPLORER_API}/transactions/${txHash}`).then((r) => r.json());
      if (res && res.result === "success") {
        console.log(`\n  ✓ Confirmed in block #${res.block_number}! Gas used: ${res.gas_used}`);
        return res;
      }
      if (res && res.result === "error") {
        throw new Error(`Transaction reverted: ${res.revert_reason || "execution error"}`);
      }
    } catch (err) {
      if (err.message.includes("reverted")) throw err;
    }
  }
  throw new Error(`Transaction ${txHash} did not confirm within timeout`);
}

async function getNextNonce(address) {
  try {
    const res = await fetch(`${EXPLORER_API}/addresses/${address}/transactions`).then((r) => r.json());
    if (res?.items?.length > 0) {
      const highest = res.items[0].nonce;
      return highest + 1;
    }
  } catch {}
  return 0;
}

async function main() {
  console.log("==================================================");
  console.log("DEPLOYING SWIZ PROTOCOL MOCK CONTRACTS TO XHAVIC");
  console.log("Chain ID:         ", CHAIN_ID, "(Xhavic)");
  console.log("RPC URL:          ", RPC_URL);
  console.log("Deployer Address: ", wallet.address);
  console.log("Admin Wallet:     ", ADMIN_WALLET);
  console.log("Treasury Wallet:  ", TREASURY_WALLET);
  console.log("==================================================");

  let currentNonce = await getNextNonce(wallet.address);
  console.log(`Current account nonce: ${currentNonce}`);

  const usdtArtifact = loadArtifact("mocks/MockUSDT.sol/MockUSDT.json");
  const wrapperArtifact = loadArtifact("USDTcWrapper.sol/USDTcWrapper.json");
  const etArtifact = loadArtifact("EcosystemToken.sol/EcosystemToken.json");
  const szArtifact = loadArtifact("SZToken.sol/SZToken.json");

  const usdtAddress = "0x911c3065150E1B08A4b5916C592F8C4d1b17561d";
  console.log(`\n[1/5] Using verified Mock USDT deployed at: ${usdtAddress}`);

  // 2. Deploy USDTcWrapper (Mock Wrapped USDT)
  console.log("\n[2/5] Deploying USDTcWrapper (MOCK-USDT.c)...");
  const wrapperFactory = new ethers.ContractFactory(wrapperArtifact.abi, wrapperArtifact.bytecode, wallet);
  const wrapperDeployData = (await wrapperFactory.getDeployTransaction(ADMIN_WALLET, wallet.address)).data;
  const wrapperTx = await wallet.sendTransaction({
    data: wrapperDeployData,
    nonce: currentNonce++,
    type: 2,
    maxFeePerGas: 15000000n,
    maxPriorityFeePerGas: 1500000n,
    gasLimit: 3000000n,
  });
  console.log(`  Tx Hash: ${wrapperTx.hash}`);
  const wrapperReceipt = await waitForTxConfirmation(wrapperTx.hash);
  const wrapperAddress = wrapperReceipt.created_contract.hash;
  console.log(`  ✓ USDTcWrapper deployed at: ${wrapperAddress}`);

  // 3. Deploy EcosystemToken (Zevn Token, zvn)
  console.log("\n[3/5] Deploying EcosystemToken (zvn)...");
  const etFactory = new ethers.ContractFactory(etArtifact.abi, etArtifact.bytecode, wallet);
  const etDeployData = (await etFactory.getDeployTransaction(wallet.address, 0)).data;
  const etTx = await wallet.sendTransaction({
    data: etDeployData,
    nonce: currentNonce++,
    type: 2,
    maxFeePerGas: 15000000n,
    maxPriorityFeePerGas: 1500000n,
    gasLimit: 2000000n,
  });
  console.log(`  Tx Hash: ${etTx.hash}`);
  const etReceipt = await waitForTxConfirmation(etTx.hash);
  const etAddress = etReceipt.created_contract.hash;
  console.log(`  ✓ EcosystemToken deployed at: ${etAddress}`);

  // 4. Deploy SZToken Core Contract (Swiz Token, Swiz)
  console.log("\n[4/5] Deploying SZToken (1,000,000,000 Initial Supply to Treasury)...");
  const initialSupplyBaseUnits = 1_000_000_000n * 1_000_000n; // 1B Swiz (6 decimals)
  const szFactory = new ethers.ContractFactory(szArtifact.abi, szArtifact.bytecode, wallet);
  const szDeployData = (
    await szFactory.getDeployTransaction(
      usdtAddress,
      etAddress,
      TREASURY_WALLET,
      ADMIN_WALLET,
      initialSupplyBaseUnits
    )
  ).data;
  const szTx = await wallet.sendTransaction({
    data: szDeployData,
    nonce: currentNonce++,
    type: 2,
    maxFeePerGas: 15000000n,
    maxPriorityFeePerGas: 1500000n,
    gasLimit: 7500000n,
  });
  console.log(`  Tx Hash: ${szTx.hash}`);
  const szReceipt = await waitForTxConfirmation(szTx.hash);
  const szAddress = szReceipt.created_contract.hash;
  console.log(`  ✓ SZToken deployed at: ${szAddress}`);

  // 5. Bind ET Minter strictly to SZToken
  console.log("\n[5/5] Binding EcosystemToken minter to SZToken contract...");
  const etContract = new ethers.Contract(etAddress, etArtifact.abi, wallet);
  const bindData = etContract.interface.encodeFunctionData("bindMinter", [szAddress]);
  const bindTx = await wallet.sendTransaction({
    to: etAddress,
    data: bindData,
    nonce: currentNonce++,
    type: 2,
    maxFeePerGas: 15000000n,
    maxPriorityFeePerGas: 1500000n,
    gasLimit: 300000n,
  });
  console.log(`  Tx Hash: ${bindTx.hash}`);
  await waitForTxConfirmation(bindTx.hash);
  console.log(`  ✓ ET minter successfully bound to SZToken (ownership renounced)!`);

  // Mint test USDT to deployer & admin
  console.log("\n[Bonus] Minting 10,000,000 test USDT to Deployer and Admin...");
  const usdtContract = new ethers.Contract(usdtAddress, usdtArtifact.abi, wallet);
  const mintDeployerData = usdtContract.interface.encodeFunctionData("mint", [
    wallet.address,
    10_000_000n * 1_000_000n,
  ]);
  const mint1Tx = await wallet.sendTransaction({
    to: usdtAddress,
    data: mintDeployerData,
    nonce: currentNonce++,
    type: 2,
    maxFeePerGas: 15000000n,
    maxPriorityFeePerGas: 1500000n,
    gasLimit: 150000n,
  });
  console.log(`  Mint to Deployer Tx: ${mint1Tx.hash}`);
  await waitForTxConfirmation(mint1Tx.hash);

  if (ADMIN_WALLET.toLowerCase() !== wallet.address.toLowerCase()) {
    const mintAdminData = usdtContract.interface.encodeFunctionData("mint", [
      ADMIN_WALLET,
      10_000_000n * 1_000_000n,
    ]);
    const mint2Tx = await wallet.sendTransaction({
      to: usdtAddress,
      data: mintAdminData,
      nonce: currentNonce++,
      type: 2,
      maxFeePerGas: 15000000n,
      maxPriorityFeePerGas: 1500000n,
      gasLimit: 150000n,
    });
    console.log(`  Mint to Admin Tx: ${mint2Tx.hash}`);
    await waitForTxConfirmation(mint2Tx.hash);
  }

  // Record deployment manifest
  const deploymentManifest = {
    network: "Xhavic",
    chainId: CHAIN_ID,
    rpc: RPC_URL,
    explorer: "https://xhaviscan.com",
    nativeCurrency: {
      name: "Xhavic",
      symbol: "XHAV",
      decimals: 18,
    },
    contracts: {
      sz: szAddress,
      et: etAddress,
      usdt: usdtAddress,
      wrapper: wrapperAddress,
      adapter: "0x0000000000000000000000000000000000000000",
    },
    roles: {
      admin: ADMIN_WALLET,
      treasury: TREASURY_WALLET,
      relayer: wallet.address,
      deployer: wallet.address,
    },
    tokens: {
      sz: { name: "Swiz Token", symbol: "Swiz", decimals: 6, address: szAddress },
      et: { name: "Zevn Token", symbol: "zvn", decimals: 6, address: etAddress },
      usdt: { name: "Mock USDT", symbol: "MOCK-USDT", decimals: 6, address: usdtAddress },
      wrapper: { name: "Xhavic USD", symbol: "USDT.x", decimals: 6, address: wrapperAddress },
    },
    deployedAt: new Date().toISOString(),
  };

  const configPath = path.resolve(__dirname, "../../config/xhavic-mainnet-deployment.json");
  fs.writeFileSync(configPath, JSON.stringify(deploymentManifest, null, 2));
  console.log(`\n✓ Manifest saved to: ${configPath}`);

  const activePath = path.resolve(__dirname, "../../config/deployment.json");
  fs.writeFileSync(activePath, JSON.stringify(deploymentManifest, null, 2));
  console.log(`✓ Active manifest updated at: ${activePath}`);

  console.log("\n==================================================");
  console.log("XHAVIC PROTOCOL DEPLOYMENT COMPLETED SUCCESSFULLY!");
  console.log("==================================================");
}

main().catch((err) => {
  console.error("\n❌ Deployment failed:", err);
  process.exit(1);
});
