"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api-client";

export default function RequestVendorPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [formData, setFormData] = useState({
    vendor_name: "",
    vendor_email: "",
    contact_person: "",
    contact_number: "",
    vendor_category: "",
    remarks: "",
  });

  const handleChange = (
    e: React.ChangeEvent<
      HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement
    >
  ) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const result = await apiClient.createVendorRequest(formData);

      // Check if email was sent successfully
      if (result.onboarding_link_sent) {
        // Email sent successfully
        alert(
          `Vendor request created successfully! Invitation email sent to ${formData.vendor_email}`
        );
        router.push("/procurement/dashboard");
      } else {
        // Vendor created but email failed - show onboarding link
        const onboardingLink = result.onboarding_link;
        const emailError = result.email_error || "Email sending failed";
        
        const message = `Vendor request created successfully!\n\n` +
          `However, the invitation email could not be sent:\n${emailError}\n\n` +
          `Please manually send this onboarding link to the vendor:\n${onboardingLink}\n\n` +
          `Click OK to copy the link to clipboard.`;
        
        if (confirm(message)) {
          // Copy link to clipboard
          if (navigator.clipboard) {
            await navigator.clipboard.writeText(onboardingLink);
            alert("Onboarding link copied to clipboard!");
          }
        }
        router.push("/procurement/dashboard");
      }
    } catch (err: any) {
      // Extract detailed error information
      const errorDetail = err.response?.data?.detail || err.message || "Failed to create vendor request";
      const errorStatus = err.response?.status;
      const errorData = err.response?.data;
      
      console.error("Vendor creation error:", {
        status: errorStatus,
        detail: errorDetail,
        fullError: err,
        responseData: errorData,
        code: err.code,
        message: err.message,
        requestURL: err.config?.url,
        baseURL: err.config?.baseURL
      });
      
      // Check if vendor was created but email failed (partial success)
      if (errorData?.onboarding_link) {
        const onboardingLink = errorData.onboarding_link;
        const message = `Vendor created but email failed!\n\n` +
          `Error: ${errorDetail}\n\n` +
          `Onboarding link: ${onboardingLink}\n\n` +
          `Click OK to copy the link to clipboard.`;
        
        if (confirm(message)) {
          if (navigator.clipboard) {
            await navigator.clipboard.writeText(onboardingLink);
            alert("Onboarding link copied to clipboard!");
          }
        }
        router.push("/procurement/dashboard");
      } else {
        // Complete failure - show detailed error
        let displayError = errorDetail;
        
        // Handle network errors (no response from server)
        if (!err.response) {
          if (err.code === "ECONNREFUSED" || err.message?.includes("Network Error") || err.message?.includes("ERR_NETWORK")) {
            displayError = `Cannot connect to backend server at http://localhost:8001. Please ensure:\n\n` +
              `1. Backend server is running (check terminal)\n` +
              `2. Backend is running on port 8001\n` +
              `3. No firewall is blocking the connection\n\n` +
              `Error: ${err.message || err.code || "Connection refused"}`;
          } else if (err.code === "ETIMEDOUT" || err.message?.includes("timeout")) {
            displayError = `Request timed out. The backend server may be slow or unresponsive. Please try again.`;
          } else {
            displayError = `Network error: ${err.message || err.code || "Unknown error"}. Please check if the backend server is running.`;
          }
        } else {
          // Add helpful context for HTTP errors
          if (errorDetail.includes("AGNO runtime not initialized")) {
            displayError = "Backend initialization error: AGNO agents are not initialized. Please restart the backend server and try again.";
          } else if (errorStatus === 500) {
            displayError = `Server error: ${errorDetail}. Please check the backend logs for more details.`;
          } else if (errorStatus === 503) {
            displayError = "Service unavailable: The backend service may be starting up. Please wait a moment and try again.";
          } else if (errorStatus === 404) {
            displayError = `Endpoint not found: ${err.config?.url}. Please check if the backend API endpoint exists.`;
          } else if (errorStatus === 403) {
            displayError = `Access forbidden: ${errorDetail}. Please check your permissions.`;
          }
        }
        
        setError(displayError);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="container mx-auto px-4 max-w-2xl">
        <div className="bg-white rounded-lg shadow-md p-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Request New Vendor
          </h1>
          <p className="text-gray-600 mb-8">
            Fill in the vendor details to send an onboarding invitation
          </p>

          {error && (
            <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Vendor Name */}
            <div>
              <label
                htmlFor="vendor_name"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Vendor Name <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                id="vendor_name"
                name="vendor_name"
                value={formData.vendor_name}
                onChange={handleChange}
                required
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="ABC Technologies Pvt. Ltd."
              />
            </div>

            {/* Vendor Email */}
            <div>
              <label
                htmlFor="vendor_email"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Vendor Email <span className="text-red-500">*</span>
              </label>
              <input
                type="email"
                id="vendor_email"
                name="vendor_email"
                value={formData.vendor_email}
                onChange={handleChange}
                required
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="vendor@abc.com"
              />
              <p className="text-xs text-gray-500 mt-1">
                Onboarding invitation will be sent to this email
              </p>
            </div>

            {/* Contact Person */}
            <div>
              <label
                htmlFor="contact_person"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Contact Person
              </label>
              <input
                type="text"
                id="contact_person"
                name="contact_person"
                value={formData.contact_person}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="John Doe"
              />
            </div>

            {/* Contact Number */}
            <div>
              <label
                htmlFor="contact_number"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Contact Number
              </label>
              <input
                type="tel"
                id="contact_number"
                name="contact_number"
                value={formData.contact_number}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="+91 9876543210"
              />
            </div>

            {/* Vendor Category */}
            <div>
              <label
                htmlFor="vendor_category"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Vendor Category
              </label>
              <select
                id="vendor_category"
                name="vendor_category"
                value={formData.vendor_category}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="">Select category...</option>
                <option value="IT Supplier">IT Supplier</option>
                <option value="Logistics">Logistics</option>
                <option value="Office Supplies">Office Supplies</option>
                <option value="Consulting">Consulting</option>
                <option value="Manufacturing">Manufacturing</option>
                <option value="Other">Other</option>
              </select>
            </div>

            {/* Remarks */}
            <div>
              <label
                htmlFor="remarks"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Remarks
              </label>
              <textarea
                id="remarks"
                name="remarks"
                value={formData.remarks}
                onChange={handleChange}
                rows={3}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Additional notes or special requirements..."
              />
            </div>

            {/* Action Buttons */}
            <div className="flex gap-4 pt-4">
              <button
                type="button"
                onClick={() => router.back()}
                className="flex-1 px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading}
                className="flex-1 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
              >
                {loading ? "Sending Invitation..." : "Send Invitation"}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

