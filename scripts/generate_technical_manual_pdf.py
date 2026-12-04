#!/usr/bin/env python3
"""
Swiz Smart Protocol - Comprehensive Technical Document & Smart Contract Specification Manual
Generates an executive, publication-grade multi-page PDF covering application modules,
smart contract architecture, Solidity functions, economic formulations, RBAC matrix, and on-chain proofs.
"""

import os
import sys
import zlib
import time

class TechDocPDF:
    def __init__(self, filename="/Users/dinez/Workspace/szToken-Dapp/docs/Swiz_Protocol_Technical_Specification_Manual.pdf"):
        self.filename = filename
        self.pages = []
        self.current_page_stream = []
        self.page_width = 595.28  # A4 standard points
        self.page_height = 841.89 # A4 standard points
        self.margin_x = 36.0
        self.margin_top = 42.0
        self.margin_bottom = 40.0
        self.content_width = self.page_width - 2 * self.margin_x
        self.cursor_y = self.page_height - self.margin_top
        self.total_pages = 0

    def start_page(self):
        self.current_page_stream = []
        self.cursor_y = self.page_height - self.margin_top

    def end_page(self):
        self.pages.append("".join(self.current_page_stream))
        self.current_page_stream = []

    def check_space(self, required_height):
        if self.cursor_y - required_height < self.margin_bottom:
            self.end_page()
            self.start_page()
            self.draw_header()

    def draw_header(self):
        s = f"""
q
0.92 0.93 0.96 rg
{self.margin_x} {self.page_height - 30} {self.content_width} 1 re f
0.55 0.1 0.1 rg
{self.margin_x} {self.page_height - 30} 45 1.5 re f
0.35 0.4 0.48 rg
BT
/F2 7.5 Tf
{self.margin_x} {self.page_height - 23} Td
(SWIZ SMART PROTOCOL  |  TECHNICAL SPECIFICATION & ARCHITECTURE MANUAL) Tj
ET
BT
/F1 7.5 Tf
{self.page_width - self.margin_x - 120} {self.page_height - 23} Td
(ENGINEERING & AUDIT REFERENCE) Tj
ET
Q
"""
        self.current_page_stream.append(s)

    def draw_footer(self, page_num, total_pages):
        s = f"""
q
0.88 0.89 0.92 RG
{self.margin_x} 32 m {self.page_width - self.margin_x} 32 l S
0.45 0.48 0.52 rg
BT
/F1 7.8 Tf
{self.margin_x} 20 Td
(Swiz Smart Protocol  -  20-Year Algorithmic Staking, FIFO Engine & Cross-Chain Gateway) Tj
ET
BT
/F2 7.8 Tf
{self.page_width - self.margin_x - 55} 20 Td
(Page {page_num} of {total_pages}) Tj
ET
Q
"""
        return s

    def escape_text(self, text):
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    def add_cover(self):
        self.start_page()
        s = f"""
q
0.07 0.08 0.12 rg
0 {self.page_height - 220} {self.page_width} 220 re f
0.55 0.1 0.1 rg
0 {self.page_height - 225} {self.page_width} 5 re f

0.55 0.1 0.1 rg
{self.margin_x} {self.page_height - 48} 105 16 re f
1 1 1 rg
BT
/F2 8.5 Tf
{self.margin_x + 8} {self.page_height - 37} Td
(TECHNICAL MANUAL) Tj
ET
BT
/F1 9 Tf
0.8 0.85 0.92 rg
{self.margin_x + 115} {self.page_height - 37} Td
(SYSTEM ARCHITECTURE, APPLICATION MODULES & SMART CONTRACT REFERENCE) Tj
ET

BT
/F2 22 Tf
1 1 1 rg
{self.margin_x} {self.page_height - 84} Td
(SWIZ SMART PROTOCOL) Tj
ET

BT
/F2 13.5 Tf
0.92 0.94 0.98 rg
{self.margin_x} {self.page_height - 108} Td
(Technical Specification, Contract Functions & Application Modules) Tj
ET

BT
/F1 9.2 Tf
0.72 0.76 0.84 rg
{self.margin_x} {self.page_height - 132} Td
(An exhaustive engineering guide to the 20-year locked vault, algorithmic dynamic pricing formula,) Tj
ET
{self.margin_x} {self.page_height - 146} Td
(automated FIFO buyback matching cashier, cross-chain deposit adapters, and DApp architecture.) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y = self.page_height - 250

        self.add_callout(
            "EXECUTIVE SYSTEM SUMMARY & ARCHITECTURAL HIGHLIGHTS",
            [
                "Protocol Name: Swiz Smart Protocol (Swiz Token / SZ). Production Testnet: Polygon Amoy (Chain ID: 80002).",
                "Core Token Economy: Swiz Token (SZ, ERC-20, 6 decimals, fixed 1B supply in contract custody), Ecosystem Token (ET, ERC-20, 6 decimals, minted on Year 2-20 buybacks), Wrapped USDT (USDT.c, 6 decimals, 1:1 cross-chain deposit receipt token).",
                "20-Year Linear Staking Schedule: Every purchase or offline sale locks tokens into custody and unlocks exactly 5.00% annually (365-day intervals) across 20 distinct tranches.",
                "Compounded Algorithmic Pricing: Algorithmic protocol reference price climbs +2.33% compounded per 1,000 completed packages and per $100,000 USD cumulative new staking volume. Computed purely on-chain without oracle risk.",
                "Fully Automated FIFO Buyback Engine: Unlocked tranches queue in an on-chain priority min-heap. When new buyers purchase SZ, the contract matches eligible stakers automatically, with zero claim transactions required from users.",
                "Rule-Enforced Multi-Asset Payout: Year 1 tranches pay 100% USDT cash directly to original stakers. Years 2-20 tranches issue 100% ET tokens to stakers, routing the incoming USDT payment directly to Corporate Treasury.",
                "Atomic Bulk Offline Ingestion: Native contract function recordOfflineSalesBatch executes up to 100 offline purchaser allocations in a single MetaMask signature, saving 90%+ in gas fees."
            ],
            color_theme="crimson"
        )

        self.add_vspace(10)
        self.add_heading_2("SYSTEM METRICS & ACTIVE PROTOCOL REGISTRY")
        registry = [
            ("Contract / Parameter", "Active Polygon Amoy Address / Value", "Functional Description"),
            ("SZToken Contract", "0x2cfac91e27B9f9c855D4d8f248Da28Ef54c54d47", "Core protocol vault, pricing engine, 20-yr tranches, FIFO matching"),
            ("EcosystemToken (ET)", "0x32105EF98AD3473036eF614C835a81475E27d06E", "Secondary reward asset. Minter permanently bound strictly to SZToken"),
            ("USDT.c Wrapper", "0xAfECBA18585f6C9eb120fD89a56B53243856a4fB", "Cross-chain 1:1 wrapped receipt asset on Polygon Amoy"),
            ("Source Deposit Adapter", "0x098DeA8e03381E8187F472308004530D52E5A0df", "Inbound bridge adapter receiving USDT and emitting verified nonces"),
            ("Mock USDT (Amoy)", "0x9effc8c62f9077EDB785E6482328A7BfD7eAbe9f", "6-decimal purchase collateral token used for purchases & Year 1 payout"),
            ("Company Treasury (AW)", "0x1Eb5FDFa920aE1E8341288e4F69c698698FC5926", "Receives buyer USDT payments from Year 2 onward and excess dust"),
            ("Protocol Admin Wallet", "0x743B5509Cc84415a9E1E20951E2fD94d05E423e9", "Authorized DEFAULT_ADMIN_ROLE & ADMIN_ROLE on all contracts"),
            ("Total Fixed Supply", "1,000,000,000 SZ (1 Billion)", "Fixed supply. Zero administrative minting, burn disabled")
        ]
        self.add_table(["Parameter / Contract", "Address / Value", "Architecture Role"], registry[1:], col_widths=[115, 235, 175])
        self.end_page()

    def add_heading_1(self, title):
        self.check_space(38)
        clean = self.escape_text(title)
        s = f"""
q
0.55 0.1 0.1 rg
{self.margin_x} {self.cursor_y - 2} 4 14 re f
0.08 0.1 0.15 rg
BT
/F2 12 Tf
{self.margin_x + 9} {self.cursor_y} Td
({clean}) Tj
ET
0.88 0.89 0.92 RG
{self.margin_x} {self.cursor_y - 6} m {self.page_width - self.margin_x} {self.cursor_y - 6} l S
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y -= 19

    def add_heading_2(self, title):
        self.check_space(26)
        clean = self.escape_text(title)
        s = f"""
q
0.18 0.22 0.28 rg
BT
/F2 9.8 Tf
{self.margin_x} {self.cursor_y} Td
({clean}) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y -= 14

    def add_paragraph(self, text, font="F1", size=8.5, leading=11.8, color=(0.18, 0.2, 0.24)):
        words = text.split(" ")
        lines = []
        cur_line = []
        max_chars = int(self.content_width / (size * 0.505))

        for w in words:
            if len(" ".join(cur_line + [w])) <= max_chars:
                cur_line.append(w)
            else:
                lines.append(" ".join(cur_line))
                cur_line = [w]
        if cur_line:
            lines.append(" ".join(cur_line))

        for line in lines:
            self.check_space(leading)
            clean = self.escape_text(line)
            s = f"""
q
{color[0]} {color[1]} {color[2]} rg
BT
/{font} {size} Tf
{self.margin_x} {self.cursor_y} Td
({clean}) Tj
ET
Q
"""
            self.current_page_stream.append(s)
            self.cursor_y -= leading

    def add_bullet(self, bold_prefix, text, size=8.2, leading=11.2):
        full_text = bold_prefix + " " + text
        words = full_text.split(" ")
        lines = []
        cur_line = []
        max_chars = int((self.content_width - 14) / (size * 0.505))

        for w in words:
            if len(" ".join(cur_line + [w])) <= max_chars:
                cur_line.append(w)
            else:
                lines.append(" ".join(cur_line))
                cur_line = [w]
        if cur_line:
            lines.append(" ".join(cur_line))

        self.check_space(len(lines) * leading + 2)
        s = f"""
q
0.55 0.1 0.1 rg
{self.margin_x + 2} {self.cursor_y + 2} 3 3 re f
Q
"""
        self.current_page_stream.append(s)

        for idx, line in enumerate(lines):
            self.check_space(leading)
            clean_line = self.escape_text(line)
            font = "F2" if idx == 0 and len(bold_prefix) > 0 else "F1"
            s = f"""
q
0.18 0.2 0.24 rg
BT
/{font} {size} Tf
{self.margin_x + 10} {self.cursor_y} Td
({clean_line}) Tj
ET
Q
"""
            self.current_page_stream.append(s)
            self.cursor_y -= leading

    def add_callout(self, title, items, color_theme="crimson"):
        if color_theme == "crimson":
            bg_col = (0.99, 0.96, 0.96)
            border_col = (0.75, 0.2, 0.2)
            title_col = (0.55, 0.1, 0.1)
        elif color_theme == "emerald":
            bg_col = (0.95, 0.99, 0.96)
            border_col = (0.2, 0.65, 0.35)
            title_col = (0.05, 0.5, 0.25)
        elif color_theme == "amber":
            bg_col = (0.99, 0.98, 0.94)
            border_col = (0.85, 0.65, 0.15)
            title_col = (0.7, 0.45, 0.05)
        else:
            bg_col = (0.96, 0.97, 0.99)
            border_col = (0.6, 0.7, 0.8)
            title_col = (0.15, 0.25, 0.4)

        total_lines = 1
        for it in items:
            total_lines += max(1, len(it) // 88 + 1)
        card_h = total_lines * 11 + 20

        self.check_space(card_h + 6)
        y = self.cursor_y - card_h + 6

        s = f"""
q
{bg_col[0]} {bg_col[1]} {bg_col[2]} rg
{border_col[0]} {border_col[1]} {border_col[2]} RG
{self.margin_x} {y} {self.content_width} {card_h} re B
{border_col[0]} {border_col[1]} {border_col[2]} rg
{self.margin_x} {y} 3.5 {card_h} re f
{title_col[0]} {title_col[1]} {title_col[2]} rg
BT
/F2 8.8 Tf
{self.margin_x + 12} {self.cursor_y - 6} Td
({self.escape_text(title)}) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y -= 17

        for it in items:
            words = it.split(" ")
            cur = []
            for w in words:
                if len(" ".join(cur + [w])) <= 92:
                    cur.append(w)
                else:
                    self.add_callout_line(" ".join(cur), indent=12)
                    cur = [w]
            if cur:
                self.add_callout_line(" ".join(cur), indent=12)
        self.cursor_y = y - 8

    def add_callout_line(self, line, indent=12):
        clean = self.escape_text(line)
        s = f"""
q
0.2 0.22 0.26 rg
BT
/F1 8.0 Tf
{self.margin_x + indent} {self.cursor_y} Td
({clean}) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y -= 11.0

    def add_table(self, headers, rows, col_widths=None):
        num_cols = len(headers)
        if not col_widths:
            col_widths = [self.content_width / num_cols] * num_cols

        row_h = 15.5
        table_h = (len(rows) + 1) * row_h + 4
        self.check_space(table_h)

        y_header = self.cursor_y - row_h
        s = f"""
q
0.1 0.12 0.18 rg
{self.margin_x} {y_header} {self.content_width} {row_h} re f
1 1 1 rg
"""
        cur_x = self.margin_x
        for i, h in enumerate(headers):
            s += f"""
BT
/F2 8.0 Tf
{cur_x + 5} {y_header + 4.2} Td
({self.escape_text(h)}) Tj
ET
"""
            cur_x += col_widths[i]
        s += "Q\n"
        self.current_page_stream.append(s)
        self.cursor_y -= row_h

        for r_idx, r in enumerate(rows):
            self.check_space(row_h)
            y_row = self.cursor_y - row_h
            bg = "0.97 0.98 0.99" if r_idx % 2 == 0 else "1 1 1"
            s = f"""
q
{bg} rg
{self.margin_x} {y_row} {self.content_width} {row_h} re f
0.88 0.89 0.91 RG
{self.margin_x} {y_row} {self.content_width} {row_h} re S
0.18 0.2 0.24 rg
"""
            cur_x = self.margin_x
            for c_idx, cell in enumerate(r):
                font_type = "F2" if c_idx == 0 else "F1"
                s += f"""
BT
/{font_type} 7.6 Tf
{cur_x + 5} {y_row + 4.2} Td
({self.escape_text(str(cell))}) Tj
ET
"""
                cur_x += col_widths[c_idx]
            s += "Q\n"
            self.current_page_stream.append(s)
            self.cursor_y -= row_h

        self.cursor_y -= 6

    def add_code_block(self, title, code_lines):
        line_h = 10.5
        block_h = len(code_lines) * line_h + 18
        self.check_space(block_h + 4)
        y = self.cursor_y - block_h + 4

        clean_title = self.escape_text(title)
        s = f"""
q
0.07 0.08 0.11 rg
0.2 0.22 0.28 RG
{self.margin_x} {y} {self.content_width} {block_h} re B

0.13 0.15 0.2 rg
{self.margin_x} {self.cursor_y - 12} {self.content_width} 14 re f

0.7 0.75 0.85 rg
BT
/F2 7.5 Tf
{self.margin_x + 8} {self.cursor_y - 8} Td
({clean_title}) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y -= 17

        for cl in code_lines:
            clean_code = self.escape_text(cl)
            s = f"""
q
0.88 0.92 0.98 rg
BT
/F4 7.2 Tf
{self.margin_x + 10} {self.cursor_y} Td
({clean_code}) Tj
ET
Q
"""
            self.current_page_stream.append(s)
            self.cursor_y -= line_h
        self.cursor_y = y - 6

    def add_vspace(self, h):
        self.cursor_y -= h

    def build(self):
        if self.current_page_stream:
            self.end_page()

        total = len(self.pages)
        final_pages = []
        for idx, p in enumerate(self.pages):
            footer = self.draw_footer(idx + 1, total) if idx > 0 else ""
            final_pages.append(p + footer)

        objects = []
        objects.append("<< /Type /Catalog /Pages 2 0 R >>")
        kids = " ".join([f"{3 + i*2} 0 R" for i in range(total)])
        objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {total} >>")

        fonts_dict = """<<
/F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
/F2 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>
/F3 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique >>
/F4 << /Type /Font /Subtype /Type1 /BaseFont /Courier >>
/F5 << /Type /Font /Subtype /Type1 /BaseFont /Courier-Bold >>
>>"""

        for i in range(total):
            page_obj_id = 3 + i * 2
            stream_obj_id = 4 + i * 2
            raw_stream = final_pages[i].encode("latin-1")
            compressed = zlib.compress(raw_stream)

            objects.append(f"""<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 {self.page_width:.2f} {self.page_height:.2f}]
/Resources << /Font {fonts_dict} >>
/Contents {stream_obj_id} 0 R
>>""")
            objects.append(f"""<<
/Length {len(compressed)}
/Filter /FlateDecode
>>
stream
""".encode("latin-1") + compressed + b"\nendstream")

        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = []

        for idx, obj in enumerate(objects):
            offset = len(out)
            offsets.append(offset)
            obj_num = idx + 1
            if isinstance(obj, bytes):
                out.extend(f"{obj_num} 0 obj\n".encode("latin-1"))
                out.extend(obj)
                out.extend(b"\nendobj\n")
            else:
                out.extend(f"{obj_num} 0 obj\n{obj}\nendobj\n".encode("latin-1"))

        startxref = len(out)
        out.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("latin-1"))
        for o in offsets:
            out.extend(f"{o:010d} 00000 n \n".encode("latin-1"))

        out.extend(f"""trailer
<<
/Size {len(objects) + 1}
/Root 1 0 R
>>
startxref
{startxref}
%%EOF
""".encode("latin-1"))

        os.makedirs(os.path.dirname(self.filename), exist_ok=True)
        with open(self.filename, "wb") as f:
            f.write(out)
        print(f"SUCCESS: Generated {self.filename} ({len(out)} bytes, {total} pages)")


def generate_technical_manual():
    pdf = TechDocPDF()

    # =============================================================
    # PAGE 1: COVER & EXECUTIVE ARCHITECTURAL SUMMARY
    # =============================================================
    pdf.add_cover()

    # =============================================================
    # PAGE 2: ARCHITECTURAL LAYERS & MULTI-TIER ECOSYSTEM
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 1: HIGH-LEVEL ARCHITECTURE & ECOSYSTEM TOPOLOGY")
    pdf.add_paragraph(
        "The Swiz Smart protocol is a non-custodial, decentralized progressive staking and automated liquidity matching ecosystem. It links a multi-chain deposit gateway, an EVM execution engine on Polygon Amoy, and an enterprise React 19 dApp with real-time on-chain synchronization."
    )
    pdf.add_vspace(6)

    pdf.add_heading_2("1.1 THREE-TIER ARCHITECTURE OVERVIEW")
    arch_tiers = [
        ("Architecture Layer", "Primary Technology Stack", "Responsibilities & Core Capabilities"),
        ("Frontend Presentation", "React 19, TypeScript, Vite, TailwindCSS, Ethers.js v6, Reown AppKit", "User portfolio tracking, 20-yr unlock schedule visualizer, bridge UI, CSV bulk offline sales uploader."),
        ("Middleware & Indexer", "Node.js, Express, Ethers.js, SQLite / Redis Store", "Bridge relayer coordination, cross-chain deposit event listener, secondary wallet registry sync."),
        ("On-Chain Smart Contracts", "Solidity 0.8.28, OpenZeppelin v5, Hardhat, Polygon Bor", "Fixed-supply custody vault, algorithmic dynamic pricing, priority min-heap FIFO buyback matching engine.")
    ]
    pdf.add_table(arch_tiers[0], arch_tiers[1:], col_widths=[110, 165, 250])

    pdf.add_vspace(8)
    pdf.add_heading_2("1.2 MULTI-TOKEN TOPOLOGY & ASSET ROLES")
    tokens_meta = [
        ("Token Asset", "Standard / Decimals", "Minting Authority", "Functional Role in Protocol"),
        ("Swiz Token (SZ)", "ERC-20 (6 Decimals)", "Pre-minted (Fixed 1B Supply)", "Locked protocol asset. Held in contract custody; unlocks 5% annually for 20 years."),
        ("Ecosystem Token (ET)", "ERC-20 (6 Decimals)", "Exclusively Bound to SZToken", "Reward token issued to stakers for Year 2 to 20 buybacks. Zero administrative minting."),
        ("Wrapped USDT (USDT.c)", "ERC-20 (6 Decimals)", "USDTcWrapper Relayer Role", "1:1 receipt token minted on Polygon Amoy against verified source network deposits."),
        ("Collateral USDT (Amoy)", "ERC-20 (6 Decimals)", "OpenZeppelin ERC-20 Mock / Native", "Official collateral used for purchase payments, Treasury reserves, and Year 1 USDT cash payouts.")
    ]
    pdf.add_table(tokens_meta[0], tokens_meta[1:], col_widths=[105, 110, 130, 180])

    pdf.add_vspace(8)
    pdf.add_heading_2("1.3 WALLET MODEL & PRIVILEGE HIERARCHY")
    pdf.add_bullet("User Wallet (UW):", "Standard community wallet. Purchases packages, receives automated Year 1 USDT payouts and Year 2-20 ET tokens directly without claims.")
    pdf.add_bullet("Corporate Treasury / Admin Wallet (AW):", "Company-controlled EVM address receiving Year 2-20 buyer USDT payments, price cap spreads, and fraction-cent rounding dust.")
    pdf.add_bullet("Secondary / Backup Wallet:", "User-designated recovery address configured in DApp. If UW is compromised, protocol admin can invoke replaceWallet() to safely rescue all staking packages.")

    pdf.end_page()

    # =============================================================
    # PAGE 3: FRONTEND APPLICATION MODULES
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 2: FRONTEND APPLICATION MODULES & USER FLOWS")
    pdf.add_paragraph(
        "The frontend is built with high modularity and enterprise UX resilience. All contract reads and writes utilize ethers.js v6 with automatic RPC fallback across Alchemy, Polygon Bor, and public endpoints."
    )
    pdf.add_vspace(6)

    pdf.add_heading_2("2.1 USER DASHBOARD & PORTFOLIO TRACKER (DashboardPage.tsx)")
    pdf.add_bullet("Live Asset Overview:", "Queries user balances in parallel: locked SZ in protocol custody, claimable/unlocked SZ, free ET token balance, and USDT liquidity.")
    pdf.add_bullet("20-Year Tranche Schedule:", "Fetches getUnlockSchedule(pkgId) for each active package. Visualizes 20 distinct annual tranches with exact countdown timestamps, unlock percentages (5% each), and status badges (Locked, Available for Buyback, or Bought Back).")
    pdf.add_bullet("Secondary Wallet Linking:", "Displays connected secondary backup wallet status. Alerts users if an active secondary recovery wallet has been bound to their account.")

    pdf.add_vspace(6)
    pdf.add_heading_2("2.2 TOKEN PURCHASE & STAKING MODULE (BuyTokensSection.tsx)")
    pdf.add_bullet("Pre-Flight Validation:", "Enforces protocol bounds (minPurchase: 1 USDT, maxPurchase: 100,000 USDT). Verifies user USDT balance and allowance.")
    pdf.add_bullet("Dynamic Price Execution:", "Calls getCurrentPrice() to calculate exact SZ allocation (qty = value * 1e6 / price). Automatically sets deadline (now + 600s) and slippage protection minSZ.")
    pdf.add_bullet("Optimized Gas Profiling:", "Employs an intelligent gas ceiling (750,000 gas) preventing MetaMask from demanding excessive POL balances (~0.015 POL actual fee).")

    pdf.add_vspace(6)
    pdf.add_heading_2("2.3 CROSS-CHAIN USDT BRIDGE PORTAL (DepositPage.tsx)")
    pdf.add_bullet("Multi-Chain Inbound Gateway:", "Allows stakers on Ethereum Sepolia (Chain 11155111) and BSC Testnet (Chain 97) to deposit USDT into SourceDepositAdapter.")
    pdf.add_bullet("Direct Treasury Custody:", "Adapter immediately sweeps deposited USDT to Corporate Treasury wallet on the native chain while emitting a Deposited event with a monotonic nonce.")
    pdf.add_bullet("Atomic Minting On Destination:", "Bridge coordinator validates confirmations and triggers USDTcWrapper.mintDeposit() on Polygon Amoy, delivering 1:1 USDT.c to the depositor.")

    pdf.add_vspace(6)
    pdf.add_heading_2("2.4 BULK OFFLINE SALES UPLOADER (ProtocolOperations.tsx)")
    pdf.add_bullet("Single-Signature Batch Execution:", "Admin can upload a CSV containing up to 100 offline sales and execute recordOfflineSalesBatch in 1 transaction, saving 90%+ gas.")
    pdf.add_bullet("Real-Time Duplicate Reference Check:", "Parses CSV and queries contract recordedReferences(hash(ref)) for every row. Invalid or previously used references trigger instant red UI warnings before broadcasting.")
    pdf.add_bullet("Checksum Sanitization:", "Auto-normalizes and checksums buyer wallet addresses via ethers.getAddress to prevent case-sensitive reverts.")

    pdf.end_page()

    # =============================================================
    # PAGE 4: SMART CONTRACT ARCHITECTURE - SZTOKEN.SOL
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 3: CORE CONTRACT DEEP DIVE - SZTOKEN.SOL")
    pdf.add_paragraph(
        "SZToken.sol (0x2cfac...4d47) is the central authority of the protocol. It combines ERC-20 fixed token custody, OpenZeppelin v5 AccessControl (RBAC), ReentrancyGuard, Pausable, and the dynamic FIFO buyback matching engine."
    )
    pdf.add_vspace(6)

    pdf.add_heading_2("3.1 STATE STRUCTURES & DATA MODELS")
    pdf.add_code_block("SZToken.sol - Storage Structs", [
        "struct Sale { address buyer; uint256 amount; uint256 value; uint256 price; uint256 purchasedAt; uint256 startedAt; bytes32 referenceId; }",
        "struct Tranche { uint256 unlockTimestamp; uint256 quantity; uint8 status; uint256 boughtBack; } // 0=Locked, 1=Available, 2=BoughtBack",
        "struct Package { uint256 id; address owner; uint256 amount; uint256 originalPrice; uint256 startTimestamp; bool isOffline; uint256 boughtBack; uint256 usdtReceived; uint256 etReceived; uint256 purchaseValue; uint256 purchaseTimestamp; bytes32 paymentReference; }",
        "struct Position { uint256 unlockAt; uint256 packageId; uint256 tranche; } // Priority Queue item"
    ])

    pdf.add_vspace(6)
    pdf.add_heading_2("3.2 ALGORITHMIC DYNAMIC PRICING FORMULATION (getCurrentPrice)")
    pdf.add_paragraph(
        "The algorithmic protocol reference price starts at exactly 1.00 USD (1,000,000 units with 6 decimals) and climbs by a compounded 2.33% (multiplied by 10233 / 10000) whenever protocol milestones are crossed:"
    )
    pdf.add_bullet("Package Counter Step:", "Increments price exponent for every 1,000 completed packages (both online purchases and verified offline sales).")
    pdf.add_bullet("Staked Volume Counter Step:", "Increments price exponent for every $100,000 USD (100,000 * 10^6) in cumulative staked purchase volume.")
    pdf.add_bullet("Compounded Exponent:", "Formula: k = (totalPackages / 1000) + (totalStakedUSD / 100,000e6). Price = initialPrice * (1.0233)^k.")
    pdf.add_bullet("Deterministic View:", "Calculated deterministically on-chain without price oracle dependencies, eliminating flash-loan manipulation risk.")

    pdf.add_vspace(6)
    pdf.add_heading_2("3.3 20-YEAR UNLOCK TRANCHE MATHEMATICS")
    pdf.add_bullet("Linear Annual Allocation:", "Tranches 0 through 18 unlock exactly amount / 20 (5.00% of the total package) every 365 days.")
    pdf.add_bullet("Final Tranche Dust Absorption:", "Tranche 19 (Year 20) unlocks: amount - (amount / 20) * 19. This guarantees 100.000000% of the tokens are unlocked without rounding losses.")
    pdf.add_bullet("Unlock Eligibility:", "Tranche t becomes eligible for buyback at: unlockAt = package.startTimestamp + (t + 1) * 365 days.")

    pdf.end_page()

    # =============================================================
    # PAGE 5: SMART CONTRACT FUNCTIONS & EXECUTION LOGIC
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 4: CORE SOLIDITY FUNCTIONS SPECIFICATION")
    pdf.add_paragraph(
        "The table and function breakdowns below document the exact signature, permissions, gas characteristics, and side effects of all key methods in SZToken.sol."
    )
    pdf.add_vspace(4)

    functions_table = [
        ("Solidity Function Signature", "Visibility / Role", "Gas Range", "Key On-Chain Action"),
        ("purchase(uint256,uint256,uint256)", "External / Public", "250k - 8.8M", "Pulls USDT, matches FIFO buyback queue, updates price, creates new 20-yr package."),
        ("recordOfflineSale(Sale)", "External / ADMIN", "~180k - 250k", "Validates offline purchase, deducts treasury inventory, creates package."),
        ("recordOfflineSalesBatch(Sale[])", "External / ADMIN", "~400k - 8.5M", "Processes up to 100 offline sales atomically in 1 single transaction."),
        ("getCurrentPrice()", "External / View", "~5,000", "Returns authoritative compounded algorithmic reference price with 6 decimals."),
        ("getUnlockSchedule(uint256)", "External / View", "~25,000", "Returns full 20-tranche array with unlock dates, quantities, and status."),
        ("getUserPackageIds(address)", "External / View", "~15,000", "Returns array of package IDs owned by specified wallet."),
        ("replaceWallet(address,address)", "External / ADMIN", "~120k", "Emergency migration: transfers packages to pre-registered secondary wallet."),
        ("setWalletPaused(address,bool)", "External / ADMIN", "~45k", "Freezes/unfreezes a wallet from purchasing or receiving buyback payouts."),
        ("setLimits(uint256,uint256,uint256)", "External / ADMIN", "~35k", "Updates minimum and maximum purchase bounds and package caps."),
        ("pause() / unpause()", "External / ADMIN", "~30k", "Emergency protocol-wide circuit breaker halts transfers and purchases.")
    ]
    pdf.add_table(functions_table[0], functions_table[1:], col_widths=[140, 95, 75, 215])

    pdf.add_vspace(8)
    pdf.add_heading_2("4.1 THE FIFO MATCHING CASHIER (_match)")
    pdf.add_paragraph(
        "When a buyer executes purchase(), the contract enters the private _match() routine before touching unsold treasury inventory:"
    )
    pdf.add_bullet("Priority Min-Heap (heap):", "Queue items Position(unlockAt, packageId, tranche) are sorted by earliest unlock timestamp. Oldest unlocked tranches are always matched first.")
    pdf.add_bullet("Price Cap Rule:", "Buyback price = min(currentPrice, 100 * package.originalPrice). Protects protocol from excessive liabilities.")
    pdf.add_bullet("Year 1 Rule (Tranche 0):", "100% of payout transferred as USDT directly to original staker's wallet. Staker receives cash return.")
    pdf.add_bullet("Years 2-20 Rule (Tranches 1-19):", "100% of payout is minted as Ecosystem Token (ET) directly to staker's wallet. 100% of buyer's USDT is routed to Company Treasury.")
    pdf.add_bullet("Treasury Spread Capture:", "If currentPrice > buybackPrice (due to the 100x cap) or if rounding dust exists, excess USDT is safely transferred to Treasury.")

    pdf.add_vspace(6)
    pdf.add_heading_2("4.2 AUTOMATED RESCHEDULING (_scheduleNext)")
    pdf.add_bullet("Continuous Queue Progression:", "When tranche t of a package is fully bought back, the contract automatically pushes tranche t + 1 into the priority heap, provided t < 19 and the tranche is already unlocked.")

    pdf.end_page()

    # =============================================================
    # PAGE 6: SUPPORTING CONTRACTS & BRIDGES
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 5: SUPPORTING CONTRACTS & CROSS-CHAIN BRIDGE")

    pdf.add_heading_2("5.1 ECOSYSTEMTOKEN.SOL (ET) - SECONDARY REWARD ASSET")
    pdf.add_paragraph(
        "EcosystemToken.sol (0x32105...d06E) is a specialized standard ERC-20 token (6 decimals) created exclusively to distribute platform value to Year 2-20 stakers."
    )
    pdf.add_bullet("Permanent Minter Binding:", "Contains bindMinter(address minter). During deployment, it was permanently locked to SZToken address. Re-binding is strictly impossible.")
    pdf.add_bullet("Zero Arbitrary Minting:", "No administrator, developer, or deployer wallet possesses minting authority. ET can only be created by SZToken when an on-chain buyback occurs.")
    pdf.add_bullet("No Direct Treasury Claim:", "ET is transferable across EVM wallets and can be utilized in secondary dApp utilities, but carries no redemption claim against company reserves.")

    pdf.add_vspace(8)
    pdf.add_heading_2("5.2 USDTCWRAPPER.SOL - ONE-WAY MANAGED WRAPPER")
    pdf.add_paragraph(
        "USDTcWrapper.sol (0xAfECB...a4fB) is deployed on Polygon Amoy. It issues USDT.c receipt tokens representing validated inbound cross-chain deposits from source EVM chains."
    )
    pdf.add_bullet("Cross-Chain Replay Protection:", "Maintains mapping(bytes32 => bool) public mintedDeposits. A deposit hash keccak256(chainId, adapter, depositor, amount, nonce, txHash) can only be minted once.")
    pdf.add_bullet("Source Adapter Whitelist:", "Function configureSource(uint256 chainId, address adapter) ensures only authorized adapter contracts on verified chains trigger minting.")
    pdf.add_bullet("One-Way Flow:", "USDT.c is minted 1:1 on Amoy. No reverse burn-and-release mechanism exists, eliminating cross-chain drain vulnerabilities.")

    pdf.add_vspace(8)
    pdf.add_heading_2("5.3 SOURCEDEPOSITADAPTER.SOL - INBOUND PORTALS")
    pdf.add_paragraph(
        "Deployed on source networks: Ethereum Sepolia (Adapter: 0x279bF...284F), BSC Testnet, and Polygon Amoy (Adapter: 0x098De...A0df)."
    )
    pdf.add_bullet("Immediate Treasury Sweep:", "When deposit(amount, recipient) is called, source USDT is immediately transferred directly into Company Treasury on that chain.")
    pdf.add_bullet("Monotonic Nonce Generation:", "Emits Deposited(nonce++, depositor, recipient, amount, block.timestamp) providing immutable cryptographic evidence for relayer minting.")

    pdf.end_page()

    # =============================================================
    # PAGE 7: SECURITY, ROLES & ON-CHAIN PROOFS
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 6: SECURITY, ACCESS CONTROL & ON-CHAIN PROOFS")

    pdf.add_heading_2("6.1 ROLE-BASED ACCESS CONTROL (RBAC) MATRIX")
    rbac_table = [
        ("Role Identifier", "Role Hash (keccak256)", "Assigned Address", "Granted Capabilities"),
        ("DEFAULT_ADMIN_ROLE", "0x0000...0000 (0x0)", "0x743B5509...23e9", "Full governance: grant/revoke roles, configure global limits, emergency pause."),
        ("ADMIN_ROLE", "0x75b238...48a2", "0x743B5509...23e9", "Operational authority: record offline sales, execute replaceWallet, add treasury funds."),
        ("Deployer Key", "Temporary Setup Signer", "0x9B5AfF...9c8E", "Initial deployment & ET minter binding. Relinquished operational control to Admin.")
    ]
    pdf.add_table(rbac_table[0], rbac_table[1:], col_widths=[105, 120, 115, 185])

    pdf.add_vspace(8)
    pdf.add_heading_2("6.2 VERIFIED LIVE TRANSACTIONS ON POLYGON AMOY (CHAIN 80002)")
    pdf.add_paragraph(
        "All protocol mechanics have been deployed and verified live on-chain. Below are official transaction proofs visible on Polygonscan Amoy:"
    )

    proofs = [
        ("Protocol Operation", "Transaction Hash / Link", "Key Verified Result"),
        ("Contract Deployment", "Block 51195330", "SZToken (0x2cfac...), ET (0x32105...), 1B SZ fixed supply minted."),
        ("ET Minter Binding", "Executed in Deploy Block", "ET.bindMinter permanently locked to SZToken contract address."),
        ("Admin Role Grants", "0x9d7396cf8379...51844", "DEFAULT_ADMIN & ADMIN_ROLE granted to 0x743B5509Cc84415a9E1E20951E2fD94d05E423e9."),
        ("Bulk Offline Upload", "0xc1c2cc4e21ee...9c8f10", "3 offline sales recorded simultaneously in 1 single transaction (Pkgs #2, #3, #4)."),
        ("100-Tranche Buyback", "0x1a5ae40e77ba...ca7e", "1,000 SZ purchase matched 100 tranches: 50 USDT paid (Yr 1) + 950 ET minted (Yrs 2-20)."),
        ("Cross-Chain Bridge", "0x9d7410b18a42...c3bf", "Source USDT deposited to adapter and swept directly into Company Treasury.")
    ]
    pdf.add_table(proofs[0], proofs[1:], col_widths=[110, 165, 250])

    pdf.add_vspace(10)
    pdf.add_callout(
        "SECURITY AUDIT & RESILIENCE ASSURANCES",
        [
            "1. Fixed Supply Invariant: Exactly 1 Billion SZ tokens exist. No mint() or burn() functions exist on SZToken.sol.",
            "2. Non-Decreasing Price: Algorithm guarantees price can only stay constant or compound upwards. Oracle manipulation is impossible.",
            "3. Rounding Dust Protection: Solidity integer division dust is caught and directed to Treasury, protecting protocol solvency.",
            "4. Zero-Claim Passive UX: Stakers never sign claim transactions. Buyback proceeds land in their wallets automatically."
        ],
        color_theme="emerald"
    )

    pdf.end_page()
    pdf.build()

if __name__ == "__main__":
    generate_technical_manual()
