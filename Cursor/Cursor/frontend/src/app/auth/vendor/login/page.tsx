"use client";

import { useState } from "react";
import { apiClient } from "@/lib/api-client";
import { User, Mail, CheckCircle2 } from "lucide-react";

export default function VendorLoginPage() {
  const [email, setEmail] = useState("");
  const [otp, setOtp] = useState("");
  const [password, setPassword] = useState("");
  const [authMethod, setAuthMethod] = useState<"otp" | "password">("otp");
  const [step, setStep] = useState<"email" | "otp" | "password" | "success">("email");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [countdown, setCountdown] = useState(0);
  
  const handleSendOTP = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      await apiClient.sendOTP(email, undefined); // No token initially for vendor login
      setStep("otp");
      setCountdown(60);

      // Start countdown timer
      const interval = setInterval(() => {
        setCountdown((prev) => {
          if (prev <= 1) {
            clearInterval(interval);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    } catch (err: any) {
      const errorDetail = err.response?.data?.detail || err.message || "Failed to send OTP. Please try again.";
      
      if (errorDetail.toLowerCase().includes("rate limit") || errorDetail.toLowerCase().includes("too many")) {
        setError("Too many requests. Please wait a few minutes before requesting another code.");
      } else {
        setError(errorDetail);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyOTP = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const result = await apiClient.verifyOTP(email, otp, undefined);
      
      const userType = result.user_type || (result.vendor_id ? 'vendor' : 'procurement');
      
      if (userType !== 'vendor') {
        setError('This email is not registered as a vendor. Please contact procurement team.');
        setLoading(false);
        return;
      }
      
      // Clear OTP but keep email for success message
      setOtp("");
      
      // Show success message - email will be sent by backend
      setStep("success");
      
    } catch (err: any) {
      setError(
        err.response?.data?.detail || "Invalid OTP. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const handlePasswordLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const result = await apiClient.loginWithPassword(
        email,
        password,
        undefined
      );
      
      const userType = result.user_type || (result.vendor_id ? 'vendor' : 'procurement');
      
      if (userType !== 'vendor') {
        setError('This email is not registered as a vendor. Please contact procurement team.');
        setLoading(false);
        return;
      }
      
      // For password login, redirect to onboarding if vendor_id exists
      if (result.vendor_id) {
        window.location.href = `/vendor/onboard/${result.vendor_id}`;
      } else {
        setError('Vendor account not found. Please use OTP authentication.');
      }
    } catch (err: any) {
      const errorDetail = err.response?.data?.detail || err.message || "Invalid email or password";
      setError(errorDetail);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-emerald-100 flex items-center justify-center p-4">
      <div className="max-w-md w-full">
        <div className="bg-white rounded-lg shadow-xl p-8">
          {step === "success" ? (
            <div className="text-center">
              <div className="flex items-center justify-center mb-4">
                <CheckCircle2 className="h-16 w-16 text-green-600" />
              </div>
              <h1 className="text-3xl font-bold mb-2 text-green-900">
                Thank You!
              </h1>
              <p className="text-gray-600 mb-6">
                Please check your email for the onboarding invitation link. Click the link to begin filling out your business details.
              </p>
              <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-6">
                <div className="flex items-start">
                  <Mail className="h-5 w-5 text-green-600 mr-2 mt-0.5" />
                  <div className="text-left">
                    <p className="text-sm font-medium text-green-900 mb-1">
                      Email Sent
                    </p>
                    <p className="text-xs text-green-700">
                      We've sent an invitation link to <strong>{email}</strong>. Please check your inbox and spam folder.
                    </p>
                  </div>
                </div>
              </div>
              <button
                onClick={() => {
                  setStep("email");
                  setEmail("");
                  setError("");
                }}
                className="w-full bg-green-600 text-white py-3 rounded-lg font-semibold hover:bg-green-700 transition-colors"
              >
                Back to Login
              </button>
            </div>
          ) : (
            <>
              <div className="text-center mb-8">
                <div className="flex items-center justify-center mb-4">
                  <User className="h-12 w-12 text-green-600" />
                </div>
                <h1 className="text-3xl font-bold mb-2 text-green-900">
                  Vendor Login
                </h1>
                <p className="text-gray-600">
                  {step === "email"
                    ? authMethod === "otp"
                      ? "Enter your email to receive a verification code for vendor onboarding"
                      : "Enter your email and password to continue onboarding"
                    : step === "otp"
                    ? "Enter the 6-digit code sent to your email"
                    : "Enter your password"}
                </p>
              </div>

              {error && (
                <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
                  {error}
                </div>
              )}

              {step === "email" ? (
                <>
                  {/* Auth Method Toggle */}
                  <div className="mb-6">
                    <div className="flex items-center justify-center space-x-4 mb-4">
                      <button
                        type="button"
                        onClick={() => {
                          setAuthMethod("otp");
                          setError("");
                        }}
                        className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                          authMethod === "otp"
                            ? "bg-green-600 text-white"
                            : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                        }`}
                      >
                        Login with OTP
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setAuthMethod("password");
                          setError("");
                        }}
                        className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                          authMethod === "password"
                            ? "bg-green-600 text-white"
                            : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                        }`}
                      >
                        Login with Password
                      </button>
                    </div>
                  </div>

                  {authMethod === "otp" ? (
                    <form onSubmit={handleSendOTP}>
                      <div className="mb-6">
                        <label
                          htmlFor="email"
                          className="block text-sm font-medium text-gray-700 mb-2"
                        >
                          Email Address
                        </label>
                        <input
                          type="email"
                          id="email"
                          value={email}
                          onChange={(e) => setEmail(e.target.value)}
                          required
                          className="w-full px-4 py-2 border border-green-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                          placeholder="vendor@example.com"
                        />
                      </div>

                      <button
                        type="submit"
                        disabled={loading}
                        className="w-full bg-green-600 text-white py-3 rounded-lg font-semibold hover:bg-green-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
                      >
                        {loading ? "Sending..." : "Send Vendor Verification Code"}
                      </button>
                    </form>
                  ) : (
                    <form onSubmit={handlePasswordLogin}>
                      <div className="mb-4">
                        <label
                          htmlFor="email-password"
                          className="block text-sm font-medium text-gray-700 mb-2"
                        >
                          Email Address
                        </label>
                        <input
                          type="email"
                          id="email-password"
                          value={email}
                          onChange={(e) => setEmail(e.target.value)}
                          required
                          className="w-full px-4 py-2 border border-green-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                          placeholder="vendor@example.com"
                        />
                      </div>

                      <div className="mb-6">
                        <label
                          htmlFor="password"
                          className="block text-sm font-medium text-gray-700 mb-2"
                        >
                          Password
                        </label>
                        <input
                          type="password"
                          id="password"
                          value={password}
                          onChange={(e) => setPassword(e.target.value)}
                          required
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                          placeholder="Enter your password"
                        />
                      </div>

                      <button
                        type="submit"
                        disabled={loading || !email || !password}
                        className="w-full bg-green-600 text-white py-3 rounded-lg font-semibold hover:bg-green-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
                      >
                        {loading ? "Logging in..." : "Login"}
                      </button>
                    </form>
                  )}
                </>
              ) : step === "otp" ? (
                <form onSubmit={handleVerifyOTP}>
                  <div className="mb-6">
                    <label
                      htmlFor="otp"
                      className="block text-sm font-medium text-gray-700 mb-2"
                    >
                      Verification Code
                    </label>
                    <input
                      type="text"
                      id="otp"
                      value={otp}
                      onChange={(e) => setOtp(e.target.value.replace(/\D/g, "").slice(0, 6))}
                      required
                      maxLength={6}
                      className="w-full px-4 py-3 text-center text-2xl font-bold tracking-widest border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                      placeholder="000000"
                    />
                    <p className="text-xs text-gray-500 mt-2">
                      Code sent to {email}
                    </p>
                  </div>

                  <button
                    type="submit"
                    disabled={loading || otp.length !== 6}
                    className="w-full bg-green-600 text-white py-3 rounded-lg font-semibold hover:bg-green-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed mb-4"
                  >
                    {loading ? "Verifying..." : "Verify Code"}
                  </button>

                  <button
                    type="button"
                    onClick={() => handleSendOTP({ preventDefault: () => {} } as any)}
                    disabled={loading || countdown > 0}
                    className="w-full text-green-600 py-2 text-sm hover:text-green-700 disabled:text-gray-400"
                  >
                    {countdown > 0
                      ? `Resend code in ${countdown}s`
                      : "Resend verification code"}
                  </button>

                  <button
                    type="button"
                    onClick={() => {
                      setStep("email");
                      setOtp("");
                      setError("");
                    }}
                    className="w-full text-gray-600 py-2 text-sm hover:text-gray-700 mt-2"
                  >
                    Change email address
                  </button>
                </form>
              ) : null}
            </>
          )}
        </div>

        <p className="text-center text-sm text-gray-600 mt-6">
          Secured with email verification and JWT authentication
        </p>
      </div>
    </div>
  );
}

