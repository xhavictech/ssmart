import { network } from "hardhat";

async function main() {
  const { ethers } = await network.create();
  const [deployer] = await ethers.getSigners();
  if (!deployer) throw Error("Configure deployer private key in .env");

  const szAddress = "0x04C24734048d85D0CdE947b84dc4D246b89A11fC";
  const targetAdmins = [
    "0xF401b88d8FaB89D6aB8D104E097d4c7e805bbf67"
  ];

  const sz = await ethers.getContractAt("SZToken", szAddress, deployer);
  const DEFAULT_ADMIN_ROLE = "0x0000000000000000000000000000000000000000000000000000000000000000";
  const ADMIN_ROLE = ethers.keccak256(ethers.toUtf8Bytes("ADMIN_ROLE"));

  console.log("Deployer:", deployer.address);
  let bal = await ethers.provider.getBalance(deployer.address);
  console.log("Current POL Balance:", ethers.formatEther(bal));

  const rolesToGrant = [
    { name: "DEFAULT_ADMIN_ROLE", role: DEFAULT_ADMIN_ROLE, account: targetAdmins[0] },
    { name: "ADMIN_ROLE", role: ADMIN_ROLE, account: targetAdmins[0] },
    { name: "DEFAULT_ADMIN_ROLE", role: DEFAULT_ADMIN_ROLE, account: targetAdmins[1] },
    { name: "ADMIN_ROLE", role: ADMIN_ROLE, account: targetAdmins[1] },
  ];

  for (const item of rolesToGrant) {
    const has = await sz.hasRole(item.role, item.account);
    if (has) {
      console.log(`✓ ${item.name} already granted to ${item.account}`);
      continue;
    }

    bal = await ethers.provider.getBalance(deployer.address);
    const block = await ethers.provider.getBlock("latest");
    const baseFee = block?.baseFeePerGas || ethers.parseUnits("250", "gwei");
    const maxPriorityFeePerGas = ethers.parseUnits("30", "gwei");
    const maxFeePerGas = baseFee + ethers.parseUnits("15", "gwei");
    const gasLimit = 135_000n;
    const requiredBal = gasLimit * maxFeePerGas;

    if (bal < requiredBal) {
      console.log(`\n⚠️ Insufficient POL for next role grant (${item.name} to ${item.account})`);
      console.log(`Available: ${ethers.formatEther(bal)} POL | Required: ${ethers.formatEther(requiredBal)} POL`);
      break;
    }

    console.log(`Granting ${item.name} to ${item.account}...`);
    const tx = await sz.grantRole(item.role, item.account, {
      maxFeePerGas,
      maxPriorityFeePerGas,
      gasLimit
    });
    console.log(`Tx submitted: ${tx.hash}, waiting for confirmation...`);
    const receipt = await tx.wait(1);
    console.log(`✓ Confirmed in block ${receipt?.blockNumber} (Gas used: ${receipt?.gasUsed.toString()})`);
  }

  console.log("\n==================================================");
  console.log("SZToken Roles Audit:");
  for (const adm of targetAdmins) {
    console.log(`Admin ${adm}:`);
    console.log(`  DEFAULT_ADMIN_ROLE: ${await sz.hasRole(DEFAULT_ADMIN_ROLE, adm)}`);
    console.log(`  ADMIN_ROLE:         ${await sz.hasRole(ADMIN_ROLE, adm)}`);
  }
  console.log("==================================================");
}

main().catch(console.error);
