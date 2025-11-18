"use client";

import { useState, useEffect } from "react";
import { apiClient } from "@/lib/api-client";

interface FormSectionData {
  section_name: string;
  form_data: Record<string, any>;
  validation_results?: any;
  document_url?: string;
  completed_at?: string;
  confidence_score?: number;
}

interface SubmissionData {
  vendor_id: string;
  vendor_name: string;
  vendor_email: string;
  status: string;
  business_details?: FormSectionData;
  contact_details?: FormSectionData;
  banking_details?: FormSectionData;
  compliance_details?: FormSectionData;
  comprehensive_validation?: {
    validation_passed: boolean;
    overall_confidence: number;
    total_issues: number;
    critical_issues: number;
    warnings: number;
  };
  onboarding_completed_at?: string;
  all_forms_completed: boolean;
  progress_percentage: number;
}

export default function OnboardingSuccess() {
  const [submissionData, setSubmissionData] = useState<SubmissionData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [downloadingPDF, setDownloadingPDF] = useState(false);
  const [downloadingJSON, setDownloadingJSON] = useState(false);
  const [resendingEmail, setResendingEmail] = useState(false);
  const [emailResent, setEmailResent] = useState(false);

  useEffect(() => {
    const fetchSubmissionData = async () => {
      try {
        const data = await apiClient.getSubmissionData();
        setSubmissionData(data);
      } catch (err: any) {
        console.error("Failed to fetch submission data:", err);
        setError("Failed to load submission data. Please try refreshing the page.");
      } finally {
        setLoading(false);
      }
    };

    fetchSubmissionData();
  }, []);

  const handleDownloadPDF = async () => {
    setDownloadingPDF(true);
    try {
      await apiClient.downloadPDF();
    } catch (err: any) {
      console.error("PDF download failed:", err);
      alert("Failed to download PDF. Please try again.");
    } finally {
      setDownloadingPDF(false);
    }
  };

  const handleDownloadJSON = async () => {
    setDownloadingJSON(true);
    try {
      await apiClient.downloadJSON();
    } catch (err: any) {
      console.error("JSON download failed:", err);
      alert("Failed to download JSON. Please try again.");
    } finally {
      setDownloadingJSON(false);
    }
  };

  const handleResendEmail = async () => {
    setResendingEmail(true);
    try {
      await apiClient.resendVerificationEmail();
      setEmailResent(true);
      setTimeout(() => setEmailResent(false), 5000);
    } catch (err: any) {
      console.error("Resend email failed:", err);
      alert("Failed to resend email. Please try again.");
    } finally {
      setResendingEmail(false);
    }
  };

  const formatFieldValue = (value: any): string => {
    if (value === null || value === undefined) return "N/A";
    if (typeof value === "object") return JSON.stringify(value);
    return String(value);
  };

  const renderFormSection = (section: FormSectionData | undefined, title: string) => {
    if (!section || !section.form_data) {
      return null;
    }

    return (
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-3">{title}</h3>
        <div className="bg-gray-50 rounded-lg p-4 space-y-2">
          {Object.entries(section.form_data)
            .filter(([key]) => !["document_url", "completed_at", "validation_results"].includes(key))
            .map(([key, value]) => (
              <div key={key} className="flex">
                <span className="font-medium text-gray-700 w-1/3">
                  {key.replace(/_/g, " ").replace(/\b\w/g, (l) => l.toUpperCase())}:
                </span>
                <span className="text-gray-600 flex-1">{formatFieldValue(value)}</span>
              </div>
            ))}
          {section.confidence_score !== undefined && (
            <div className="mt-3 pt-3 border-t border-gray-200">
              <span className="text-sm text-gray-500">
                Confidence Score: {(section.confidence_score * 100).toFixed(1)}%
              </span>
            </div>
          )}
        </div>
      </div>
    );
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading submission data...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 flex items-center justify-center p-4">
        <div className="bg-white rounded-lg shadow-xl p-8 max-w-md w-full text-center">
          <div className="text-red-600 mb-4">
            <svg className="w-16 h-16 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Error</h2>
          <p className="text-gray-600 mb-6">{error}</p>
          <button
            onClick={() => window.location.reload()}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Refresh Page
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 py-8 px-4">
      <div className="max-w-4xl mx-auto">
        {/* Success Header */}
        <div className="bg-white rounded-lg shadow-xl p-8 mb-6 text-center">
          <div className="mb-6">
            <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mx-auto">
              <svg className="w-12 h-12 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
          </div>

          <h1 className="text-3xl font-bold text-gray-900 mb-4">Onboarding Complete!</h1>
          <p className="text-lg text-gray-600 mb-2">
            Thank you, <strong>{submissionData?.vendor_name || "Vendor"}</strong>, for completing your vendor onboarding submission.
          </p>
          {submissionData?.onboarding_completed_at && (
            <p className="text-sm text-gray-500">
              Completed on {new Date(submissionData.onboarding_completed_at).toLocaleString()}
            </p>
          )}
          {submissionData?.vendor_id && (
            <p className="text-xs text-gray-400 mt-2">Vendor ID: {submissionData.vendor_id}</p>
          )}
        </div>

        {/* Validation Summary */}
        {submissionData?.comprehensive_validation && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Validation Summary</h2>
            <div className={`border-l-4 p-4 rounded ${
              submissionData.comprehensive_validation.validation_passed
                ? "bg-green-50 border-green-500"
                : "bg-yellow-50 border-yellow-500"
            }`}>
              <div className="flex items-center justify-between mb-2">
                <span className="font-semibold">
                  Status: {submissionData.comprehensive_validation.validation_passed ? "PASSED" : "REQUIRES REVIEW"}
                </span>
                <span className="text-sm">
                  Confidence: {(submissionData.comprehensive_validation.overall_confidence * 100).toFixed(1)}%
                </span>
              </div>
              <div className="text-sm text-gray-600">
                <p>Total Issues: {submissionData.comprehensive_validation.total_issues}</p>
                <p>Critical Issues: {submissionData.comprehensive_validation.critical_issues}</p>
                <p>Warnings: {submissionData.comprehensive_validation.warnings}</p>
              </div>
            </div>
          </div>
        )}

        {/* Download Section */}
        <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Download Your Submission</h2>
          <div className="flex flex-wrap gap-4">
            <button
              onClick={handleDownloadPDF}
              disabled={downloadingPDF}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              {downloadingPDF ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  <span>Generating...</span>
                </>
              ) : (
                <>
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  <span>Download PDF Summary</span>
                </>
              )}
            </button>
            <button
              onClick={handleDownloadJSON}
              disabled={downloadingJSON}
              className="px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              {downloadingJSON ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  <span>Exporting...</span>
                </>
              ) : (
                <>
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  <span>Download JSON Data</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Email Verification Section */}
        <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Email Verification</h2>
          <div className="space-y-4">
            <p className="text-gray-600">
              A verification email with all your submission details has been sent to{" "}
              <strong>{submissionData?.vendor_email}</strong>
            </p>
            <button
              onClick={handleResendEmail}
              disabled={resendingEmail || emailResent}
              className="px-6 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {resendingEmail
                ? "Sending..."
                : emailResent
                ? "Email Sent!"
                : "Resend Verification Email"}
            </button>
            {emailResent && (
              <p className="text-sm text-green-600">Email sent successfully!</p>
            )}
          </div>
        </div>

        {/* Data Preview Section */}
        <div className="bg-white rounded-lg shadow-xl p-8">
          <h2 className="text-2xl font-semibold text-gray-900 mb-6">Your Submission Details</h2>
          <div className="space-y-6">
            {renderFormSection(submissionData?.business_details, "Business Details")}
            {renderFormSection(submissionData?.contact_details, "Contact Information")}
            {renderFormSection(submissionData?.banking_details, "Banking & Payment")}
            {renderFormSection(submissionData?.compliance_details, "Compliance & Certifications")}
          </div>
        </div>

        {/* Next Steps */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mt-6">
          <h3 className="font-semibold text-blue-900 mb-3">What happens next?</h3>
          <ul className="space-y-2 text-sm text-blue-800">
            <li className="flex items-start">
              <span className="mr-2">✓</span>
              <span>Our procurement team will review your submitted information</span>
            </li>
            <li className="flex items-start">
              <span className="mr-2">✓</span>
              <span>AI-powered validation has been applied to your documents</span>
            </li>
            <li className="flex items-start">
              <span className="mr-2">✓</span>
              <span>You'll receive an email notification once your application is reviewed</span>
            </li>
            <li className="flex items-start">
              <span className="mr-2">✓</span>
              <span>If any clarifications are needed, we'll reach out to you promptly</span>
            </li>
          </ul>
        </div>

        {/* Contact Info */}
        <div className="bg-white rounded-lg shadow-xl p-6 mt-6 text-center">
          <p className="text-sm text-gray-600 mb-2">Questions or need assistance?</p>
          <p className="text-sm text-blue-600 font-medium">
            Contact our procurement team at{" "}
            <a href="mailto:procurement@company.com" className="underline">
              procurement@company.com
            </a>
          </p>
        </div>

        {/* Return Home Button */}
        <div className="mt-8 text-center">
          <a
            href="/"
            className="inline-block px-8 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            Return to Home
          </a>
        </div>
      </div>
    </div>
  );
}
