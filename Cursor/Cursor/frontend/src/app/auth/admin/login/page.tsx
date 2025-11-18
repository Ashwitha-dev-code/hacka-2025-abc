"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api-client";
import { Building2 } from "lucide-react";

export default function AdminLoginPage() {
  const [email, setEmail] = useState("");
  const [otp, setOtp] = useState("");
  const [password, setPassword] = useState("");
  const [authMethod, setAuthMethod] = useState<"otp" | "password">("otp");
  const [step, setStep] = useState<"email" | "otp" | "password">("email");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [countdown, setCountdown] = useState(0);
  const [redirecting, setRedirecting] = useState(false);
  
  const router = useRouter();

  const handleSendOTP = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      await apiClient.sendOTP(email, undefined); // No token for admin login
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
      const result = await apiClient.verifyOTP(email, otp, undefined); // No token for admin
      
      // Enhanced user type detection with admin email fallback
      let userType = result.user_type;
      
      // If user_type is not returned, determine it based on vendor_id and email patterns
      if (!userType) {
        if (result.vendor_id) {
          userType = 'vendor';
        } else {
          // Check if this looks like an admin email (no vendor_id and matches admin pattern)
          // For admin login, we assume admin unless proven otherwise
          userType = 'procurement';
        }
      }
      
      console.log('Admin OTP Verification Result:', result);
      console.log('Admin User Type:', userType);
      console.log('Admin Email:', email);
      
      // For admin login, be more permissive - accept procurement, admin, or unknown (assume admin)
      if (userType !== 'procurement' && userType !== 'admin' && userType !== 'unknown') {
        setError('This email is not authorized for admin access. Please use vendor login.');
        setLoading(false);
        return;
      }
      
      // Set redirecting state
      setRedirecting(true);
      
      // IMMEDIATE redirect with multiple fallback mechanisms
      console.log('Admin authentication successful, redirecting immediately');
      
      // Try multiple redirect methods immediately
      try {
        // Method 1: Router push
        router.push("/procurement/dashboard");
        console.log('Router.push successful');
        return;
      } catch (routerError) {
        console.error('Router.push failed:', routerError);
      }
      
      try {
        // Method 2: window.location.href
        window.location.href = "/procurement/dashboard";
        console.log('window.location.href successful');
        return;
      } catch (locationError) {
        console.error('window.location.href failed:', locationError);
      }
      
      try {
        // Method 3: window.location.replace
        window.location.replace("/procurement/dashboard");
        console.log('window.location.replace successful');
        return;
      } catch (replaceError) {
        console.error('window.location.replace failed:', replaceError);
      }
      
      // Method 4: Force reload to dashboard
      console.log('Using force reload method');
      window.location.assign("/procurement/dashboard");
      
    } catch (err: any) {
      setError(
        err.response?.data?.detail || "Invalid OTP. Please try again."
      );
      setLoading(false);
      setRedirecting(false);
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
        undefined // No token for admin
      );
      
      // Enhanced user type detection
      let userType = result.user_type;
      
      // If user_type is not returned, determine it based on vendor_id
      if (!userType) {
        userType = result.vendor_id ? 'vendor' : 'procurement';
      }
      
      console.log('Admin Password Login Result:', result);
      console.log('Admin User Type:', userType);
      
      if (userType !== 'procurement' && userType !== 'admin') {
        setError('This email is not authorized for admin access. Please use vendor login.');
        setLoading(false);
        return;
      }
      
      // Enhanced redirect with fallback
      try {
        router.push("/procurement/dashboard");
      } catch (redirectError) {
        console.error('Admin router push failed, using window.location:', redirectError);
        window.location.href = "/procurement/dashboard";
      }
    } catch (err: any) {
      const errorDetail = err.response?.data?.detail || err.message || "Invalid email or password";
      setError(errorDetail);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <div className="max-w-md w-full">
        <div className="bg-white rounded-lg shadow-xl p-8">
          <div className="text-center mb-8">
            <div className="flex items-center justify-center mb-4">
              <Building2 className="h-12 w-12 text-blue-600" />
            </div>
            <h1 className="text-3xl font-bold mb-2 text-blue-900">
              Admin Login
            </h1>
            <p className="text-gray-600">
              {step === "email"
                ? authMethod === "otp"
                  ? "Enter your email to access the procurement dashboard"
                  : "Enter your email and password to access the dashboard"
                : step === "otp"
                ? "Enter the 6-digit code sent to your email"
                : "Enter your password"}
            </p>
          </div>

          {redirecting && (
            <div className="mb-6">
              <div className="p-4 bg-green-50 border-2 border-green-200 rounded-lg text-center">
                <div className="flex items-center justify-center mb-3">
                  <div className="animate-spin rounded-full h-5 w-5 border-2 border-green-600 mr-3"></div>
                  <span className="text-green-800 font-semibold text-sm">Authentication successful! Redirecting to Admin Dashboard...</span>
                </div>
                <div className="space-y-2">
                  <button
                    onClick={() => {
                      console.log('Manual admin redirect clicked');
                      try {
                        router.push("/procurement/dashboard");
                      } catch (e) {
                        window.location.href = "/procurement/dashboard";
                      }
                    }}
                    className="w-full bg-green-600 text-white py-2 px-4 rounded-lg font-medium hover:bg-green-700 transition-colors text-sm"
                  >
                    🚀 Go to Admin Dashboard Now
                  </button>
                  <button
                    onClick={() => window.location.href = "/procurement/dashboard"}
                    className="w-full bg-blue-100 text-blue-800 py-2 px-4 rounded-lg font-medium hover:bg-blue-200 transition-colors text-sm"
                  >
                    Continue to Dashboard
                  </button>
                </div>
                <p className="text-xs text-green-600 mt-2">
                  If redirect takes longer than 3 seconds, use the buttons above
                </p>
              </div>
            </div>
          )}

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
                      className="w-full px-4 py-2 border border-blue-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="admin@company.com"
                    />
                  </div>

                  <button
                    type="submit"
                    disabled={loading || redirecting}
                    className="w-full bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
                  >
                    {loading ? "Sending..." : "Send Admin Verification Code"}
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
                      className="w-full px-4 py-2 border border-blue-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="admin@company.com"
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

                  <button
                    type="submit"
                    disabled={loading || !email || !password}
                    className="w-full bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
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
                  className="w-full px-4 py-3 text-center text-2xl font-bold tracking-widest border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="000000"
                />
                <p className="text-xs text-gray-500 mt-2">
                  Code sent to {email}
                </p>
              </div>

              <button
                type="submit"
                disabled={loading || otp.length !== 6 || redirecting}
                className="w-full bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed mb-4"
              >
                {redirecting ? "Redirecting..." : loading ? "Verifying..." : "Verify Code"}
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

