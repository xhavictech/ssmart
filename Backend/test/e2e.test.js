import test from "node:test";
import assert from "node:assert/strict";
import express from "express";
import { Wallet } from "ethers";
import { api } from "../src/routes/api.js";
import { Store } from "../src/db/index.js";

test("End-to-End Flow: Full API Security, Lifecycle & State Transitions", async () => {
  const store = new Store(":memory:");
  const app = express();
  app.use(express.json());

  const mockProtocol = {
    sz: {
      getCurrentPrice: async () => 1000000n,
      totalStakingPackages: async () => 5n,
      totalStakedAmountUSD: async () => 5000000000n,
      getUserPackageIds: async () => [1n, 2n],
      packages: async (id) => ({
        toObject: () => ({ id: Number(id), amount: "100000000", owner: "0x111" }),
      }),
      secondaryWallets: async () => "0x0000000000000000000000000000000000000000",
      activePackages: async () => 2n,
      balanceOf: async () => 100000000n,
      ADMIN_ROLE: async () => "0xdf8b4c520ffe197c5343c6f5aec59570151ef9a492f2c624fd45ddde6135ec42",
      hasRole: async () => false,
    },
  };

  const mockConfig = {
    chainId: 137,
    sz: "0x04C24734048d85D0CdE947b84dc4D246b89A11fC",
    et: "0x383f2d3607E78cfC92C33aAB40A140E17968ce98",
    wrapper: "0x1B057046EdB6F9cedA240C495f0BC11051D45C77",
    sources: [
      {
        chainId: 1,
        name: "Ethereum",
        adapter: "0x1111111111111111111111111111111111111111",
        rpc: "https://eth.llamarpc.com",
      },
    ],
  };

  process.env.ADMIN_API_KEY = "e2e_admin_secret_key_99182";
  const status = { lastSuccess: new Date().toISOString(), error: null };
  app.use("/api/v1", api({ store, protocol: mockProtocol, config: mockConfig, status }));

  const server = app.listen(0, "127.0.0.1");
  await new Promise((r) => server.once("listening", r));
  const baseUrl = `http://127.0.0.1:${server.address().port}/api/v1`;

  const adminHeaders = {
    "Content-Type": "application/json",
    "x-admin-key": process.env.ADMIN_API_KEY,
  };

  try {
    // 1. Health & Config endpoints
    const healthRes = await fetch(`${baseUrl}/health`);
    assert.equal(healthRes.status, 200);
    const healthData = await healthRes.json();
    assert.equal(healthData.status, "ok");

    const configRes = await fetch(`${baseUrl}/config`);
    assert.equal(configRes.status, 200);
    const configData = await configRes.json();
    assert.equal(configData.chainId, 137);

    // 2. Pricing & Protocol Stats
    const priceRes = await fetch(`${baseUrl}/price`);
    assert.equal(priceRes.status, 200);
    const priceData = await priceRes.json();
    assert.equal(priceData.priceUSD, "1000000");

    // 3. Verify Decommissioned Endpoints (Permanent 410 Gone)
    const relayRes = await fetch(`${baseUrl}/deposits/relay`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ source: 1, sourceTx: "0x123" }),
    });
    assert.equal(relayRes.status, 410);

    const updateSecRes = await fetch(`${baseUrl}/admin/update-secondary-wallet`, {
      method: "POST",
      headers: adminHeaders,
      body: JSON.stringify({ primaryWallet: "0x111", secondaryWallet: "0x222" }),
    });
    assert.equal(updateSecRes.status, 410);

    const buyRes = await fetch(`${baseUrl}/packages/buy`, { method: "POST" });
    assert.equal(buyRes.status, 410);

    // 4. Cryptographic Signature Required for Secondary Wallet Registration
    const primarySigner = Wallet.createRandom();
    const primary = primarySigner.address;
    const secondary = Wallet.createRandom().address;
    const attackerSigner = Wallet.createRandom();

    // Attacker tries to submit for primary -> Fails 401
    const badTimestamp = Date.now();
    const forgedSig = await attackerSigner.signMessage(
      `Swiz Protocol: Register secondary backup wallet ${secondary.toLowerCase()} for primary ${primary.toLowerCase()} at ${badTimestamp}`
    );
    const forgedRes = await fetch(`${baseUrl}/user/secondary-wallet`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primaryWallet: primary,
        secondaryWallet: secondary,
        signature: forgedSig,
        timestamp: badTimestamp,
      }),
    });
    assert.equal(forgedRes.status, 401);

    // Authentic primary signer signs -> Succeeds 200
    const validTimestamp = Date.now();
    const validSig = await primarySigner.signMessage(
      `Swiz Protocol: Register secondary backup wallet ${secondary.toLowerCase()} for primary ${primary.toLowerCase()} at ${validTimestamp}`
    );
    const validRes = await fetch(`${baseUrl}/user/secondary-wallet`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primaryWallet: primary,
        secondaryWallet: secondary,
        signature: validSig,
        timestamp: validTimestamp,
      }),
    });
    assert.equal(validRes.status, 200);

    // 5. Admin Authorization & EVM Transaction Hash Enforcement
    const validTxHash = "0x" + "f".repeat(64);
    const syntheticTxHash = `sync_${Date.now()}`;

    // Admin endpoint without auth key -> 401 Unauthorized
    const unauthRepRes = await fetch(`${baseUrl}/admin/replace-wallet`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        oldWallet: primary,
        newWallet: secondary,
        txHash: validTxHash,
      }),
    });
    assert.equal(unauthRepRes.status, 401);

    // Admin endpoint with synthetic sync_* txHash -> 400 Bad Request
    const badHashRepRes = await fetch(`${baseUrl}/admin/replace-wallet`, {
      method: "POST",
      headers: adminHeaders,
      body: JSON.stringify({
        oldWallet: primary,
        newWallet: secondary,
        txHash: syntheticTxHash,
      }),
    });
    assert.equal(badHashRepRes.status, 400);

    // Admin endpoint with verified 66-character EVM txHash -> 200 Success
    const goodRepRes = await fetch(`${baseUrl}/admin/replace-wallet`, {
      method: "POST",
      headers: adminHeaders,
      body: JSON.stringify({
        oldWallet: primary,
        newWallet: secondary,
        txHash: validTxHash,
        packagesMigrated: 2,
      }),
    });
    assert.equal(goodRepRes.status, 200);

    // 6. Query Updated User State & Verify Primary Freezing
    const userStatusRes = await fetch(`${baseUrl}/user/secondary-wallet/${primary}`);
    assert.equal(userStatusRes.status, 200);
    const userStatusData = await userStatusRes.json();
    assert.equal(userStatusData.isReplaced, true);
    assert.equal(userStatusData.isMigrated, true);
    assert.equal(userStatusData.migratedTo, secondary.toLowerCase());
  } finally {
    server.close();
    store.close();
  }
});
