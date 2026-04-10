import { useState, useEffect } from "react";
import { getPrice } from "../services/api";
import type { PricingResponse } from "../types";

interface Props {
  cardNumber: string;
  issuer: string;
  balance: number;
  onAccept: (pricing: PricingResponse) => void;
  onBack: () => void;
}

export default function PricingDisplay({
  cardNumber,
  issuer,
  balance,
  onAccept,
  onBack,
}: Props) {
  const [pricing, setPricing] = useState<PricingResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError("");
    getPrice({ issuer, balance, card_number: cardNumber })
      .then((data) => {
        if (!cancelled) setPricing(data);
      })
      .catch((err) => {
        if (!cancelled) setError(err.response?.data?.error || "Failed to get pricing");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [cardNumber, issuer, balance]);

  if (loading) {
    return (
      <div className="space-y-4">
        <h2 className="text-2xl font-bold text-white">Calculating Your Offer...</h2>
        <div className="bg-gray-800 rounded-xl p-6 space-y-4 animate-pulse">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="h-6 bg-gray-700 rounded w-3/4" />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="space-y-4">
        <h2 className="text-2xl font-bold text-white">Pricing Error</h2>
        <p className="text-red-400">{error}</p>
        <button
          onClick={onBack}
          className="text-blue-400 hover:text-blue-300 underline"
        >
          Go Back
        </button>
      </div>
    );
  }

  if (!pricing) return null;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-white">Your Offer</h2>

      <div className="bg-gray-800 rounded-xl p-6 space-y-4">
        <div className="flex justify-between items-center text-gray-300">
          <span>Card Value</span>
          <span className="text-white font-medium transition-all duration-300">
            ${balance.toFixed(2)}
          </span>
        </div>

        <div className="flex justify-between items-center text-gray-300">
          <span>Exchange Rate</span>
          <span className="text-white font-medium transition-all duration-300">
            {(pricing.exchange_rate * 100).toFixed(0)}%
          </span>
        </div>

        <div className="flex justify-between items-center text-gray-300">
          <span>Offer Price</span>
          <span className="text-white font-medium transition-all duration-300">
            ${pricing.offer_price.toFixed(2)}
          </span>
        </div>

        <div className="border-t border-gray-700 pt-4" />

        <div className="flex justify-between items-center text-gray-400">
          <span>
            Platform Fee ({pricing.fee_breakdown.platform_fee_pct}%)
          </span>
          <span className="text-red-400 transition-all duration-300">
            -${pricing.trade_fee.toFixed(2)}
          </span>
        </div>

        <div className="flex justify-between items-center text-gray-400">
          <span>
            Processing Fee ({pricing.fee_breakdown.processing_fee_pct}%)
          </span>
          <span className="text-red-400 transition-all duration-300">
            -${pricing.processing_fee.toFixed(2)}
          </span>
        </div>

        <div className="border-t border-gray-700 pt-4" />

        <div className="flex justify-between items-center">
          <span className="text-xl font-bold text-white">Your Payout</span>
          <span className="text-3xl font-bold text-green-500 transition-all duration-300">
            ${pricing.final_payout.toFixed(2)}
          </span>
        </div>
      </div>

      <div className="flex gap-4">
        <button
          onClick={onBack}
          className="flex-1 py-3 px-6 rounded-lg font-semibold border border-gray-600 text-gray-300 hover:bg-gray-800 transition-colors"
        >
          Back
        </button>
        <button
          onClick={() => onAccept(pricing)}
          className="flex-1 py-3 px-6 rounded-lg font-semibold bg-green-600 hover:bg-green-700 text-white transition-colors"
        >
          Accept Offer
        </button>
      </div>
    </div>
  );
}
