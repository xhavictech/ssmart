import { Link } from "react-router-dom";
import { SwizLogo } from "./SwizLogo";
import { ExternalLink } from "lucide-react";
import { EXPLORER } from "../constants/contracts";
import { useUiData as useWeb3 } from "../hooks/useUiData";

export function Footer() {
  const { walletState } = useWeb3();

  return (
    <footer className="w-full bg-[#0C0C0C] text-white border-t-[3px] border-t-[#8B1A1A] mt-20 pt-16 pb-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
        {/* Footer Top Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-10">
          {/* Col 1 & 2: Brand Information */}
          <div className="lg:col-span-2 space-y-4">
            <SwizLogo size="md" forceTheme="dark" showTagline />
            <p className="font-cond font-semibold text-xs tracking-wider uppercase text-[#8B1A1A]">
              We Deliver Wealth. Not Just Promises.
            </p>
            <p className="text-xs text-white/50 leading-relaxed max-w-sm font-light">
              Swizcoin pioneers algorithmic dynamic pricing combined with twenty-year progressive unlock schedules, automated FIFO buybacks, and multi-sig treasury governance.
            </p>

            <div className="flex items-center gap-3 pt-2">
              <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-white/5 border border-white/10 text-xs font-mono text-white/70">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                <span>{walletState.networkName || "Xhavic Network"}</span>
              </div>
            </div>
          </div>

          {/* Col 3: DApp Navigation */}
          <div className="space-y-3">
            <h4 className="font-cond font-bold text-xs tracking-widest uppercase text-white pb-2 border-b border-white/10">
              Protocol DApp
            </h4>
            <ul className="space-y-2 text-xs font-cond tracking-wide text-white/60">
              <li>
                <Link to="/" className="hover:text-white hover:text-[#8B1A1A] transition-colors">
                  Overview & Calculator
                </Link>
              </li>
              <li>
                <Link to="/buy" className="hover:text-white hover:text-[#8B1A1A] transition-colors">
                  Buy Swiz Tokens
                </Link>
              </li>
              <li>
                <Link to="/bridge" className="hover:text-white hover:text-[#8B1A1A] transition-colors">
                  Cross-Chain USDT Bridge
                </Link>
              </li>
              <li>
                <Link to="/dashboard" className="hover:text-white hover:text-[#8B1A1A] transition-colors">
                  Staking Dashboard
                </Link>
              </li>
            </ul>
          </div>

          {/* Col 4: Architecture */}
          <div className="space-y-3">
            <h4 className="font-cond font-bold text-xs tracking-widest uppercase text-white pb-2 border-b border-white/10">
              Architecture
            </h4>
            <ul className="space-y-2 text-xs font-cond tracking-wide text-white/60">
              <li>
                <span className="text-white/40">Pricing:</span> +2.33% / Threshold Step
              </li>
              <li>
                <span className="text-white/40">Vesting:</span> 20 Years (5% Annual)
              </li>
              <li>
                <span className="text-white/40">Matching:</span> Automated FIFO Engine
              </li>
              <li>
                <a
                  href={EXPLORER}
                  target="_blank"
                  rel="noreferrer"
                  className="hover:text-white text-[#8B1A1A] flex items-center gap-1 transition-colors"
                >
                  <span>Block Explorer</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              </li>
            </ul>
          </div>

          {/* Col 5: Security & Governance */}
          <div className="space-y-3">
            <h4 className="font-cond font-bold text-xs tracking-widest uppercase text-white pb-2 border-b border-white/10">
              Governance
            </h4>
            <ul className="space-y-2 text-xs font-cond tracking-wide text-white/60">
              <li>
                <Link to="/admin" className="hover:text-white hover:text-[#8B1A1A] transition-colors">
                  Admin Console
                </Link>
              </li>
              <li>
                <span className="text-emerald-400/90 font-mono">100% Contract Custody</span>
              </li>
              <li>
                <span className="text-white/40">Multi-Sig:</span> Treasury Guarded
              </li>
              {import.meta.env.VITE_TERMS_URL && (
                <li>
                  <a href={import.meta.env.VITE_TERMS_URL} className="hover:text-white">Terms of Use</a>
                </li>
              )}
              {import.meta.env.VITE_PRIVACY_URL && (
                <li>
                  <a href={import.meta.env.VITE_PRIVACY_URL} className="hover:text-white">Privacy Policy</a>
                </li>
              )}
            </ul>
          </div>
        </div>

        {/* Footer Bottom Disclaimers */}
        <div className="pt-8 border-t border-white/10 flex flex-col md:flex-row items-center justify-between gap-4 text-xs font-mono text-white/40">
          <div>
            © {new Date().getFullYear()} Swizcoin Protocol Ecosystem. All rights reserved.
          </div>
          <p className="text-[11px] text-white/35 max-w-xl text-center md:text-right leading-relaxed font-sans">
            Protocol reference price is an algorithmic benchmark and not a guaranteed market price or financial return. Staking unlocks occur in linear 365-day increments. Non-custodial operations deployed on Xhavic Network.
          </p>
        </div>
      </div>
    </footer>
  );
}
