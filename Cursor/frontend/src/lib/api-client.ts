/**
 * API Client
 * Type-safe HTTP client for backend API
 */

import axios, { AxiosInstance, AxiosError } from "axios";

// Backend API Base URL
// Set NEXT_PUBLIC_API_BASE_URL in .env.local to override
// Default port is 8001 (backend runs on port 8001)
const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8001";

class APIClient {
  private client: AxiosInstance;
  private isRefreshing: boolean = false;
  private refreshPromise: Promise<any> | null = null;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      withCredentials: true, // Include cookies for JWT
      headers: {
        "Content-Type": "application/json",
      },
    });

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        // Log request details in development
        if (process.env.NODE_ENV === "development") {
          console.log("API Request:", {
            method: config.method?.toUpperCase(),
            url: config.url,
            baseURL: config.baseURL,
            fullURL: `${config.baseURL}${config.url}`,
            headers: config.headers,
          });
        }
        return config;
      },
      (error) => {
        console.error("Request interceptor error:", error);
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => {
        return response;
      },
      async (error: AxiosError) => {
        // Log error details in development
        if (process.env.NODE_ENV === "development") {
          console.error("API Error:", {
            message: error.message,
            code: error.code,
            status: error.response?.status,
            statusText: error.response?.statusText,
            data: error.response?.data,
            config: {
              url: error.config?.url,
              baseURL: error.config?.baseURL,
              method: error.config?.method,
              headers: error.config?.headers,
            },
          });
        }

        // Handle 401 unauthorized
        if (error.response?.status === 401) {
          const originalRequest = error.config;
          
          // Don't retry if this is already a refresh-token request (prevents infinite loop)
          if (originalRequest?.url?.includes("/api/auth/refresh-token")) {
            // Refresh token endpoint itself failed, redirect to login
            if (typeof window !== "undefined") {
              const currentPath = window.location.pathname;
              const token = new URLSearchParams(window.location.search).get("token");
              if (token && currentPath.includes("/vendor/onboard")) {
                window.location.href = `/auth/login?token=${token}`;
              } else {
                window.location.href = "/auth/login";
              }
            }
            return Promise.reject(error);
          }

          // Prevent concurrent refresh attempts
          if (!this.isRefreshing) {
            this.isRefreshing = true;
            this.refreshPromise = this.client
              .post("/api/auth/refresh-token")
              .then(() => {
                this.isRefreshing = false;
                this.refreshPromise = null;
              })
              .catch((refreshError) => {
                this.isRefreshing = false;
                this.refreshPromise = null;
                // Refresh failed, redirect to login
                if (typeof window !== "undefined") {
                  const currentPath = window.location.pathname;
                  const token = new URLSearchParams(window.location.search).get("token");
                  if (token && currentPath.includes("/vendor/onboard")) {
                    window.location.href = `/auth/login?token=${token}`;
                  } else {
                    window.location.href = "/auth/login";
                  }
                }
                return Promise.reject(refreshError);
              });
          }

          // Wait for refresh to complete, then retry original request
          try {
            await this.refreshPromise;
            if (originalRequest) {
              return this.client.request(originalRequest);
            }
          } catch (refreshError) {
            return Promise.reject(error);
          }
        }

        return Promise.reject(error);
      }
    );
  }

  // Auth methods
  async sendOTP(email: string, onboardingToken?: string) {
    const response = await this.client.post("/api/auth/send-otp", {
      email,
      onboarding_token: onboardingToken,
    });
    return response.data;
  }

  async verifyOTP(email: string, otp: string, onboardingToken?: string) {
    const response = await this.client.post("/api/auth/verify-otp", {
      email,
      otp,
      onboarding_token: onboardingToken,
    });
    return response.data;
  }

  /**
   * Check authentication status by making a lightweight API call
   */
  async checkAuthStatus() {
    try {
      // Try to get dashboard metrics as a way to verify authentication
      await this.client.get("/api/procurement/dashboard/metrics");
      return true;
    } catch (error: any) {
      if (error.response?.status === 401) {
        return false;
      }
      // For other errors, assume authenticated (might be a different issue)
      return true;
    }
  }

  async setPassword(email: string, password: string, onboardingToken: string) {
    const response = await this.client.post("/api/auth/set-password", {
      email,
      password,
      onboarding_token: onboardingToken,
    });
    return response.data;
  }

  async loginWithPassword(email: string, password: string, onboardingToken?: string) {
    const response = await this.client.post("/api/auth/login-password", {
      email,
      password,
      onboarding_token: onboardingToken,
    });
    return response.data;
  }

  async logout() {
    const response = await this.client.post("/api/auth/logout");
    return response.data;
  }

  // Procurement methods
  async createVendorRequest(data: any) {
    const response = await this.client.post(
      "/api/procurement/vendor-request",
      data
    );
    return response.data;
  }

  async listVendors(filters?: {
    status_filter?: string;
    category_filter?: string;
    search?: string;
    skip?: number;
    limit?: number;
  }) {
    const response = await this.client.get("/api/procurement/vendors", {
      params: filters,
    });
    return response.data;
  }

  async getVendorDetails(vendorId: string) {
    const response = await this.client.get(
      `/api/procurement/vendors/${vendorId}`
    );
    return response.data;
  }

  async getBatchVendorDetails(vendorIds: string[]) {
    const response = await this.client.post(
      "/api/procurement/vendors/batch-details",
      vendorIds
    );
    return response.data;
  }

  async validateVendor(vendorId: string) {
    const response = await this.client.put(
      `/api/procurement/vendors/${vendorId}/validate`
    );
    return response.data;
  }

  async denyVendor(vendorId: string, reason: string) {
    const response = await this.client.put(
      `/api/procurement/vendors/${vendorId}/deny`,
      { reason }
    );
    return response.data;
  }

  async deleteVendor(vendorId: string, hardDelete: boolean = false) {
    const response = await this.client.delete(
      `/api/procurement/vendors/${vendorId}`,
      {
        params: { hard_delete: hardDelete },
      }
    );
    return response.data;
  }

  async getDashboardMetrics() {
    const response = await this.client.get(
      "/api/procurement/dashboard/metrics"
    );
    return response.data;
  }

  // Vendor onboarding methods
  async submitBusinessDetails(formData: FormData) {
    const response = await this.client.post(
      "/api/vendor/onboard/business",
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response.data;
  }

  async submitContactDetails(formData: FormData) {
    const response = await this.client.post(
      "/api/vendor/onboard/contact",
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response.data;
  }

  async submitBankingDetails(formData: FormData) {
    const response = await this.client.post(
      "/api/vendor/onboard/banking",
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response.data;
  }

  async submitComplianceDetails(formData: FormData) {
    const response = await this.client.post(
      "/api/vendor/onboard/compliance",
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response.data;
  }

  async getOnboardingProgress() {
    const response = await this.client.get("/api/vendor/onboard/progress");
    return response.data;
  }

  async getSubmissionData() {
    const response = await this.client.get("/api/vendor/onboard/submission-data");
    return response.data;
  }

  async downloadPDF() {
    const response = await this.client.get("/api/vendor/onboard/download/pdf", {
      responseType: "blob",
    });
    // Create blob URL and trigger download
    const blob = new Blob([response.data], { type: "application/pdf" });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `vendor-submission-${Date.now()}.pdf`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
    return { success: true };
  }

  async downloadJSON() {
    const response = await this.client.get("/api/vendor/onboard/download/json", {
      responseType: "blob",
    });
    // Create blob URL and trigger download
    const blob = new Blob([response.data], { type: "application/json" });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `vendor-submission-${Date.now()}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
    return { success: true };
  }

  async resendVerificationEmail() {
    const response = await this.client.post("/api/vendor/onboard/resend-verification-email");
    return response.data;
  }

  // Follow-up methods
  async listFollowups(vendorId?: string) {
    const response = await this.client.get("/api/followups", {
      params: { vendor_id: vendorId },
    });
    return response.data;
  }

  async triggerManualFollowup(data: any) {
    const response = await this.client.post("/api/followups/manual", data);
    return response.data;
  }

  async approveFollowup(followupId: string) {
    const response = await this.client.put(
      `/api/followups/${followupId}/approve`
    );
    return response.data;
  }

  // Draft methods
  async saveDraft(section: string, formData: any) {
    const response = await this.client.post(
      `/api/vendor/onboard/draft/${section}`,
      formData
    );
    return response.data;
  }

  async loadDraft(section: string) {
    const response = await this.client.get(
      `/api/vendor/onboard/draft/${section}`
    );
    return response.data;
  }

  async exportVendorsPDF() {
    const response = await this.client.get(
      "/api/procurement/vendors/export/pdf",
      {
        responseType: "blob",
      }
    );
    // Create blob URL and trigger download
    const blob = new Blob([response.data], { type: "application/pdf" });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `vendors-export-${Date.now()}.pdf`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
    return { success: true };
  }
}

// Export singleton instance
export const apiClient = new APIClient();

