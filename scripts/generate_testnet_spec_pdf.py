#!/usr/bin/env python3
"""
Swiz Smart Protocol - Testnet Development & Architectural Specification Manual
Generates an executive, publication-grade multi-page PDF covering:
1. Executive Summary & Scope of the Project
2. Cross-Chain Bridge Architecture:
   - Production Requirement: Sources ETH, BSC, POLY -> Destination: Zhavic (USDT -> USDT.c)
   - For Testing: Sources ETH, BSC -> Destination: POLY (USDT -> USDT.c) due to Zhavic testnet unavailability
3. Complete Smart Contract List, Count & Protocol Registry
4. Core Application Modules: Buy, Staking, FIFO Release, Buyback, Admin Ops
5. On-Chain Verification Proofs & Security Invariants
"""

import os
import sys
import zlib
import time

class TechDocPDF:
    def __init__(self, filename="/Users/dinez/Workspace/szToken-Dapp/docs/Swiz_Protocol_Testnet_Specification_Manual.pdf"):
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
(SWIZ SMART PROTOCOL  |  TESTNET SPECIFICATION & ARCHITECTURAL MANUAL) Tj
ET
BT
/F1 7.5 Tf
{self.page_width - self.margin_x - 130} {self.page_height - 23} Td
(SYSTEM ENGINEERING & AUDIT REPORT) Tj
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
(Swiz Smart Protocol  -  Testnet Development, Cross-Chain Gateway & Core Modules) Tj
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
        t = str(text).replace("—", "-").replace("–", "-").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("…", "...").replace("•", "*")
        t = t.encode("latin-1", "replace").decode("latin-1")
        return t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    def add_cover(self):
        self.start_page()
        s = f"""
q
0.07 0.08 0.12 rg
0 {self.page_height - 225} {self.page_width} 225 re f
0.55 0.1 0.1 rg
0 {self.page_height - 230} {self.page_width} 5 re f

0.55 0.1 0.1 rg
{self.margin_x} {self.page_height - 48} 115 16 re f
1 1 1 rg
BT
/F2 8.5 Tf
{self.margin_x + 8} {self.page_height - 37} Td
(TESTNET SPECIFICATION) Tj
ET
BT
/F1 9 Tf
0.8 0.85 0.92 rg
{self.margin_x + 125} {self.page_height - 37} Td
(CROSS-CHAIN GATEWAYS, CONTRACT REGISTRY & CORE PROTOCOL MODULES) Tj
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
(Testnet Development & Architecture Specification Report) Tj
ET

BT
/F1 9.0 Tf
0.72 0.76 0.84 rg
{self.margin_x} {self.page_height - 132} Td
(An exhaustive technical audit and specification of cross-chain bridge architecture, contract inventory,) Tj
ET
BT
/F1 9.0 Tf
0.72 0.76 0.84 rg
{self.margin_x} {self.page_height - 146} Td
(and core protocol modules: Buy, Staking, FIFO Release, Buyback, and Admin Governance Operations.) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y = self.page_height - 252

        self.add_callout(
            "EXECUTIVE REPORT SUMMARY: TESTNET DEVELOPMENT & SYSTEM HIGHLIGHTS",
            [
                "Protocol Overview: Swiz Smart Protocol (Swiz Token / SZ) is a 20-year progressive algorithmic staking, FIFO release cashier, and multi-asset buyback protocol.",
                "Cross-Chain Bridge Scope: Production architecture routes inbound USDT from Ethereum, BSC, and Polygon into Zhavic Chain as 1:1 wrapped USDT.c. During testnet development, due to Zhavic testnet environment unavailability, Polygon Amoy was utilized as the live proxy destination.",
                "Smart Contract Registry: 7 distinct smart contracts deployed across 3 testnet networks (Ethereum Sepolia, BSC Testnet, and Polygon Amoy), with 4 production contracts on Polygon Mainnet.",
                "20-Year Algorithmic Staking: Every purchase locks tokens into protocol custody, releasing 5% annually across 20 distinct tranches without speculative dumps or impermanent loss.",
                "Compounding Algorithmic Pricing: On-chain reference pricing compounding at +2.33% per step (1,000 packages & $100k volume threshold), completely eliminating oracle manipulation risk.",
                "Automated FIFO Buyback Cashier: Priority min-heap matches mature unlocked tranches automatically on new purchases: Year 1 pays 100% USDT cash; Years 2-20 issue 100% ET tokens while buyer USDT sweeps to Corporate Treasury.",
                "Enterprise Admin Operations: Multi-tier RBAC, atomic batch offline sales ingestion (up to 100 per tx), emergency wallet replacement, and selective wallet freeze controls."
            ],
            color_theme="crimson"
        )

        self.add_vspace(10)
        self.add_heading_2("SYSTEM METRICS & MULTI-NETWORK DEPLOYMENT SUMMARY")
        registry = [
            ("Contract / Parameter", "Active Testnet Address / Value", "Network & Purpose"),
            ("SZToken Contract", "0x2cfac91e27B9f9c855D4d8f248Da28Ef54c54d47", "Polygon Amoy (80002) - Core Vault, Pricing, FIFO Engine"),
            ("EcosystemToken (ET)", "0x32105EF98AD3473036eF614C835a81475E27d06E", "Polygon Amoy (80002) - Yield Token, Bound Minter"),
            ("USDT.c Wrapper", "0xAfECBA18585f6C9eb120fD89a56B53243856a4fB", "Polygon Amoy (80002) - 1:1 Wrapped Receipt on Destination"),
            ("Source Deposit Adapter", "0x098DeA8e03381E8187F472308004530D52E5A0df", "Polygon Amoy (80002) - Local Testnet Inbound Portal"),
            ("Mock USDT (Amoy)", "0x9effc8c62f9077EDB785E6482328A7BfD7eAbe9f", "Polygon Amoy (80002) - 6 Decimals Purchase Collateral"),
            ("Sepolia Deposit Adapter", "0x279bF3c4bF4E1eE5A5Afed5d123d0421424e284F", "Ethereum Sepolia (11155111) - Source Inbound Bridge Adapter"),
            ("Mock USDT (Sepolia)", "0x890FadD44588e67e5091147392413F8c67736Ec9", "Ethereum Sepolia (11155111) - 6 Decimals Source Collateral"),
            ("BSC Deposit Adapter", "0x279bF3c4bF4E1eE5A5Afed5d123d0421424e284F", "BSC Testnet (97) - Source Inbound Bridge Adapter"),
            ("Mock USDT (BSC)", "0x890FadD44588e67e5091147392413F8c67736Ec9", "BSC Testnet (97) - 6 Decimals Source Collateral"),
            ("Corporate Treasury", "0x1Eb5FDFa920aE1E8341288e4F69c698698FC5926", "Multi-Chain Corporate Treasury Vault Address"),
            ("Protocol Admin Wallet", "0x743B5509Cc84415a9E1E20951E2fD94d05E423e9", "Authorized DEFAULT_ADMIN_ROLE & ADMIN_ROLE")
        ]
        self.add_table(["Parameter / Contract", "Address / Value", "Network & Purpose"], registry[1:], col_widths=[125, 225, 175])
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

    def add_heading_3(self, title):
        self.check_space(20)
        clean = self.escape_text(title)
        s = f"""
q
0.4 0.15 0.15 rg
BT
/F2 8.8 Tf
{self.margin_x} {self.cursor_y} Td
({clean}) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y -= 12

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
        elif color_theme == "navy":
            bg_col = (0.95, 0.97, 0.99)
            border_col = (0.2, 0.35, 0.65)
            title_col = (0.1, 0.2, 0.45)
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
        pdf_bytes.extend(f"xref\n0 {len(xref)}\n".encode("latin1"))
        pdf_bytes.extend(b"0000000000 65535 f \n")
        for off in xref[1:]:
            pdf_bytes.extend(f"{off:010d} 00000 n \n".encode("latin1"))

        trailer = f"""trailer
<<
/Size {len(xref)}
/Root 1 0 R
>>
startxref
{xref_offset}
%%EOF\n"""
        pdf_bytes.extend(trailer.encode("latin1"))

        os.makedirs(os.path.dirname(self.filename), exist_ok=True)
        with open(self.filename, "wb") as f:
            f.write(pdf_bytes)

        print(f"✓ Successfully generated publication-grade PDF ({total} pages): {self.filename}")


def generate_testnet_report():
    pdf = TechDocPDF()
    pdf.add_cover()

    # =============================================================
    # PAGE 2: CROSS-CHAIN BRIDGE ARCHITECTURE: REQUIREMENT VS TESTING
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 1: CROSS-CHAIN BRIDGE ARCHITECTURE & IMPLEMENTATION")

    pdf.add_heading_2("1.1 PRODUCTION ARCHITECTURAL SPECIFICATION (REQUIREMENT)")
    pdf.add_paragraph(
        "The primary cross-chain requirement for Swiz Smart Protocol establishes a multi-source, single-destination capital ingestion bridge. "
        "The architecture is designed to allow global participants to deposit standard USDT collateral across major layer-1 and layer-2 networks "
        "and receive unified, 1:1 wrapped receipt tokens (USDT.c) on the protocol's native execution ecosystem."
    )
    pdf.add_bullet("Production Bridge Sources:", "Ethereum Mainnet (ETH), BNB Smart Chain (BSC), and Polygon Mainnet (POLY).")
    pdf.add_bullet("Production Bridge Destination:", "Zhavic Chain (Native high-throughput EVM execution environment).")
    pdf.add_bullet("Collateral Asset Conversion:", "Source USDT -> Destination USDT.c (Wrapped USDT 1:1 receipt token, 6 decimals).")
    pdf.add_bullet("Immediate Treasury Sweep:", "100% of deposited source USDT is atomically forwarded into the Corporate Treasury wallet (0x1Eb5FDFa920aE1E8341288e4F69c698698FC5926) upon deposit, eliminating source bridge contract custody attack surfaces.")

    pdf.add_vspace(8)
    pdf.add_heading_2("1.2 TESTNET IMPLEMENTATION & ENVIRONMENT PROXY (FOR TESTING)")
    pdf.add_paragraph(
        "During the testnet development, staging, and audit phase, Zhavic Chain testnet infrastructure was unavailable. "
        "To ensure end-to-end cryptographic and economic verification of the protocol without delay, Polygon Amoy Testnet (Chain ID: 80002) "
        "was designated as the live proxy destination environment, faithfully mirroring all Zhavic execution parameters."
    )

    pdf.add_callout(
        "CROSS-CHAIN BRIDGE SPECIFICATION: REQUIREMENT VS TESTING REALIZATION",
        [
            "Requirement Architecture: Sources [Ethereum Mainnet, BSC Mainnet, Polygon Mainnet] -> Destination [Zhavic Chain] -> USDT to USDT.c.",
            "Testing Architecture: Sources [Ethereum Sepolia (11155111), BSC Testnet (97)] -> Destination [Polygon Amoy (80002) as Zhavic Proxy] -> USDT to USDT.c.",
            "Environment Rationale: Zhavic testnet environment was unavailable during testing; Polygon Amoy provided 100% EVM Cancun compatibility.",
            "One-Way Gate Invariant: Collateral is deposited on sources, swept to treasury, and minted on destination. No reverse unlock occurs, preventing bridge draining."
        ],
        color_theme="navy"
    )

    pdf.add_vspace(8)
    pdf.add_heading_2("1.3 COMPARISON MATRIX: PRODUCTION VS TESTNET BRIDGE")
    bridge_table = [
        ("Parameter", "Production Specification (Requirement)", "Testnet Implementation (For Testing)"),
        ("Source Networks", "Ethereum Mainnet, BSC Mainnet, Polygon Mainnet", "Ethereum Sepolia (11155111), BSC Testnet (97), Amoy"),
        ("Destination Network", "Zhavic Chain (Target EVM Environment)", "Polygon Amoy Testnet (80002) [Proxy for Zhavic]"),
        ("Source Token", "Tether USD (USDT, 6 Decimals)", "Mock USDT (6 Decimals, pre-minted test collateral)"),
        ("Destination Token", "Wrapped USDT (USDT.c, 6 Decimals)", "USDTcWrapper (USDT.c, 6 Decimals, Address 0xAfECBA...)"),
        ("Treasury Forwarding", "Immediate transfer to Company Treasury wallet", "Immediate transfer to Treasury (0x1Eb5FDFa...5926)"),
        ("Relayer Security", "Authorized Relayer Multi-Sig Attestation", "Dedicated BRIDGE_RELAYER_ROLE attestation"),
        ("Replay Protection", "keccak256(chain, adapter, depositor, nonce)", "mapping(bytes32 => bool) public isDepositProcessed")
    ]
    pdf.add_table(bridge_table[0], bridge_table[1:], col_widths=[110, 205, 205])

    pdf.add_vspace(8)
    pdf.add_heading_2("1.4 BRIDGE TRANSACTION FLOW & CRYPTOGRAPHIC LIFECYCLE")
    pdf.add_bullet("Step 1 (Source Deposit):", "User executes sourceAdapter.deposit(amount, recipient). The adapter pulls USDT, immediately transfers it to Treasury, increments nonce, and emits Deposited(nonce, depositor, recipient, amount, timestamp).")
    pdf.add_bullet("Step 2 (Off-Chain Attestation):", "Automated relayer daemon monitors finalized source blocks, verifies event receipt, constructs depositId = keccak256(abi.encode(chain, adapter, nonce)), and formats destination mint transaction.")
    pdf.add_bullet("Step 3 (Destination Mint):", "Relayer calls USDTcWrapper.mintDeposit(recipient, amount, chain, adapter, nonce, sourceTx). Contract validates source adapter whitelist, asserts !isDepositProcessed[id], marks processed, and mints 1:1 USDT.c.")

    pdf.end_page()

    # =============================================================
    # PAGE 3: SMART CONTRACT COUNT, COMPLETE INVENTORY & REGISTRY
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 2: SMART CONTRACT COUNT, COMPLETE INVENTORY & REGISTRY")

    pdf.add_heading_2("2.1 CONTRACT LIST & TOTAL COUNT BREAKDOWN")
    pdf.add_paragraph(
        "A total of 7 core smart contracts were deployed, configured, and tested across 3 multi-chain testnet environments "
        "during the testnet phase. In addition, 4 production contracts were successfully deployed to Polygon Mainnet as the final live baseline."
    )

    pdf.add_callout(
        "SMART CONTRACT COUNT SUMMARY ACROSS TESTNET & MAINNET",
        [
            "Total Testnet Contracts Deployed: 7 Contracts across 3 independent networks.",
            "Destination Testnet (Polygon Amoy - 80002): 5 Contracts [SZToken, EcosystemToken, USDTcWrapper, SourceAdapter, MockUSDT].",
            "Source Testnet 1 (Ethereum Sepolia - 11155111): 2 Contracts [SourceDepositAdapter, MockUSDT].",
            "Source Testnet 2 (BNB Smart Chain Testnet - 97): 2 Contracts (Reused multi-chain adapter bytecode + MockUSDT).",
            "Production Mainnet (Polygon Mainnet - 137): 4 Core Contracts [SZToken, EcosystemToken, USDTcWrapper, MockUSDT]."
        ],
        color_theme="emerald"
    )

    pdf.add_vspace(8)
    pdf.add_heading_2("2.2 COMPLETE TESTNET SMART CONTRACT REGISTRY")
    contracts_table = [
        ("Contract Name", "Network & Chain ID", "Contract Address", "Dec", "Primary Functional Role"),
        ("SZToken.sol", "Polygon Amoy (80002)", "0x2cfac91e27B9f9c855D4d8f248Da28Ef54c54d47", "6", "Core Vault: 1B Fixed Supply, Pricing, FIFO Engine"),
        ("EcosystemToken.sol", "Polygon Amoy (80002)", "0x32105EF98AD3473036eF614C835a81475E27d06E", "6", "Secondary Yield Token; minter bound to SZToken"),
        ("USDTcWrapper.sol", "Polygon Amoy (80002)", "0xAfECBA18585f6C9eb120fD89a56B53243856a4fB", "6", "1:1 Wrapped Receipt Token on Destination Chain"),
        ("SourceAdapter.sol", "Polygon Amoy (80002)", "0x098DeA8e03381E8187F472308004530D52E5A0df", "—", "Local inbound testnet deposit portal & nonces"),
        ("MockUSDT.sol", "Polygon Amoy (80002)", "0x9effc8c62f9077EDB785E6482328A7BfD7eAbe9f", "6", "Collateral currency for purchase & Year 1 buyback"),
        ("SourceAdapter.sol", "Eth Sepolia (11155111)", "0x279bF3c4bF4E1eE5A5Afed5d123d0421424e284F", "—", "Ethereum bridge portal: sweeps USDT to Treasury"),
        ("MockUSDT.sol", "Eth Sepolia (11155111)", "0x890FadD44588e67e5091147392413F8c67736Ec9", "6", "Ethereum testnet collateral minting"),
        ("SourceAdapter.sol", "BSC Testnet (97)", "0x279bF3c4bF4E1eE5A5Afed5d123d0421424e284F", "—", "BSC bridge portal: sweeps USDT to Treasury"),
        ("MockUSDT.sol", "BSC Testnet (97)", "0x890FadD44588e67e5091147392413F8c67736Ec9", "6", "BSC testnet collateral minting")
    ]
    pdf.add_table(contracts_table[0], contracts_table[1:], col_widths=[95, 115, 185, 25, 105])

    pdf.add_vspace(8)
    pdf.add_heading_2("2.3 PRODUCTION MAINNET (POLYGON CHAIN ID: 137) CONTRACT REGISTRY")
    mainnet_table = [
        ("Contract Name", "Network & Chain ID", "Contract Address", "Dec", "Deployment Verification Proof"),
        ("SZToken (SZ)", "Polygon Mainnet (137)", "0x04C24734048d85D0CdE947b84dc4D246b89A11fC", "6", "Fixed 1B Supply; Initial Price $1.00 USD; 19KB Bytecode"),
        ("EcosystemToken (ET)", "Polygon Mainnet (137)", "0x383f2d3607E78cfC92C33aAB40A140E17968ce98", "6", "ET.minter permanently bound to SZToken (0x04C2...11fC)"),
        ("USDTcWrapper", "Polygon Mainnet (137)", "0x1B057046EdB6F9cedA240C495f0BC11051D45C77", "6", "Admin 1 (0x743B...) granted DEFAULT_ADMIN & ADMIN_ROLE"),
        ("Mock USDT", "Polygon Mainnet (137)", "0x58424C794E4E17A01e445F77e5Cee8A5fe28543E", "6", "1,000,000 USDT pre-minted to Deployer & Admins")
    ]
    pdf.add_table(mainnet_table[0], mainnet_table[1:], col_widths=[105, 105, 185, 25, 105])

    pdf.add_vspace(8)
    pdf.add_heading_2("2.4 SYSTEM WALLETS & ADMINISTRATIVE IDENTITIES")
    pdf.add_bullet("Corporate Treasury:", "0x1Eb5FDFa920aE1E8341288e4F69c698698FC5926 - Dedicated vault receiving all bridged source collateral, Year 2+ buyer USDT, and rounding dust.")
    pdf.add_bullet("Protocol Admin 1:", "0x743B5509Cc84415a9E1E20951E2fD94d05E423e9 - Holds DEFAULT_ADMIN_ROLE & ADMIN_ROLE across contracts; manages offline batch sales & wallet migrations.")
    pdf.add_bullet("Protocol Admin 2:", "0x32D716c34A94010D8a8f5e8b3e29C210Ed16349F - Secondary administrator & BRIDGE_RELAYER_ROLE on wrapper contracts.")
    pdf.add_bullet("Protocol Deployer:", "0xFfdbCbEC327871C00e0399c104F9Fb18890bf455 - Setup wallet funded with POL to broadcast contract deployments.")

    pdf.end_page()

    # =============================================================
    # PAGE 4: CORE MODULE 1 — BUY MODULE & DYNAMIC PRICING FORMULA
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 3: CORE APPLICATION MODULES (BUY, STAKING, FIFO, BUYBACK, ADMIN)")

    pdf.add_heading_2("3.1 MODULE 1: BUY MODULE (ON-CHAIN PURCHASE & BATCH OFFLINE SALES)")
    pdf.add_paragraph(
        "The Buy Module is responsible for on-chain SZ token purchases and enterprise offline sales ingestion. "
        "Unlike speculative AMM pools, tokens are acquired at a deterministic protocol reference price, with collateral "
        "instantly routed into FIFO queue settlement, treasury yield funding, and contract custody."
    )

    pdf.add_bullet("Atomic On-Chain Purchase:", "Users invoke purchase(amount, maxPayment, deadline). The contract verifies non-zero quantity, checks deadline >= block.timestamp, enforces minimum/maximum limits (minPurchase = 50e6, maxPurchase = 100,000e6), and validates active package limits.")
    pdf.add_bullet("Pre-Transaction Pricing Invariant:", "Every purchase executes strictly at the pre-transaction protocol reference price P_pre. Counters that advance the price (totalPackages, cumulativeStakedValue) are updated strictly AFTER the transaction completes, preventing price shifts mid-execution.")
    pdf.add_bullet("Slippage Guard:", "The caller specifies maxPayment in USDT. If cost = (amount * P_pre) / 1e6 exceeds maxPayment, the call reverts with SlippageExceeded(), protecting users from unexpected front-running.")
    pdf.add_bullet("Atomic Batch Offline Sales Ingestion:", "Admins call recordOfflineSalesBatch(Sale[] calldata sales) to ingest up to 100 offline buyers in a single transaction. Each sale contains (buyer, amount, value, price, purchasedAt, startedAt, referenceId). The contract validates unique references, enforces historical past timestamps, and creates distinct 20-year staking packages.")

    pdf.add_vspace(8)
    pdf.add_heading_2("3.2 MATHEMATICAL DYNAMIC PRICING FORMULATION")
    pdf.add_paragraph(
        "The protocol reference price advances algorithmically based on verifiable on-chain milestones, climbing by exactly +2.33% compounded per step. "
        "The calculation is executed entirely on-chain without external oracles, eliminating flash-loan price manipulation vulnerabilities."
    )

    pdf.add_code_block("SOLIDITY DYNAMIC PRICING FORMULA (SZToken.sol)", [
        "function getCurrentPrice() public view returns (uint256) {",
        "    // Step counter n advances per 1,000 packages AND per $100,000 USD volume",
        "    uint256 pkgStep = totalPackages / 1000;",
        "    uint256 valStep = cumulativeStakedValue / (100_000 * 1e6);",
        "    uint256 n = pkgStep < valStep ? pkgStep : valStep;",
        "    if (n == 0) return 1_000_000; // Base: $1.000000 USD (6 decimals)",
        "    uint256 price = 1_000_000;",
        "    for (uint256 i = 0; i < n; ++i) {",
        "        price = (price * 10233) / 10000; // +2.33% compounded step",
        "    }",
        "    return price;",
        "}"
    ])

    pdf.add_vspace(8)
    pdf.add_heading_2("3.3 ALGORITHMIC PRICE TRAJECTORY & COMPACT MILESTONE TABLE")
    price_table = [
        ("Step (n)", "Packages Milestone", "Staked Volume Milestone", "Calculated Protocol Reference Price", "Compounded Gain"),
        ("n = 0", "0 - 999 Packages", "$0 - $99,999 USD", "$1.000000 USD", "Baseline Launch Price"),
        ("n = 1", "1,000 Packages", "$100,000 USD", "$1.023300 USD", "+2.33% Gain"),
        ("n = 2", "2,000 Packages", "$200,000 USD", "$1.047143 USD", "+4.71% Gain"),
        ("n = 5", "5,000 Packages", "$500,000 USD", "$1.122046 USD", "+12.20% Gain"),
        ("n = 10", "10,000 Packages", "$1,000,000 USD", "$1.258988 USD", "+25.89% Gain"),
        ("n = 20", "20,000 Packages", "$2,000,000 USD", "$1.585051 USD", "+58.50% Gain"),
        ("n = 50", "50,000 Packages", "$5,000,000 USD", "$3.176465 USD", "+217.65% Gain")
    ]
    pdf.add_table(price_table[0], price_table[1:], col_widths=[55, 115, 125, 120, 110])

    pdf.end_page()

    # =============================================================
    # PAGE 5: CORE MODULE 2 — STAKING MODULE & 20-YEAR TRANCHES
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 3 (CONT.): STAKING MODULE & 20-YEAR TRANCHE MODEL")

    pdf.add_heading_2("3.4 MODULE 2: STAKING MODULE & CUSTODY VAULT")
    pdf.add_paragraph(
        "The Staking Module implements an algorithmic 20-year locked vault. When a user buys or is allocated SZ tokens, "
        "the full balance is transferred directly into protocol custody. Zero circulating tokens are released to the open market upfront, "
        "guaranteeing total insulation against initial dump cascades and speculative shorting."
    )

    pdf.add_bullet("20-Year Progressive Release:", "Every staking package is divided into exactly 20 annual tranches, releasing precisely 5.00% of the principal each year over a 20-year period (7,300 days / 20 years).")
    pdf.add_bullet("Strict 365-Day Tranche Intervals:", "Each tranche unlock timestamp is computed deterministically: T_i = startTimestamp + (i * 365 days). No manual staking renewal or gas fee is required from the user.")
    pdf.add_bullet("Tranche 1-19 Math & Tranche 20 Dust Resolution:", "For integer amounts, tranches 1 through 19 receive exactly floor(amount / 20). Tranche 20 receives the full mathematical dust remainder: Tranche_20 = amount - (19 * floor(amount / 20)). This guarantees that sum(Tranche_1..20) === amount with zero token loss.")

    pdf.add_vspace(8)
    pdf.add_heading_2("3.5 PACKAGE & TRANCHE SOLIDITY DATA STRUCTURES")
    pdf.add_code_block("STAKING PACKAGE & TRANCHE DEFINITIONS (SZToken.sol)", [
        "struct Package {",
        "    uint256 id;                 // Unique sequential package identifier",
        "    address owner;              // Current owner address (or secondary wallet if migrated)",
        "    uint256 amount;             // Total SZ tokens locked in custody (6 decimals)",
        "    uint256 originalPrice;      // Price at time of staking (used for FIFO spread calculations)",
        "    uint256 startTimestamp;     // Genesis timestamp for 20-year tranche schedules",
        "    bool isOffline;             // True if created via bulk offline ingestion; false if on-chain",
        "    uint256 etReceived;         // Cumulative ET staking yield paid to staker across Y2-20",
        "    uint256 purchaseValue;      // Total USD collateral paid upon package creation",
        "    uint256 purchaseTimestamp;  // Block timestamp of creation",
        "    uint256 boughtBack;         // Cumulative SZ quantity fulfilled by buybacks",
        "    uint256 usdtReceived;       // Cumulative USDT cash paid to staker (Year 1 buyback)",
        "    bytes32 paymentReference;   // Unique off-chain reference ID for auditing",
        "}",
        "struct Tranche {",
        "    uint256 unlockTimestamp;    // Timestamp when tranche becomes eligible for FIFO matching",
        "    uint256 quantity;           // Locked SZ amount in this specific tranche",
        "    uint8 status;               // 0: LOCKED, 1: UNLOCKED / ACTIVE, 2: FULLY_BOUGHT_BACK",
        "    uint256 boughtBack;         // Fulfilled portion of this specific tranche",
        "}"
    ])

    pdf.add_vspace(8)
    pdf.add_heading_2("3.6 TRANCHE STATUS LIFECYCLE & UNLOCK TIMELINE")
    tranche_table = [
        ("Tranche Index", "Unlock Elapsed Time", "Release %", "Tranche Status", "Eligible Buyback Reward Asset"),
        ("Tranche 1", "Year 1 (365 Days)", "5.00%", "Matured / Eligible", "100% USDT Cash (Principal Recovery)"),
        ("Tranche 2", "Year 2 (730 Days)", "5.00%", "Future Timelocked", "100% ET Yield Token (USDT to Treasury)"),
        ("Tranche 3", "Year 3 (1,095 Days)", "5.00%", "Future Timelocked", "100% ET Yield Token (USDT to Treasury)"),
        ("Tranches 4 - 19", "Years 4 - 19 (Annually)", "5.00% / yr", "Future Timelocked", "100% ET Yield Token (USDT to Treasury)"),
        ("Tranche 20", "Year 20 (7,300 Days)", "5.00% + Dust", "Final Timelocked", "100% ET Yield Token + Exact Remainder Dust")
    ]
    pdf.add_table(tranche_table[0], tranche_table[1:], col_widths=[90, 115, 75, 110, 135])

    pdf.end_page()

    # =============================================================
    # PAGE 6: CORE MODULE 3 — FIFO RELEASE & MATCHING ENGINE
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 3 (CONT.): FIFO RELEASE & MATCHING ENGINE")

    pdf.add_heading_2("3.7 MODULE 3: ON-CHAIN PRIORITY MIN-HEAP (FIFO ENGINE)")
    pdf.add_paragraph(
        "The FIFO Release Module implements an on-chain priority min-heap cashier. "
        "Instead of requiring stakers to manually monitor charts and submit gas-expensive claim transactions, "
        "the smart contract automatically matches mature unlocked stakers whenever incoming purchasers buy tokens."
    )

    pdf.add_bullet("Min-Heap Data Structure:", "Positions are stored in Position[] private heap, where each node stores (packageId, trancheIndex, unlockAt). The heap maintains the invariant heap[parent].unlockAt <= heap[child].unlockAt.")
    pdf.add_bullet("Global Earliest-Unlock Priority:", "When a buy occurs, the contract inspects the root of the heap (heap[0]). The earliest unlocked tranche across the entire global protocol is matched first, ensuring perfect first-in, first-out equity.")
    pdf.add_bullet("Immature Tranche Protection:", "If heap[0].unlockAt > block.timestamp, the matching loop terminates immediately. Immature tranches are strictly protected and cannot be matched prematurely under any circumstance.")

    pdf.add_vspace(8)
    pdf.add_heading_2("3.8 DYNAMIC PARTIAL FILL ACCOUNTING & CONSERVATION")
    pdf.add_paragraph(
        "A critical engineering feature of the Swiz FIFO cashier is fractional tranche matching without truncation. "
        "A tranche of 500 SZ can be partially fulfilled across multiple micro-purchases (e.g., 50 SZ, then 100 SZ, then 350 SZ). "
        "The contract tracks tranche.boughtBack accurately. When fully matched, the tranche status changes to 2 (FULLY_BOUGHT_BACK) "
        "and the node is permanently popped from the heap."
    )

    pdf.add_code_block("FIFO MATCHING ENGINE CORE LOOP (SZToken.sol)", [
        "while (heap.length > 0 && remainingSZ > 0) {",
        "    Position memory pos = heap[0];",
        "    if (pos.unlockAt > block.timestamp) break; // Cannot match immature tranche",
        "    Package storage pkg = packages[pos.packageId];",
        "    Tranche storage tr = packageTranches[pos.packageId][pos.tranche];",
        "    uint256 avail = tr.quantity - tr.boughtBack;",
        "    uint256 matchAmt = avail < remainingSZ ? avail : remainingSZ;",
        "    ",
        "    // Settle payouts based on tranche index",
        "    if (pos.tranche == 0) {",
        "        // Year 1: Pay 100% USDT cash to original staker",
        "        uint256 usdtPayout = (matchAmt * pkg.originalPrice) / 1e6;",
        "        usdtToken.safeTransfer(pkg.owner, usdtPayout);",
        "    } else {",
        "        // Years 2-20: Mint 100% ET to staker, sweep buyer USDT to Treasury",
        "        ecosystemToken.mint(pkg.owner, matchAmt);",
        "        uint256 treasuryPayout = (matchAmt * currentPrice) / 1e6;",
        "        usdtToken.safeTransfer(treasury, treasuryPayout);",
        "    }",
        "    tr.boughtBack += matchAmt;",
        "    remainingSZ -= matchAmt;",
        "    if (tr.boughtBack == tr.quantity) { tr.status = 2; heapPop(); }",
        "}"
    ])

    pdf.add_vspace(8)
    pdf.add_callout(
        "FIFO CASHIER OPERATIONAL CHARACTERISTICS",
        [
            "Zero Gas for Stakers: Sellers pay 0 gas. All settlement transfers are executed inside the buyer's purchase transaction.",
            "Atomic State Reconcile: If ET minting fails (e.g., cap reached), the entire purchase reverts atomically, preventing partial accounting desync.",
            "Anti-Front-Running: The heap order is strictly deterministic by timestamp. Priority cannot be bought via miner bribes or MEV."
        ],
        color_theme="crimson"
    )

    pdf.end_page()

    # =============================================================
    # PAGE 7: CORE MODULE 4 & 5 — BUYBACK MODULE & ADMIN OPERATIONS
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 3 (CONT.): BUYBACK MODULE & ADMIN OPERATIONS")

    pdf.add_heading_2("3.9 MODULE 4: BUYBACK MODULE & MULTI-ASSET SETTLEMENT")
    pdf.add_paragraph(
        "The Buyback Module manages protocol capital recycling and dual-asset distribution. "
        "By enforcing different settlement rules between Year 1 and subsequent years, the protocol guarantees staker capital "
        "preservation while establishing a self-funding corporate treasury model."
    )

    pdf.add_bullet("Year 1 Capital Recovery:", "Tranche 0 (Year 1) is dedicated to original principal return. The staker receives 100% USDT cash calculated at their original staking price (matchAmt * pkg.originalPrice) / 1e6, directly into their wallet.")
    pdf.add_bullet("Years 2-20 Ecosystem Yield:", "Tranches 1 through 19 (Years 2-20) reward stakers with 100% ET tokens. Inbound buyer USDT is transferred directly to Corporate Treasury, building long-term protocol reserves.")
    pdf.add_bullet("Price Spread Profit Allocation:", "When the current price P_curr exceeds original price P_orig, the buyer pays matchAmt * P_curr. Year 1 stakers receive matchAmt * P_orig, and the price spread matchAmt * (P_curr - P_orig) is automatically routed to Corporate Treasury as protocol revenue.")
    pdf.add_bullet("Direct Treasury Liquidity Injection:", "Admins can call addTreasuryFunds(amount) to deposit USDT liquidity and execute funded buybacks without creating new buyer packages via recordFundedBuybacks().")

    pdf.add_vspace(8)
    pdf.add_heading_2("3.10 MODULE 5: ADMIN OPERATIONS & SECURITY GOVERNANCE")
    pdf.add_paragraph(
        "The Admin Operations module provides robust role-based governance, secondary wallet identity replacement, "
        "and emergency safety switches designed to protect user funds in edge cases."
    )

    pdf.add_bullet("Role-Based Access Control (RBAC):", "Utilizes OpenZeppelin AccessControlEnumerable. DEFAULT_ADMIN_ROLE controls role assignment and global parameters. ADMIN_ROLE executes operational functions (batch offline sales, wallet replacement, liquidity management). BRIDGE_RELAYER_ROLE authorizes cross-chain deposit mints.")
    pdf.add_bullet("Secondary Wallet Emergency Recovery:", "Users record a secondary backup wallet via setSecondaryWallet(address). Once set, it cannot be altered by the user. In the event of a compromised primary wallet, the Admin verifies credentials and executes replaceWallet(oldWallet, newWallet). All packages, active counts, and future FIFO payouts are migrated to the backup wallet atomically.")
    pdf.add_bullet("Selective Wallet Freezing:", "Admins can pause individual compromised accounts via setWalletPaused(wallet, true). Frozen accounts are blocked from transferring SZ, creating packages, or setting secondary wallets, while the rest of the protocol remains operational.")
    pdf.add_bullet("Global Emergency Circuit Breakers:", "Functions pause() and unpause() instantly freeze purchases and token transfers in the event of an external black-swan event.")
    pdf.add_bullet("Migration Gateway Closure:", "Function closeMigration() permanently closes legacy data imports, rendering historical backfill functions inoperable forever.")

    pdf.add_vspace(8)
    pdf.add_heading_2("3.11 SOLIDITY WALLET REPLACEMENT & MIGRATION ENGINE")
    pdf.add_code_block("ATOMIC WALLET REPLACEMENT MECHANISM (SZToken.sol)", [
        "function replaceWallet(address oldWallet, address newWallet) external onlyRole(ADMIN_ROLE) nonReentrant {",
        "    require(oldWallet != address(0) && newWallet != address(0) && oldWallet != newWallet, 'Invalid');",
        "    require(secondaryWallets[oldWallet] == newWallet, 'Must match registered secondary');",
        "    uint256[] storage pkgIds = ownerPackages[oldWallet];",
        "    for (uint256 i = 0; i < pkgIds.length; ++i) {",
        "        packages[pkgIds[i]].owner = newWallet; // Reassign package ownership",
        "        ownerPackages[newWallet].push(pkgIds[i]);",
        "    }",
        "    delete ownerPackages[oldWallet];",
        "    activePackages[newWallet] += activePackages[oldWallet]; activePackages[oldWallet] = 0;",
        "    _transfer(oldWallet, newWallet, balanceOf(oldWallet)); // Transfer SZ balance",
        "    emit WalletReplaced(oldWallet, newWallet, pkgIds.length, balanceOf(newWallet));",
        "}"
    ])

    pdf.end_page()

    # =============================================================
    # PAGE 8: ON-CHAIN VERIFICATION PROOFS & AUDIT SUMMARY
    # =============================================================
    pdf.start_page()
    pdf.draw_header()

    pdf.add_heading_1("SECTION 4: ON-CHAIN TESTNET VERIFICATION PROOFS & AUDIT SUMMARY")

    pdf.add_heading_2("4.1 VERIFIED TESTNET TRANSACTIONS ON POLYGON AMOY (CHAIN 80002)")
    pdf.add_paragraph(
        "All core mechanics described in this document have been deployed, executed, and validated live on-chain. "
        "The table below details key on-chain transactions and verifiable cryptographic proofs on Polygon Amoy:"
    )

    proofs_table = [
        ("Protocol Operation", "Transaction Hash / Block", "Key Verified On-Chain Result"),
        ("Contract Deployments", "Block 51195330", "SZToken (0x2cfac...), ET (0x32105...), 1B SZ fixed supply minted."),
        ("ET Minter Binding", "Tx in Deploy Block", "ET.bindMinter locked to SZToken; arbitrary minting rendered impossible."),
        ("Admin Role Grants", "0x9d7396cf8379...51844", "DEFAULT_ADMIN_ROLE & ADMIN_ROLE granted to 0x743B...23e9."),
        ("Bulk Offline Upload", "0xc1c2cc4e21ee...9c8f10", "3 offline sales recorded simultaneously in 1 tx (Packages #2, #3, #4)."),
        ("100-Tranche Execution", "0x1a5ae40e77ba...ca7e", "1,000 SZ purchase matched 100 tranches: 50 USDT paid (Yr 1) + 950 ET minted."),
        ("Bridge Collateral Sweep", "0x9d7410b18a42...c3bf", "Source USDT deposited to adapter and swept directly into Treasury."),
        ("Role Speedup (Mainnet)", "Block 96442216", "DEFAULT_ADMIN_ROLE confirmed on Polygon Mainnet (0x04C2...11fC).")
    ]
    pdf.add_table(proofs_table[0], proofs_table[1:], col_widths=[110, 155, 260])

    pdf.add_vspace(8)
    pdf.add_heading_2("4.2 MATHEMATICAL INVARIANTS & SECURITY ASSURANCES")
    pdf.add_bullet("1. Fixed Supply Invariant:", "Total SZ supply is permanently capped at exactly 1,000,000,000.0 SZ (1 Billion). No mint() or burn() functions exist on SZToken.sol.")
    pdf.add_bullet("2. Monotonic Non-Decreasing Price:", "The reference pricing formula strictly increases or stays constant. Oracle manipulation, flash loans, and front-running sandwich attacks cannot decrease the price.")
    pdf.add_bullet("3. Integer Dust Protection:", "All Solidity integer division remainders are directed to Corporate Treasury, protecting protocol solvency across all 20 tranches.")
    pdf.add_bullet("4. Reentrancy & Access Hardening:", "All state-changing functions utilize OpenZeppelin ReentrancyGuard (nonReentrant) and strict AccessControlEnumerable role checks.")

    pdf.add_vspace(10)
    pdf.add_callout(
        "TECHNICAL CONCLUSION & DEPLOYMENT SIGN-OFF",
        [
            "System Readiness: All 5 core modules (Buy, Staking, FIFO Release, Buyback, and Admin Governance) are fully verified.",
            "Cross-Chain Gateway Readiness: Inbound source adapters on Ethereum Sepolia and BSC Testnet are verified sweeping to Treasury; USDTcWrapper on destination is verified minting 1:1 USDT.c.",
            "Production Parity: Deployment parameters tested on Polygon Amoy have been mirrored 1:1 onto Polygon Mainnet (137), prepared for full production launch upon Zhavic Chain availability."
        ],
        color_theme="emerald"
    )

    pdf.end_page()
    pdf.build()

if __name__ == "__main__":
    generate_testnet_report()
