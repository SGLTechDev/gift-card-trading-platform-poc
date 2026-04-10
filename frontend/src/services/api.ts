import axios from "axios";
import type {
  ValidationRequest,
  ValidationResponse,
  PricingRequest,
  PricingResponse,
  TokenizeRequest,
  TokenizeResponse,
  ProcessPaymentRequest,
  ProcessPaymentResponse,
} from "../types";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:5000",
  timeout: 10000,
  headers: {
    "Content-Type": "application/json",
  },
});

// Retry interceptor: 1 retry on network error
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const config = error.config;
    if (!config || config._retry) {
      return Promise.reject(error);
    }
    if (!error.response) {
      config._retry = true;
      return api(config);
    }
    return Promise.reject(error);
  }
);

export async function validateCard(
  data: ValidationRequest
): Promise<ValidationResponse> {
  const resp = await api.post<ValidationResponse>("/api/validate", data);
  return resp.data;
}

export async function getPrice(
  data: PricingRequest
): Promise<PricingResponse> {
  const resp = await api.post<PricingResponse>("/api/price", data);
  return resp.data;
}

export async function tokenizeCard(
  data: TokenizeRequest
): Promise<TokenizeResponse> {
  const resp = await api.post<TokenizeResponse>("/api/payment/tokenize", data);
  return resp.data;
}

export async function processPayment(
  data: ProcessPaymentRequest
): Promise<ProcessPaymentResponse> {
  const resp = await api.post<ProcessPaymentResponse>(
    "/api/payment/process",
    data
  );
  return resp.data;
}
