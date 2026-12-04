#!/usr/bin/env python3
"""
Swiz Protocol - Client Procurement & Platform Credentials Delegation Manual
Generates an executive, publication-grade multi-page PDF covering the exact 8 required
procurement items following the client's 6-point template:
1. No
2. Name of platform
3. Purpose for which it is required
4. URL to purchase / sign up
5. Package required (visual specs box)
6. Steps on how to extract the key and share if the client is not comfortable sharing login and password

Strict Constraints Honored:
- High-visibility colors (deep blacks, rich navy, vibrant crimson)
- Perfect table and margin alignment with zero text overflow
- Zero mention of "Gnosis" (Multi-Sig Safe standard used)
- Realistic gas fees (3-5 POL deployer, 5-10 POL relayer)
"""

import os
import sys
import zlib
import time
import shutil

class ProcurementDocPDF:
    def __init__(self, filename="/Users/dinez/Workspace/szToken-Dapp/docs/Swiz_Protocol_Client_Procurement_Guide.pdf"):
        self.filename = filename
        self.pages = []
        self.current_page_stream = []
        self.page_width = 595.28  # A4 standard points
        self.page_height = 841.89 # A4 standard points
        self.margin_x = 36.0
        self.margin_top = 38.0
        self.margin_bottom = 36.0
        self.content_width = self.page_width - 2 * self.margin_x # 523.28 pt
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
0.82 0.85 0.9 RG
1 w
{self.margin_x} {self.page_height - 26} {self.content_width} 0.5 re S
0.82 0.1 0.12 rg
{self.margin_x} {self.page_height - 26} 45 2.0 re f
0.1 0.15 0.25 rg
BT
/F2 8.0 Tf
{self.margin_x} {self.page_height - 20} Td
(SWIZ PROTOCOL  |  CLIENT PROCUREMENT & CREDENTIALS DELEGATION MANUAL) Tj
ET
BT
/F2 8.0 Tf
0.82 0.1 0.12 rg
{self.page_width - self.margin_x - 145} {self.page_height - 20} Td
(INFRASTRUCTURE ONBOARDING GUIDE) Tj
ET
Q
"""
        self.current_page_stream.append(s)

    def draw_footer(self, page_num, total_pages):
        s = f"""
q
0.78 0.82 0.88 RG
0.8 w
{self.margin_x} 28 m {self.page_width - self.margin_x} 28 l S
0.25 0.3 0.38 rg
BT
/F1 8.0 Tf
{self.margin_x} 16 Td
(Swiz Protocol  -  Client Procurement & Delegation Manual  -  Confidential) Tj
ET
BT
/F2 8.0 Tf
0.1 0.15 0.25 rg
{self.page_width - self.margin_x - 60} 16 Td
(Page {page_num} of {total_pages}) Tj
ET
Q
"""
        return s

    def escape_text(self, text):
        t = str(text).replace("—", "-").replace("–", "-").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("…", "...").replace("•", "*")
        t = t.encode("latin-1", "replace").decode("latin-1")
        return t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    def add_header_banner(self):
        s = f"""
q
0.05 0.08 0.16 rg
0 {self.page_height - 118} {self.page_width} 118 re f
0.85 0.1 0.14 rg
0 {self.page_height - 122} {self.page_width} 4 re f

0.85 0.1 0.14 rg
{self.margin_x} {self.page_height - 28} 145 15 re f
1 1 1 rg
BT
/F2 8.0 Tf
{self.margin_x + 8} {self.page_height - 18} Td
(CLIENT PROCUREMENT GUIDE) Tj
ET
BT
/F1 8.5 Tf
0.85 0.9 0.98 rg
{self.margin_x + 155} {self.page_height - 18} Td
(PLATFORM REQUIREMENTS, PACKAGES & DELEGATION STEPS) Tj
ET

BT
/F2 17.0 Tf
1 1 1 rg
{self.margin_x} {self.page_height - 52} Td
(SWIZ PROTOCOL: GO-LIVE PROCUREMENT MANUAL) Tj
ET

BT
/F2 10.0 Tf
0.9 0.94 1.0 rg
{self.margin_x} {self.page_height - 70} Td
(Step-by-Step Instructions to Procure Services and Safely Share Keys Without Disclosing Passwords) Tj
ET

BT
/F1 8.0 Tf
0.72 0.78 0.88 rg
{self.margin_x} {self.page_height - 88} Td
(Target Blockchain: Polygon Mainnet (137)  |  Inbound Bridge Sources: Ethereum (1) & BSC (56)  |  Version: 2.0) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y = self.page_height - 132

    def add_item_card(self, item_num, platform_name, purpose, url, package_lines, steps_lines):
        # Calculate needed height
        title_h = 24
        purpose_lines = max(1, len(purpose) // 85 + 1)
        purpose_h = purpose_lines * 11.5 + 14
        pkg_h = len(package_lines) * 11.0 + 16
        steps_h = len(steps_lines) * 11.5 + 24
        card_h = title_h + purpose_h + pkg_h + steps_h + 12

        self.check_space(card_h + 8)
        y = self.cursor_y - card_h + 6

        # Draw card container
        s = f"""
q
1 1 1 rg
0.8 w
0.75 0.8 0.88 RG
{self.margin_x} {y} {self.content_width} {card_h} re B

0.07 0.11 0.20 rg
{self.margin_x} {y + card_h - title_h} {self.content_width} {title_h} re f

0.85 0.1 0.14 rg
{self.margin_x} {y + card_h - title_h} 55 {title_h} re f
1 1 1 rg
BT
/F2 9.0 Tf
{self.margin_x + 8} {y + card_h - 16} Td
(ITEM {item_num:02d}) Tj
ET

BT
/F2 10.0 Tf
1 1 1 rg
{self.margin_x + 65} {y + card_h - 16} Td
({self.escape_text(platform_name)}) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y = y + card_h - title_h - 8

        # 3. Purpose
        self.add_field_line("Purpose Required", purpose)

        # 4. URL
        self.add_field_line("Official Sign-up URL", url, font_val="F4", color_val=(0.08, 0.25, 0.65))

        # 5. Package Required (Visual Box)
        self.add_package_box("Package / Plan Required:", package_lines)

        # 6. Delegation Steps
        self.add_delegation_steps("Steps to Extract Key / Delegate Access (No Password Sharing Required):", steps_lines)

        self.cursor_y = y - 10

    def add_field_line(self, label, value, font_val="F1", color_val=(0.05, 0.07, 0.12)):
        self.check_space(15)
        clean_lbl = self.escape_text(label)
        clean_val = self.escape_text(value)
        s = f"""
q
0.35 0.4 0.5 rg
BT
/F2 7.8 Tf
{self.margin_x + 10} {self.cursor_y} Td
({clean_lbl}:) Tj
ET

{color_val[0]} {color_val[1]} {color_val[2]} rg
BT
/{font_val} 8.0 Tf
{self.margin_x + 115} {self.cursor_y} Td
({clean_val}) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y -= 12.5

    def add_package_box(self, title, lines):
        box_h = len(lines) * 11.0 + 16
        self.check_space(box_h + 8)
        y = self.cursor_y - box_h + 4
        s = f"""
q
0.95 0.97 1.0 rg
0.6 w
0.65 0.72 0.85 RG
{self.margin_x + 10} {y} {self.content_width - 20} {box_h} re B

0.1 0.18 0.35 rg
BT
/F2 7.6 Tf
{self.margin_x + 18} {y + box_h - 11} Td
({self.escape_text(title)}) Tj
ET
"""
        cur_y = y + box_h - 22
        for line in lines:
            clean_line = self.escape_text(line)
            s += f"""
0.05 0.08 0.15 rg
BT
/F4 7.4 Tf
{self.margin_x + 24} {cur_y} Td
({clean_line}) Tj
ET
"""
            cur_y -= 11.0
        s += "Q\n"
        self.current_page_stream.append(s)
        self.cursor_y = y - 6

    def add_delegation_steps(self, title, steps):
        self.check_space(len(steps) * 11.5 + 16)
        s = f"""
q
0.82 0.1 0.12 rg
BT
/F2 7.8 Tf
{self.margin_x + 10} {self.cursor_y} Td
({self.escape_text(title)}) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y -= 11.5

        for step in steps:
            self.check_space(11.5)
            clean_step = self.escape_text(step)
            s = f"""
q
0.82 0.1 0.12 rg
{self.margin_x + 14} {self.cursor_y + 2.5} 3 3 re f

0.05 0.07 0.12 rg
BT
/F1 7.8 Tf
{self.margin_x + 22} {self.cursor_y} Td
({clean_step}) Tj
ET
Q
"""
            self.current_page_stream.append(s)
            self.cursor_y -= 11.0

    def add_vspace(self, h):
        self.cursor_y -= h

    def build(self):
        if self.current_page_stream:
            self.end_page()

        total = len(self.pages)
        final_pages = []
        for idx, p in enumerate(self.pages):
            footer = self.draw_footer(idx + 1, total)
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

        for idx, content in enumerate(final_pages):
            page_obj_idx = 3 + idx * 2
            content_obj_idx = page_obj_idx + 1

            page_dict = f"""<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 {self.page_width:.2f} {self.page_height:.2f}]
/Contents {content_obj_idx} 0 R
/Resources <<
  /Font {fonts_dict}
>>
>>"""
            objects.append(page_dict)

            compressed = zlib.compress(content.encode("latin1", "replace"))
            stream_dict = f"""<<
/Length {len(compressed)}
/Filter /FlateDecode
>>
stream
"""
            objects.append((stream_dict, compressed))

        pdf_bytes = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        xref = []
        xref.append(0)

        for obj in objects:
            offset = len(pdf_bytes)
            xref.append(offset)
            obj_idx = len(xref) - 1
            if isinstance(obj, tuple):
                header, raw = obj
                pdf_bytes.extend(f"{obj_idx} 0 obj\n{header}".encode("latin1"))
                pdf_bytes.extend(raw)
                pdf_bytes.extend(b"\nendstream\nendobj\n")
            else:
                pdf_bytes.extend(f"{obj_idx} 0 obj\n{obj}\nendobj\n".encode("latin1"))

        xref_offset = len(pdf_bytes)
        pdf_bytes.extend(f"xref\n0 {len(xref)}\n0000000000 65535 f \n".encode("latin1"))
        for off in xref[1:]:
            pdf_bytes.extend(f"{off:010d} 00000 n \n".encode("latin1"))
        pdf_bytes.extend(f"trailer\n<< /Size {len(xref)} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("latin1"))

        os.makedirs(os.path.dirname(self.filename), exist_ok=True)
        with open(self.filename, "wb") as f:
            f.write(pdf_bytes)
        print(f"✅ Generated Procurement Guide PDF: {self.filename} ({len(pdf_bytes):,} bytes, {total} pages)")


def generate_manual():
    pdf = ProcurementDocPDF()

    # =============================================================
    # PAGE 1: HEADER & ITEMS 1 & 2
    # =============================================================
    pdf.start_page()
    pdf.add_header_banner()

    # ITEM 1: Cloud Server
    pdf.add_item_card(
        item_num=1,
        platform_name="DigitalOcean (or AWS Lightsail / Hetzner Cloud)",
        purpose="Host the 24/7 automated Bridge Relayer daemon, event database, and REST API.",
        url="https://www.digitalocean.com",
        package_lines=[
            "Tier: Basic Droplet  |  OS: Ubuntu 22.04 LTS x64",
            "Specs: 2 vCPU Cores, 4 GB RAM, 50 GB NVMe SSD, 3,000 GB Transfer",
            "Estimated Cost: ~$24.00 / month"
        ],
        steps_lines=[
            "Step 1: Log into DigitalOcean Dashboard -> Click 'Settings' in left sidebar -> Select 'Team'.",
            "Step 2: Click green 'Invite Members' button -> Enter developer email: [developer-email@domain.com].",
            "Step 3: Assign the role 'Member' (grants server management without access to your billing or credit card).",
            "Step 4: Click 'Send Invite' (Alternatively: Add our public SSH key in Settings -> Security -> SSH Keys)."
        ]
    )

    # ITEM 2: DNS & Wildcard SSL
    pdf.add_item_card(
        item_num=2,
        platform_name="Cloudflare (DNS & Automated Universal SSL)",
        purpose="Route app & api subdomains, provide DDoS protection, and issue free Wildcard SSL (*.domain.com).",
        url="https://dash.cloudflare.com/sign-up",
        package_lines=[
            "Plan: Free Plan ($0.00 / month)",
            "Features: Global Anycast DNS, Free Wildcard TLS/SSL, Unmetered DDoS Protection, Web WAF",
            "Estimated Cost: $0.00 (100% Free Tier)"
        ],
        steps_lines=[
            "Step 1: Log into Cloudflare Dashboard -> Click 'Manage Account' in left menu -> Click 'Members'.",
            "Step 2: Click 'Invite Members' -> Enter developer email: [developer-email@domain.com].",
            "Step 3: Under 'Scope', select 'Include specific domains' and pick your registered domain name.",
            "Step 4: Under 'Roles', select 'DNS Administrator' (allows adding CNAME & A records only) -> Send Invite."
        ]
    )
    pdf.end_page()

    # =============================================================
    # PAGE 2: ITEMS 3 & 4
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    # ITEM 3: Frontend Web3 Hosting
    pdf.add_item_card(
        item_num=3,
        platform_name="Vercel (Decentralized Frontend DApp Hosting)",
        purpose="Deploy and host the React/Vite Web3 user interface with global CDN, zero-downtime, and automatic SSL.",
        url="https://vercel.com/signup",
        package_lines=[
            "Plan: Hobby Plan (Free) or Pro Plan ($20 / month)",
            "Features: Global Edge CDN, Custom Domain Binding, Automated Git Deployments, DDoS Defense",
            "Estimated Cost: $0.00 (Free Hobby Plan) or $20.00 / month (Pro Plan)"
        ],
        steps_lines=[
            "Option A (Recommended): Grant developer GitHub account access to the front-end repository (Vercel builds automatically).",
            "Option B (Vercel Team): Log into Vercel -> Go to Team Settings -> 'Members' -> Click 'Invite'.",
            "Step 2: Enter developer email: [developer-email@domain.com] with role 'Developer' -> Click 'Invite'."
        ]
    )

    # ITEM 4: RPC Node Provider
    pdf.add_item_card(
        item_num=4,
        platform_name="Alchemy (Dedicated Blockchain RPC Node Provider)",
        purpose="Provide high-speed dedicated RPC connection to Polygon, Ethereum, and BSC for indexing and transactions.",
        url="https://www.alchemy.com",
        package_lines=[
            "Plan: Starter (Free) or Growth Plan ($49 / month)",
            "Features: 300M Compute Units / mo, Dedicated Polygon & Ethereum Mainnet HTTPS + WebSocket (WSS)",
            "Estimated Cost: $0.00 to start (Upgrade to $49/mo Growth tier during public launch)"
        ],
        steps_lines=[
            "Step 1: Log into Alchemy Dashboard -> Click 'Apps' in left sidebar -> Click 'Create new app'.",
            "Step 2: Set Name: 'Swiz Mainnet', Chain: 'Polygon POS', Network: 'Polygon Mainnet' -> Click 'Create App'.",
            "Step 3: In the app overview, click the blue 'API Key' button in the top right corner.",
            "Step 4: Copy the HTTPS URL and WebSockets (WSS) URL -> Send only these text URLs to the developer."
        ]
    )
    pdf.end_page()

    # =============================================================
    # PAGE 3: ITEMS 5 & 6
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    # ITEM 5: Reown AppKit / WalletConnect
    pdf.add_item_card(
        item_num=5,
        platform_name="Reown Cloud (formerly WalletConnect AppKit)",
        purpose="Enable Web3 modal connecting 350+ mobile and desktop wallets (MetaMask, Trust, Coinbase, Phantom, etc.).",
        url="https://cloud.reown.com",
        package_lines=[
            "Plan: Free Developer Tier ($0.00 / month)",
            "Features: Multi-Chain WalletConnect v2 Protocol, QR Modal, Analytics, Domain Whitelisting",
            "Estimated Cost: $0.00 (100% Free)"
        ],
        steps_lines=[
            "Step 1: Log into cloud.reown.com -> Click 'Create Project' in the top right.",
            "Step 2: Name: 'Swiz Protocol', Type: 'App', Category: 'DeFi' -> Click 'Create'.",
            "Step 3: Go to Settings -> 'Allowed Domains' -> Enter your live domains (e.g. app.domain.com and domain.com).",
            "Step 4: Back in Project Overview, copy the 32-character 'Project ID' -> Send only this Project ID string."
        ]
    )

    # ITEM 6: Block Explorer Verification
    pdf.add_item_card(
        item_num=6,
        platform_name="Polygonscan & Etherscan (Explorer Verification APIs)",
        purpose="Publish and verify 100% open-source Solidity code with green checkmarks on block explorers.",
        url="https://polygonscan.com/register (and https://etherscan.io/register)",
        package_lines=[
            "Plan: Free Developer API Key ($0.00 / month)",
            "Features: 5 API calls / second, automated compiler verification, public contract certification",
            "Estimated Cost: $0.00 (100% Free)"
        ],
        steps_lines=[
            "Step 1: Log into Polygonscan -> Click your username in top right corner -> Click 'API-Keys'.",
            "Step 2: Click '+ Add' to generate a new key -> Label it: 'Swiz Production Deploy'.",
            "Step 3: Copy the 32-character API Key Token -> Send this API Key Token to the developer.",
            "Step 4: Repeat the same on Etherscan.io and BscScan.com to generate keys for source bridge adapters."
        ]
    )
    pdf.end_page()

    # =============================================================
    # PAGE 4: ITEMS 7 & 8 + CHECKLIST SUMMARY
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    # ITEM 7: Gas Tokens
    pdf.add_item_card(
        item_num=7,
        platform_name="Centralized Exchange (Binance, Coinbase, Kraken, or DEX)",
        purpose="Acquire native blockchain gas tokens to deploy contracts and fund the automated bridge relayer bot.",
        url="https://www.binance.com (or your existing crypto exchange)",
        package_lines=[
            "Polygon Mainnet: ~8 to 15 POL total (approx. $3.50 - $5.00 USD)",
            "  - Deployer Wallet: ~3 to 5 POL (deploys all contracts & role bonds)",
            "  - Bridge Relayer Bot: ~5 to 10 POL (covers 1,500+ bridge transactions)",
            "Ethereum Mainnet: ~0.03 to 0.05 ETH  |  BNB Smart Chain: ~0.08 to 0.10 BNB"
        ],
        steps_lines=[
            "Step 1: Log into your crypto exchange account -> Navigate to 'Spot Wallet' -> Click 'Withdraw'.",
            "Step 2: Select POL -> Choose native 'Polygon POS network' (Important: do NOT select Ethereum ERC-20).",
            "Step 3: Enter the Deployer address provided by the engineering team -> Withdraw 5 POL.",
            "Step 4: Repeat for Relayer Bot address (10 POL), Ethereum Deployer (0.05 ETH), and BSC Deployer (0.1 BNB)."
        ]
    )

    # ITEM 8: Multi-Sig Governance
    pdf.add_item_card(
        item_num=8,
        platform_name="Multi-Signature Governance Vault (Safe Protocol)",
        purpose="Institutional cold custody for 1M SZ genesis inventory, USDT revenues, and admin recovery controls.",
        url="https://app.safe.global",
        package_lines=[
            "Vault Architecture: Decentralized Multi-Sig Smart Contract (Zero Software Cost)",
            "Network: Polygon POS Mainnet (Chain ID: 137)",
            "Signer Configuration: 2-of-3 threshold among trusted executives recommended",
            "Estimated Cost: Free ($0 software cost, ~0.05 POL on-chain deployment fee)"
        ],
        steps_lines=[
            "Step 1: Open https://app.safe.global with your hardware wallet or MetaMask connected.",
            "Step 2: Click 'Create Account' -> Select network: 'Polygon Mainnet' -> Name: 'Swiz Admin Vault'.",
            "Step 3: Add the wallet addresses of your executive signers -> Set threshold to '2-of-3'.",
            "Step 4: Confirm creation -> Copy the resulting public 0x address -> Repeat for 'Swiz Treasury Vault'.",
            "Step 5: Share ONLY the two public 0x addresses with the development team (Zero private keys shared)."
        ]
    )

    pdf.end_page()
    pdf.build()

if __name__ == "__main__":
    generate_manual()
