import { useState } from "react";
import { tokenizeCard, processPayment } from "../services/api";
import {
  formatCardNumber,
  formatExpiry,
  detectCardBrand,
} from "../services/validation";
import type { PricingResponse, ProcessPaymentResponse } from "../types";

interface Props {
  pricing: PricingResponse;
  onComplete: (result: ProcessPaymentResponse) => void;
  onBack: () => void;
}

const BRAND_ICONS: Record<string, string> = {
  visa: "💳 Visa",
  mastercard: "💳 MC",
  amex: "💳 Amex",
  unknown: "💳",
};

export default function PaymentForm({ pricing, onComplete, onBack }: Props) {
  const [cardNumber, setCardNumber] = useState("");
  const [expiry, setExpiry] = useState("");
  const [cvv, setCvv] = useState("");
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const rawNumber = cardNumber.replace(/\s/g, "");
  const brand = detectCardBrand(rawNumber);

  const isFormValid =
    rawNumber.length >= 13 &&
    expiry.length >= 4 &&
    cvv.length >= 3 &&
    name.trim().length > 0;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isFormValid) return;

    setLoading(true);
    setError("");

    try {
      const [expMonth, expYear] = expiry.split("/");
      const tokenResp = await tokenizeCard({
        card_number: rawNumber,
        exp_month: expMonth,
        exp_year: expYear.length === 2 ? "20" + expYear : expYear,
        cvv,
      });

      const paymentResp = await processPayment({
        token: tokenResp.token,
        amount: pricing.final_payout,
        gift_card_offer_id: `offer_${Date.now()}`,
      });

      onComplete(paymentResp);
    } catch (err: unknown) {
      const error = err as { response?: { data?: { message?: string; description?: string } } };
      setError(
        error.response?.data?.message ||
          error.response?.data?.description ||
          "Payment processing failed. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-white">Payout Details</h2>
      <p className="text-gray-400">
        Enter where you'd like to receive{" "}
        <span className="text-green-500 font-bold">
          ${pricing.final_payout.toFixed(2)}
        </span>
      </p>

      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Cardholder Name */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-1">
            Cardholder Name
          </label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="John Doe"
            className="w-full bg-gray-700 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {/* Card Number */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-1">
            Card Number
          </label>
          <div className="relative">
            <input
              type="text"
              value={cardNumber}
              onChange={(e) => setCardNumber(formatCardNumber(e.target.value))}
              placeholder="4242 4242 4242 4242"
              maxLength={23}
              className="w-full bg-gray-700 border border-gray-600 rounded-lg px-4 py-3 pr-20 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <span className="absolute right-3 top-3 text-gray-400 text-sm">
              {BRAND_ICONS[brand]}
            </span>
          </div>
        </div>

        {/* Expiry + CVV */}
        <div className="flex gap-4">
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-300 mb-1">
              Expiry
            </label>
            <input
              type="text"
              value={expiry}
              onChange={(e) => setExpiry(formatExpiry(e.target.value))}
              placeholder="MM/YY"
              maxLength={5}
              className="w-full bg-gray-700 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-300 mb-1">
              CVV
            </label>
            <input
              type="text"
              value={cvv}
              onChange={(e) =>
                setCvv(e.target.value.replace(/\D/g, "").slice(0, 4))
              }
              placeholder="123"
              maxLength={4}
              className="w-full bg-gray-700 border border-gray-600 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        {error && (
          <p className="text-red-400 text-sm bg-red-900/20 p-3 rounded-lg">
            {error}
          </p>
        )}

        <div className="flex gap-4 pt-2">
          <button
            type="button"
            onClick={onBack}
            disabled={loading}
            className="flex-1 py-3 px-6 rounded-lg font-semibold border border-gray-600 text-gray-300 hover:bg-gray-800 transition-colors"
          >
            Back
          </button>
          <button
            type="submit"
            disabled={!isFormValid || loading}
            className={`flex-1 py-3 px-6 rounded-lg font-semibold text-white transition-all ${
              isFormValid && !loading
                ? "bg-green-600 hover:bg-green-700 cursor-pointer"
                : "bg-gray-600 cursor-not-allowed"
            }`}
          >
            {loading ? (
              <span className="flex items-center justify-center gap-2">
                <span className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                Processing...
              </span>
            ) : (
              `Pay Out $${pricing.final_payout.toFixed(2)}`
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
