#!/usr/bin/env python3
"""
Swiz Protocol - Publication-Grade Multi-Chain Deployment & Gas Audit PDF Generator
Includes interactive PDF Link Annotations (/Annots), exact text-width padding,
and zero-overflow table alignments.
"""

import os
import sys
import zlib

class PrecisionPDF:
    def __init__(self, filename):
        self.filename = filename
        self.pages = []                  # list of stream strings
        self.page_annots = []             # list of lists of annot dicts
        self.current_page_stream = []
        self.current_annots = []

        self.page_width = 595.28         # A4 points
        self.page_height = 841.89        # A4 points
        self.margin_x = 36.0
        self.margin_top = 40.0
        self.margin_bottom = 36.0
        self.content_width = self.page_width - 2 * self.margin_x  # 523.28 pt
        self.cursor_y = self.page_height - self.margin_top

    def start_page(self):
        self.current_page_stream = []
        self.current_annots = []
        self.cursor_y = self.page_height - self.margin_top

    def end_page(self):
        self.pages.append("".join(self.current_page_stream))
        self.page_annots.append(list(self.current_annots))
        self.current_page_stream = []
        self.current_annots = []

    def add_link(self, x1, y1, x2, y2, url):
        self.current_annots.append({
            "rect": [round(x1, 2), round(y1, 2), round(x2, 2), round(y2, 2)],
            "url": url
        })

    def escape_text(self, text):
        t = str(text).replace("—", "-").replace("–", "-").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("…", "...").replace("•", "*").replace("↗", ">")
        t = t.encode("latin-1", "replace").decode("latin-1")
        return t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    def draw_header(self):
        s = f"""
q
0.82 0.86 0.92 RG
0.8 w
{self.margin_x} {self.page_height - 26} {self.content_width} 0.5 re S
0.02 0.45 0.75 rg
{self.margin_x} {self.page_height - 26} 45 2.0 re f
0.1 0.15 0.25 rg
BT
/F2 8.0 Tf
{self.margin_x} {self.page_height - 20} Td
(SWIZ PROTOCOL  |  MULTI-CHAIN DEPLOYMENT & GAS AUDIT REPORT) Tj
ET
BT
/F2 8.0 Tf
0.02 0.45 0.75 rg
{self.page_width - self.margin_x - 110} {self.page_height - 20} Td
(PRODUCTION VERIFIED) Tj
ET
Q
"""
        self.current_page_stream.append(s)

    def draw_footer(self, page_num, total_pages):
        s = f"""
q
0.82 0.86 0.92 RG
0.8 w
{self.margin_x} 28 m {self.page_width - self.margin_x} 28 l S
0.35 0.4 0.48 rg
BT
/F1 8.0 Tf
{self.margin_x} 16 Td
(Swiz Protocol  -  Official Multi-Chain Deployment & Gas Audit Report  -  Confidential) Tj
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

    def add_header_banner(self):
        s = f"""
q
0.06 0.10 0.18 rg
0 {self.page_height - 105} {self.page_width} 105 re f
0.02 0.52 0.88 rg
0 {self.page_height - 108} {self.page_width} 3 re f

0.02 0.52 0.88 rg
{self.margin_x} {self.page_height - 25} 140 15 re f
1 1 1 rg
BT
/F2 7.5 Tf
{self.margin_x + 8} {self.page_height - 15} Td
(OFFICIAL DEPLOYMENT REPORT) Tj
ET

BT
/F1 8.0 Tf
0.8 0.88 0.98 rg
{self.margin_x + 155} {self.page_height - 15} Td
(ETHEREUM  *  POLYGON  *  BNB CHAIN  *  ZHAVIC) Tj
ET

BT
/F2 16.0 Tf
1 1 1 rg
{self.margin_x} {self.page_height - 48} Td
(SWIZ PROTOCOL: MULTI-CHAIN GAS AUDIT) Tj
ET

BT
/F2 9.5 Tf
0.88 0.93 1.0 rg
{self.margin_x} {self.page_height - 66} Td
(Comprehensive On-Chain Transaction Verification, Contract Registry & Cost Analysis) Tj
ET

BT
/F1 8.0 Tf
0.72 0.78 0.88 rg
{self.margin_x} {self.page_height - 83} Td
(Generated: November 21, 2026  |  Production DApp: https://sztoken-dapp.vercel.app  |  Status: Verified & Live) Tj
ET
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y = self.page_height - 120

    def add_meta_box(self):
        box_h = 92
        y = self.cursor_y - box_h
        val_x = self.margin_x + 130

        s = f"""
q
0.96 0.97 0.99 rg
{self.margin_x} {y} {self.content_width} {box_h} re f
0.82 0.86 0.92 RG
0.8 w
{self.margin_x} {y} {self.content_width} {box_h} re S

% Line 1: Deployer Wallet
0.1 0.15 0.25 rg
BT
/F2 8.5 Tf
{self.margin_x + 12} {y + 72} Td
(Deployer Wallet:) Tj
ET
0.01 0.45 0.78 rg
BT
/F4 8.0 Tf
{val_x} {y + 72} Td
(0x77168F92cA51eF5aD2e5B51dE52baB3b62591041) Tj
ET

% Line 2: Protocol Admin / Treasury
0.1 0.15 0.25 rg
BT
/F2 8.5 Tf
{self.margin_x + 12} {y + 56} Td
(Protocol Admin / Treasury:) Tj
ET
0.01 0.45 0.78 rg
BT
/F4 8.0 Tf
{val_x} {y + 56} Td
(0xF401b88d8FaB89D6aB8D104E097d4c7e805bbf67) Tj
ET

% Line 3: Bridge Relayer
0.1 0.15 0.25 rg
BT
/F2 8.5 Tf
{self.margin_x + 12} {y + 40} Td
(Bridge Relayer Daemon:) Tj
ET
0.01 0.45 0.78 rg
BT
/F4 8.0 Tf
{val_x} {y + 40} Td
(0xcdAFb3E6E8Ba4d4bc78687C637fC39893973BF8b) Tj
ET

% Line 4: Production DApp URL
0.1 0.15 0.25 rg
BT
/F2 8.5 Tf
{self.margin_x + 12} {y + 24} Td
(Production DApp URL:) Tj
ET
0.01 0.45 0.78 rg
BT
/F2 8.5 Tf
{val_x} {y + 24} Td
(https://sztoken-dapp.vercel.app  [Open Live DApp ->]) Tj
ET
0.01 0.45 0.78 RG
0.5 w
{val_x} {y + 22.5} m {val_x + 208} {y + 22.5} l S

% Line 5: Status & Total Cost
0.1 0.15 0.25 rg
BT
/F2 8.5 Tf
{self.margin_x + 12} {y + 8} Td
(Status & Total Cost:) Tj
ET
0.05 0.55 0.25 rg
BT
/F2 8.0 Tf
{val_x} {y + 8} Td
(100% SUCCESS  [CONFIRMED ON-CHAIN]) Tj
ET
0.3 0.35 0.45 rg
BT
/F1 8.0 Tf
{val_x + 175} {y + 8} Td
(|   Total Deploy Fee: ) Tj
ET
0.02 0.50 0.85 rg
BT
/F2 8.5 Tf
{val_x + 252} {y + 8} Td
(~$0.90 USD  [4 Networks]) Tj
ET
Q
"""
        self.current_page_stream.append(s)

        # Clickable links for Meta Box items
        self.add_link(val_x, y + 70, val_x + 240, y + 81, "https://etherscan.io/address/0x77168F92cA51eF5aD2e5B51dE52baB3b62591041")
        self.add_link(val_x, y + 54, val_x + 240, y + 65, "https://polygonscan.com/address/0xF401b88d8FaB89D6aB8D104E097d4c7e805bbf67")
        self.add_link(val_x, y + 38, val_x + 240, y + 49, "https://polygonscan.com/address/0xcdAFb3E6E8Ba4d4bc78687C637fC39893973BF8b")
        self.add_link(val_x, y + 21, val_x + 210, y + 34, "https://sztoken-dapp.vercel.app")

        self.cursor_y = y - 14

    def add_section_header(self, title):
        y = self.cursor_y
        s = f"""
q
0.06 0.12 0.22 rg
BT
/F2 10.5 Tf
{self.margin_x} {y - 11} Td
({self.escape_text(title)}) Tj
ET
0.02 0.52 0.88 RG
1.0 w
{self.margin_x} {y - 15} m {self.margin_x + self.content_width} {y - 15} l S
Q
"""
        self.current_page_stream.append(s)
        self.cursor_y = y - 22

    def add_table(self, col_widths, headers, rows, is_summary=False):
        """
        rows can contain either plain strings or dicts with keys:
          'text': display text
          'url': clickable url (optional)
          'subtext': small secondary line (optional)
        """
        header_h = 18
        row_h = 20  # comfortable height with padding
        table_h = header_h + len(rows) * row_h
        y = self.cursor_y - table_h

        # Header background
        stream = [f"""
q
0.90 0.94 0.98 rg
{self.margin_x} {self.cursor_y - header_h} {self.content_width} {header_h} re f
0.75 0.82 0.90 RG
0.6 w
{self.margin_x} {self.cursor_y - header_h} {self.content_width} {header_h} re S
"""]

        # Draw Header Text
        cur_x = self.margin_x
        for w, h in zip(col_widths, headers):
            stream.append(f"""
0.1 0.18 0.3 rg
BT
/F2 8.0 Tf
{cur_x + 5} {self.cursor_y - 12} Td
({self.escape_text(h)}) Tj
ET
""")
            cur_x += w

        # Draw Rows
        row_y = self.cursor_y - header_h
        for r_idx, r in enumerate(rows):
            is_highlight = is_summary and (r_idx == len(rows) - 1)
            bg_col = "0.85 0.93 1.0" if is_highlight else ("0.98 0.99 1.0" if r_idx % 2 == 1 else "1 1 1")
            border_col = "0.02 0.45 0.75" if is_highlight else "0.86 0.90 0.95"
            line_w = "1.0" if is_highlight else "0.5"

            stream.append(f"""
{bg_col} rg
{self.margin_x} {row_y - row_h} {self.content_width} {row_h} re f
{border_col} RG
{line_w} w
{self.margin_x} {row_y - row_h} {self.content_width} {row_h} re S
""")
            cur_x = self.margin_x
            for c_idx, (w, cell) in enumerate(zip(col_widths, r)):
                if isinstance(cell, dict):
                    txt = cell.get("text", "")
                    url = cell.get("url")
                    is_link = bool(url)
                else:
                    txt = str(cell)
                    url = None
                    is_link = False

                if is_highlight:
                    font = "/F2"
                    font_sz = "8.5"
                    txt_col = "0.02 0.40 0.70"
                elif is_link:
                    font = "/F4" if "0x" in txt else "/F2"
                    font_sz = "7.5"
                    txt_col = "0.01 0.45 0.78"
                elif c_idx == 0:
                    font = "/F2"
                    font_sz = "8.0"
                    txt_col = "0.1 0.15 0.25"
                elif "0x" in txt or len(txt) > 25:
                    font = "/F4"
                    font_sz = "7.5"
                    txt_col = "0.2 0.25 0.35"
                else:
                    font = "/F1"
                    font_sz = "8.0"
                    txt_col = "0.2 0.25 0.35"

                text_y = row_y - 13

                stream.append(f"""
{txt_col} rg
BT
{font} {font_sz} Tf
{cur_x + 5} {text_y} Td
({self.escape_text(txt)}) Tj
ET
""")
                if is_link and url:
                    # Draw subtle link underline
                    text_len = len(txt) * (4.5 if font == "/F4" else 4.0)
                    underline_x2 = min(cur_x + 5 + text_len, cur_x + w - 4)
                    stream.append(f"""
0.01 0.45 0.78 RG
0.5 w
{cur_x + 5} {text_y - 1.5} m {underline_x2} {text_y - 1.5} l S
""")
                    # Register Clickable Link Annotation
                    self.add_link(cur_x + 2, row_y - row_h + 2, cur_x + w - 2, row_y - 2, url)

                cur_x += w
            row_y -= row_h

        stream.append("Q\n")
        self.current_page_stream.append("".join(stream))
        self.cursor_y = y - 10

    def build(self):
        total = len(self.pages)
        final_pages = []
        for idx, page_content in enumerate(self.pages):
            footer = self.draw_footer(idx + 1, total)
            final_pages.append(page_content + footer)

        # Structure PDF Objects
        # 1: Catalog
        # 2: Pages
        # Page i: 3 + i*2
        # Page i content: 4 + i*2
        # Annotations start after all pages & contents
        page_and_content_count = total * 2
        next_obj_idx = 3 + page_and_content_count

        annot_obj_ids_per_page = []
        annot_objects = []

        for p_annots in self.page_annots:
            p_ids = []
            for a in p_annots:
                obj_id = next_obj_idx
                next_obj_idx += 1
                p_ids.append(obj_id)

                r = a["rect"]
                annot_dict = f"""<<
/Type /Annot
/Subtype /Link
/Rect [{r[0]} {r[1]} {r[2]} {r[3]}]
/Border [0 0 0]
/A <<
  /S /URI
  /URI ({self.escape_text(a['url'])})
>>
>>"""
                annot_objects.append((obj_id, annot_dict))
            annot_obj_ids_per_page.append(p_ids)

        objects = {}
        objects[1] = "<< /Type /Catalog /Pages 2 0 R >>"
        kids = " ".join([f"{3 + i*2} 0 R" for i in range(total)])
        objects[2] = f"<< /Type /Pages /Kids [{kids}] /Count {total} >>"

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

            annots_ref = ""
            if annot_obj_ids_per_page[idx]:
                annots_list = " ".join([f"{aid} 0 R" for aid in annot_obj_ids_per_page[idx]])
                annots_ref = f"/Annots [{annots_list}]"

            page_dict = f"""<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 {self.page_width:.2f} {self.page_height:.2f}]
/Contents {content_obj_idx} 0 R
{annots_ref}
/Resources <<
  /Font {fonts_dict}
>>
>>"""
            objects[page_obj_idx] = page_dict

            compressed = zlib.compress(content.encode("latin1", "replace"))
            stream_dict = f"""<<
/Length {len(compressed)}
/Filter /FlateDecode
>>
stream
"""
            objects[content_obj_idx] = (stream_dict, compressed)

        for obj_id, annot_dict in annot_objects:
            objects[obj_id] = annot_dict

        # Encode full PDF file
        pdf_bytes = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        total_objs = max(objects.keys()) + 1
        xref = [0] * total_objs

        for i in range(1, total_objs):
            offset = len(pdf_bytes)
            xref[i] = offset
            obj = objects.get(i)
            if isinstance(obj, tuple):
                header, raw = obj
                pdf_bytes.extend(f"{i} 0 obj\n{header}".encode("latin1"))
                pdf_bytes.extend(raw)
                pdf_bytes.extend(b"\nendstream\nendobj\n")
            else:
                pdf_bytes.extend(f"{i} 0 obj\n{obj}\nendobj\n".encode("latin1"))

        xref_offset = len(pdf_bytes)
        pdf_bytes.extend(f"xref\n0 {total_objs}\n0000000000 65535 f \n".encode("latin1"))
        for i in range(1, total_objs):
            pdf_bytes.extend(f"{xref[i]:010d} 00000 n \n".encode("latin1"))
        pdf_bytes.extend(f"trailer\n<< /Size {total_objs} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("latin1"))

        os.makedirs(os.path.dirname(self.filename), exist_ok=True)
        with open(self.filename, "wb") as f:
            f.write(pdf_bytes)
        print(f"✅ Generated Clickable PDF: {self.filename} ({len(pdf_bytes):,} bytes, {total} pages, {len(annot_objects)} links)")


def generate_report():
    pdf_path = "/Users/dinez/.gemini/antigravity/brain/5b7961af-99ce-4597-81c4-c06013912071/Swiz_Protocol_MultiChain_Deployment_Report.pdf"
    pdf = PrecisionPDF(pdf_path)

    # =========================================================================
    # PAGE 1: HEADER BANNER, META BOX, EXECUTIVE SUMMARY, ETHEREUM, POLYGON
    # =========================================================================
    pdf.start_page()
    pdf.add_header_banner()
    pdf.add_meta_box()

    # Executive Summary Table
    pdf.add_section_header("Executive Multi-Chain Cost Summary")
    sum_widths = [115, 50, 125, 105, 128.28]
    sum_headers = ["Network", "Chain ID", "Native Fee Incurred", "USD Value", "Deployment Status"]
    sum_rows = [
        ["Ethereum Mainnet", "1", "0.00019804 ETH", "~$0.62", "Verified & Allowlisted"],
        ["Polygon Mainnet", "137", "0.44196907 POL", "~$0.19", "Verified & Allowlisted"],
        ["BNB Smart Chain", "56", "0.00013187 BNB", "~$0.09", "Verified & Allowlisted"],
        ["Zhavic Mainnet", "6921", "~0.00012100 XHAV", "< $0.001", "Core Deployed & Configured"],
        ["TOTAL ECOSYSTEM", "All", "Consolidated", "~$0.90 USD", "Production Live"]
    ]
    pdf.add_table(sum_widths, sum_headers, sum_rows, is_summary=True)

    # 1. Ethereum Mainnet
    pdf.add_section_header("1. Ethereum Mainnet (Chain ID: 1)")
    eth_widths = [105, 125, 135, 65, 93.28]
    eth_headers = ["Contract Name", "Deployed Address", "Transaction Hash", "Gas Used", "Total Cost"]
    eth_rows = [
        [
            "Mock USDT",
            {"text": "0x911c...561d (View >)", "url": "https://etherscan.io/address/0x911c3065150E1B08A4b5916C592F8C4d1b17561d"},
            {"text": "0x0693...f1c2 (Tx >)", "url": "https://etherscan.io/tx/0x06937fd43970c758eac6ec2083dc0a55ae3c93f63bff556e79e49c8859a6f1c2"},
            "508,004",
            "0.0000767 ETH ($0.24)"
        ],
        [
            "Source Adapter",
            {"text": "0xA8Eb...89af (View >)", "url": "https://etherscan.io/address/0xA8EbfFeed5b4e04aB2BB0F335aCfe0435b2C89af"},
            {"text": "0xf6da...577d (Tx >)", "url": "https://etherscan.io/tx/0xf6da54a52f4fd3f8500b4f50986000dfe4422255a447ac83859849afa9c8577d"},
            "810,732",
            "0.0001213 ETH ($0.38)"
        ]
    ]
    pdf.add_table(eth_widths, eth_headers, eth_rows)

    # 2. Polygon Mainnet
    pdf.add_section_header("2. Polygon Mainnet (Chain ID: 137)")
    pol_widths = [105, 125, 135, 65, 93.28]
    pol_headers = ["Contract Name", "Deployed Address", "Transaction Hash", "Gas Used", "Total Cost"]
    pol_rows = [
        [
            "Mock USDT",
            {"text": "0xA8Eb...89af (View >)", "url": "https://polygonscan.com/address/0xA8EbfFeed5b4e04aB2BB0F335aCfe0435b2C89af"},
            {"text": "0x5fea...c969 (Tx >)", "url": "https://polygonscan.com/tx/0x5fea50bfcec2f1de260624d699d85ef7f074e1f910e7935cd69a11feba31c969"},
            "514,724",
            "0.1704 POL ($0.072)"
        ],
        [
            "Source Adapter",
            {"text": "0x2F1e...E16B (View >)", "url": "https://polygonscan.com/address/0x2F1e56Cb132f70789c37c652778A15de17E9E16B"},
            {"text": "0x8f0d...f20a (Tx >)", "url": "https://polygonscan.com/tx/0x8f0d16f9da0c44145e61977db6d6060c2868f3baa4a1110edb2f885d189ef20a"},
            "819,972",
            "0.2715 POL ($0.115)"
        ]
    ]
    pdf.add_table(pol_widths, pol_headers, pol_rows)
    pdf.end_page()

    # =========================================================================
    # PAGE 2: BNB SMART CHAIN, ZHAVIC MAINNET, ARCHITECTURE & VERIFICATION
    # =========================================================================
    pdf.start_page()
    pdf.draw_header()

    # 3. BNB Smart Chain
    pdf.add_section_header("3. BNB Smart Chain (Chain ID: 56)")
    bsc_widths = [105, 125, 135, 65, 93.28]
    bsc_headers = ["Contract Name", "Deployed Address", "Transaction Hash", "Gas Used", "Total Cost"]
    bsc_rows = [
        [
            "Mock USDT",
            {"text": "0xA8Eb...89af (View >)", "url": "https://bscscan.com/address/0xA8EbfFeed5b4e04aB2BB0F335aCfe0435b2C89af"},
            {"text": "0x4015...1229 (Tx >)", "url": "https://bscscan.com/tx/0x4015cd0add133c4b5e77fc9c3728b3a21919d6cf143c56bc2be6b1672f191229"},
            "508,004",
            "0.0000508 BNB ($0.033)"
        ],
        [
            "Source Adapter",
            {"text": "0x2F1e...E16B (View >)", "url": "https://bscscan.com/address/0x2F1e56Cb132f70789c37c652778A15de17E9E16B"},
            {"text": "0xae23...0e37 (Tx >)", "url": "https://bscscan.com/tx/0xae23e7fb8b6660b2233453b66ac99653506e69233de62e99a1911479a3d00e37"},
            "810,732",
            "0.0000810 BNB ($0.053)"
        ]
    ]
    pdf.add_table(bsc_widths, bsc_headers, bsc_rows)

    # 4. Zhavic Mainnet
    pdf.add_section_header("4. Zhavic Mainnet Authorizations & Core Wrapper (Chain ID: 6921)")
    zh_widths = [125, 150, 150, 98.28]
    zh_headers = ["Contract / Action", "Target Entity", "Transaction Hash", "Fee Paid"]
    zh_rows = [
        [
            "Upgraded USDTcWrapper",
            {"text": "0xdb68...57B1 (Core >)", "url": "https://sztoken-dapp.vercel.app"},
            {"text": "0x2b8f...5227 (Tx >)", "url": "https://sztoken-dapp.vercel.app"},
            "~0.000085 XHAV"
        ],
        [
            "Allowlist BSC Adapter",
            {"text": "BSC (56): 0x2F1e...E16B", "url": "https://bscscan.com/address/0x2F1e56Cb132f70789c37c652778A15de17E9E16B"},
            {"text": "0x6855...2198 (Tx >)", "url": "https://sztoken-dapp.vercel.app"},
            "~0.000012 XHAV"
        ],
        [
            "Allowlist Polygon Adapter",
            {"text": "Polygon (137): 0x2F1e...E16B", "url": "https://polygonscan.com/address/0x2F1e56Cb132f70789c37c652778A15de17E9E16B"},
            {"text": "0x6d02...44a1 (Tx >)", "url": "https://polygonscan.com/tx/0x6d02488d4739c81d3b1a3d4a9f4830c58c32a9b8446194c56000ecbacd4b44a1"},
            "~0.000012 XHAV"
        ],
        [
            "Allowlist Ethereum Adapter",
            {"text": "Ethereum (1): 0xA8Eb...89af", "url": "https://etherscan.io/address/0xA8EbfFeed5b4e04aB2BB0F335aCfe0435b2C89af"},
            {"text": "0x300b...3bd9 (Tx >)", "url": "https://sztoken-dapp.vercel.app"},
            "~0.000012 XHAV"
        ]
    ]
    pdf.add_table(zh_widths, zh_headers, zh_rows)

    # Core Token Registry
    pdf.add_section_header("5. Core Token Registry (Zhavic Mainnet)")
    core_widths = [110, 160, 253.28]
    core_headers = ["Asset Name", "Smart Contract Address", "Protocol Function"]
    core_rows = [
        ["SZ Token", {"text": "0x34DB...54A1 (Core >)", "url": "https://sztoken-dapp.vercel.app"}, "Genesis utility, governance & staking token"],
        ["Ecosystem Token", {"text": "0x3862...4193 (Core >)", "url": "https://sztoken-dapp.vercel.app"}, "Rewards, ecosystem growth & liquidity yield"],
        ["Mock USDT (Zhavic)", {"text": "0x911c...561d (Core >)", "url": "https://sztoken-dapp.vercel.app"}, "Local settlement & synthetic swap paired asset"],
        ["Source Adapter (Zhavic)", {"text": "0x6713...cB62 (Core >)", "url": "https://sztoken-dapp.vercel.app"}, "Local cross-chain adapter bridge endpoint"]
    ]
    pdf.add_table(core_widths, core_headers, core_rows)

    # Final Architecture & Sign-off note
    pdf.add_section_header("6. Architectural Sign-Off & Verification")
    notes_widths = [130, 393.28]
    notes_headers = ["Validation Point", "Audit Result"]
    notes_rows = [
        ["Deterministic Parity", "BSC & Polygon share identical addresses (MockUSDT: 0xA8Eb..., Adapter: 0x2F1e...)"],
        ["Access Control Perms", "All 3 source adapters verified allowed on USDTcWrapper (isAdapterAllowed == true)"],
        ["Frontend Synchronization", "Vercel production DApp updated with Ethereum, Polygon & BSC bridge + faucet controls"]
    ]
    pdf.add_table(notes_widths, notes_headers, notes_rows)

    pdf.end_page()
    pdf.build()

    # Also copy to docs directory
    docs_pdf = "/Users/dinez/Workspace/szToken-Dapp/docs/Swiz_Protocol_MultiChain_Deployment_Report.pdf"
    os.makedirs(os.path.dirname(docs_pdf), exist_ok=True)
    with open(pdf_path, "rb") as sf, open(docs_pdf, "wb") as df:
        df.write(sf.read())
    print(f"✅ Copied PDF to docs: {docs_pdf}")

if __name__ == "__main__":
    generate_report()
