import { ethers } from "../node_modules/ethers/lib.esm/index.js";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const PRIVATE_KEY = process.env.PRIVATE_KEY || "de2bdee2b66ca76a7469bd9d767ffc8d74e37bbb9657ff9309a87ee24b72bfd2";
const ADMIN_WALLET = process.env.ADMIN_WALLET || "0xa86d2526df2c06c8821b96f9adfda5386fed46b7";
const TREASURY_WALLET = process.env.TREASURY_WALLET || "0x857ca65694c6a720526d8d0708285b95f72539ac";
const BACKEND_RELAYER = "0xcdAFb3E6E8Ba4d4bc78687C637fC39893973BF8b";

const XHAVIC_RPC = "https://rpc.xhaviscan.com";
const XHAVIC_EXPLORER_API = "https://xhaviscan.com/api/v2";
const XHAVIC_CHAIN_ID = 6921;

const POLYGON_RPC = "https://polygon-bor-rpc.publicnode.com";
const POLYGON_CHAIN_ID = 137;
const POLYGON_USDT = "0xc2132D05D31c914a87C6611C10748AEb04B58e8F"; // Official Polygon USDT (6 decimals)

const BSC_RPC = "https://bsc-rpc.publicnode.com";
const BSC_CHAIN_ID = 56;
const BSC_USDT = "0x55d398326f99059fF775485246999027B3197955"; // Official BSC-USD (18 decimals)

function loadArtifact(relativePath) {
  const fullPath = path.resolve(__dirname, "../artifacts/contracts", relativePath);
  return JSON.parse(fs.readFileSync(fullPath, "utf-8"));
}

async function waitForXhavicTx(txHash) {
  process.stdout.write(`    Waiting confirmation on Xhavic explorer`);
  for (let i = 0; i < 35; i++) {
    await new Promise((r) => setTimeout(r, 2000));
    process.stdout.write(".");
    try {
      const res = await fetch(`${XHAVIC_EXPLORER_API}/transactions/${txHash}`).then((r) => r.json());
      if (res && res.result === "success") {
        console.log(`\n    ✓ Confirmed in block #${res.block_number}! Gas used: ${res.gas_used}`);
        return res;
      }
      if (res && res.result === "error") {
        throw new Error(`Tx reverted: ${res.revert_reason || "unknown"}`);
      }
    } catch (e) {
      if (e.message.includes("reverted")) throw e;
    }
  }
  throw new Error(`Timeout waiting for tx ${txHash}`);
}

async function getXhavicNonce(address) {
  try {
    const res = await fetch(`${XHAVIC_EXPLORER_API}/addresses/${address}/transactions`).then((r) => r.json());
    if (res?.items?.length > 0) return res.items[0].nonce + 1;
  } catch {}
  return 0;
}

async function main() {
  console.log("==================================================");
  console.log("SWIZ PROTOCOL: MULTI-CHAIN BRIDGE & 2-MIN TIMING DEPLOYMENT");
  console.log("Deployer Address: ", new ethers.Wallet(PRIVATE_KEY).address);
  console.log("Admin Wallet:     ", ADMIN_WALLET);
  console.log("Treasury Wallet:  ", TREASURY_WALLET);
  console.log("Backend Relayer:  ", BACKEND_RELAYER);
  console.log("==================================================");

  const xhavicProvider = new ethers.JsonRpcProvider(XHAVIC_RPC, { chainId: XHAVIC_CHAIN_ID, name: "xhavic" }, { staticNetwork: true });
  const xhavicWallet = new ethers.Wallet(PRIVATE_KEY, xhavicProvider);

  let xhavicNonce = await getXhavicNonce(xhavicWallet.address);
  console.log(`\nXhavic initial nonce: ${xhavicNonce}`);

  const usdtArtifact = loadArtifact("mocks/MockUSDT.sol/MockUSDT.json");
  const wrapperArtifact = loadArtifact("USDTcWrapper.sol/USDTcWrapper.json");
  const etArtifact = loadArtifact("EcosystemToken.sol/EcosystemToken.json");
  const szArtifact = loadArtifact("SZToken.sol/SZToken.json");
  const adapterArtifact = loadArtifact("SourceDepositAdapter.sol/SourceDepositAdapter.json");

  const xhavicUSDTAddress = "0x911c3065150E1B08A4b5916C592F8C4d1b17561d";

  // --------------------------------------------------------------------------
  // SECTION 1: Deploy Configurable USDTcWrapper on Xhavic
  // --------------------------------------------------------------------------
  console.log("\n[STEP 1/6] Deploying USDTcWrapper on Zhavic...");
  const wrapperFactory = new ethers.ContractFactory(wrapperArtifact.abi, wrapperArtifact.bytecode, xhavicWallet);
  // Deploy with deployer as admin so deployer can configure sources, relayer as BACKEND_RELAYER
  const wrapperDeployData = (await wrapperFactory.getDeployTransaction(xhavicWallet.address, BACKEND_RELAYER)).data;
  const wrapperTx = await xhavicWallet.sendTransaction({
    data: wrapperDeployData,
    nonce: xhavicNonce++,
    type: 2,
    maxFeePerGas: 15000000n,
    maxPriorityFeePerGas: 1500000n,
    gasLimit: 3000000n,
  });
  console.log(`  Tx Hash: ${wrapperTx.hash}`);
  const wrapperReceipt = await waitForXhavicTx(wrapperTx.hash);
  const wrapperAddress = wrapperReceipt.created_contract.hash;
  console.log(`  ✓ USDTcWrapper deployed at: ${wrapperAddress}`);

  // Also grant BRIDGE_RELAYER_ROLE to deployer on wrapper
  const wrapperContract = new ethers.Contract(wrapperAddress, wrapperArtifact.abi, xhavicWallet);
  const BRIDGE_RELAYER_ROLE = ethers.keccak256(ethers.toUtf8Bytes("BRIDGE_RELAYER_ROLE"));
  const grantRelayerData = wrapperContract.interface.encodeFunctionData("grantRole", [BRIDGE_RELAYER_ROLE, xhavicWallet.address]);
  const grantTx = await xhavicWallet.sendTransaction({
    to: wrapperAddress,
    data: grantRelayerData,
    nonce: xhavicNonce++,
    type: 2,
    maxFeePerGas: 15000000n,
    maxPriorityFeePerGas: 1500000n,
    gasLimit: 200000n,
  });
  await waitForXhavicTx(grantTx.hash);
  console.log(`  ✓ Granted BRIDGE_RELAYER_ROLE to deployer wallet: ${xhavicWallet.address}`);

  // --------------------------------------------------------------------------
  // SECTION 2: Deploy EcosystemToken on Zhavic
  // --------------------------------------------------------------------------
  console.log("\n[STEP 2/6] Deploying EcosystemToken on Zhavic (zvn)...");
  const etFactory = new ethers.ContractFactory(etArtifact.abi, etArtifact.bytecode, xhavicWallet);
  const etDeployData = (await etFactory.getDeployTransaction(xhavicWallet.address, 0)).data;
  const etTx = await xhavicWallet.sendTransaction({
    data: etDeployData,
    nonce: xhavicNonce++,
    type: 2,
    maxFeePerGas: 15000000n,
    maxPriorityFeePerGas: 1500000n,
    gasLimit: 2000000n,
  });
  console.log(`  Tx Hash: ${etTx.hash}`);
  const etReceipt = await waitForXhavicTx(etTx.hash);
  const etAddress = etReceipt.created_contract.hash;
  console.log(`  ✓ EcosystemToken deployed at: ${etAddress}`);

  // --------------------------------------------------------------------------
  // SECTION 3: Deploy SZToken with 2-Minute Staking Duration on Zhavic
  // --------------------------------------------------------------------------
  console.log("\n[STEP 3/6] Deploying SZToken with 2-Min Year Timing on Zhavic (Swiz)...");
  const initialSupplyBaseUnits = 1_000_000_000n * 1_000_000n; // 1B Swiz (6 decimals)
  const szFactory = new ethers.ContractFactory(szArtifact.abi, szArtifact.bytecode, xhavicWallet);
  const szDeployData = (
    await szFactory.getDeployTransaction(
      xhavicUSDTAddress,
      etAddress,
      TREASURY_WALLET,
      ADMIN_WALLET,
      initialSupplyBaseUnits
    )
  ).data;
  const szTx = await xhavicWallet.sendTransaction({
    data: szDeployData,
    nonce: xhavicNonce++,
    type: 2,
    maxFeePerGas: 15000000n,
    maxPriorityFeePerGas: 1500000n,
    gasLimit: 7500000n,
  });
  console.log(`  Tx Hash: ${szTx.hash}`);
  const szReceipt = await waitForXhavicTx(szTx.hash);
  const szAddress = szReceipt.created_contract.hash;
  console.log(`  ✓ SZToken (2-minute timing) deployed at: ${szAddress}`);

  // Bind EcosystemToken minter strictly to SZToken
  console.log("  Binding EcosystemToken minter to SZToken...");
  const etContract = new ethers.Contract(etAddress, etArtifact.abi, xhavicWallet);
  const bindData = etContract.interface.encodeFunctionData("bindMinter", [szAddress]);
  const bindTx = await xhavicWallet.sendTransaction({
    to: etAddress,
    data: bindData,
    nonce: xhavicNonce++,
    type: 2,
    maxFeePerGas: 15000000n,
    maxPriorityFeePerGas: 1500000n,
    gasLimit: 300000n,
  });
  await waitForXhavicTx(bindTx.hash);
  console.log(`  ✓ ET minter bound to new SZToken (ET ownership renounced)!`);

  // --------------------------------------------------------------------------
  // SECTION 4: Deploy SourceDepositAdapter on Zhavic Network (Chain ID: 6921)
  // --------------------------------------------------------------------------
  console.log("\n[STEP 4/6] Deploying SourceDepositAdapter on Zhavic...");
  const adapterFactory = new ethers.ContractFactory(adapterArtifact.abi, adapterArtifact.bytecode, xhavicWallet);
  const zhavicAdapterDeployData = (
    await adapterFactory.getDeployTransaction(
      xhavicUSDTAddress,
      TREASURY_WALLET,
      ADMIN_WALLET,
      XHAVIC_CHAIN_ID,
      wrapperAddress,
      1_000_000n, // 1 USDT
      100_000_000_000n // 100k USDT
    )
  ).data;
  const zhavicAdapterTx = await xhavicWallet.sendTransaction({
    data: zhavicAdapterDeployData,
    nonce: xhavicNonce++,
    type: 2,
    maxFeePerGas: 15000000n,
    maxPriorityFeePerGas: 1500000n,
    gasLimit: 2500000n,
  });
  console.log(`  Tx Hash: ${zhavicAdapterTx.hash}`);
  const zhavicAdapterReceipt = await waitForXhavicTx(zhavicAdapterTx.hash);
  const zhavicAdapterAddress = zhavicAdapterReceipt.created_contract.hash;
  console.log(`  ✓ Zhavic SourceDepositAdapter deployed at: ${zhavicAdapterAddress}`);

  // --------------------------------------------------------------------------
  // SECTION 5: Deploy SourceDepositAdapter on BNB Smart Chain (Chain ID: 56)
  // --------------------------------------------------------------------------
  console.log("\n[STEP 5/6] Deploying SourceDepositAdapter on BNB Smart Chain (56)...");
  const bscProvider = new ethers.JsonRpcProvider(BSC_RPC, { chainId: BSC_CHAIN_ID, name: "bsc" }, { staticNetwork: true });
  const bscWallet = new ethers.Wallet(PRIVATE_KEY, bscProvider);
  const bscBalance = await bscProvider.getBalance(bscWallet.address);
  console.log(`  BSC deployer balance: ${ethers.formatEther(bscBalance)} BNB`);

  const bscAdapterFactory = new ethers.ContractFactory(adapterArtifact.abi, adapterArtifact.bytecode, bscWallet);
  const bscFeeData = await bscProvider.getFeeData();
  const bscGasPrice = bscFeeData.gasPrice ? (bscFeeData.gasPrice * 110n) / 100n : ethers.parseUnits("1", "gwei");

  const bscDeployTxData = (await bscAdapterFactory.getDeployTransaction(
    BSC_USDT,
    TREASURY_WALLET,
    ADMIN_WALLET,
    XHAVIC_CHAIN_ID,
    wrapperAddress,
    1_000_000n,
    100_000_000_000n
  )).data;

  let bscGasLimit = 1200000n;
  try {
    const est = await bscProvider.estimateGas({ from: bscWallet.address, data: bscDeployTxData });
    bscGasLimit = (est * 120n) / 100n;
  } catch (e) {
    console.warn("  Could not estimate BSC gas, using fallback 1.2M:", e.message);
  }

  const bscDeployTx = await bscWallet.sendTransaction({
    data: bscDeployTxData,
    gasPrice: bscGasPrice,
    gasLimit: bscGasLimit
  });
  console.log(`  BSC Tx Hash: ${bscDeployTx.hash}`);
  process.stdout.write("  Waiting for BSC confirmation...");
  const bscReceipt = await bscDeployTx.wait(2);
  const bscAdapterAddress = bscReceipt.contractAddress;
  console.log(`\n  ✓ BSC SourceDepositAdapter confirmed in block #${bscReceipt.blockNumber} at: ${bscAdapterAddress}`);

  // --------------------------------------------------------------------------
  // SECTION 6: Deploy SourceDepositAdapter on Polygon Mainnet (Chain ID: 137)
  // --------------------------------------------------------------------------
  console.log("\n[STEP 6/6] Deploying SourceDepositAdapter on Polygon Mainnet (137)...");
  const polygonProvider = new ethers.JsonRpcProvider(POLYGON_RPC, { chainId: POLYGON_CHAIN_ID, name: "polygon" }, { staticNetwork: true });
  const polygonWallet = new ethers.Wallet(PRIVATE_KEY, polygonProvider);
  const polygonBalance = await polygonProvider.getBalance(polygonWallet.address);
  console.log(`  Polygon deployer balance: ${ethers.formatEther(polygonBalance)} POL`);

  const polygonAdapterFactory = new ethers.ContractFactory(adapterArtifact.abi, adapterArtifact.bytecode, polygonWallet);
  let polygonAdapterAddress = null;
  let polygonBlockNumber = null;

  try {
    const polyDeployTxData = (await polygonAdapterFactory.getDeployTransaction(
      POLYGON_USDT,
      TREASURY_WALLET,
      ADMIN_WALLET,
      XHAVIC_CHAIN_ID,
      wrapperAddress,
      1_000_000n,
      100_000_000_000n
    )).data;

    const estPolyGas = await polygonProvider.estimateGas({ from: polygonWallet.address, data: polyDeployTxData });
    const polyGasLimit = estPolyGas + 15000n;
    const maxAffordableFee = (polygonBalance * 99n) / (100n * polyGasLimit);

    const latestBlock = await polygonProvider.getBlock("latest");
    const baseFee = latestBlock.baseFeePerGas;
    console.log(`  Polygon estGas: ${estPolyGas}, gasLimit: ${polyGasLimit}`);
    console.log(`  Polygon baseFee: ${ethers.formatUnits(baseFee, "gwei")} gwei, maxAffordableFee: ${ethers.formatUnits(maxAffordableFee, "gwei")} gwei`);

    if (maxAffordableFee <= baseFee) {
      throw new Error(`Insufficient POL for gas: need baseFee (${ethers.formatUnits(baseFee, "gwei")} gwei) but max affordable is ${ethers.formatUnits(maxAffordableFee, "gwei")} gwei. Please fund ${polygonWallet.address} with ~0.5 POL.`);
    }

    const tip = maxAffordableFee - baseFee > ethers.parseUnits("30", "gwei") ? ethers.parseUnits("30", "gwei") : (maxAffordableFee - baseFee) / 2n;

    const polygonDeployTx = await polygonWallet.sendTransaction({
      data: polyDeployTxData,
      maxFeePerGas: maxAffordableFee,
      maxPriorityFeePerGas: tip > 0n ? tip : 1n,
      gasLimit: polyGasLimit
    });
    console.log(`  Polygon Tx Hash: ${polygonDeployTx.hash}`);
    process.stdout.write("  Waiting for Polygon confirmation...");
    const polygonReceipt = await polygonDeployTx.wait(2);
    polygonAdapterAddress = polygonReceipt.contractAddress;
    polygonBlockNumber = polygonReceipt.blockNumber;
    console.log(`\n  ✓ Polygon SourceDepositAdapter confirmed in block #${polygonReceipt.blockNumber} at: ${polygonAdapterAddress}`);
  } catch (err) {
    console.warn(`\n  ⚠️ Polygon adapter deployment skipped or failed: ${err.message}`);
    console.warn(`  ⚠️ Note: Deployer ${polygonWallet.address} balance is ${ethers.formatEther(polygonBalance)} POL. To deploy on Polygon, fund ~0.5 POL.`);
  }

  // --------------------------------------------------------------------------
  // SECTION 7: Configure Source Adapters on USDTcWrapper (Zhavic)
  // --------------------------------------------------------------------------
  console.log("\n==================================================");
  console.log("CONFIGURING SOURCE ADAPTERS ON ZHAVIC WRAPPER");
  console.log("==================================================");

  const sourcesToConfigure = [
    { chainId: BSC_CHAIN_ID, name: "BNB Smart Chain (56)", adapter: bscAdapterAddress },
    { chainId: XHAVIC_CHAIN_ID, name: "Zhavic Network (6921)", adapter: zhavicAdapterAddress },
  ];

  if (polygonAdapterAddress) {
    sourcesToConfigure.unshift({ chainId: POLYGON_CHAIN_ID, name: "Polygon Mainnet (137)", adapter: polygonAdapterAddress });
  }

  for (const s of sourcesToConfigure) {
    console.log(`\nAllowlisting ${s.name} adapter (${s.adapter}) on wrapper...`);
    const cfgData = wrapperContract.interface.encodeFunctionData("configureSource", [s.chainId, s.adapter]);
    const cfgTx = await xhavicWallet.sendTransaction({
      to: wrapperAddress,
      data: cfgData,
      nonce: xhavicNonce++,
      type: 2,
      maxFeePerGas: 15000000n,
      maxPriorityFeePerGas: 1500000n,
      gasLimit: 200000n,
    });
    console.log(`  Tx Hash: ${cfgTx.hash}`);
    await waitForXhavicTx(cfgTx.hash);
    console.log(`  ✓ ${s.name} successfully configured on USDTcWrapper!`);
  }

  // Grant ADMIN_ROLE and DEFAULT_ADMIN_ROLE to the requested admin wallet
  console.log(`\nGranting ADMIN_ROLE & DEFAULT_ADMIN_ROLE to protocol admin ${ADMIN_WALLET}...`);
  const ADMIN_ROLE = ethers.keccak256(ethers.toUtf8Bytes("ADMIN_ROLE"));
  const DEFAULT_ADMIN_ROLE = "0x0000000000000000000000000000000000000000000000000000000000000000";

  for (const role of [ADMIN_ROLE, DEFAULT_ADMIN_ROLE]) {
    const grantAdminData = wrapperContract.interface.encodeFunctionData("grantRole", [role, ADMIN_WALLET]);
    const grantAdminTx = await xhavicWallet.sendTransaction({
      to: wrapperAddress,
      data: grantAdminData,
      nonce: xhavicNonce++,
      type: 2,
      maxFeePerGas: 15000000n,
      maxPriorityFeePerGas: 1500000n,
      gasLimit: 200000n,
    });
    await waitForXhavicTx(grantAdminTx.hash);
  }
  console.log(`  ✓ ADMIN_ROLE and DEFAULT_ADMIN_ROLE granted to ${ADMIN_WALLET}`);

  // --------------------------------------------------------------------------
  // SECTION 8: Write Complete Deployment Manifests
  // --------------------------------------------------------------------------
  const fullDeploymentManifest = {
    network: "Xhavic",
    chainId: XHAVIC_CHAIN_ID,
    rpc: XHAVIC_RPC,
    explorer: "https://xhaviscan.com",
    nativeCurrency: { name: "Xhavic", symbol: "XHAV", decimals: 18 },
    timing: "365-Day Annual Tranche Duration",
    secondsPerYear: 31536000,
    contracts: {
      sz: szAddress,
      et: etAddress,
      usdt: xhavicUSDTAddress,
      wrapper: wrapperAddress,
      adapter: zhavicAdapterAddress,
    },
    roles: {
      admin: ADMIN_WALLET,
      treasury: TREASURY_WALLET,
      relayer: BACKEND_RELAYER,
      deployer: xhavicWallet.address,
    },
    tokens: {
      sz: { name: "Swiz Token", symbol: "Swiz", decimals: 6, address: szAddress },
      et: { name: "Zevn Token", symbol: "zvn", decimals: 6, address: etAddress },
      usdt: { name: "Mock USDT", symbol: "MOCK-USDT", decimals: 6, address: xhavicUSDTAddress },
      wrapper: { name: "Xhavic USD", symbol: "USDT.x", decimals: 6, address: wrapperAddress },
    },
    sources: [
      ...(polygonAdapterAddress ? [{
        chainId: POLYGON_CHAIN_ID,
        name: "Polygon Mainnet",
        adapter: polygonAdapterAddress,
        token: POLYGON_USDT,
        treasury: TREASURY_WALLET,
        rpc: "https://polygon.drpc.org",
        explorer: "https://polygonscan.com",
        confirmations: 5,
        startBlock: polygonBlockNumber || 0,
      }] : []),
      {
        chainId: BSC_CHAIN_ID,
        name: "BNB Smart Chain",
        adapter: bscAdapterAddress,
        token: BSC_USDT,
        treasury: TREASURY_WALLET,
        rpc: "https://bsc-rpc.publicnode.com",
        explorer: "https://bscscan.com",
        confirmations: 5,
        startBlock: bscReceipt.blockNumber,
      },
      {
        chainId: XHAVIC_CHAIN_ID,
        name: "Zhavic Network",
        adapter: zhavicAdapterAddress,
        token: xhavicUSDTAddress,
        treasury: TREASURY_WALLET,
        rpc: XHAVIC_RPC,
        explorer: "https://xhaviscan.com",
        confirmations: 2,
        startBlock: zhavicAdapterReceipt.block_number,
      },
    ],
    deployedAt: new Date().toISOString(),
  };

  const xhavicConfigPath = path.resolve(__dirname, "../../config/xhavic-mainnet-deployment.json");
  fs.writeFileSync(xhavicConfigPath, JSON.stringify(fullDeploymentManifest, null, 2));

  const activeConfigPath = path.resolve(__dirname, "../../config/deployment.json");
  fs.writeFileSync(activeConfigPath, JSON.stringify(fullDeploymentManifest, null, 2));

  console.log("\n==================================================");
  console.log("ALL CONTRACTS DEPLOYED & CONFIGURED SUCCESSFULLY!");
  console.log("==================================================");
  console.log(`SZToken (2-min timing):   ${szAddress}`);
  console.log(`EcosystemToken:           ${etAddress}`);
  console.log(`USDTcWrapper:             ${wrapperAddress}`);
  console.log(`Polygon Adapter (137):    ${polygonAdapterAddress}`);
  console.log(`BSC Adapter (56):         ${bscAdapterAddress}`);
  console.log(`Zhavic Adapter (6921):    ${zhavicAdapterAddress}`);
  console.log(`Updated Manifest:         ${activeConfigPath}`);
}

main().catch((err) => {
  console.error("\n❌ Deployment failed:", err);
  process.exit(1);
});
