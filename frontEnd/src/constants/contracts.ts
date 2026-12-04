// ABIs are generated from freshly compiled contracts by scripts/export-abis.mjs.
import abis from "./abis.json";
export const SZ_ABI = abis.SZToken;
export const WRAPPER_ABI = abis.USDTcWrapper;
export const ADAPTER_ABI = abis.SourceDepositAdapter;
export const TOKEN_ABI = [
  "function balanceOf(address) view returns(uint256)",
  "function allowance(address,address) view returns(uint256)",
  "function approve(address,uint256) returns(bool)",
  "function decimals() view returns(uint8)",
];
export const CHAIN_ID = Number(import.meta.env.VITE_CHAIN_ID || 6921);
export const RPC =
  import.meta.env.VITE_XHAVIC_RPC_URL ||
  import.meta.env.VITE_RPC_URL ||
  "https://rpc.xhaviscan.com";
export const FALLBACK_RPCS = [
  "https://rpc.xhaviscan.com",
];
export const RPC_ENDPOINTS = Array.from(
  new Set([RPC, ...FALLBACK_RPCS].filter(Boolean))
);
export const EXPLORER =
  import.meta.env.VITE_EXPLORER_URL || "https://xhaviscan.com";
export const PROTOCOL_ADMIN = "0xa86d2526df2c06c8821b96f9adfda5386fed46b7";
export const ADDRESSES = {
  sz: import.meta.env.VITE_SZ_ADDRESS || "0xcBfbE07103e84fa29EA82A559F9C6C19d1E57535",
  et: import.meta.env.VITE_ET_ADDRESS || "0xfD0f706F76C9D2e177E208A3d8C93d85408C4913",
  usdt: import.meta.env.VITE_USDT_ADDRESS || "0xaa8451b68f9f1afFeAEc9a71095f9c1143CD5497",
  wrapper: import.meta.env.VITE_WRAPPER_ADDRESS || "0xaa8451b68f9f1afFeAEc9a71095f9c1143CD5497",
  adapter: import.meta.env.VITE_ADAPTER_ADDRESS || "0xE050bc1FCd01f41aEF571F462d8A1521C670537D",
};

export const CONTRACT_ADDRESSES: Record<number, Record<string, string>> = {
  6921: {
    szToken: ADDRESSES.sz,
    etToken: ADDRESSES.et,
    usdtToken: ADDRESSES.usdt,
    usdtcWrapper: ADDRESSES.wrapper,
    sourceAdapter: ADDRESSES.adapter,
    szManager: ADDRESSES.sz,
  },
  137: {
    szToken: ADDRESSES.sz,
    etToken: ADDRESSES.et,
    usdtToken: "0xc2132D05D31c914a87C6611C10748AEb04B58e8F",
    usdtcWrapper: ADDRESSES.wrapper,
    sourceAdapter: "0xaa8451b68f9f1afFeAEc9a71095f9c1143CD5497",
    szManager: ADDRESSES.sz,
  },
  56: {
    usdtToken: "0x55d398326f99059fF775485246999027B3197955",
    sourceAdapter: "0xfD0f706F76C9D2e177E208A3d8C93d85408C4913",
  },
  1: {
    usdtToken: "0xdAC17F958D2ee523a2206206994597C13D831ec7",
    sourceAdapter: "0xfD0f706F76C9D2e177E208A3d8C93d85408C4913",
  },
};
