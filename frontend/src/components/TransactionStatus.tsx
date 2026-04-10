import type { ProcessPaymentResponse, PricingResponse } from "../types";

interface Props {
  result: ProcessPaymentResponse;
  pricing: PricingResponse;
  onReset: () => void;
}

export default function TransactionStatus({ result, pricing, onReset }: Props) {
  const isSuccess = result.status === "success";

  return (
    <div className="space-y-6 text-center">
      {/* Status Icon */}
      <div
        className={`w-20 h-20 mx-auto rounded-full flex items-center justify-center text-4xl animate-bounce-once ${
          isSuccess ? "bg-green-900/40" : "bg-red-900/40"
        }`}
      >
        {isSuccess ? (
          <span className="text-green-500">&#10003;</span>
        ) : (
          <span className="text-red-500">&#10007;</span>
        )}
      </div>

      {/* Status Message */}
      <h2
        className={`text-2xl font-bold ${
          isSuccess ? "text-green-500" : "text-red-500"
        }`}
      >
        {isSuccess ? "Payment Successful!" : "Payment Failed"}
      </h2>
      <p className="text-gray-400">{result.message}</p>

      {/* Summary Card */}
      <div className="bg-gray-800 rounded-xl p-6 text-left space-y-3 max-w-md mx-auto">
        <h3 className="text-lg font-semibold text-white mb-4">
          Trade Summary
        </h3>

        {result.transaction_id && (
          <div className="flex justify-between text-sm">
            <span className="text-gray-400">Transaction ID</span>
            <span className="text-white font-mono text-xs">
              {result.transaction_id}
            </span>
          </div>
        )}

        <div className="flex justify-between text-sm">
          <span className="text-gray-400">Offer Price</span>
          <span className="text-white">${pricing.offer_price.toFixed(2)}</span>
        </div>

        <div className="flex justify-between text-sm">
          <span className="text-gray-400">Total Fees</span>
          <span className="text-red-400">
            -${(pricing.trade_fee + pricing.processing_fee).toFixed(2)}
          </span>
        </div>

        <div className="border-t border-gray-700 pt-3 flex justify-between">
          <span className="font-semibold text-white">Payout Amount</span>
          <span
            className={`font-bold text-lg ${
              isSuccess ? "text-green-500" : "text-gray-500"
            }`}
          >
            ${pricing.final_payout.toFixed(2)}
          </span>
        </div>

        {result.error_code && (
          <div className="flex justify-between text-sm pt-2">
            <span className="text-gray-400">Error Code</span>
            <span className="text-red-400 font-mono">{result.error_code}</span>
          </div>
        )}

        {result.timestamp && (
          <div className="flex justify-between text-sm">
            <span className="text-gray-400">Time</span>
            <span className="text-gray-300 text-xs">
              {new Date(result.timestamp).toLocaleString()}
            </span>
          </div>
        )}
      </div>

      {/* Actions */}
      <button
        onClick={onReset}
        className={`py-3 px-8 rounded-lg font-semibold transition-colors ${
          isSuccess
            ? "bg-gray-700 hover:bg-gray-600 text-white"
            : "bg-red-600 hover:bg-red-700 text-white"
        }`}
      >
        {isSuccess ? "Trade Another Card" : "Try Again"}
      </button>
    </div>
  );
}
