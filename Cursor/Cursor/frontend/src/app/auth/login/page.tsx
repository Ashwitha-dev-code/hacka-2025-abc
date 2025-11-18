"use client";

import { useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { apiClient } from "@/lib/api-client";
import { Building2, User } from "lucide-react";

function LoginContent() {
  const [email, setEmail] = useState("");
  const [otp, setOtp] = useState("");
  const [password, setPassword] = useState("");
  const [authMethod, setAuthMethod] = useState<"otp" | "password">("otp");
  const [step, setStep] = useState<"email" | "otp" | "password">("email");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [countdown, setCountdown] = useState(0);
  const [showSetPassword, setShowSetPassword] = useState(false);
  const [redirecting, setRedirecting] = useState(false);
  
  const router = useRouter();
  const searchParams = useSearchParams();
  const token = searchParams.get("token"); // Onboarding token from email
  const returnUrl = searchParams.get("returnUrl"); // Return URL after login (for admin dashboard)
  
  // Determine login type: vendor has token, admin has returnUrl or no token
  const isVendorLogin = !!token;
  const isAdminLogin = !!returnUrl || (!token && !returnUrl);
  const loginType = isVendorLogin ? 'vendor' : 'admin';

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
      
      // Log for debugging
      console.log('OTP Verification Result:', result);
      
      // Redirect based on user_type from response or vendor_id
      // Priority: user_type from response > vendor_id check > URL token
      let userType = result.user_type;
      
      // If user_type is not returned, determine it based on vendor_id and email patterns
      if (!userType) {
        if (result.vendor_id) {
          userType = 'vendor';
        } else {
          // Check if this looks like an admin/procurement email (not vendor email)
          // Admin emails typically don't have vendor tokens and are not in vendor format
          const isVendorEmailPattern = email.includes('vendor') || email.includes('supplier') || token;
          userType = isVendorEmailPattern ? 'vendor' : 'procurement';
        }
      }
      
      console.log('User Type:', userType);
      
      // Clear form state
      setOtp("");
      setEmail("");
      setStep("email");
      
      // Set redirecting state
      setRedirecting(true);
      
      // Determine redirect URL
      let redirectUrl = "";
      if (userType === 'procurement' || userType === 'admin') {
        // Admin/Procurement users ALWAYS go to dashboard, ignore any token in URL
        redirectUrl = returnUrl || "/procurement/dashboard";
        console.log('Redirecting admin to:', redirectUrl);
      } else if (userType === 'vendor') {
        // Vendor onboarding flow - preserve token from URL or use vendor_id
        const onboardingToken = token || result.vendor_id;
        if (onboardingToken) {
          redirectUrl = `/vendor/onboard/${onboardingToken}`;
          console.log('Redirecting vendor to:', redirectUrl);
        } else {
          // Fallback: redirect to dashboard for vendors without tokens
          redirectUrl = '/procurement/dashboard';
          console.log('No token found, redirecting vendor to dashboard:', redirectUrl);
        }
        
        // Add immediate console debugging
        console.log('Final redirect decision:', { userType, redirectUrl, email, token, returnUrl });
      } else {
        // Fallback: default to dashboard for unknown user types
        redirectUrl = returnUrl || "/procurement/dashboard";
        console.log('Unknown user type, redirecting to dashboard:', redirectUrl);
      }
      
      // Use window.location.href for more reliable redirect
      setTimeout(() => {
        console.log('Performing redirect to:', redirectUrl);
        try {
          window.location.href = redirectUrl;
        } catch (redirectError) {
          console.error('Redirect failed:', redirectError);
          // Fallback: try window.location.replace
          window.location.replace(redirectUrl);
        }
      }, 1000); // Increased delay to ensure message is visible
      
    } catch (err: any) {
      setError(
        err.response?.data?.detail || "Invalid OTP. Please try again."
      );
      setLoading(false);
      setRedirecting(false);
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
      
      // Redirect based on user_type from response or vendor_id
      // Priority: user_type from response > vendor_id check > URL token
      const userType = result.user_type || (result.vendor_id ? 'vendor' : 'procurement');
      
      if (userType === 'procurement') {
        // Admin/Procurement users ALWAYS go to dashboard, ignore any token in URL
        router.push(returnUrl || "/procurement/dashboard");
      } else if (userType === 'vendor') {
        // Vendor onboarding flow - preserve token from URL or use vendor_id
        const onboardingToken = token || result.vendor_id;
        if (onboardingToken) {
          router.push(`/vendor/onboard/${onboardingToken}`);
        } else {
          // Fallback: redirect to vendor onboarding without token (will need to re-authenticate)
          router.push('/auth/login');
        }
      } else {
        // Fallback: default to dashboard for unknown user types
        router.push(returnUrl || "/procurement/dashboard");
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
            <div className="flex items-center justify-center mb-4">
              {loginType === 'admin' ? (
                <Building2 className="h-12 w-12 text-blue-600" />
              ) : (
                <User className="h-12 w-12 text-green-600" />
              )}
            </div>
            <h1 className={`text-3xl font-bold mb-2 ${loginType === 'admin' ? 'text-blue-900' : 'text-green-900'}`}>
              {loginType === 'vendor' ? "Vendor Onboarding" : "Admin Login"}
            </h1>
            <p className="text-gray-600">
              {step === "email"
                ? authMethod === "otp"
                  ? loginType === 'vendor'
                    ? "Enter your email to receive a verification code for vendor onboarding"
                    : "Enter your email to access the procurement dashboard"
                  : loginType === 'vendor'
                  ? "Enter your email and password to continue onboarding"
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
                  <span className="text-green-800 font-semibold text-sm">Authentication successful! Redirecting to dashboard...</span>
                </div>
                <div className="space-y-2">
                  <button
                    onClick={() => {
                      console.log('Manual redirect to dashboard clicked');
                      window.location.href = "/procurement/dashboard";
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
                      className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:border-transparent ${
                        loginType === 'admin' 
                          ? 'border-blue-300 focus:ring-blue-500' 
                          : 'border-green-300 focus:ring-green-500'
                      }`}
                      placeholder={loginType === 'vendor' ? "vendor@example.com" : "admin@company.com"}
                    />
                  </div>

                  <button
                    type="submit"
                    disabled={loading || redirecting}
                    className={`w-full text-white py-3 rounded-lg font-semibold transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed ${
                      loginType === 'admin'
                        ? 'bg-blue-600 hover:bg-blue-700'
                        : 'bg-green-600 hover:bg-green-700'
                    }`}
                  >
                    {loading ? "Sending..." : loginType === 'admin' ? "Send Admin Verification Code" : "Send Vendor Verification Code"}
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
                      className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:border-transparent ${
                        loginType === 'admin' 
                          ? 'border-blue-300 focus:ring-blue-500' 
                          : 'border-green-300 focus:ring-green-500'
                      }`}
                      placeholder={loginType === 'vendor' ? "vendor@example.com" : "admin@company.com"}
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
                disabled={loading || otp.length !== 6 || redirecting}
                className={`w-full text-white py-3 rounded-lg font-semibold transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed mb-4 ${
                  loginType === 'admin'
                    ? 'bg-blue-600 hover:bg-blue-700'
                    : 'bg-green-600 hover:bg-green-700'
                }`}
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

export default function LoginPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    }>
      <LoginContent />
    </Suspense>
  );
}
