"use client";

import { useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { apiClient } from "@/lib/api-client";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [otp, setOtp] = useState("");
  const [password, setPassword] = useState("");
  const [authMethod, setAuthMethod] = useState<"otp" | "password">("otp");
  const [step, setStep] = useState<"email" | "otp" | "password">("email");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [countdown, setCountdown] = useState(0);
  const [showSetPassword, setShowSetPassword] = useState(false);
  
  const router = useRouter();
  const searchParams = useSearchParams();
  const token = searchParams.get("token"); // Onboarding token from email

  const handleSendOTP = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      // Only pass token if it exists and is not empty
      // This allows procurement portal login without a token
      const onboardingToken = token && token.trim() ? token : undefined;
      
      await apiClient.sendOTP(email, onboardingToken);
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
      // Provide more specific error messages
      const errorDetail = err.response?.data?.detail || err.message || "Failed to send OTP. Please try again.";
      
      // Check for specific error types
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
      const result = await apiClient.verifyOTP(email, otp, token || undefined);
      
      // Redirect based on context
      if (token) {
        // Vendor onboarding flow
        router.push(`/vendor/onboard/${token}`);
      } else {
        // Procurement flow
        router.push("/procurement/dashboard");
      }
    } catch (err: any) {
      setError(
        err.response?.data?.detail || "Invalid OTP. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleSetPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    if (!token) {
      setError("Onboarding token is required to set password");
      setLoading(false);
      return;
    }

    try {
      await apiClient.setPassword(email, password, token);
      setError("");
      setShowSetPassword(false);
      setAuthMethod("password");
      setStep("password");
      // Show success message
      alert("Password set successfully! You can now login with your password.");
    } catch (err: any) {
      setError(
        err.response?.data?.detail || "Failed to set password. Please try again."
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
        token || undefined
      );
      
      // Redirect based on context
      if (token) {
        // Vendor onboarding flow
        router.push(`/vendor/onboard/${token}`);
      } else {
        // Procurement flow
        router.push("/procurement/dashboard");
      }
    } catch (err: any) {
      const errorDetail = err.response?.data?.detail || err.message || "Invalid email or password";
      
      // Check if password is not set
      if (errorDetail.includes("Password not set") || errorDetail.includes("password not set")) {
        setError("Password not set. Please use OTP authentication or set a password first.");
        if (token) {
          setShowSetPassword(true);
        }
      } else {
        setError(errorDetail);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <div className="max-w-md w-full">
        <div className="bg-white rounded-lg shadow-xl p-8">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              {token ? "Vendor Onboarding" : "Procurement Portal"}
            </h1>
            <p className="text-gray-600">
              {step === "email"
                ? authMethod === "otp"
                  ? "Enter your email to receive a verification code"
                  : "Enter your email and password to login"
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
                        ? "bg-blue-600 text-white"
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
                        ? "bg-blue-600 text-white"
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
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="vendor@example.com"
                    />
                  </div>

                  <button
                    type="submit"
                    disabled={loading}
                    className="w-full bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
                  >
                    {loading ? "Sending..." : "Send Verification Code"}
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
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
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
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="Enter your password"
                    />
                  </div>

                  {token && !showSetPassword && (
                    <button
                      type="button"
                      onClick={() => setShowSetPassword(true)}
                      className="w-full text-blue-600 py-2 text-sm hover:text-blue-700 mb-4"
                    >
                      Set a password instead
                    </button>
                  )}

                  <button
                    type="submit"
                    disabled={loading || !email || !password}
                    className="w-full bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
                  >
                    {loading ? "Logging in..." : "Login"}
                  </button>
                </form>
              )}

              {showSetPassword && token && (
                <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
                  <h3 className="text-sm font-semibold text-blue-900 mb-2">
                    Set Password
                  </h3>
                  <form onSubmit={handleSetPassword}>
                    <div className="mb-4">
                      <label
                        htmlFor="new-password"
                        className="block text-sm font-medium text-gray-700 mb-2"
                      >
                        New Password (min 8 characters, must include letters and numbers)
                      </label>
                      <input
                        type="password"
                        id="new-password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        required
                        minLength={8}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        placeholder="Enter new password"
                      />
                    </div>
                    <div className="flex space-x-2">
                      <button
                        type="submit"
                        disabled={loading || password.length < 8}
                        className="flex-1 bg-green-600 text-white py-2 rounded-lg font-medium hover:bg-green-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
                      >
                        Set Password
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setShowSetPassword(false);
                          setPassword("");
                        }}
                        className="flex-1 bg-gray-200 text-gray-700 py-2 rounded-lg font-medium hover:bg-gray-300 transition-colors"
                      >
                        Cancel
                      </button>
                    </div>
                  </form>
                </div>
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
                  className="w-full px-4 py-3 text-center text-2xl font-bold tracking-widest border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="000000"
                />
                <p className="text-xs text-gray-500 mt-2">
                  Code sent to {email}
                </p>
              </div>

              <button
                type="submit"
                disabled={loading || otp.length !== 6}
                className="w-full bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed mb-4"
              >
                {loading ? "Verifying..." : "Verify Code"}
              </button>

              <button
                type="button"
                onClick={() => handleSendOTP({ preventDefault: () => {} } as any)}
                disabled={loading || countdown > 0}
                className="w-full text-blue-600 py-2 text-sm hover:text-blue-700 disabled:text-gray-400"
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
        </div>

        <p className="text-center text-sm text-gray-600 mt-6">
          Secured with email verification and JWT authentication
        </p>
      </div>
    </div>
  );
}

