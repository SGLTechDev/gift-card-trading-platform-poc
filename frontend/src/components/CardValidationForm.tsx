import { useState, useEffect, useRef, useCallback } from "react";
import { validateCard } from "../services/api";
import { formatCardNumber } from "../services/validation";
import type { ValidationResponse } from "../types";

interface Props {
  onValid: (cardNumber: string, issuer: string, balance: number) => void;
}

const ISSUERS = [
  { value: "amazon", label: "Amazon" },
  { value: "visa", label: "Visa" },
  { value: "mastercard", label: "Mastercard" },
  { value: "apple", label: "Apple" },
  { value: "google_play", label: "Google Play" },
  { value: "steam", label: "Steam" },
  { value: "netflix", label: "Netflix" },
  { value: "spotify", label: "Spotify" },
];

export default function CardValidationForm({ onValid }: Props) {
  const [cardNumber, setCardNumber] = useState("");
  const [issuer, setIssuer] = useState("");
  const [balance, setBalance] = useState("");
  const [validation, setValidation] = useState<ValidationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const rawCardNumber = cardNumber.replace(/\s/g, "");

  const doValidate = useCallback(async () => {
    if (!rawCardNumber || !issuer || !balance) {
      setValidation(null);
      return;
    }
    setLoading(true);
    try {
      const result = await validateCard({
        card_number: rawCardNumber,
        issuer,
        balance: parseFloat(balance),
      });
      setValidation(result);
    } catch (err: unknown) {
      const error = err as { response?: { data?: ValidationResponse } };
      if (error.response?.data) {
        setValidation(error.response.data);
      }
    } finally {
      setLoading(false);
    }
  }, [rawCardNumber, issuer, balance]);

  useEffect(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(doValidate, 500);
    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current);
    };
  }, [doValidate]);

  const fieldError = (field: string) =>
    validation?.errors?.find((e) => e.field === field)?.message;

  const isValid = validation?.valid === true;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-white">Sell Your Gift Card</h2>
      <p className="text-gray-400">Enter your gift card details to get an instant quote.</p>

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
            placeholder="1234 5678 9012 3456"
            maxLength={23}
            className={`w-full bg-gray-700 border rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 transition-colors ${
              fieldError("card_number")
                ? "border-red-500 focus:ring-red-500"
                : isValid
                ? "border-green-500 focus:ring-green-500"
                : "border-gray-600 focus:ring-blue-500"
            }`}
          />
          {isValid && !fieldError("card_number") && (
            <span className="absolute right-3 top-3 text-green-500 text-xl">&#10003;</span>
          )}
        </div>
        {fieldError("card_number") && (
          <p className="text-red-400 text-sm mt-1">{fieldError("card_number")}</p>
        )}
      </div>

      {/* Issuer */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-1">
          Card Issuer
        </label>
        <select
          value={issuer}
          onChange={(e) => setIssuer(e.target.value)}
          className={`w-full bg-gray-700 border rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 transition-colors ${
            fieldError("issuer")
              ? "border-red-500 focus:ring-red-500"
              : issuer && isValid
              ? "border-green-500 focus:ring-green-500"
              : "border-gray-600 focus:ring-blue-500"
          }`}
        >
          <option value="">Select issuer...</option>
          {ISSUERS.map((i) => (
            <option key={i.value} value={i.value}>
              {i.label}
            </option>
          ))}
        </select>
        {fieldError("issuer") && (
          <p className="text-red-400 text-sm mt-1">{fieldError("issuer")}</p>
        )}
      </div>

      {/* Balance */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-1">
          Card Balance ($)
        </label>
        <input
          type="number"
          value={balance}
          onChange={(e) => setBalance(e.target.value)}
          placeholder="50.00"
          min="1"
          max="2000"
          step="0.01"
          className={`w-full bg-gray-700 border rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 transition-colors ${
            fieldError("balance")
              ? "border-red-500 focus:ring-red-500"
              : balance && isValid
              ? "border-green-500 focus:ring-green-500"
              : "border-gray-600 focus:ring-blue-500"
          }`}
        />
        {fieldError("balance") && (
          <p className="text-red-400 text-sm mt-1">{fieldError("balance")}</p>
        )}
      </div>

      {loading && (
        <p className="text-gray-400 text-sm animate-pulse">Validating...</p>
      )}

      <button
        onClick={() => onValid(rawCardNumber, issuer, parseFloat(balance))}
        disabled={!isValid}
        className={`w-full py-3 px-6 rounded-lg font-semibold text-lg transition-all ${
          isValid
            ? "bg-green-600 hover:bg-green-700 text-white cursor-pointer"
            : "bg-gray-600 text-gray-400 cursor-not-allowed"
        }`}
      >
        Continue to Pricing
      </button>
    </div>
  );
}
