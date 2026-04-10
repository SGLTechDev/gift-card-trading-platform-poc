import { useState } from "react";
import CardValidationForm from "./components/CardValidationForm";
import PricingDisplay from "./components/PricingDisplay";
import PaymentForm from "./components/PaymentForm";
import TransactionStatus from "./components/TransactionStatus";
import type { PricingResponse, ProcessPaymentResponse } from "./types";

type Step = "validate" | "pricing" | "payment" | "result";

const STEP_LABELS: Record<Step, string> = {
  validate: "Card Details",
  pricing: "Pricing",
  payment: "Payment",
  result: "Complete",
};

const STEPS: Step[] = ["validate", "pricing", "payment", "result"];

export default function App() {
  const [step, setStep] = useState<Step>("validate");
  const [cardNumber, setCardNumber] = useState("");
  const [issuer, setIssuer] = useState("");
  const [balance, setBalance] = useState(0);
  const [pricing, setPricing] = useState<PricingResponse | null>(null);
  const [result, setResult] = useState<ProcessPaymentResponse | null>(null);

  const reset = () => {
    setStep("validate");
    setCardNumber("");
    setIssuer("");
    setBalance(0);
    setPricing(null);
    setResult(null);
  };

  return (
    <div className="min-h-screen bg-gray-900 flex items-center justify-center p-4">
      <div className="w-full max-w-lg">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-white mb-2">
            Gift Card Exchange
          </h1>
          <p className="text-gray-500">
            Trade your gift cards for instant cash
          </p>
        </div>

        {/* Step Indicator */}
        <div className="flex items-center justify-between mb-8 px-2">
          {STEPS.map((s, i) => {
            const isActive = STEPS.indexOf(step) >= i;
            return (
              <div key={s} className="flex items-center flex-1">
                <div className="flex flex-col items-center flex-1">
                  <div
                    className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold transition-colors ${
                      isActive
                        ? "bg-green-600 text-white"
                        : "bg-gray-700 text-gray-500"
                    }`}
                  >
                    {i + 1}
                  </div>
                  <span
                    className={`text-xs mt-1 ${
                      isActive ? "text-green-500" : "text-gray-600"
                    }`}
                  >
                    {STEP_LABELS[s]}
                  </span>
                </div>
                {i < STEPS.length - 1 && (
                  <div
                    className={`h-0.5 flex-1 mx-1 mb-5 transition-colors ${
                      STEPS.indexOf(step) > i ? "bg-green-600" : "bg-gray-700"
                    }`}
                  />
                )}
              </div>
            );
          })}
        </div>

        {/* Card */}
        <div className="bg-gray-800/50 backdrop-blur rounded-2xl p-6 shadow-xl border border-gray-700/50">
          {step === "validate" && (
            <CardValidationForm
              onValid={(cn, iss, bal) => {
                setCardNumber(cn);
                setIssuer(iss);
                setBalance(bal);
                setStep("pricing");
              }}
            />
          )}

          {step === "pricing" && (
            <PricingDisplay
              cardNumber={cardNumber}
              issuer={issuer}
              balance={balance}
              onAccept={(p) => {
                setPricing(p);
                setStep("payment");
              }}
              onBack={() => setStep("validate")}
            />
          )}

          {step === "payment" && pricing && (
            <PaymentForm
              pricing={pricing}
              onComplete={(r) => {
                setResult(r);
                setStep("result");
              }}
              onBack={() => setStep("pricing")}
            />
          )}

          {step === "result" && result && pricing && (
            <TransactionStatus
              result={result}
              pricing={pricing}
              onReset={reset}
            />
          )}
        </div>

        {/* Footer */}
        <p className="text-center text-gray-600 text-xs mt-6">
          This is a POC demo. No real transactions are processed.
        </p>
      </div>
    </div>
  );
}
