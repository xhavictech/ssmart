import test from "node:test";
import assert from "node:assert/strict";
import express from "express";
import { Wallet } from "ethers";
import { api } from "../src/routes/api.js";
import { Store } from "../src/db/index.js";
test("forged sale and confirmation posts cannot write records", async () => {
  const store = new Store(":memory:");
  const app = express();
  app.use(express.json());
  app.use(
    "/api/v1",
    api({ store, protocol: {}, config: { sources: [] }, status: {} })
  );
  const server = app.listen(0, "127.0.0.1");
  await new Promise((r) => server.once("listening", r));
  try {
    for (const route of ["/admin/record-offchain-sale", "/packages/buy"]) {
      const r = await fetch(
        `http://127.0.0.1:${server.address().port}/api/v1${route}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            user: "0x0000000000000000000000000000000000000001",
            usdtAmountUSD: 1000,
          }),
        }
      );
      assert.equal(r.status, 410);
    }
    assert.equal(store.events().length, 0);
  } finally {
    server.close();
    store.close();
  }
});
test("secondary wallet registration and admin replacement API endpoints", async () => {
  process.env.ADMIN_API_KEY = "test_admin_secure_key_8921";
  const store = new Store(":memory:");
  const app = express();
  app.use(express.json());
  app.use(
    "/api/v1",
    api({ store, protocol: {}, config: { sources: [] }, status: {} })
  );
  const server = app.listen(0, "127.0.0.1");
  await new Promise((r) => server.once("listening", r));
  const baseUrl = `http://127.0.0.1:${server.address().port}/api/v1`;
  const primarySigner = Wallet.createRandom();
  const primary = primarySigner.address;
  const secondary = Wallet.createRandom().address;
  const adminHeaders = {
    "Content-Type": "application/json",
    "x-admin-key": process.env.ADMIN_API_KEY,
  };
  const validTxHash = "0x" + "a".repeat(64);

  try {
    // 1. Register secondary wallet with cryptographic signature (APP-H-01)
    const timestamp = Date.now();
    const msg = `Swiz Protocol: Register secondary backup wallet ${secondary.toLowerCase()} for primary ${primary.toLowerCase()} at ${timestamp}`;
    const sig = await primarySigner.signMessage(msg);

    const regRes = await fetch(`${baseUrl}/user/secondary-wallet`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primaryWallet: primary,
        secondaryWallet: secondary,
        signature: sig,
        timestamp,
      }),
    });
    assert.equal(regRes.status, 200);
    const regData = await regRes.json();
    assert.equal(regData.success, true);
    assert.equal(regData.secondary_wallet, secondary.toLowerCase());

    // 2. Reject registering same wallet
    const errRes = await fetch(`${baseUrl}/user/secondary-wallet`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primaryWallet: primary,
        secondaryWallet: primary,
        signature: sig,
      }),
    });
    assert.equal(errRes.status, 400);

    // 2b. Reject updating secondary wallet once already configured (one chance rule)
    const updateSig = await primarySigner.signMessage(
      `Swiz Protocol: Register secondary backup wallet 0x3333333333333333333333333333333333333333 for primary ${primary.toLowerCase()} at ${timestamp}`
    );
    const updateAttemptRes = await fetch(`${baseUrl}/user/secondary-wallet`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primaryWallet: primary,
        secondaryWallet: "0x3333333333333333333333333333333333333333",
        signature: updateSig,
        timestamp,
      }),
    });
    assert.equal(updateAttemptRes.status, 403);
    const updateAttemptData = await updateAttemptRes.json();
    assert.match(updateAttemptData.error, /once set, it cannot be updated/i);

    // 3. Query secondary wallet
    const getRes = await fetch(`${baseUrl}/user/secondary-wallet/${primary}`);
    assert.equal(getRes.status, 200);
    const getData = await getRes.json();
    assert.equal(getData.secondaryWallet, secondary.toLowerCase());
    assert.equal(getData.status, "PENDING_ACTIVATION");

    // 4. Admin replace wallet with recorded secondary wallet (requires admin auth APP-C-02 and valid txHash APP-M-07)
    const repRes = await fetch(`${baseUrl}/admin/replace-wallet`, {
      method: "POST",
      headers: adminHeaders,
      body: JSON.stringify({
        oldWallet: primary,
        newWallet: secondary,
        txHash: validTxHash,
        packagesMigrated: 2,
      }),
    });
    assert.equal(repRes.status, 200);
    const repData = await repRes.json();
    assert.equal(repData.success, true);
    assert.equal(repData.result.new_wallet, secondary.toLowerCase());

    // 5. Unrecorded wallet cannot be replaced by admin
    const unrecorded = "0x9999999999999999999999999999999999999999";
    const failRepRes = await fetch(`${baseUrl}/admin/replace-wallet`, {
      method: "POST",
      headers: adminHeaders,
      body: JSON.stringify({
        oldWallet: unrecorded,
        newWallet: secondary,
        txHash: validTxHash,
      }),
    });
    assert.equal(failRepRes.status, 400);

    // 6. Admin can pause unrecorded or compromised primary wallet
    const pauseRes = await fetch(`${baseUrl}/admin/pause-wallet`, {
      method: "POST",
      headers: adminHeaders,
      body: JSON.stringify({
        wallet: unrecorded,
        isPaused: true,
        reason: "Compromised keys without backup wallet",
      }),
    });
    assert.equal(pauseRes.status, 200);
    const pauseData = await pauseRes.json();
    assert.equal(pauseData.is_paused, true);

    // 7. Check paused status
    const statusRes = await fetch(`${baseUrl}/user/paused-status/${unrecorded}`);
    assert.equal(statusRes.status, 200);
    const statusData = await statusRes.json();
    assert.equal(statusData.isPaused, true);

    // 8. Check admin replacements audit log
    const auditRes = await fetch(`${baseUrl}/admin/replacements`, {
      headers: adminHeaders,
    });
    assert.equal(auditRes.status, 200);
    const auditData = await auditRes.json();
    assert.ok(auditData.total >= 1);
    assert.ok(Array.isArray(auditData.replacements));
  } finally {
    server.close();
    store.close();
  }
});

test("security: elimination of hardcoded fallback admin key", async () => {
  const previousEnv = process.env.ADMIN_API_KEY;
  delete process.env.ADMIN_API_KEY;
  process.env.STRICT_ADMIN_AUTH = "true";

  const store = new Store(":memory:");
  const app = express();
  app.use(express.json());
  app.use(
    "/api/v1",
    api({ store, protocol: {}, config: { sources: [] }, status: {} })
  );
  const server = app.listen(0, "127.0.0.1");
  await new Promise((r) => server.once("listening", r));
  const baseUrl = `http://127.0.0.1:${server.address().port}/api/v1`;

  try {
    // 1. Sending the old hardcoded key 'swiz_admin_secure_live_key_2026' MUST fail with 401
    const resOldKey = await fetch(`${baseUrl}/admin/replacements`, {
      headers: { "x-admin-key": "swiz_admin_secure_live_key_2026" },
    });
    assert.equal(resOldKey.status, 401);

    // 2. Sending empty or arbitrary key fails
    const resNoKey = await fetch(`${baseUrl}/admin/replacements`);
    assert.equal(resNoKey.status, 401);
  } finally {
    delete process.env.STRICT_ADMIN_AUTH;
    if (previousEnv) process.env.ADMIN_API_KEY = previousEnv;
    server.close();
    store.close();
  }
});

test("security: anti-replay and strict timestamp verification for user signatures", async () => {
  const store = new Store(":memory:");
  const app = express();
  app.use(express.json());
  app.use(
    "/api/v1",
    api({ store, protocol: {}, config: { sources: [] }, status: {} })
  );
  const server = app.listen(0, "127.0.0.1");
  await new Promise((r) => server.once("listening", r));
  const baseUrl = `http://127.0.0.1:${server.address().port}/api/v1`;

  const primarySigner = Wallet.createRandom();
  const primary = primarySigner.address;
  const secondary1 = Wallet.createRandom().address;
  const secondary2 = Wallet.createRandom().address;

  try {
    // 1. Fresh valid signature (within 5 minutes) succeeds 200
    const now = Date.now();
    const validMsg = `Swiz Protocol: Register secondary backup wallet ${secondary1.toLowerCase()} for primary ${primary.toLowerCase()} at ${now}`;
    const validSig = await primarySigner.signMessage(validMsg);

    const firstRes = await fetch(`${baseUrl}/user/secondary-wallet`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primaryWallet: primary,
        secondaryWallet: secondary1,
        signature: validSig,
        timestamp: now,
      }),
    });
    assert.equal(firstRes.status, 200);

    // 2. Replay of the EXACT SAME signature on another endpoint or attempt MUST be rejected with 401
    const user2Signer = Wallet.createRandom();
    const replayRes = await fetch(`${baseUrl}/user/secondary-wallet`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primaryWallet: user2Signer.address,
        secondaryWallet: secondary2,
        signature: validSig, // Attacker replaying same signature
        timestamp: now,
      }),
    });
    assert.equal(replayRes.status, 401);
    const replayData = await replayRes.json();
    assert.match(replayData.error, /Signature replay detected/i);

    // 3. Expired timestamp (> 5 minutes in the past) MUST be rejected with 401
    const expiredTimestamp = Date.now() - 350_000; // 5.8 minutes ago
    const expiredMsg = `Swiz Protocol: Register secondary backup wallet ${secondary2.toLowerCase()} for primary ${user2Signer.address.toLowerCase()} at ${expiredTimestamp}`;
    const expiredSig = await user2Signer.signMessage(expiredMsg);

    const expiredRes = await fetch(`${baseUrl}/user/secondary-wallet`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primaryWallet: user2Signer.address,
        secondaryWallet: secondary2,
        signature: expiredSig,
        timestamp: expiredTimestamp,
      }),
    });
    assert.equal(expiredRes.status, 401);
    const expiredData = await expiredRes.json();
    assert.match(expiredData.error, /Signature expired or timestamp drift too large/i);

    // 4. Future timestamp drift (> 5 minutes into the future) MUST be rejected with 401
    const futureTimestamp = Date.now() + 350_000;
    const futureMsg = `Swiz Protocol: Register secondary backup wallet ${secondary2.toLowerCase()} for primary ${user2Signer.address.toLowerCase()} at ${futureTimestamp}`;
    const futureSig = await user2Signer.signMessage(futureMsg);

    const futureRes = await fetch(`${baseUrl}/user/secondary-wallet`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primaryWallet: user2Signer.address,
        secondaryWallet: secondary2,
        signature: futureSig,
        timestamp: futureTimestamp,
      }),
    });
    assert.equal(futureRes.status, 401);
    const futureData = await futureRes.json();
    assert.match(futureData.error, /Signature expired or timestamp drift too large/i);

    // 5. Missing timestamp MUST be rejected with 401
    const noTsRes = await fetch(`${baseUrl}/user/secondary-wallet`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primaryWallet: user2Signer.address,
        secondaryWallet: secondary2,
        signature: validSig,
      }),
    });
    assert.equal(noTsRes.status, 401);
    const noTsData = await noTsRes.json();
    assert.match(noTsData.error, /Missing or invalid timestamp/i);
  } finally {
    server.close();
    store.close();
  }
});

test("security: anti-replay and strict timestamp verification for Web3 admin signatures", async () => {
  process.env.STRICT_ADMIN_AUTH = "true";
  delete process.env.ADMIN_API_KEY;

  const adminSigner = Wallet.createRandom();
  const adminAddress = adminSigner.address;

  const store = new Store(":memory:");
  const app = express();
  app.use(express.json());
  app.use(
    "/api/v1",
    api({
      store,
      protocol: {},
      config: { roles: { admins: [adminAddress] }, sources: [] },
      status: {},
    })
  );
  const server = app.listen(0, "127.0.0.1");
  await new Promise((r) => server.once("listening", r));
  const baseUrl = `http://127.0.0.1:${server.address().port}/api/v1`;

  try {
    const now = Date.now();
    const adminMsg = `Swiz Protocol Admin Authorization: ${adminAddress.toLowerCase()} at ${now}`;
    const adminSig = await adminSigner.signMessage(adminMsg);

    // 1. Fresh valid Web3 admin signature succeeds 200
    const firstAdminRes = await fetch(`${baseUrl}/admin/replacements`, {
      headers: {
        "x-admin-address": adminAddress,
        "x-admin-signature": adminSig,
        "x-admin-timestamp": String(now),
      },
    });
    assert.equal(firstAdminRes.status, 200);

    // 2. Replay of same admin signature MUST fail with 401
    const replayAdminRes = await fetch(`${baseUrl}/admin/replacements`, {
      headers: {
        "x-admin-address": adminAddress,
        "x-admin-signature": adminSig,
        "x-admin-timestamp": String(now),
      },
    });
    assert.equal(replayAdminRes.status, 401);
    const replayAdminData = await replayAdminRes.json();
    assert.match(replayAdminData.error, /Signature replay detected/i);

    // 3. Expired admin signature MUST fail with 401
    const expiredTs = Date.now() - 400_000;
    const expAdminMsg = `Swiz Protocol Admin Authorization: ${adminAddress.toLowerCase()} at ${expiredTs}`;
    const expAdminSig = await adminSigner.signMessage(expAdminMsg);

    const expAdminRes = await fetch(`${baseUrl}/admin/replacements`, {
      headers: {
        "x-admin-address": adminAddress,
        "x-admin-signature": expAdminSig,
        "x-admin-timestamp": String(expiredTs),
      },
    });
    assert.equal(expAdminRes.status, 401);
    const expAdminData = await expAdminRes.json();
    assert.match(expAdminData.error, /Signature expired or timestamp drift too large/i);

    // 4. Missing timestamp on admin signature MUST fail with 401
    const noTsAdminRes = await fetch(`${baseUrl}/admin/replacements`, {
      headers: {
        "x-admin-address": adminAddress,
        "x-admin-signature": expAdminSig,
      },
    });
    assert.equal(noTsAdminRes.status, 401);
  } finally {
    delete process.env.STRICT_ADMIN_AUTH;
    server.close();
    store.close();
  }
});

