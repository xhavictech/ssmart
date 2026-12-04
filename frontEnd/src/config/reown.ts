import { createAppKit } from "@reown/appkit/react";
import { EthersAdapter } from "@reown/appkit-adapter-ethers";
import { polygon, bsc, mainnet, defineChain } from "@reown/appkit/networks";
import { ConnectionController } from "@reown/appkit-controllers";
import { CHAIN_ID } from "../constants/contracts";

// Bridge extension RDNS on window.ethereum so AppKit checkInstalled detects browser extensions directly
if (typeof window !== "undefined" && (window as any).ethereum) {
  try {
    const eth = (window as any).ethereum;
    if (eth.isMetaMask) {
      eth["io.metamask"] = true;
    }
    if (eth.isCoinbaseWallet) {
      eth["com.coinbase.wallet"] = true;
    }
    if (eth.isRabby) {
      eth["io.rabby"] = true;
    }
  } catch {}
}

export const xhavic = defineChain({
  id: 6921,
  name: "Xhavic",
  chainNamespace: "eip155",
  caipNetworkId: "eip155:6921",
  nativeCurrency: { name: "Xhavic", symbol: "XHAV", decimals: 18 },
  rpcUrls: {
    default: { http: ["https://rpc.xhaviscan.com"] },
  },
  blockExplorers: {
    default: { name: "XhaviScan", url: "https://xhaviscan.com" },
  },
});

const customPolygon = {
  ...polygon,
  rpcUrls: {
    ...polygon.rpcUrls,
    default: {
      http: ["https://polygon-bor-rpc.publicnode.com", "https://polygon.drpc.org"],
    },
  },
};

const getOrigin = () => {
  if (typeof window !== "undefined" && window.location?.origin) {
    return window.location.origin;
  }
  return "https://swizsmart.com";
};

const origin = getOrigin();
const iconUrl = `${origin}/swiz-logo-nav.jpg`;

const activeDefaultNetwork = CHAIN_ID === 137 ? customPolygon : xhavic;

export const appKitModal = createAppKit({
  adapters: [new EthersAdapter()],
  networks: [xhavic, customPolygon, bsc, mainnet],
  defaultNetwork: activeDefaultNetwork,
  projectId: import.meta.env.VITE_REOWN_PROJECT_ID || "9ce8edabce7cd1b12d6efad5b0af9c5f",
  metadata: {
    name: "Swiz Smart",
    description: "Twenty-year progressive token unlock",
    url: origin,
    icons: [iconUrl],
  },
  themeMode: "light",
  themeVariables: {
    "--w3m-accent": "#8B1A1A",
    "--w3m-border-radius-master": "12px",
    "--w3m-z-index": 99999,
  },
  featuredWalletIds: [
    "c57ca95b47569778a828d19178114f4db188b89b763c899ba0be274e97267d96", // MetaMask
    "4622a2b2d6af1c9844944291e5e7351a6aa24cd7b23099efac1b2fd875da31a0", // Trust Wallet
    "19177a98252e07ddfc9d0b19ba8caf39f9b65964b3b952f4eed0df8400a047a1", // Rabby
    "fd20dc426fb3704d1f62d8280cb265b7339d8a1f8d49fa1800ae31014812821f", // Coinbase Wallet
  ],
  features: { analytics: false, email: false, socials: [] },
  enableInjected: true,
  enableEIP6963: true,
  enableCoinbase: true,
  allWallets: "SHOW",
});

/**
 * Open AppKit modal while resetting any stale WalletConnect connection error flags
 */
export const openAppKit = async (options?: any) => {
  try {
    ConnectionController.setWcError(false);
    ConnectionController.resetWcConnection();
  } catch {}
  return appKitModal.open(options);
};
