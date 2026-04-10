export interface ValidationRequest {
  card_number: string;
  issuer: string;
  balance: number;
}

export interface ValidationError {
  field: string;
  message: string;
}

export interface ValidationResponse {
  valid: boolean;
  issuer_name: string;
  card_type: string;
  errors: ValidationError[];
}

export interface PricingRequest {
  issuer: string;
  balance: number;
  card_number: string;
}

export interface PricingResponse {
  offer_price: number;
  trade_fee: number;
  processing_fee: number;
  final_payout: number;
  exchange_rate: number;
  fee_breakdown: {
    platform_fee_pct: number;
    processing_fee_pct: number;
  };
}

export interface TokenizeRequest {
  card_number: string;
  exp_month: string;
  exp_year: string;
  cvv: string;
}

export interface TokenizeResponse {
  token: string;
  last4: string;
  brand: string;
}

export interface ProcessPaymentRequest {
  token: string;
  amount: number;
  gift_card_offer_id: string;
}

export interface ProcessPaymentResponse {
  transaction_id: string | null;
  status: "success" | "failed";
  message: string;
  amount?: number;
  gift_card_offer_id?: string;
  timestamp?: string;
  error_code?: string;
}
