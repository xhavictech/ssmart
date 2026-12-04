import { expect } from "chai";
import { network } from "hardhat";

const { ethers, networkHelpers } = await network.create();
const U = 1_000_000n;
const ONE_YEAR = 365 * 86400;

describe("Comprehensive Swiz Protocol End-to-End Flow Verification", () => {
  async function deployProtocolFixture() {
    const [admin, treasury, relayer, alice, bob, charlie, secondaryAlice] =
      await ethers.getSigners();

    // 1. Deploy USDT Mock Collateral and USDTcWrapper
    const mockUSDT = await ethers.deployContract("MockUSDT");
    const wrapper = await ethers.deployContract("USDTcWrapper", [
      admin.address,
      relayer.address,
    ]);

    // 2. Deploy Ecosystem Token (ET)
    const et = await ethers.deployContract("EcosystemToken", [admin.address, 0]);

    // 3. Deploy SZToken Core Contract
    const sz = await ethers.deployContract("SZToken", [
      await wrapper.getAddress(),
      await et.getAddress(),
      treasury.address,
      admin.address,
      1_000_000n * U,
    ]);

    // 4. Bind ET Minter strictly to SZToken
    await et.bindMinter(await sz.getAddress());

    // 5. Deploy SourceDepositAdapter (simulating source chain like Ethereum / BSC)
    const adapter = await ethers.deployContract("SourceDepositAdapter", [
      await mockUSDT.getAddress(),
      treasury.address,
      admin.address,
      137, // Destination: Polygon Mainnet
      await wrapper.getAddress(),
      20n * U,
      10_000n * U,
    ]);

    // Configure source adapter on wrapper
    await wrapper.configureSource(1, await adapter.getAddress());

    let depositNonce = 1;
    async function mintWrapperTokens(recipient: any, amount: bigint) {
      const sourceTx = ethers.keccak256(ethers.toUtf8Bytes(`source-tx-${depositNonce}`));
      await wrapper
        .connect(relayer)
        .mintDeposit(
          recipient.address,
          amount,
          1,
          await adapter.getAddress(),
          depositNonce++,
          sourceTx
        );
      await wrapper.connect(recipient).approve(await sz.getAddress(), amount);
    }

    return {
      admin,
      treasury,
      relayer,
      alice,
      bob,
      charlie,
      secondaryAlice,
      mockUSDT,
      wrapper,
      et,
      sz,
      adapter,
      mintWrapperTokens,
    };
  }

  it("FLOW 1: Verifies Genesis Setup, Invariant Pricing, and Initial Custody", async () => {
    const { sz, et, treasury, admin } = await deployProtocolFixture();

    expect(await sz.totalSupply()).to.equal(1_000_000n * U);
    expect(await sz.balanceOf(treasury.address)).to.equal(1_000_000n * U);
    expect(await sz.balanceOf(await sz.getAddress())).to.equal(0n);
    expect(await sz.getCurrentPrice()).to.equal(1n * U); // $1.000000
    expect(await sz.totalStakingPackages()).to.equal(0n);
    expect(await sz.treasury()).to.equal(treasury.address);
    expect(await sz.hasRole(await sz.ADMIN_ROLE(), admin.address)).to.be.true;
    expect(await et.minter()).to.equal(await sz.getAddress());
  });

  it("FLOW 2: Bridge Deposit -> Wrapper Mint -> Staking Purchase & 20-Tranche Schedule", async () => {
    const { mockUSDT, adapter, wrapper, relayer, sz, alice, treasury } =
      await deployProtocolFixture();

    const depositAmount = 500n * U; // 500 USDT
    await mockUSDT.mint(alice.address, depositAmount);
    await mockUSDT.connect(alice).approve(await adapter.getAddress(), depositAmount);

    // Alice deposits into Source Adapter
    const depositTx = await adapter.connect(alice).deposit(depositAmount, alice.address);
    await expect(depositTx)
      .to.emit(adapter, "Deposited")
      .withArgs(
        1,
        alice.address,
        alice.address,
        depositAmount,
        depositAmount,
        137,
        await wrapper.getAddress()
      );

    expect(await mockUSDT.balanceOf(treasury.address)).to.equal(depositAmount);

    // Relayer detects event and mints 1:1 synthetic USDTc on Polygon
    const sourceTxHash = ethers.id("tx_hash_1");
    await wrapper
      .connect(relayer)
      .mintDeposit(
        alice.address,
        depositAmount,
        1,
        await adapter.getAddress(),
        1,
        sourceTxHash
      );
    expect(await wrapper.balanceOf(alice.address)).to.equal(depositAmount);

    // Alice approves SZ contract to spend 500 USDTc
    await wrapper.connect(alice).approve(await sz.getAddress(), depositAmount);

    // Alice executes purchase of 500 SZ tokens
    const block = await ethers.provider.getBlock("latest");
    const deadline = block!.timestamp + 3600;
    await sz.connect(alice).purchase(depositAmount, 500n * U, deadline);

    // Verify package created with exact 20 tranches
    expect(await sz.totalStakingPackages()).to.equal(1n);
    const alicePackageIds = await sz.getUserPackageIds(alice.address);
    expect(alicePackageIds.length).to.equal(1);

    const pkg = await sz.packages(alicePackageIds[0]);
    expect(pkg.owner).to.equal(alice.address);
    expect(pkg.amount).to.equal(500n * U);
    expect(pkg.purchaseValue).to.equal(500n * U);
    expect(pkg.originalPrice).to.equal(1n * U);

    const schedule = await sz.getUnlockSchedule(alicePackageIds[0]);
    expect(schedule.length).to.equal(20);

    let sumQuantity = 0n;
    for (const tranche of schedule) {
      sumQuantity += tranche.quantity;
      expect(tranche.status).to.equal(0); // 0 = Locked
      expect(tranche.boughtBack).to.equal(0n);
    }
    expect(sumQuantity).to.equal(500n * U);
  });

  it("FLOW 3: FIFO Buyback Matching (Year 1: 100% USDT, Year 2: 100% ET to Staker & 100% USDT to Treasury)", async () => {
    const { wrapper, sz, et, alice, bob, charlie, treasury, mintWrapperTokens } =
      await deployProtocolFixture();

    // 1. Alice stakes 200 SZ at $1.00
    await mintWrapperTokens(alice, 200n * U);
    const block1 = await ethers.provider.getBlock("latest");
    await sz.connect(alice).purchase(200n * U, 200n * U, block1!.timestamp + 3600);

    // Verify Alice initial balances
    expect(await wrapper.balanceOf(alice.address)).to.equal(0n);
    expect(await et.balanceOf(alice.address)).to.equal(0n);

    // 2. Fast forward time by 1 Year + 1 day
    await networkHelpers.time.increase(ONE_YEAR + 86400);

    // 3. Bob purchases 50 SZ -> Triggers Year 1 Buyback (100% USDT to Alice)
    const alicePreUsdt = await wrapper.balanceOf(alice.address);
    await mintWrapperTokens(bob, 50n * U);

    const block2 = await ethers.provider.getBlock("latest");
    await sz.connect(bob).purchase(50n * U, 40n * U, block2!.timestamp + 3600);

    const alicePostUsdt = await wrapper.balanceOf(alice.address);
    expect(alicePostUsdt - alicePreUsdt).to.be.gt(0n); // Received USDT payout!
    expect(await et.balanceOf(alice.address)).to.equal(0n); // No ET in Year 1!

    // 4. Fast forward time by another Year (Year 2)
    await networkHelpers.time.increase(ONE_YEAR);

    // 5. Charlie purchases 50 SZ -> Triggers Year 2 Buyback (100% ET to Alice, 100% USDT to Corporate Treasury)
    const treasuryPreUsdt = await wrapper.balanceOf(treasury.address);
    const alicePreET = await et.balanceOf(alice.address);

    await mintWrapperTokens(charlie, 50n * U);

    const block3 = await ethers.provider.getBlock("latest");
    await sz.connect(charlie).purchase(50n * U, 40n * U, block3!.timestamp + 3600);

    const alicePostET = await et.balanceOf(alice.address);
    const treasuryPostUsdt = await wrapper.balanceOf(treasury.address);

    expect(alicePostET - alicePreET).to.be.gt(0n); // 100% ET Minted to Alice!
    expect(treasuryPostUsdt - treasuryPreUsdt).to.be.gt(0n); // 100% USDT to Treasury!
  });

  it("FLOW 4: Secondary Backup Wallet Registration, Collision Prevention & Full Migration", async () => {
    const { sz, admin, alice, bob, secondaryAlice, mintWrapperTokens } =
      await deployProtocolFixture();

    // Alice buys a package
    await mintWrapperTokens(alice, 100n * U);
    const b = await ethers.provider.getBlock("latest");
    await sz.connect(alice).purchase(100n * U, 100n * U, b!.timestamp + 3600);

    // 1. Alice sets secondary wallet
    await sz.connect(alice).setSecondaryWallet(secondaryAlice.address);
    expect(await sz.secondaryWallets(alice.address)).to.equal(secondaryAlice.address);
    expect(await sz.primaryOfSecondary(secondaryAlice.address)).to.equal(alice.address);

    // 2. Prohibit updating secondary wallet (one-chance rule)
    await expect(
      sz.connect(alice).setSecondaryWallet(bob.address)
    ).to.be.revertedWithCustomError(sz, "InvalidInput");

    // 3. Prohibit collision (Bob cannot claim secondaryAlice)
    await expect(
      sz.connect(bob).setSecondaryWallet(secondaryAlice.address)
    ).to.be.revertedWithCustomError(sz, "InvalidInput");

    // 4. Admin executes replaceWallet (migrating Alice to secondaryAlice)
    expect(await sz.activePackages(alice.address)).to.equal(1n);
    expect(await sz.activePackages(secondaryAlice.address)).to.equal(0n);

    await sz.connect(admin).replaceWallet(alice.address, secondaryAlice.address);

    // Verify packages and active count fully migrated to secondary
    expect(await sz.activePackages(alice.address)).to.equal(0n);
    expect(await sz.activePackages(secondaryAlice.address)).to.equal(1n);
    expect(await sz.pausedWallets(alice.address)).to.be.true; // Primary frozen!

    const secondaryPkgIds = await sz.getUserPackageIds(secondaryAlice.address);
    expect(secondaryPkgIds.length).to.equal(1);
    const migratedPkg = await sz.packages(secondaryPkgIds[0]);
    expect(migratedPkg.owner).to.equal(secondaryAlice.address);
  });

  it("FLOW 5: Emergency Administrative Pause & Full Freeze Protection", async () => {
    const { sz, admin, alice, treasury, mintWrapperTokens } =
      await deployProtocolFixture();

    // Admin pauses protocol
    await sz.connect(admin).pause();
    expect(await sz.paused()).to.be.true;

    // Purchases blocked
    await mintWrapperTokens(alice, 100n * U);
    const b = await ethers.provider.getBlock("latest");

    await expect(
      sz.connect(alice).purchase(100n * U, 100n * U, b!.timestamp + 3600)
    ).to.be.revertedWithCustomError(sz, "EnforcedPause");

    // Transfers blocked
    await expect(
      sz.connect(treasury).transfer(alice.address, 100n * U)
    ).to.be.revertedWithCustomError(sz, "EnforcedPause");

    // Treasury withdrawals blocked (SWZ-M-05)
    await expect(
      sz.connect(admin).withdrawTreasuryFunds(100n * U)
    ).to.be.revertedWithCustomError(sz, "EnforcedPause");

    // Unpause restores operations immediately
    await sz.connect(admin).unpause();
    expect(await sz.paused()).to.be.false;

    const resumeTx = await sz.connect(alice).purchase(100n * U, 100n * U, b!.timestamp + 3600);
    expect(resumeTx.hash).to.be.a("string");
  });
});
