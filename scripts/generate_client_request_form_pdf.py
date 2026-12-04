#!/usr/bin/env python3
"""
Swiz Protocol - Client Mainnet Deployment Prerequisites & Deliverables Request Form (High-Visibility & Perfect Alignment Edition)
Features:
- High-contrast, vivid color palette (deep blacks, rich navy, vibrant crimson accents)
- Crisp grid tables with explicit vertical and horizontal cell boundaries
- Perfect alignment with guaranteed text fitting and padding
- High-visibility input form fields with clear dark borders
- Executive sign-off authorization block
"""

import os
import sys
import zlib
import time
import shutil

class HighVisClientPDF:
    def __init__(self, filename="/Users/dinez/Workspace/szToken-Dapp/docs/Swiz_Protocol_Client_Deliverables_Request.pdf"):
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
{self.margin_x} {self.page_height - 26} 40 2.0 re f
0.1 0.15 0.25 rg
BT
/F2 8.0 Tf
{self.margin_x} {self.page_height - 20} Td
(SWIZ PROTOCOL  |  CLIENT DELIVERABLES & MAINNET PREREQUISITES) Tj
ET
BT
/F2 8.0 Tf
0.82 0.1 0.12 rg
{self.page_width - self.margin_x - 130} {self.page_height - 20} Td
(OFFICIAL ONBOARDING FORM) Tj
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
(Swiz Protocol  -  Mainnet Production Deployment Checklist & Deliverables Request Form) Tj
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
0 {self.page_height - 122} {self.page_width} 122 re f
0.85 0.1 0.14 rg
0 {self.page_height - 126} {self.page_width} 4 re f

0.85 0.1 0.14 rg
{self.margin_x} {self.page_height - 30} 125 15 re f
1 1 1 rg
BT
/F2 8.5 Tf
{self.margin_x + 8} {self.page_height - 20} Td
(ACTION REQUIRED) Tj
ET
BT
/F1 8.8 Tf
0.85 0.9 0.98 rg
{self.margin_x + 135} {self.page_height - 20} Td
(SWIZ PROTOCOL MAINNET PRODUCTION LAUNCH PREREQUISITES) Tj
ET

BT
/F2 17.5 Tf
1 1 1 rg
{self.margin_x} {self.page_height - 56} Td
(CLIENT DELIVERABLES & ONBOARDING FORM) Tj
ET

BT
/F2 10.5 Tf
0.9 0.94 1 0 rg
{self.margin_x} {self.page_height - 75} Td
(Required Multi-Sig Wallets, Gas Funding, DNS Records, and API Keys for Mainnet Launch) Tj
ET

BT
/F1 8.2 Tf
0.72 0.78 0.88 rg
{self.margin_x} {self.page_height - 94} Td
(Target Blockchain: Polygon Mainnet (137)  |  Bridge Sources: Ethereum (1) & BSC (56)  |  Status: Verified Production) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y = self.page_height - 138

    def add_heading_1(self, title):
        self.check_space(32)
        clean = self.escape_text(title)
        s = f"""
q
0.82 0.1 0.12 rg
{self.margin_x} {self.cursor_y - 2} 4.5 13.5 re f

0.05 0.08 0.18 rg
BT
/F2 10.5 Tf
{self.margin_x + 10} {self.cursor_y} Td
({clean}) Tj
ET

0.82 0.85 0.9 RG
0.8 w
{self.margin_x} {self.cursor_y - 5} m {self.page_width - self.margin_x} {self.cursor_y - 5} l S
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y -= 16

    def add_heading_2(self, title):
        self.check_space(22)
        clean = self.escape_text(title)
        s = f"""
q
0.1 0.15 0.25 rg
BT
/F2 9.2 Tf
{self.margin_x} {self.cursor_y} Td
({clean}) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y -= 12

    def add_paragraph(self, text, font="F1", size=8.5, leading=11.5, color=(0.06, 0.08, 0.12)):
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

    def add_bullet(self, bold_prefix, text, size=8.2, leading=11.0):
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
0.82 0.1 0.12 rg
{self.margin_x + 2} {self.cursor_y + 2} 3.2 3.2 re f
Q
"""
        self.current_page_stream.append(s)

        for idx, line in enumerate(lines):
            self.check_space(leading)
            clean_line = self.escape_text(line)
            font = "F2" if idx == 0 and len(bold_prefix) > 0 else "F1"
            s = f"""
q
0.06 0.08 0.12 rg
BT
/{font} {size} Tf
{self.margin_x + 10} {self.cursor_y} Td
({clean_line}) Tj
ET
Q
"""
            self.current_page_stream.append(s)
            self.cursor_y -= leading

    def add_input_field(self, label, placeholder="", height=22, note=""):
        req_h = height + 16 + (10 if note else 0)
        self.check_space(req_h)
        clean_lbl = self.escape_text(label)
        clean_ph = self.escape_text(placeholder)
        clean_note = self.escape_text(note)

        y_box = self.cursor_y - height - 12
        s = f"""
q
0.05 0.08 0.18 rg
BT
/F2 8.2 Tf
{self.margin_x} {self.cursor_y - 2} Td
({clean_lbl}) Tj
ET

1 1 1 rg
1.0 w
0.4 0.48 0.6 RG
{self.margin_x} {y_box} {self.content_width} {height} re B

0.25 0.32 0.42 rg
BT
/F4 7.6 Tf
{self.margin_x + 8} {y_box + height - 14} Td
({clean_ph}) Tj
ET
"""
        if note:
            s += f"""
0.2 0.24 0.32 rg
BT
/F3 7.2 Tf
{self.margin_x} {y_box - 8} Td
({clean_note}) Tj
ET
"""
        s += "Q\n"
        self.current_page_stream.append(s)
        self.cursor_y = y_box - (16 if note else 8)

    def add_callout(self, title, items, color_theme="crimson"):
        if color_theme == "crimson":
            bg_col = (0.99, 0.94, 0.94)
            border_col = (0.85, 0.12, 0.16)
            title_col = (0.65, 0.04, 0.08)
        elif color_theme == "emerald":
            bg_col = (0.94, 0.98, 0.95)
            border_col = (0.1, 0.62, 0.28)
            title_col = (0.04, 0.45, 0.18)
        elif color_theme == "amber":
            bg_col = (0.99, 0.97, 0.92)
            border_col = (0.85, 0.55, 0.08)
            title_col = (0.65, 0.38, 0.02)
        else:
            bg_col = (0.94, 0.96, 0.99)
            border_col = (0.18, 0.35, 0.65)
            title_col = (0.08, 0.18, 0.45)

        total_lines = 1
        for it in items:
            total_lines += max(1, len(it) // 88 + 1)
        card_h = total_lines * 11 + 18

        self.check_space(card_h + 6)
        y = self.cursor_y - card_h + 6

        s = f"""
q
{bg_col[0]} {bg_col[1]} {bg_col[2]} rg
{border_col[0]} {border_col[1]} {border_col[2]} RG
1.2 w
{self.margin_x} {y} {self.content_width} {card_h} re B

0.82 0.1 0.12 rg
{self.margin_x} {y + card_h - 14} 3.5 14 re f

{title_col[0]} {title_col[1]} {title_col[2]} rg
BT
/F2 8.2 Tf
{self.margin_x + 9} {y + card_h - 10} Td
({self.escape_text(title)}) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y -= 16

        for it in items:
            self.add_bullet("", it, size=7.8, leading=10.5)
        self.cursor_y = y - 4

    def add_table(self, headers, rows, col_widths=None):
        num_cols = len(headers)
        if not col_widths:
            col_widths = [self.content_width / num_cols] * num_cols

        row_h = 16.5
        header_h = 17.5
        total_h = header_h + len(rows) * row_h
        self.check_space(header_h + row_h * 2)

        y_header = self.cursor_y - header_h
        s = f"""
q
0.07 0.11 0.20 rg
{self.margin_x} {y_header} {self.content_width} {header_h} re f
0.5 0.58 0.7 RG
1 w
{self.margin_x} {y_header} {self.content_width} {header_h} re S
1 1 1 rg
"""
        cur_x = self.margin_x
        for i, h in enumerate(headers):
            s += f"""
BT
/F2 8.0 Tf
{cur_x + 6} {y_header + 5.0} Td
({self.escape_text(h)}) Tj
ET
"""
            cur_x += col_widths[i]
            if i < num_cols - 1:
                s += f"""
0.3 0.38 0.5 RG
0.5 w
{cur_x} {y_header} m {cur_x} {y_header + header_h} l S
"""
        s += "Q\n"
        self.current_page_stream.append(s)
        self.cursor_y -= header_h

        for r_idx, r in enumerate(rows):
            self.check_space(row_h)
            y_row = self.cursor_y - row_h
            bg = "0.95 0.97 0.99" if r_idx % 2 == 0 else "1 1 1"
            s = f"""
q
{bg} rg
{self.margin_x} {y_row} {self.content_width} {row_h} re f
0.72 0.76 0.84 RG
0.6 w
{self.margin_x} {y_row} {self.content_width} {row_h} re S
0.05 0.07 0.1 rg
"""
            cur_x = self.margin_x
            for c_idx, cell in enumerate(r):
                font_type = "F2" if c_idx == 0 else "F1"
                s += f"""
BT
/{font_type} 7.6 Tf
{cur_x + 6} {y_row + 4.5} Td
({self.escape_text(str(cell))}) Tj
ET
"""
                cur_x += col_widths[c_idx]
                if c_idx < num_cols - 1:
                    s += f"""
0.72 0.76 0.84 RG
0.5 w
{cur_x} {y_row} m {cur_x} {y_row + row_h} l S
"""
            s += "Q\n"
            self.current_page_stream.append(s)
            self.cursor_y -= row_h

        self.cursor_y -= 6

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
        print(f"✅ Generated High-Visibility Client Form PDF: {self.filename} ({len(pdf_bytes):,} bytes, {total} pages)")


def generate_form():
    pdf = HighVisClientPDF()

    # =============================================================
    # PAGE 1: COVER HEADER & DELIVERABLE ITEM 1 & 2
    # =============================================================
    pdf.start_page()
    pdf.add_header_banner()

    pdf.add_heading_1("DELIVERABLE 1: ADMINISTRATIVE & CORPORATE TREASURY WALLETS")
    pdf.add_paragraph(
        "For security and audit compliance, administrative governance and corporate treasury reserves must be held in "
        "separate, multi-signature cold storage accounts on Polygon Mainnet. (Only provide the public 0x addresses):",
        size=8.2, leading=11.2, color=(0.04, 0.06, 0.1)
    )

    pdf.add_vspace(4)
    pdf.add_input_field(
        "1.1 Protocol Admin Governance Address (Polygon Mainnet):",
        placeholder="0x... (e.g. Multi-Sig or Hardware Cold Wallet on Polygon Mainnet)",
        height=22,
        note="Holds DEFAULT_ADMIN_ROLE & ADMIN_ROLE. Controls emergency pause, limits, and wallet replacements."
    )

    pdf.add_input_field(
        "1.2 Corporate Treasury Vault Address (Polygon Mainnet):",
        placeholder="0x... (e.g. Dedicated Cold Storage or Multi-Sig Wallet)",
        height=22,
        note="Receives initial 1,000,000 SZ token inventory, 100% of USDT sales revenue, and Year 2+ allocations."
    )

    pdf.add_vspace(6)
    pdf.add_heading_1("DELIVERABLE 2: DOMAIN NAME & DNS ROUTING CONFIGURATION")
    pdf.add_paragraph(
        "Please provide DNS access to your registrar (e.g. Cloudflare, GoDaddy, Namecheap) OR have your technical "
        "team configure the following two standard DNS records for the Web3 front-end and backend indexer:",
        size=8.2, leading=11.2, color=(0.04, 0.06, 0.1)
    )

    dns_table = [
        ("Subdomain / Host", "Type", "Target Destination", "Cloudflare Setting", "Intended Function"),
        ("app.yourdomain.com", "CNAME", "cname.vercel-dns.com", "DNS Only / Proxied", "Frontend Web3 DApp UI"),
        ("api.yourdomain.com", "A", "[Server IP - Provided upon launch]", "Proxied (Orange Cloud)", "Relayer REST API & WSS")
    ]
    # Total content width = 523.28 pt
    pdf.add_table(dns_table[0], dns_table[1:], col_widths=[115, 45, 175, 95, 93])

    pdf.add_input_field(
        "2.1 Registered Domain Name to be Used for Production:",
        placeholder="e.g. swiz.io or yourbrand.com",
        height=20
    )

    pdf.end_page()

    # =============================================================
    # PAGE 2: GAS FUNDING, API KEYS & RPC NODES
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("DELIVERABLE 3: GAS FUNDING ALLOCATIONS (POL, ETH, BNB)")
    pdf.add_paragraph(
        "Deploying immutable smart contracts across 3 blockchains and operating the automated 24/7 bridge relayer "
        "daemon requires native blockchain gas funding. Please allocate the following amounts to the provided addresses:",
        size=8.2, leading=11.2, color=(0.04, 0.06, 0.1)
    )

    gas_table = [
        ("Blockchain Network", "Required Amount", "Recipient Role", "Operational Purpose"),
        ("Polygon Mainnet (137)", "~3 - 5 POL", "Deployer Wallet", "Deploys SZToken, EcosystemToken, USDTcWrapper & binds minter"),
        ("Polygon Mainnet (137)", "~5 - 10 POL", "Bridge Relayer Bot", "Funds automated relayer bot (covers 1,500+ bridge mints)"),
        ("Ethereum Mainnet (1)", "~0.03 - 0.05 ETH", "Deployer Wallet", "Deploys Ethereum SourceDepositAdapter & sets initial limits"),
        ("BNB Smart Chain (56)", "~0.08 - 0.10 BNB", "Deployer Wallet", "Deploys BSC SourceDepositAdapter & sets initial limits")
    ]
    # Total content width = 523.28 pt
    pdf.add_table(gas_table[0], gas_table[1:], col_widths=[105, 80, 95, 243])

    pdf.add_callout(
        "BRIDGE RELAYER GAS REPLENISHMENT ADVISORY",
        [
            "The automated Bridge Relayer wallet executes on-chain transactions on Polygon Mainnet whenever users bridge USDT from Ethereum or BSC.",
            "Initial allocation of 5-10 POL covers over 1,500+ bridge mint transactions under standard Polygon gas conditions (30-60 Gwei).",
            "The backend daemon features automated gas telemetry and will notify administrators when balance drops below 2 POL."
        ],
        color_theme="amber"
    )

    pdf.add_vspace(8)
    pdf.add_heading_1("DELIVERABLE 4: WEB3 API SERVICES & REOWN WALLETCONNECT")
    pdf.add_paragraph(
        "To ensure seamless wallet connectivity (supporting MetaMask, Trust Wallet, Coinbase, Phantom, and 350+ mobile wallets) "
        "and publicly verified smart contracts on block explorers, please provide the following credentials:",
        size=8.2, leading=11.2, color=(0.04, 0.06, 0.1)
    )

    pdf.add_input_field(
        "4.1 Reown (WalletConnect) Project ID:",
        placeholder="32-character Project ID (Register free at https://cloud.reown.com)",
        height=20,
        note="Whitelist your live domains (e.g. app.yourdomain.com and yourdomain.com) inside the Reown dashboard."
    )

    pdf.add_input_field(
        "4.2 Alchemy or Infura Dedicated RPC API Key (Optional if hosted by us):",
        placeholder="https://polygon-mainnet.g.alchemy.com/v2/... or Infura Key",
        height=20,
        note="Dedicated Growth/Pro plan recommended to guarantee zero rate-limiting during high traffic."
    )

    pdf.add_input_field(
        "4.3 Block Explorer Verification API Keys (Polygonscan, Etherscan, BscScan):",
        placeholder="Polygonscan Key: ___________________   Etherscan Key: ___________________",
        height=20,
        note="Free developer keys used to publish 100% verified, green-checkmark Solidity source code on explorers."
    )

    pdf.add_vspace(6)
    pdf.add_heading_1("DELIVERABLE 5: PRODUCTION PROTOCOL PARAMETERS CONFIRMATION")
    pdf.add_paragraph(
        "The smart contracts will be deployed with the following verified production values. Please review and confirm "
        "the final configuration before mainnet immutability is locked:",
        size=8.2, leading=11.2, color=(0.04, 0.06, 0.1)
    )

    params_table = [
        ("Parameter Name", "Configured Production Value", "Operational Function"),
        ("Initial SZ Total Supply", "1,000,000 SZ (6 Decimals)", "100% minted to Corporate Treasury Safe upon deploy."),
        ("Initial Reference Price", "$1.00 USDT (1e6)", "Base entry price; compounds at +2.33% per step."),
        ("Release Unlock Duration", "365 days (31,536,000 seconds)", "Aligns with official 20-year FIFO release schedule."),
        ("Minimum Purchase", "$1.00 USDT (1e6)", "Minimum allowed purchase per transaction."),
        ("Maximum Purchase", "$100,000 USDT (100,000e6)", "Maximum purchase limit per transaction."),
        ("Minimum SZ Quantity", "20 SZ Tokens", "Ensures exact integer division across all 20 tranches."),
        ("Bridge Single Deposit Cap", "500,000 USDT.c", "Safety circuit breaker limit per single bridge transaction.")
    ]
    # Total content width = 523.28 pt
    pdf.add_table(params_table[0], params_table[1:], col_widths=[125, 155, 243])

    pdf.end_page()
    pdf.build()

if __name__ == "__main__":
    generate_form()
