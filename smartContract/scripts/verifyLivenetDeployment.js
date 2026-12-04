import { ethers } from "../node_modules/ethers/lib.esm/index.js";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const manifest = JSON.parse(
  fs.readFileSync(path.resolve(__dirname, "../../config/deployment.json"), "utf-8")
);

function loadAbi(rel) {
  return JSON.parse(
    fs.readFileSync(path.resolve(__dirname, "../artifacts/contracts", rel), "utf-8")
  ).abi;
}

async function main() {
  const provider = new ethers.JsonRpcProvider(manifest.rpc, manifest.chainId, {
    staticNetwork: true,
  });
  const admin = manifest.roles.admin;
  const treasury = manifest.roles.treasury;
  const relayer = manifest.roles.relayer;

  const sz = new ethers.Contract(
    manifest.contracts.sz,
    loadAbi("SZToken.sol/SZToken.json"),
    provider
  );
  const et = new ethers.Contract(
    manifest.contracts.et,
    loadAbi("EcosystemToken.sol/EcosystemToken.json"),
    provider
  );
  const wrapper = new ethers.Contract(
    manifest.contracts.wrapper,
    loadAbi("USDTcWrapper.sol/USDTcWrapper.json"),
    provider
  );

  const ADMIN_ROLE = ethers.id("ADMIN_ROLE");
  const DEFAULT_ADMIN_ROLE = ethers.ZeroHash;
  const RELAYER_ROLE = ethers.id("BRIDGE_RELAYER_ROLE");

  console.log("=== XHAVIC (6921) ON-CHAIN VERIFICATION ===");
  console.log("SZToken:", manifest.contracts.sz);
  console.log("  name():             ", await sz.name());
  console.log("  symbol():           ", await sz.symbol());
  console.log("  decimals():         ", Number(await sz.decimals()));
  console.log("  totalSupply():      ", ethers.formatUnits(await sz.totalSupply(), 6));
  console.log("  treasury():         ", await sz.treasury());
  console.log("  balanceOf(treasury):", ethers.formatUnits(await sz.balanceOf(treasury), 6));
  console.log("  INITIAL_PRICE():    ", ethers.formatUnits(await sz.INITIAL_PRICE(), 6), "USDT");
  console.log("  minPurchase():      ", ethers.formatUnits(await sz.minPurchase(), 6), "USDT");
  console.log("  maxPurchase():      ", ethers.formatUnits(await sz.maxPurchase(), 6), "USDT");
  console.log("  SECONDS_PER_YEAR(): ", Number(await sz.SECONDS_PER_YEAR()), "seconds");
  console.log("  DEFAULT_ADMIN_ROLE: ", await sz.hasRole(DEFAULT_ADMIN_ROLE, admin), `(${admin})`);
  console.log("  ADMIN_ROLE:         ", await sz.hasRole(ADMIN_ROLE, admin), `(${admin})`);

  console.log("\nEcosystemToken:", manifest.contracts.et);
  console.log("  name():   ", await et.name());
  console.log("  symbol(): ", await et.symbol());
  console.log("  decimals():", Number(await et.decimals()));
  console.log("  cap():    ", (await et.cap()).toString(), "(0 = uncapped)");
  console.log("  minter(): ", await et.minter());
  console.log("  owner():  ", await et.owner());

  console.log("\nUSDTcWrapper:", manifest.contracts.wrapper);
  console.log("  name():             ", await wrapper.name());
  console.log("  symbol():           ", await wrapper.symbol());
  console.log("  decimals():         ", Number(await wrapper.decimals()));
  console.log("  DEFAULT_ADMIN_ROLE: ", await wrapper.hasRole(DEFAULT_ADMIN_ROLE, admin), `(${admin})`);
  console.log("  ADMIN_ROLE:         ", await wrapper.hasRole(ADMIN_ROLE, admin), `(${admin})`);
  console.log("  RELAYER_ROLE:       ", await wrapper.hasRole(RELAYER_ROLE, relayer), `(${relayer})`);

  for (const s of manifest.sources) {
    console.log(`\n=== ${s.name} (${s.chainId}) ON-CHAIN VERIFICATION ===`);
    const srcProvider = new ethers.JsonRpcProvider(s.rpc, s.chainId, {
      staticNetwork: true,
    });
    const adapter = new ethers.Contract(
      s.adapter,
      loadAbi("SourceDepositAdapter.sol/SourceDepositAdapter.json"),
      srcProvider
    );
    console.log("SourceDepositAdapter:", s.adapter);
    console.log("  token():              ", await adapter.token());
    console.log("  treasury():           ", await adapter.treasury());
    console.log("  destinationChainId(): ", Number(await adapter.destinationChainId()));
    console.log("  destinationWrapper(): ", await adapter.destinationWrapper());
    console.log("  minimum() (6 dec):    ", ethers.formatUnits(await adapter.minimum(), 6), "USDT");
    console.log("  maximum() (6 dec):    ", ethers.formatUnits(await adapter.maximum(), 6), "USDT");
    console.log("  owner() (Admin):      ", await adapter.owner());
  }
}

main().catch((err) => {
  console.error("Verification failed:", err);
  process.exit(1);
});
