"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { apiClient } from "@/lib/api-client";

const STEPS = [
  { id: 1, name: "Business Details", section: "business" },
  { id: 2, name: "Contact Information", section: "contact" },
  { id: 3, name: "Banking & Payment", section: "banking" },
  { id: 4, name: "Compliance & Certifications", section: "compliance" },
];

export default function VendorOnboarding() {
  const params = useParams();
  const router = useRouter();
  const token = params.token as string;

  const [currentStep, setCurrentStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [validationResults, setValidationResults] = useState<any>(null);

  // Check authentication and redirect if needed
  useEffect(() => {
    // Check if user is authenticated by trying to fetch onboarding progress
    const checkAuth = async () => {
      try {
        await apiClient.getOnboardingProgress();
      } catch (err: any) {
        // If 401, redirect to login with token
        if (err.response?.status === 401) {
          router.push(`/auth/login?token=${token}`);
        }
      }
    };
    
    if (token) {
      checkAuth();
    }
  }, [token, router]);

  const handleNext = () => {
    if (currentStep < STEPS.length) {
      setCurrentStep(currentStep + 1);
      setValidationResults(null);
    }
  };

  const handleBack = () => {
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1);
    }
  };

  const handleFormSubmit = async (formData: any, file: File) => {
    setLoading(true);
    setError("");
    setValidationResults(null);

    try {
      const data = new FormData();
      
      // Add form fields to FormData
      Object.keys(formData).forEach((key) => {
        if (formData[key] !== null && formData[key] !== undefined) {
          data.append(key, formData[key]);
        }
      });
      
      // Add PDF file
      data.append(`${STEPS[currentStep - 1].section}_pdf`, file);

      // Submit to appropriate endpoint with timeout
      let result;
      const submitPromise = (() => {
        switch (STEPS[currentStep - 1].section) {
          case "business":
            return apiClient.submitBusinessDetails(data);
          case "contact":
            return apiClient.submitContactDetails(data);
          case "banking":
            return apiClient.submitBankingDetails(data);
          case "compliance":
            return apiClient.submitComplianceDetails(data);
          default:
            throw new Error("Invalid step");
        }
      })();

      // Add timeout to prevent stuck "Validating..." state
      const timeoutPromise = new Promise((_, reject) => {
        setTimeout(() => reject(new Error("Request timeout. Please try again.")), 60000); // 60 second timeout
      });

      result = await Promise.race([submitPromise, timeoutPromise]) as any;

      setValidationResults(result);

      // If validation passed or user wants to continue anyway
      if (result.confidence_score > 0.85 || result.mismatches.length === 0) {
        if (currentStep === STEPS.length) {
          // All forms complete
          router.push("/vendor/onboard/success");
        } else {
          // Move to next step
          setTimeout(() => handleNext(), 2000);
        }
      }
    } catch (err: any) {
      // Handle authentication errors
      if (err.response?.status === 401) {
        // Token expired or invalid, redirect to login
        setError("Your session has expired. Please log in again.");
        setTimeout(() => {
          router.push(`/auth/login?token=${token}`);
        }, 2000);
        return;
      }

      // Handle timeout errors
      if (err.message?.includes("timeout")) {
        setError("Request timed out. Please check your connection and try again.");
        return;
      }

      // Handle network errors
      if (err.code === "ECONNABORTED" || err.message?.includes("Network Error")) {
        setError("Network error. Please check your connection and try again.");
        return;
      }

      // Handle other errors with specific messages
      const errorMessage = err.response?.data?.detail || err.message || "Failed to submit form. Please try again.";
      setError(errorMessage);
      
      // Log error for debugging
      console.error("Form submission error:", {
        error: err,
        step: STEPS[currentStep - 1].section,
        status: err.response?.status,
        data: err.response?.data,
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="container mx-auto px-4 max-w-4xl">
        {/* Progress Stepper */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            {STEPS.map((step, index) => (
              <div key={step.id} className="flex items-center flex-1">
                <div className="flex items-center">
                  <div
                    className={`w-10 h-10 rounded-full flex items-center justify-center font-semibold
                    ${
                      currentStep > step.id
                        ? "bg-green-500 text-white"
                        : currentStep === step.id
                        ? "bg-blue-600 text-white"
                        : "bg-gray-200 text-gray-600"
                    }`}
                  >
                    {currentStep > step.id ? "✓" : step.id}
                  </div>
                  <div className="ml-3 hidden md:block">
                    <p
                      className={`text-sm font-medium ${
                        currentStep >= step.id
                          ? "text-gray-900"
                          : "text-gray-500"
                      }`}
                    >
                      {step.name}
                    </p>
                  </div>
                </div>
                {index < STEPS.length - 1 && (
                  <div
                    className={`flex-1 h-1 mx-4 ${
                      currentStep > step.id ? "bg-green-500" : "bg-gray-200"
                    }`}
                  />
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Form Container */}
        <div className="bg-white rounded-lg shadow-md p-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">
            {STEPS[currentStep - 1].name}
          </h2>

          {error && (
            <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
              {error}
            </div>
          )}

          {validationResults && (
            <div
              className={`mb-4 p-4 rounded-lg ${
                validationResults.confidence_score > 0.85
                  ? "bg-green-50 border border-green-200 text-green-700"
                  : "bg-yellow-50 border border-yellow-200 text-yellow-700"
              }`}
            >
              <p className="font-semibold">
                Validation Confidence: {(validationResults.confidence_score * 100).toFixed(1)}%
              </p>
              {validationResults.mismatches.length > 0 && (
                <div className="mt-2">
                  <p className="text-sm">
                    Mismatches found in: {validationResults.mismatches.map((m: any) => m.field).join(", ")}
                  </p>
                </div>
              )}
            </div>
          )}

          {/* Dynamic Form Component */}
          <FormStepContent
            step={currentStep}
            onSubmit={handleFormSubmit}
            loading={loading}
            onBack={handleBack}
            isFirstStep={currentStep === 1}
            isLastStep={currentStep === STEPS.length}
          />
        </div>
      </div>
    </div>
  );
}

// Form component with proper fields for each step
function FormStepContent({
  step,
  onSubmit,
  loading,
  onBack,
  isFirstStep,
  isLastStep,
}: any) {
  const [formData, setFormData] = useState<any>({});
  const [file, setFile] = useState<File | null>(null);
  const [errors, setErrors] = useState<any>({});

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>
  ) => {
    const { name, value } = e.target;
    setFormData((prev: any) => ({
      ...prev,
      [name]: name === "year_established" || name === "number_of_employees" 
        ? (value ? parseInt(value) : undefined)
        : value,
    }));
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors((prev: any) => {
        const newErrors = { ...prev };
        delete newErrors[name];
        return newErrors;
      });
    }
  };

  const validateForm = () => {
    const newErrors: any = {};
    
    if (step === 1) {
      // Business Details validation
      if (!formData.legal_business_name?.trim()) {
        newErrors.legal_business_name = "Legal business name is required";
      }
      if (!formData.business_registration_number?.trim()) {
        newErrors.business_registration_number = "Business registration number is required";
      }
      if (!formData.business_type) {
        newErrors.business_type = "Business type is required";
      }
      if (!formData.year_established) {
        newErrors.year_established = "Year established is required";
      } else if (formData.year_established < 1800 || formData.year_established > new Date().getFullYear()) {
        newErrors.year_established = `Year must be between 1800 and ${new Date().getFullYear()}`;
      }
      if (!formData.business_address?.trim() || formData.business_address.trim().length < 10) {
        newErrors.business_address = "Business address must be at least 10 characters";
      }
      if (!formData.industry_sector?.trim()) {
        newErrors.industry_sector = "Industry sector is required";
      }
    } else if (step === 2) {
      // Contact Details validation
      if (!formData.primary_contact_name?.trim()) {
        newErrors.primary_contact_name = "Primary contact name is required";
      }
      if (!formData.job_title?.trim()) {
        newErrors.job_title = "Job title is required";
      }
      if (!formData.email_address?.trim()) {
        newErrors.email_address = "Email address is required";
      } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email_address)) {
        newErrors.email_address = "Invalid email address";
      }
      if (!formData.phone_number?.trim()) {
        newErrors.phone_number = "Phone number is required";
      }
    } else if (step === 3) {
      // Banking Details validation
      if (!formData.bank_name?.trim()) {
        newErrors.bank_name = "Bank name is required";
      }
      if (!formData.account_holder_name?.trim()) {
        newErrors.account_holder_name = "Account holder name is required";
      }
      if (!formData.account_number?.trim()) {
        newErrors.account_number = "Account number is required";
      } else if (formData.account_number.length < 8 || formData.account_number.length > 18) {
        newErrors.account_number = "Account number must be 8-18 characters";
      }
      if (!formData.account_type) {
        newErrors.account_type = "Account type is required";
      }
      if (!formData.routing_swift_code?.trim()) {
        newErrors.routing_swift_code = "Routing/SWIFT code is required";
      }
      if (!formData.payment_terms?.trim()) {
        newErrors.payment_terms = "Payment terms is required";
      }
      if (!formData.currency?.trim() || formData.currency.length !== 3) {
        newErrors.currency = "Currency code is required (3 letters, e.g., USD)";
      }
    } else if (step === 4) {
      // Compliance Details validation
      if (!formData.tax_identification_number?.trim()) {
        newErrors.tax_identification_number = "Tax identification number is required";
      }
      if (!formData.business_license_number?.trim()) {
        newErrors.business_license_number = "Business license number is required";
      }
      if (!formData.license_expiry_date?.trim()) {
        newErrors.license_expiry_date = "License expiry date is required";
      }
      if (!formData.insurance_provider?.trim()) {
        newErrors.insurance_provider = "Insurance provider is required";
      }
      if (!formData.insurance_policy_number?.trim()) {
        newErrors.insurance_policy_number = "Insurance policy number is required";
      }
      if (!formData.insurance_expiry_date?.trim()) {
        newErrors.insurance_expiry_date = "Insurance expiry date is required";
      }
    }
    
    if (!file) {
      newErrors.file = "Please upload the required PDF document";
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (validateForm()) {
      onSubmit(formData, file!);
    }
  };

  // Render form fields based on step
  const renderFormFields = () => {
    if (step === 1) {
      // Business Details Form
      return (
        <div className="space-y-6">
          <div>
            <label htmlFor="legal_business_name" className="block text-sm font-medium text-gray-700 mb-2">
              Legal Business Name <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="legal_business_name"
              name="legal_business_name"
              value={formData.legal_business_name || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.legal_business_name ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="ABC Technologies Private Limited"
            />
            {errors.legal_business_name && (
              <p className="mt-1 text-sm text-red-600">{errors.legal_business_name}</p>
            )}
          </div>

          <div>
            <label htmlFor="business_registration_number" className="block text-sm font-medium text-gray-700 mb-2">
              Business Registration Number <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="business_registration_number"
              name="business_registration_number"
              value={formData.business_registration_number || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.business_registration_number ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="U74999MH2020PTC123456"
            />
            {errors.business_registration_number && (
              <p className="mt-1 text-sm text-red-600">{errors.business_registration_number}</p>
            )}
          </div>

          <div>
            <label htmlFor="business_type" className="block text-sm font-medium text-gray-700 mb-2">
              Business Type <span className="text-red-500">*</span>
            </label>
            <select
              id="business_type"
              name="business_type"
              value={formData.business_type || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.business_type ? "border-red-500" : "border-gray-300"
              }`}
            >
              <option value="">Select business type...</option>
              <option value="Sole Proprietorship">Sole Proprietorship</option>
              <option value="LLC">LLC</option>
              <option value="Corporation">Corporation</option>
              <option value="Partnership">Partnership</option>
            </select>
            {errors.business_type && (
              <p className="mt-1 text-sm text-red-600">{errors.business_type}</p>
            )}
          </div>

          <div>
            <label htmlFor="year_established" className="block text-sm font-medium text-gray-700 mb-2">
              Year Established <span className="text-red-500">*</span>
            </label>
            <input
              type="number"
              id="year_established"
              name="year_established"
              value={formData.year_established || ""}
              onChange={handleChange}
              required
              min="1800"
              max={new Date().getFullYear()}
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.year_established ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="2020"
            />
            {errors.year_established && (
              <p className="mt-1 text-sm text-red-600">{errors.year_established}</p>
            )}
          </div>

          <div>
            <label htmlFor="business_address" className="block text-sm font-medium text-gray-700 mb-2">
              Business Address <span className="text-red-500">*</span>
            </label>
            <textarea
              id="business_address"
              name="business_address"
              value={formData.business_address || ""}
              onChange={handleChange}
              required
              rows={3}
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.business_address ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="123 Tech Park, Electronic City, Bangalore, Karnataka, India - 560100"
            />
            {errors.business_address && (
              <p className="mt-1 text-sm text-red-600">{errors.business_address}</p>
            )}
          </div>

          <div>
            <label htmlFor="number_of_employees" className="block text-sm font-medium text-gray-700 mb-2">
              Number of Employees
            </label>
            <input
              type="number"
              id="number_of_employees"
              name="number_of_employees"
              value={formData.number_of_employees || ""}
              onChange={handleChange}
              min="1"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="150"
            />
          </div>

          <div>
            <label htmlFor="industry_sector" className="block text-sm font-medium text-gray-700 mb-2">
              Industry Sector <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="industry_sector"
              name="industry_sector"
              value={formData.industry_sector || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.industry_sector ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="Information Technology"
            />
            {errors.industry_sector && (
              <p className="mt-1 text-sm text-red-600">{errors.industry_sector}</p>
            )}
          </div>
        </div>
      );
    } else if (step === 2) {
      // Contact Details Form
      return (
        <div className="space-y-6">
          <div>
            <label htmlFor="primary_contact_name" className="block text-sm font-medium text-gray-700 mb-2">
              Primary Contact Name <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="primary_contact_name"
              name="primary_contact_name"
              value={formData.primary_contact_name || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.primary_contact_name ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="John Smith"
            />
            {errors.primary_contact_name && (
              <p className="mt-1 text-sm text-red-600">{errors.primary_contact_name}</p>
            )}
          </div>

          <div>
            <label htmlFor="job_title" className="block text-sm font-medium text-gray-700 mb-2">
              Job Title <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="job_title"
              name="job_title"
              value={formData.job_title || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.job_title ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="Chief Operating Officer"
            />
            {errors.job_title && (
              <p className="mt-1 text-sm text-red-600">{errors.job_title}</p>
            )}
          </div>

          <div>
            <label htmlFor="email_address" className="block text-sm font-medium text-gray-700 mb-2">
              Email Address <span className="text-red-500">*</span>
            </label>
            <input
              type="email"
              id="email_address"
              name="email_address"
              value={formData.email_address || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.email_address ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="john.smith@abc.com"
            />
            {errors.email_address && (
              <p className="mt-1 text-sm text-red-600">{errors.email_address}</p>
            )}
          </div>

          <div>
            <label htmlFor="phone_number" className="block text-sm font-medium text-gray-700 mb-2">
              Phone Number <span className="text-red-500">*</span>
            </label>
            <input
              type="tel"
              id="phone_number"
              name="phone_number"
              value={formData.phone_number || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.phone_number ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="+91 9876543210"
            />
            {errors.phone_number && (
              <p className="mt-1 text-sm text-red-600">{errors.phone_number}</p>
            )}
          </div>

          <div>
            <label htmlFor="secondary_contact_name" className="block text-sm font-medium text-gray-700 mb-2">
              Secondary Contact Name (Optional)
            </label>
            <input
              type="text"
              id="secondary_contact_name"
              name="secondary_contact_name"
              value={formData.secondary_contact_name || ""}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Jane Doe"
            />
          </div>

          <div>
            <label htmlFor="secondary_contact_email" className="block text-sm font-medium text-gray-700 mb-2">
              Secondary Contact Email (Optional)
            </label>
            <input
              type="email"
              id="secondary_contact_email"
              name="secondary_contact_email"
              value={formData.secondary_contact_email || ""}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="jane.doe@abc.com"
            />
          </div>

          <div>
            <label htmlFor="website" className="block text-sm font-medium text-gray-700 mb-2">
              Website (Optional)
            </label>
            <input
              type="url"
              id="website"
              name="website"
              value={formData.website || ""}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="https://www.abc.com"
            />
          </div>
        </div>
      );
    } else if (step === 3) {
      // Banking Details Form
      return (
        <div className="space-y-6">
          <div>
            <label htmlFor="bank_name" className="block text-sm font-medium text-gray-700 mb-2">
              Bank Name <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="bank_name"
              name="bank_name"
              value={formData.bank_name || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.bank_name ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="HDFC Bank"
            />
            {errors.bank_name && (
              <p className="mt-1 text-sm text-red-600">{errors.bank_name}</p>
            )}
          </div>

          <div>
            <label htmlFor="account_holder_name" className="block text-sm font-medium text-gray-700 mb-2">
              Account Holder Name <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="account_holder_name"
              name="account_holder_name"
              value={formData.account_holder_name || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.account_holder_name ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="ABC Technologies Private Limited"
            />
            {errors.account_holder_name && (
              <p className="mt-1 text-sm text-red-600">{errors.account_holder_name}</p>
            )}
          </div>

          <div>
            <label htmlFor="account_number" className="block text-sm font-medium text-gray-700 mb-2">
              Account Number <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="account_number"
              name="account_number"
              value={formData.account_number || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.account_number ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="12345678901234"
            />
            {errors.account_number && (
              <p className="mt-1 text-sm text-red-600">{errors.account_number}</p>
            )}
          </div>

          <div>
            <label htmlFor="account_type" className="block text-sm font-medium text-gray-700 mb-2">
              Account Type <span className="text-red-500">*</span>
            </label>
            <select
              id="account_type"
              name="account_type"
              value={formData.account_type || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.account_type ? "border-red-500" : "border-gray-300"
              }`}
            >
              <option value="">Select account type...</option>
              <option value="Checking">Checking</option>
              <option value="Savings">Savings</option>
              <option value="Business">Business</option>
            </select>
            {errors.account_type && (
              <p className="mt-1 text-sm text-red-600">{errors.account_type}</p>
            )}
          </div>

          <div>
            <label htmlFor="routing_swift_code" className="block text-sm font-medium text-gray-700 mb-2">
              Routing/SWIFT Code <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="routing_swift_code"
              name="routing_swift_code"
              value={formData.routing_swift_code || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.routing_swift_code ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="HDFCINBBXXX"
            />
            {errors.routing_swift_code && (
              <p className="mt-1 text-sm text-red-600">{errors.routing_swift_code}</p>
            )}
          </div>

          <div>
            <label htmlFor="iban" className="block text-sm font-medium text-gray-700 mb-2">
              IBAN (Optional)
            </label>
            <input
              type="text"
              id="iban"
              name="iban"
              value={formData.iban || ""}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="GB82WEST12345698765432"
            />
          </div>

          <div>
            <label htmlFor="payment_terms" className="block text-sm font-medium text-gray-700 mb-2">
              Payment Terms <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="payment_terms"
              name="payment_terms"
              value={formData.payment_terms || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.payment_terms ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="Net 30"
            />
            {errors.payment_terms && (
              <p className="mt-1 text-sm text-red-600">{errors.payment_terms}</p>
            )}
          </div>

          <div>
            <label htmlFor="currency" className="block text-sm font-medium text-gray-700 mb-2">
              Currency <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="currency"
              name="currency"
              value={formData.currency || ""}
              onChange={handleChange}
              required
              maxLength={3}
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.currency ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="USD"
            />
            {errors.currency && (
              <p className="mt-1 text-sm text-red-600">{errors.currency}</p>
            )}
          </div>
        </div>
      );
    } else if (step === 4) {
      // Compliance Details Form
      return (
        <div className="space-y-6">
          <div>
            <label htmlFor="tax_identification_number" className="block text-sm font-medium text-gray-700 mb-2">
              Tax Identification Number <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="tax_identification_number"
              name="tax_identification_number"
              value={formData.tax_identification_number || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.tax_identification_number ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="12ABCDE1234F1Z5"
            />
            {errors.tax_identification_number && (
              <p className="mt-1 text-sm text-red-600">{errors.tax_identification_number}</p>
            )}
          </div>

          <div>
            <label htmlFor="business_license_number" className="block text-sm font-medium text-gray-700 mb-2">
              Business License Number <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="business_license_number"
              name="business_license_number"
              value={formData.business_license_number || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.business_license_number ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="LIC123456789"
            />
            {errors.business_license_number && (
              <p className="mt-1 text-sm text-red-600">{errors.business_license_number}</p>
            )}
          </div>

          <div>
            <label htmlFor="license_expiry_date" className="block text-sm font-medium text-gray-700 mb-2">
              License Expiry Date <span className="text-red-500">*</span>
            </label>
            <input
              type="date"
              id="license_expiry_date"
              name="license_expiry_date"
              value={formData.license_expiry_date || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.license_expiry_date ? "border-red-500" : "border-gray-300"
              }`}
            />
            {errors.license_expiry_date && (
              <p className="mt-1 text-sm text-red-600">{errors.license_expiry_date}</p>
            )}
          </div>

          <div>
            <label htmlFor="insurance_provider" className="block text-sm font-medium text-gray-700 mb-2">
              Insurance Provider <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="insurance_provider"
              name="insurance_provider"
              value={formData.insurance_provider || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.insurance_provider ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="ABC Insurance Company"
            />
            {errors.insurance_provider && (
              <p className="mt-1 text-sm text-red-600">{errors.insurance_provider}</p>
            )}
          </div>

          <div>
            <label htmlFor="insurance_policy_number" className="block text-sm font-medium text-gray-700 mb-2">
              Insurance Policy Number <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="insurance_policy_number"
              name="insurance_policy_number"
              value={formData.insurance_policy_number || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.insurance_policy_number ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="POL123456789"
            />
            {errors.insurance_policy_number && (
              <p className="mt-1 text-sm text-red-600">{errors.insurance_policy_number}</p>
            )}
          </div>

          <div>
            <label htmlFor="insurance_expiry_date" className="block text-sm font-medium text-gray-700 mb-2">
              Insurance Expiry Date <span className="text-red-500">*</span>
            </label>
            <input
              type="date"
              id="insurance_expiry_date"
              name="insurance_expiry_date"
              value={formData.insurance_expiry_date || ""}
              onChange={handleChange}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.insurance_expiry_date ? "border-red-500" : "border-gray-300"
              }`}
            />
            {errors.insurance_expiry_date && (
              <p className="mt-1 text-sm text-red-600">{errors.insurance_expiry_date}</p>
            )}
          </div>

          <div>
            <label htmlFor="industry_certifications" className="block text-sm font-medium text-gray-700 mb-2">
              Industry Certifications (Optional)
            </label>
            <textarea
              id="industry_certifications"
              name="industry_certifications"
              value={formData.industry_certifications || ""}
              onChange={handleChange}
              rows={3}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="ISO 9001:2015, ISO 27001:2013, etc."
            />
          </div>
        </div>
      );
    }
    
    return null;
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Form Fields */}
      {renderFormFields()}
      
      {/* File Upload */}
      <div className="mt-6 pt-6 border-t border-gray-200">
        <label htmlFor="file_upload" className="block text-sm font-medium text-gray-700 mb-2">
          Upload PDF Document <span className="text-red-500">*</span>
        </label>
        <input
          type="file"
          id="file_upload"
          accept=".pdf"
          onChange={(e) => {
            const selectedFile = e.target.files?.[0] || null;
            setFile(selectedFile);
            if (errors.file) {
              setErrors((prev: any) => {
                const newErrors = { ...prev };
                delete newErrors.file;
                return newErrors;
              });
            }
          }}
          className={`block w-full text-sm text-gray-500
            file:mr-4 file:py-2 file:px-4
            file:rounded-full file:border-0
            file:text-sm file:font-semibold
            file:bg-blue-50 file:text-blue-700
            hover:file:bg-blue-100 ${
              errors.file ? "border-red-500" : ""
            }`}
        />
        {file && (
          <p className="mt-2 text-sm text-green-600">
            ✓ {file.name} selected
          </p>
        )}
        {errors.file && (
          <p className="mt-1 text-sm text-red-600">{errors.file}</p>
        )}
      </div>

      {/* Navigation Buttons */}
      <div className="flex justify-between pt-6">
        {!isFirstStep && (
          <button
            type="button"
            onClick={onBack}
            disabled={loading}
            className="px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50"
          >
            Back
          </button>
        )}
        
        <button
          type="submit"
          disabled={loading || !file}
          className="ml-auto px-8 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
        >
          {loading
            ? "Validating..."
            : isLastStep
            ? "Submit for Review"
            : "Save & Continue"}
        </button>
      </div>
    </form>
  );
}

