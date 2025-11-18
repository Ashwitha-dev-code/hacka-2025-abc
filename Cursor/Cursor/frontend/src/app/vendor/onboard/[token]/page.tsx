"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import { useParams, useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { apiClient } from "@/lib/api-client";
import { useToast } from "@/hooks/use-toast";
import StepIndicator from "@/components/vendor/StepIndicator";
import FormCard from "@/components/vendor/FormCard";
import DragDropZone from "@/components/vendor/DragDropZone";
import { Card, CardContent } from "@/components/ui/card";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { CheckCircle2, AlertCircle, Loader2, Building2, Users, CreditCard, Shield, ArrowLeft, ArrowRight, Save, Sparkles } from "lucide-react";

const STEPS = [
  { 
    id: 1, 
    name: "Business Details", 
    section: "business",
    description: "Company information",
    icon: Building2
  },
  { 
    id: 2, 
    name: "Contact Information", 
    section: "contact",
    description: "Primary contacts",
    icon: Users
  },
  { 
    id: 3, 
    name: "Banking & Payment", 
    section: "banking",
    description: "Payment details",
    icon: CreditCard
  },
  { 
    id: 4, 
    name: "Compliance & Certifications", 
    section: "compliance",
    description: "Legal & compliance",
    icon: Shield
  },
];

export default function VendorOnboarding() {
  const params = useParams();
  const router = useRouter();
  const token = params.token as string;
  const { toast } = useToast();

  const [currentStep, setCurrentStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [validationResults, setValidationResults] = useState<any>(null);
  const [savingDraft, setSavingDraft] = useState(false);
  const autoSaveTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  // Check authentication and redirect if needed
  useEffect(() => {
    // Check if user is authenticated and is a vendor (not admin)
    const checkAuth = async () => {
      try {
        // Check if user is procurement/admin - redirect to dashboard
        const { isAuthenticated, getUserType } = await import("@/lib/jwt-utils");
        if (isAuthenticated()) {
          const userType = getUserType();
          if (userType === 'procurement') {
            // Admin/procurement users should not access vendor onboarding
            router.push("/procurement/dashboard");
            return;
          }
        }
        
        // Check if user is authenticated by trying to fetch onboarding progress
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
      setValidationResults(null);
    }
  };

  const handleSaveDraft = async (formData: any) => {
    setSavingDraft(true);
    try {
      const section = STEPS[currentStep - 1].section;
      await apiClient.saveDraft(section, formData);
      toast({
        title: "Draft saved",
        description: "Your progress has been saved. You can continue later.",
      });
    } catch (err: any) {
      toast({
        title: "Failed to save draft",
        description: err.response?.data?.detail || "Please try again.",
        variant: "destructive",
      });
    } finally {
      setSavingDraft(false);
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

      // Handle validation errors from backend (422 status)
      if (err.response?.status === 422 || err.response?.status === 400) {
        const errorData = err.response?.data;
        
        // Handle structured validation errors
        if (errorData?.detail && Array.isArray(errorData.detail)) {
          let errorMessages: string[] = [];
          errorData.detail.forEach((errorItem: any) => {
            if (errorItem.field && errorItem.message) {
              errorMessages.push(`${errorItem.field.replace(/_/g, ' ')}: ${errorItem.message}`);
            } else if (errorItem.loc && errorItem.msg) {
              const fieldName = errorItem.loc[errorItem.loc.length - 1];
              errorMessages.push(`${fieldName.replace(/_/g, ' ')}: ${errorItem.msg}`);
            }
          });
          if (errorMessages.length > 0) {
            setError(`Validation errors: ${errorMessages.join('; ')}`);
            return;
          }
        } else if (errorData?.detail && typeof errorData.detail === 'string') {
          // Single error message
          setError(errorData.detail);
          return;
        } else if (typeof errorData === 'string') {
          setError(errorData);
          return;
        }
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

  const currentStepData = STEPS[currentStep - 1];
  const stepIndicatorSteps = STEPS.map((step) => ({
    number: step.id,
    title: step.name,
    description: step.description,
    icon: step.icon,
  }));

  return (
    <div className="min-h-screen bg-gradient-to-br from-brand-50 via-white to-secondary-50 py-8 px-4 relative overflow-hidden">
      {/* Animated background elements */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <motion.div
          className="absolute top-20 left-10 w-72 h-72 bg-brand-200/20 rounded-full blur-3xl"
          animate={{
            x: [0, 50, 0],
            y: [0, 30, 0],
            scale: [1, 1.1, 1],
          }}
          transition={{
            duration: 8,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />
        <motion.div
          className="absolute bottom-20 right-10 w-96 h-96 bg-secondary-200/20 rounded-full blur-3xl"
          animate={{
            x: [0, -30, 0],
            y: [0, -50, 0],
            scale: [1, 1.2, 1],
          }}
          transition={{
            duration: 10,
            repeat: Infinity,
            ease: "easeInOut",
            delay: 1,
          }}
        />
      </div>

      <div className="container mx-auto max-w-5xl relative z-10">
        {/* Enhanced Progress Stepper */}
        <motion.div
          className="mb-8 md:mb-12"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <StepIndicator steps={stepIndicatorSteps} currentStep={currentStep} />
        </motion.div>

        {/* Form Container with Glassmorphism */}
        <AnimatePresence mode="wait">
          <motion.div
            key={currentStep}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.4 }}
          >
            <FormCard
              title={currentStepData.name}
              description={`Step ${currentStep} of ${STEPS.length} - ${currentStepData.description}`}
              icon={<currentStepData.icon className="w-7 h-7 text-white" />}
              currentStep={currentStep}
              totalSteps={STEPS.length}
            >
            {/* Error Alert */}
            <AnimatePresence>
              {error && (
                <motion.div
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  transition={{ duration: 0.3 }}
                >
                  <Alert variant="destructive" className="mb-6">
                    <AlertCircle className="h-4 w-4" />
                    <AlertTitle>Error</AlertTitle>
                    <AlertDescription>{error}</AlertDescription>
                  </Alert>
                </motion.div>
              )}
            </AnimatePresence>

            {/* Validation Results */}
            <AnimatePresence>
              {validationResults && (
                <motion.div
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  transition={{ duration: 0.3 }}
                >
                  <Card
                    className={`mb-6 border-2 ${
                      validationResults.confidence_score > 0.85
                        ? "border-success-500 bg-success-50"
                        : "border-warning-500 bg-warning-50"
                    }`}
                  >
                    <CardContent className="pt-6">
                      <div className="flex items-start space-x-3">
                        <motion.div
                          animate={{
                            rotate: [0, 10, -10, 0],
                            scale: [1, 1.1, 1],
                          }}
                          transition={{
                            duration: 0.5,
                          }}
                        >
                          {validationResults.confidence_score > 0.85 ? (
                            <CheckCircle2 className="w-6 h-6 text-success-600 mt-0.5" />
                          ) : (
                            <AlertCircle className="w-6 h-6 text-warning-600 mt-0.5" />
                          )}
                        </motion.div>
                        <div className="flex-1">
                          <h4 className="font-bold text-lg text-gray-900 mb-1">
                            Validation Confidence:{" "}
                            <span className="text-brand-600">
                              {(validationResults.confidence_score * 100).toFixed(1)}%
                            </span>
                          </h4>
                          {validationResults.mismatches.length > 0 && (
                            <motion.p
                              className="text-sm text-gray-600 mt-2"
                              initial={{ opacity: 0 }}
                              animate={{ opacity: 1 }}
                              transition={{ delay: 0.2 }}
                            >
                              <span className="font-medium">Mismatches found in:</span>{" "}
                              {validationResults.mismatches.map((m: any) => m.field).join(", ")}
                            </motion.p>
                          )}
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </motion.div>
              )}
            </AnimatePresence>

            {/* Dynamic Form Component */}
            <FormStepContent
              step={currentStep}
              onSubmit={handleFormSubmit}
              loading={loading}
              onBack={handleBack}
              isFirstStep={currentStep === 1}
              isLastStep={currentStep === STEPS.length}
              onSaveDraft={handleSaveDraft}
              savingDraft={savingDraft}
              token={token}
            />
          </FormCard>
        </motion.div>
        </AnimatePresence>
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
  onSaveDraft,
  savingDraft,
  token,
}: any) {
  const [formData, setFormData] = useState<any>({});
  const [file, setFile] = useState<File | null>(null);
  const [errors, setErrors] = useState<any>({});
  const [draftLoaded, setDraftLoaded] = useState(false);
  const autoSaveTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const { toast } = useToast();

  const STEPS = [
    { id: 1, name: "Business Details", section: "business" },
    { id: 2, name: "Contact Information", section: "contact" },
    { id: 3, name: "Banking & Payment", section: "banking" },
    { id: 4, name: "Compliance & Certifications", section: "compliance" },
  ];

  const currentSection = STEPS[step - 1]?.section;

  // Auto-save handler
  const handleAutoSave = useCallback(async () => {
    if (!currentSection || Object.keys(formData).length === 0) return;
    
    try {
      await apiClient.saveDraft(currentSection, formData);
      // Silent auto-save - no toast notification
    } catch (err) {
      // Silent fail for auto-save
      console.error("Auto-save failed:", err);
    }
  }, [currentSection, formData]);

  // Load draft on mount
  useEffect(() => {
    const loadDraft = async () => {
      if (!currentSection) return;
      
      try {
        const draft = await apiClient.loadDraft(currentSection);
        if (draft.exists && draft.form_data) {
          setFormData(draft.form_data);
          setDraftLoaded(true);
          toast({
            title: "Draft loaded",
            description: "Your previously saved draft has been loaded.",
          });
        }
      } catch (err) {
        // Silently fail - draft may not exist
        console.log("No draft found for section:", currentSection);
      }
    };

    loadDraft();
  }, [step, currentSection, toast]);

  // Auto-save functionality (every 30 seconds)
  useEffect(() => {
    // Clear previous timeout
    if (autoSaveTimeoutRef.current) {
      clearTimeout(autoSaveTimeoutRef.current);
    }

    // Only auto-save if form has data and user is typing
    if (Object.keys(formData).length > 0 && !draftLoaded) {
      autoSaveTimeoutRef.current = setTimeout(() => {
        handleAutoSave();
      }, 30000); // 30 seconds
    }

    return () => {
      if (autoSaveTimeoutRef.current) {
        clearTimeout(autoSaveTimeoutRef.current);
      }
    };
  }, [formData, draftLoaded, handleAutoSave]);

  // Helper function to validate a single field
  const validateField = (name: string, value: any) => {
    const fieldErrors: any = {};
    const trimmedValue = typeof value === 'string' ? value.trim() : value;
    
    // Step 1: Business Details
    if (step === 1) {
      if (name === 'legal_business_name') {
        if (!trimmedValue) {
          fieldErrors[name] = "Legal business name is required. Use your official registered company name (e.g., ABC Technologies Private Limited)";
        } else if (trimmedValue.length > 200) {
          fieldErrors[name] = "Legal business name must not exceed 200 characters";
        } else if (!/^[a-zA-Z0-9\s\.,\-&()]+$/.test(trimmedValue)) {
          fieldErrors[name] = "Legal business name must contain only alphanumeric characters, spaces, and basic punctuation (., - & ())";
        }
      } else if (name === 'business_registration_number') {
        if (!trimmedValue) {
          fieldErrors[name] = "Business registration number is required. Enter your unique registration or tax ID (e.g., U74999MH2020PTC123456)";
        } else if (trimmedValue.length > 100) {
          fieldErrors[name] = "Business registration number must not exceed 100 characters";
        }
      } else if (name === 'year_established') {
        const year = parseInt(value);
        const currentYear = new Date().getFullYear();
        if (!value) {
          fieldErrors[name] = `Year established is required. Enter the year your company was officially registered (between 1800 and ${currentYear})`;
        } else if (year < 1800 || year > currentYear) {
          fieldErrors[name] = `Year must be between 1800 and ${currentYear}. Enter the year your company was officially registered`;
        }
      } else if (name === 'business_address') {
        if (!trimmedValue) {
          fieldErrors[name] = "Business address is required. Please provide your complete physical address";
        } else if (trimmedValue.length < 10) {
          fieldErrors[name] = "Business address must be at least 10 characters. Please provide a complete address (e.g., 123 Tech Park, Electronic City, Bangalore, Karnataka, India - 560100)";
        } else if (trimmedValue.length > 500) {
          fieldErrors[name] = "Business address must not exceed 500 characters";
        }
      }
    }
    
    // Step 2: Contact Details
    if (step === 2) {
      if (name === 'primary_contact_name') {
        if (!trimmedValue) {
          fieldErrors[name] = "Primary contact name is required. Enter the full name of the main contact person";
        } else if (!/^[a-zA-Z\s\.]+$/.test(trimmedValue)) {
          fieldErrors[name] = "Name must contain only letters, spaces, and periods (e.g., John Smith or Dr. Jane Doe)";
        } else if (trimmedValue.length > 100) {
          fieldErrors[name] = "Primary contact name must not exceed 100 characters";
        }
      } else if (name === 'email_address') {
        if (!trimmedValue) {
          fieldErrors[name] = "Email address is required. Enter a valid business email address";
        } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmedValue)) {
          fieldErrors[name] = "Please enter a valid email address (e.g., john.smith@company.com)";
        }
      } else if (name === 'phone_number') {
        if (!trimmedValue) {
          fieldErrors[name] = "Phone number is required. Enter your direct business phone number";
        } else {
          const cleaned = trimmedValue.replace(/[\s\-\(\)]/g, '');
          if (!/^\+?\d{10,15}$/.test(cleaned)) {
            fieldErrors[name] = "Please enter a valid phone number. Format: +[country code][number] or [number] (10-15 digits, e.g., +91 9876543210)";
          }
        }
      } else if (name === 'website' && trimmedValue) {
        try {
          new URL(trimmedValue);
          if (!trimmedValue.startsWith('http://') && !trimmedValue.startsWith('https://')) {
            fieldErrors[name] = "Please enter a valid URL starting with http:// or https:// (e.g., https://www.company.com)";
          }
        } catch {
          fieldErrors[name] = "Please enter a valid URL starting with http:// or https:// (e.g., https://www.company.com)";
        }
      }
    }
    
    // Step 3: Banking Details
    if (step === 3) {
      if (name === 'account_number') {
        if (!trimmedValue) {
          fieldErrors[name] = "Account number is required. Enter your bank account number";
        } else {
          const cleaned = trimmedValue.replace(/[\s\-]/g, '');
          if (!/^\d+$/.test(cleaned)) {
            fieldErrors[name] = "Account number must contain only digits. Spaces and dashes are allowed (e.g., 1234 5678 9012)";
          } else if (cleaned.length < 8 || cleaned.length > 18) {
            fieldErrors[name] = `Account number must be 8-18 digits. You entered ${cleaned.length} digit(s). Spaces and dashes are allowed (e.g., 1234 5678 9012)`;
          }
        }
      } else if (name === 'routing_swift_code') {
        if (!trimmedValue) {
          fieldErrors[name] = "Routing/SWIFT code is required. Enter your bank's routing number or SWIFT code";
        } else {
          const cleaned = trimmedValue.replace(/[\s\-]/g, '').toUpperCase();
          if (cleaned.length < 6 || cleaned.length > 15) {
            fieldErrors[name] = "Invalid routing/SWIFT code format. Expected: 6-15 alphanumeric characters (e.g., HDFCINBBXXX for SWIFT)";
          } else if (!/^[A-Z0-9]+$/.test(cleaned)) {
            fieldErrors[name] = "Routing/SWIFT code must contain only letters and numbers. Dashes and spaces are allowed (e.g., HDFCINBBXXX)";
          }
        }
      } else if (name === 'iban' && trimmedValue) {
        const cleaned = trimmedValue.replace(/[\s\-]/g, '').toUpperCase();
        if (cleaned.length < 4) {
          fieldErrors[name] = "IBAN must be at least 4 characters";
        } else if (cleaned.length > 34) {
          fieldErrors[name] = "IBAN must not exceed 34 characters";
        } else if (!/^[A-Z0-9]+$/.test(cleaned)) {
          fieldErrors[name] = "IBAN must contain only letters and numbers. Format: CC12XXXXXXXXX (country code + check digits + account)";
        }
      } else if (name === 'currency') {
        if (!trimmedValue) {
          fieldErrors[name] = "Please select a currency code from the dropdown (3-letter ISO code, e.g., USD, EUR, INR)";
        } else if (trimmedValue.length !== 3) {
          fieldErrors[name] = "Currency must be a 3-letter ISO code. Please select from the dropdown (e.g., USD, EUR, INR)";
        } else if (!/^[A-Z]{3}$/.test(trimmedValue.toUpperCase())) {
          fieldErrors[name] = "Currency must be a 3-letter ISO code (uppercase letters only, e.g., USD, EUR, INR)";
        }
      }
    }
    
    // Step 4: Compliance Details
    if (step === 4) {
      if (name === 'tax_identification_number') {
        if (!trimmedValue) {
          fieldErrors[name] = "Tax identification number is required. Enter your official tax ID, VAT number, or EIN (e.g., AAACT1234A)";
        } else {
          const cleaned = trimmedValue.toUpperCase();
          if (cleaned.length > 50) {
            fieldErrors[name] = "Tax identification number must not exceed 50 characters";
          } else if (!/^[A-Z0-9\-]+$/.test(cleaned)) {
            fieldErrors[name] = "Tax ID must contain only alphanumeric characters and hyphens (e.g., AAACT1234A or 12-3456789)";
          }
        }
      } else if (name === 'license_expiry_date' || name === 'insurance_expiry_date') {
        if (!trimmedValue) {
          const fieldLabel = name === 'license_expiry_date' ? 'License' : 'Insurance';
          fieldErrors[name] = `${fieldLabel} expiry date is required. Select a date that is today or in the future`;
        } else {
          const expiryDate = new Date(trimmedValue);
          const today = new Date();
          today.setHours(0, 0, 0, 0);
          if (expiryDate < today) {
            const fieldLabel = name === 'license_expiry_date' ? 'License' : 'Insurance';
            fieldErrors[name] = `${fieldLabel} expiry date must be today or in the future. Expired ${fieldLabel.toLowerCase()} is not accepted`;
          }
        }
      }
    }
    
    return fieldErrors;
  };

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

  // Handle field blur for real-time validation
  const handleBlur = (e: React.FocusEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    const fieldErrors = validateField(name, value);
    
    if (Object.keys(fieldErrors).length > 0) {
      setErrors((prev: any) => ({
        ...prev,
        ...fieldErrors
      }));
    } else {
      // Clear error if field is now valid
      setErrors((prev: any) => {
        const newErrors = { ...prev };
        delete newErrors[name];
        return newErrors;
      });
    }
  };

  const validateForm = () => {
    const newErrors: any = {};
    const currentYear = new Date().getFullYear();
    
    if (step === 1) {
      // Business Details validation
      if (!formData.legal_business_name?.trim()) {
        newErrors.legal_business_name = "Legal business name is required. Use your official registered company name (e.g., ABC Technologies Private Limited)";
      } else if (formData.legal_business_name.trim().length > 200) {
        newErrors.legal_business_name = "Legal business name must not exceed 200 characters";
      } else if (!/^[a-zA-Z0-9\s\.,\-&()]+$/.test(formData.legal_business_name.trim())) {
        newErrors.legal_business_name = "Legal business name must contain only alphanumeric characters, spaces, and basic punctuation (., - & ())";
      }
      
      if (!formData.business_registration_number?.trim()) {
        newErrors.business_registration_number = "Business registration number is required. Enter your unique registration or tax ID (e.g., U74999MH2020PTC123456)";
      } else if (formData.business_registration_number.trim().length > 100) {
        newErrors.business_registration_number = "Business registration number must not exceed 100 characters";
      }
      
      if (!formData.business_type) {
        newErrors.business_type = "Please select a business type from the dropdown";
      }
      
      if (!formData.year_established) {
        newErrors.year_established = `Year established is required. Enter the year your company was officially registered (between 1800 and ${currentYear})`;
      } else if (formData.year_established < 1800 || formData.year_established > currentYear) {
        newErrors.year_established = `Year must be between 1800 and ${currentYear}. Enter the year your company was officially registered`;
      }
      
      if (!formData.business_address?.trim()) {
        newErrors.business_address = "Business address is required. Please provide your complete physical address";
      } else if (formData.business_address.trim().length < 10) {
        newErrors.business_address = "Business address must be at least 10 characters. Please provide a complete address (e.g., 123 Tech Park, Electronic City, Bangalore, Karnataka, India - 560100)";
      } else if (formData.business_address.trim().length > 500) {
        newErrors.business_address = "Business address must not exceed 500 characters";
      }
      
      if (!formData.industry_sector?.trim()) {
        newErrors.industry_sector = "Please select your primary industry sector from the dropdown";
      }
      
      if (formData.number_of_employees !== undefined && formData.number_of_employees !== null && formData.number_of_employees < 1) {
        newErrors.number_of_employees = "Number of employees must be a positive number";
      }
    } else if (step === 2) {
      // Contact Details validation
      if (!formData.primary_contact_name?.trim()) {
        newErrors.primary_contact_name = "Primary contact name is required. Enter the full name of the main contact person";
      } else if (!/^[a-zA-Z\s\.]+$/.test(formData.primary_contact_name.trim())) {
        newErrors.primary_contact_name = "Name must contain only letters, spaces, and periods (e.g., John Smith or Dr. Jane Doe)";
      } else if (formData.primary_contact_name.trim().length > 100) {
        newErrors.primary_contact_name = "Primary contact name must not exceed 100 characters";
      }
      
      if (!formData.job_title?.trim()) {
        newErrors.job_title = "Job title is required. Enter the role/position of the primary contact (e.g., Chief Operating Officer)";
      } else if (formData.job_title.trim().length > 100) {
        newErrors.job_title = "Job title must not exceed 100 characters";
      }
      
      if (!formData.email_address?.trim()) {
        newErrors.email_address = "Email address is required. Enter a valid business email address";
      } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email_address.trim())) {
        newErrors.email_address = "Please enter a valid email address (e.g., john.smith@company.com)";
      }
      
      if (!formData.phone_number?.trim()) {
        newErrors.phone_number = "Phone number is required. Enter your direct business phone number";
      } else {
        // Validate phone format: 10-15 digits with optional + prefix
        const cleaned = formData.phone_number.replace(/[\s\-\(\)]/g, '');
        if (!/^\+?\d{10,15}$/.test(cleaned)) {
          newErrors.phone_number = "Please enter a valid phone number. Format: +[country code][number] or [number] (10-15 digits, e.g., +91 9876543210)";
        }
      }
      
      if (formData.secondary_contact_name && !/^[a-zA-Z\s\.]+$/.test(formData.secondary_contact_name.trim())) {
        newErrors.secondary_contact_name = "Name must contain only letters, spaces, and periods (e.g., Jane Doe)";
      }
      
      if (formData.secondary_contact_email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.secondary_contact_email.trim())) {
        newErrors.secondary_contact_email = "Please enter a valid email address (e.g., jane.doe@company.com)";
      }
      
      if (formData.website && formData.website.trim()) {
        try {
          new URL(formData.website.trim());
          if (!formData.website.trim().startsWith('http://') && !formData.website.trim().startsWith('https://')) {
            newErrors.website = "Please enter a valid URL starting with http:// or https:// (e.g., https://www.company.com)";
          }
        } catch {
          newErrors.website = "Please enter a valid URL starting with http:// or https:// (e.g., https://www.company.com)";
        }
      }
    } else if (step === 3) {
      // Banking Details validation
      if (!formData.bank_name?.trim()) {
        newErrors.bank_name = "Bank name is required. Enter the name of your financial institution (e.g., HDFC Bank)";
      } else if (formData.bank_name.trim().length > 100) {
        newErrors.bank_name = "Bank name must not exceed 100 characters";
      }
      
      if (!formData.account_holder_name?.trim()) {
        newErrors.account_holder_name = "Account holder name is required. This must match your business name exactly";
      } else if (formData.account_holder_name.trim().length > 200) {
        newErrors.account_holder_name = "Account holder name must not exceed 200 characters";
      }
      
      if (!formData.account_number?.trim()) {
        newErrors.account_number = "Account number is required. Enter your bank account number";
      } else {
        // Remove spaces and dashes for validation
        const cleaned = formData.account_number.replace(/[\s\-]/g, '');
        if (!/^\d+$/.test(cleaned)) {
          newErrors.account_number = "Account number must contain only digits. Spaces and dashes are allowed (e.g., 1234 5678 9012)";
        } else if (cleaned.length < 8 || cleaned.length > 18) {
          newErrors.account_number = `Account number must be 8-18 digits. You entered ${cleaned.length} digit(s). Spaces and dashes are allowed (e.g., 1234 5678 9012)`;
        }
      }
      
      if (!formData.account_type) {
        newErrors.account_type = "Please select an account type from the dropdown (Checking, Savings, or Business)";
      }
      
      if (!formData.routing_swift_code?.trim()) {
        newErrors.routing_swift_code = "Routing/SWIFT code is required. Enter your bank's routing number or SWIFT code";
      } else {
        const cleaned = formData.routing_swift_code.replace(/[\s\-]/g, '').toUpperCase();
        if (cleaned.length < 6 || cleaned.length > 15) {
          newErrors.routing_swift_code = "Invalid routing/SWIFT code format. Expected: 6-15 alphanumeric characters (e.g., HDFCINBBXXX for SWIFT)";
        } else if (!/^[A-Z0-9]+$/.test(cleaned)) {
          newErrors.routing_swift_code = "Routing/SWIFT code must contain only letters and numbers. Dashes and spaces are allowed (e.g., HDFCINBBXXX)";
        }
      }
      
      if (formData.iban && formData.iban.trim()) {
        const cleaned = formData.iban.replace(/[\s\-]/g, '').toUpperCase();
        if (cleaned.length < 4) {
          newErrors.iban = "IBAN must be at least 4 characters";
        } else if (cleaned.length > 34) {
          newErrors.iban = "IBAN must not exceed 34 characters";
        } else if (!/^[A-Z0-9]+$/.test(cleaned)) {
          newErrors.iban = "IBAN must contain only letters and numbers. Format: CC12XXXXXXXXX (country code + check digits + account)";
        }
      }
      
      if (!formData.payment_terms?.trim()) {
        newErrors.payment_terms = "Please select payment terms from the dropdown (e.g., Net 15, Net 30, Net 45)";
      }
      
      if (!formData.currency?.trim()) {
        newErrors.currency = "Please select a currency code from the dropdown (3-letter ISO code, e.g., USD, EUR, INR)";
      } else if (formData.currency.trim().length !== 3) {
        newErrors.currency = "Currency must be a 3-letter ISO code. Please select from the dropdown (e.g., USD, EUR, INR)";
      } else if (!/^[A-Z]{3}$/.test(formData.currency.trim().toUpperCase())) {
        newErrors.currency = "Currency must be a 3-letter ISO code (uppercase letters only, e.g., USD, EUR, INR)";
      }
    } else if (step === 4) {
      // Compliance Details validation
      if (!formData.tax_identification_number?.trim()) {
        newErrors.tax_identification_number = "Tax identification number is required. Enter your official tax ID, VAT number, or EIN (e.g., AAACT1234A)";
      } else {
        const cleaned = formData.tax_identification_number.trim().toUpperCase();
        if (cleaned.length > 50) {
          newErrors.tax_identification_number = "Tax identification number must not exceed 50 characters";
        } else if (!/^[A-Z0-9\-]+$/.test(cleaned)) {
          newErrors.tax_identification_number = "Tax ID must contain only alphanumeric characters and hyphens (e.g., AAACT1234A or 12-3456789)";
        }
      }
      
      if (!formData.business_license_number?.trim()) {
        newErrors.business_license_number = "Business license number is required. Enter your valid license number (e.g., BL-2020-MH-123456)";
      } else if (formData.business_license_number.trim().length > 50) {
        newErrors.business_license_number = "Business license number must not exceed 50 characters";
      }
      
      if (!formData.license_expiry_date?.trim()) {
        newErrors.license_expiry_date = "License expiry date is required. Select a date that is today or in the future";
      } else {
        const expiryDate = new Date(formData.license_expiry_date);
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        if (expiryDate < today) {
          newErrors.license_expiry_date = "License expiry date must be today or in the future. Expired licenses are not accepted";
        }
      }
      
      if (!formData.insurance_provider?.trim()) {
        newErrors.insurance_provider = "Insurance provider is required. Enter the name of your insurance company (e.g., ICICI Lombard General Insurance)";
      } else if (formData.insurance_provider.trim().length > 100) {
        newErrors.insurance_provider = "Insurance provider name must not exceed 100 characters";
      }
      
      if (!formData.insurance_policy_number?.trim()) {
        newErrors.insurance_policy_number = "Insurance policy number is required. Enter your unique policy identifier (e.g., POL-2025-ABC-123456)";
      } else if (formData.insurance_policy_number.trim().length > 50) {
        newErrors.insurance_policy_number = "Insurance policy number must not exceed 50 characters";
      }
      
      if (!formData.insurance_expiry_date?.trim()) {
        newErrors.insurance_expiry_date = "Insurance expiry date is required. Select a date that is today or in the future";
      } else {
        const expiryDate = new Date(formData.insurance_expiry_date);
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        if (expiryDate < today) {
          newErrors.insurance_expiry_date = "Insurance expiry date must be today or in the future. Expired insurance is not accepted";
        }
      }
      
      if (formData.industry_certifications && formData.industry_certifications.trim().length > 500) {
        newErrors.industry_certifications = "Industry certifications must not exceed 500 characters";
      }
    }
    
    if (!file) {
      const stepNames = ["Business Registration", "Contact Information", "Banking Information", "Compliance & Certifications"];
      newErrors.file = `Please upload the required ${stepNames[step - 1]} document. Accepted formats: PDF, Word (.doc, .docx), Images (.jpg, .jpeg, .png)`;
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
        <motion.div
          className="space-y-6"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.4 }}
        >
          <motion.div
            className="space-y-2"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
          >
            <Label htmlFor="legal_business_name">
              Legal Business Name <span className="text-error-600">*</span>
            </Label>
            <Input
              id="legal_business_name"
              name="legal_business_name"
              value={formData.legal_business_name || ""}
              onChange={handleChange}
              onBlur={handleBlur}
              required
              className={errors.legal_business_name ? "border-error-500 focus-visible:ring-error-500" : ""}
              placeholder="ABC Technologies Private Limited"
            />
            {!errors.legal_business_name && (
              <p className="text-xs text-gray-500 mt-1">
                Use your official registered company name as it appears on legal documents
              </p>
            )}
            <AnimatePresence>
              {errors.legal_business_name && (
                <motion.div
                  className="flex items-start gap-2 mt-1"
                  initial={{ opacity: 0, y: -5 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -5 }}
                >
                  <AlertCircle className="h-4 w-4 text-error-600 mt-0.5 flex-shrink-0" />
                  <p className="text-sm text-error-600">
                    {errors.legal_business_name}
                  </p>
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>

          <motion.div
            className="space-y-2"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.15 }}
          >
            <Label htmlFor="business_registration_number">
              Business Registration Number <span className="text-error-600">*</span>
            </Label>
            <Input
              id="business_registration_number"
              name="business_registration_number"
              value={formData.business_registration_number || ""}
              onChange={handleChange}
              onBlur={handleBlur}
              required
              className={errors.business_registration_number ? "border-error-500 focus-visible:ring-error-500" : ""}
              placeholder="U74999MH2020PTC123456"
            />
            {!errors.business_registration_number && (
              <p className="text-xs text-gray-500 mt-1">
                Format: U74999MH2020PTC123456 (Company Registration Number or Tax ID)
              </p>
            )}
            <AnimatePresence>
              {errors.business_registration_number && (
                <motion.div
                  className="flex items-start gap-2 mt-1"
                  initial={{ opacity: 0, y: -5 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -5 }}
                >
                  <AlertCircle className="h-4 w-4 text-error-600 mt-0.5 flex-shrink-0" />
                  <p className="text-sm text-error-600">
                    {errors.business_registration_number}
                  </p>
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>

          <motion.div
            className="space-y-2"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <Label htmlFor="business_type">
              Business Type <span className="text-error-600">*</span>
            </Label>
            <Select
              value={formData.business_type || ""}
              onValueChange={(value) => {
                setFormData((prev: any) => ({ ...prev, business_type: value }));
                if (errors.business_type) {
                  setErrors((prev: any) => {
                    const newErrors = { ...prev };
                    delete newErrors.business_type;
                    return newErrors;
                  });
                }
              }}
            >
              <SelectTrigger className={errors.business_type ? "border-error-500" : ""}>
                <SelectValue placeholder="Select business type..." />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="Sole Proprietorship">Sole Proprietorship</SelectItem>
                <SelectItem value="LLC">LLC</SelectItem>
                <SelectItem value="Corporation">Corporation</SelectItem>
                <SelectItem value="Partnership">Partnership</SelectItem>
              </SelectContent>
            </Select>
            <AnimatePresence>
              {errors.business_type && (
                <motion.p
                  className="text-sm text-error-600"
                  initial={{ opacity: 0, y: -5 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -5 }}
                >
                  {errors.business_type}
                </motion.p>
              )}
            </AnimatePresence>
          </motion.div>

          <motion.div
            className="space-y-2"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.25 }}
          >
            <Label htmlFor="year_established">
              Year Established <span className="text-error-600">*</span>
            </Label>
            <Input
              type="number"
              id="year_established"
              name="year_established"
              value={formData.year_established || ""}
              onChange={handleChange}
              required
              min="1800"
              max={new Date().getFullYear()}
              className={errors.year_established ? "border-error-500 focus-visible:ring-error-500" : ""}
              placeholder="2020"
            />
            <AnimatePresence>
              {errors.year_established && (
                <motion.p
                  className="text-sm text-error-600"
                  initial={{ opacity: 0, y: -5 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -5 }}
                >
                  {errors.year_established}
                </motion.p>
              )}
            </AnimatePresence>
          </motion.div>

          <motion.div
            className="space-y-2"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <Label htmlFor="business_address">
              Business Address <span className="text-error-600">*</span>
            </Label>
            <Textarea
              id="business_address"
              name="business_address"
              value={formData.business_address || ""}
              onChange={handleChange}
              required
              rows={3}
              className={errors.business_address ? "border-error-500 focus-visible:ring-error-500" : ""}
              placeholder="123 Tech Park, Electronic City, Bangalore, Karnataka, India - 560100"
            />
            <AnimatePresence>
              {errors.business_address && (
                <motion.p
                  className="text-sm text-error-600"
                  initial={{ opacity: 0, y: -5 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -5 }}
                >
                  {errors.business_address}
                </motion.p>
              )}
            </AnimatePresence>
          </motion.div>

          <motion.div
            className="space-y-2"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.35 }}
          >
            <Label htmlFor="number_of_employees">
              Number of Employees
            </Label>
            <Input
              type="number"
              id="number_of_employees"
              name="number_of_employees"
              value={formData.number_of_employees || ""}
              onChange={handleChange}
              min="1"
              placeholder="150"
            />
          </motion.div>

          <motion.div
            className="space-y-2"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
          >
            <Label htmlFor="industry_sector">
              Industry Sector <span className="text-error-600">*</span>
            </Label>
            <Select
              value={formData.industry_sector || ""}
              onValueChange={(value) => {
                setFormData((prev: any) => ({ ...prev, industry_sector: value }));
                if (errors.industry_sector) {
                  setErrors((prev: any) => {
                    const newErrors = { ...prev };
                    delete newErrors.industry_sector;
                    return newErrors;
                  });
                }
              }}
            >
              <SelectTrigger className={errors.industry_sector ? "border-error-500" : ""}>
                <SelectValue placeholder="Select industry sector..." />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="Information Technology">Information Technology</SelectItem>
                <SelectItem value="Manufacturing">Manufacturing</SelectItem>
                <SelectItem value="Logistics & Transportation">Logistics & Transportation</SelectItem>
                <SelectItem value="Healthcare">Healthcare</SelectItem>
                <SelectItem value="Finance & Banking">Finance & Banking</SelectItem>
                <SelectItem value="Retail & E-commerce">Retail & E-commerce</SelectItem>
                <SelectItem value="Construction">Construction</SelectItem>
                <SelectItem value="Energy & Utilities">Energy & Utilities</SelectItem>
                <SelectItem value="Food & Beverage">Food & Beverage</SelectItem>
                <SelectItem value="Education">Education</SelectItem>
                <SelectItem value="Real Estate">Real Estate</SelectItem>
                <SelectItem value="Media & Entertainment">Media & Entertainment</SelectItem>
                <SelectItem value="Telecommunications">Telecommunications</SelectItem>
                <SelectItem value="Agriculture">Agriculture</SelectItem>
                <SelectItem value="Other">Other</SelectItem>
              </SelectContent>
            </Select>
            <AnimatePresence>
              {errors.industry_sector && (
                <motion.p
                  className="text-sm text-error-600"
                  initial={{ opacity: 0, y: -5 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -5 }}
                >
                  {errors.industry_sector}
                </motion.p>
              )}
            </AnimatePresence>
          </motion.div>
        </motion.div>
      );
    } else if (step === 2) {
      // Contact Details Form
      return (
        <motion.div
          className="space-y-6"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.4 }}
        >
          <motion.div
            className="space-y-2"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
          >
            <Label htmlFor="primary_contact_name">
              Primary Contact Name <span className="text-error-600">*</span>
            </Label>
            <Input
              id="primary_contact_name"
              name="primary_contact_name"
              value={formData.primary_contact_name || ""}
              onChange={handleChange}
              required
              className={errors.primary_contact_name ? "border-error-500 focus-visible:ring-error-500" : ""}
              placeholder="John Smith"
            />
            <AnimatePresence>
              {errors.primary_contact_name && (
                <motion.p
                  className="text-sm text-error-600"
                  initial={{ opacity: 0, y: -5 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -5 }}
                >
                  {errors.primary_contact_name}
                </motion.p>
              )}
            </AnimatePresence>
          </motion.div>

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
              onBlur={handleBlur}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.email_address ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="john.smith@abc.com"
            />
            {!errors.email_address && (
              <p className="mt-1 text-xs text-gray-500">Format: name@company.com (Use business email address)</p>
            )}
            {errors.email_address && (
              <div className="mt-1 flex items-start gap-2">
                <AlertCircle className="h-4 w-4 text-red-600 mt-0.5 flex-shrink-0" />
                <p className="text-sm text-red-600">{errors.email_address}</p>
              </div>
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
              onBlur={handleBlur}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.phone_number ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="+91 9876543210"
            />
            {!errors.phone_number && (
              <p className="mt-1 text-xs text-gray-500">Format: +[country code][number] or [number] (10-15 digits, e.g., +91 9876543210)</p>
            )}
            {errors.phone_number && (
              <div className="mt-1 flex items-start gap-2">
                <AlertCircle className="h-4 w-4 text-red-600 mt-0.5 flex-shrink-0" />
                <p className="text-sm text-red-600">{errors.phone_number}</p>
              </div>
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
        </motion.div>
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
              onBlur={handleBlur}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.account_number ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="12345678901234"
            />
            {!errors.account_number && (
              <p className="mt-1 text-xs text-gray-500">8-18 digits (spaces/dashes allowed, e.g., 1234 5678 9012)</p>
            )}
            {errors.account_number && (
              <div className="mt-1 flex items-start gap-2">
                <AlertCircle className="h-4 w-4 text-red-600 mt-0.5 flex-shrink-0" />
                <p className="text-sm text-red-600">{errors.account_number}</p>
              </div>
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
              onBlur={handleBlur}
              required
              className={`w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                errors.routing_swift_code ? "border-red-500" : "border-gray-300"
              }`}
              placeholder="HDFCINBBXXX"
            />
            {!errors.routing_swift_code && (
              <p className="mt-1 text-xs text-gray-500">6-15 alphanumeric characters (e.g., HDFCINBBXXX for SWIFT)</p>
            )}
            {errors.routing_swift_code && (
              <div className="mt-1 flex items-start gap-2">
                <AlertCircle className="h-4 w-4 text-red-600 mt-0.5 flex-shrink-0" />
                <p className="text-sm text-red-600">{errors.routing_swift_code}</p>
              </div>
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
            <Select
              value={formData.payment_terms || ""}
              onValueChange={(value) => {
                setFormData((prev: any) => ({ ...prev, payment_terms: value }));
                if (errors.payment_terms) {
                  setErrors((prev: any) => {
                    const newErrors = { ...prev };
                    delete newErrors.payment_terms;
                    return newErrors;
                  });
                }
              }}
            >
              <SelectTrigger className={errors.payment_terms ? "border-red-500" : ""}>
                <SelectValue placeholder="Select payment terms..." />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="Due on Receipt">Due on Receipt</SelectItem>
                <SelectItem value="Net 15">Net 15</SelectItem>
                <SelectItem value="Net 30">Net 30</SelectItem>
                <SelectItem value="Net 45">Net 45</SelectItem>
                <SelectItem value="Net 60">Net 60</SelectItem>
                <SelectItem value="Net 90">Net 90</SelectItem>
                <SelectItem value="2/10 Net 30">2/10 Net 30</SelectItem>
                <SelectItem value="Cash on Delivery">Cash on Delivery</SelectItem>
                <SelectItem value="Letter of Credit">Letter of Credit</SelectItem>
                <SelectItem value="Other">Other</SelectItem>
              </SelectContent>
            </Select>
            {errors.payment_terms && (
              <p className="mt-1 text-sm text-red-600">{errors.payment_terms}</p>
            )}
          </div>

          <div>
            <label htmlFor="currency" className="block text-sm font-medium text-gray-700 mb-2">
              Currency <span className="text-red-500">*</span>
            </label>
            <Select
              value={formData.currency || ""}
              onValueChange={(value) => {
                setFormData((prev: any) => ({ ...prev, currency: value }));
                if (errors.currency) {
                  setErrors((prev: any) => {
                    const newErrors = { ...prev };
                    delete newErrors.currency;
                    return newErrors;
                  });
                }
              }}
            >
              <SelectTrigger className={errors.currency ? "border-red-500" : ""}>
                <SelectValue placeholder="Select currency..." />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="USD">USD - US Dollar</SelectItem>
                <SelectItem value="EUR">EUR - Euro</SelectItem>
                <SelectItem value="GBP">GBP - British Pound</SelectItem>
                <SelectItem value="INR">INR - Indian Rupee</SelectItem>
                <SelectItem value="AUD">AUD - Australian Dollar</SelectItem>
                <SelectItem value="CAD">CAD - Canadian Dollar</SelectItem>
                <SelectItem value="JPY">JPY - Japanese Yen</SelectItem>
                <SelectItem value="CNY">CNY - Chinese Yuan</SelectItem>
                <SelectItem value="CHF">CHF - Swiss Franc</SelectItem>
                <SelectItem value="SGD">SGD - Singapore Dollar</SelectItem>
                <SelectItem value="AED">AED - UAE Dirham</SelectItem>
                <SelectItem value="SAR">SAR - Saudi Riyal</SelectItem>
                <SelectItem value="ZAR">ZAR - South African Rand</SelectItem>
                <SelectItem value="BRL">BRL - Brazilian Real</SelectItem>
                <SelectItem value="MXN">MXN - Mexican Peso</SelectItem>
                <SelectItem value="NZD">NZD - New Zealand Dollar</SelectItem>
                <SelectItem value="HKD">HKD - Hong Kong Dollar</SelectItem>
                <SelectItem value="SEK">SEK - Swedish Krona</SelectItem>
                <SelectItem value="NOK">NOK - Norwegian Krone</SelectItem>
                <SelectItem value="DKK">DKK - Danish Krone</SelectItem>
              </SelectContent>
            </Select>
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
        
      {/* File Upload with DragDropZone */}
      <div className="mt-8 pt-8 border-t border-gray-200/50">
        {(() => {
          // Step-specific document upload configurations
          const uploadConfigs: Record<number, { label: string; description: string; helpText: string }> = {
            1: {
              label: "Upload Business.pdf",
              description: "Upload your Business.pdf document (PDF, Word, or Image formats accepted)",
              helpText: "The form should accept a Business.pdf file upload. Parse and validate the document to confirm that the business details entered match the uploaded file. Accepted formats: PDF, Word (.doc, .docx), Images (.jpg, .jpeg, .png)."
            },
            2: {
              label: "Upload Contact Information.pdf",
              description: "Upload your Contact Information.pdf document (PDF, Word, or Image formats accepted)",
              helpText: "The form should accept a Contact Information.pdf file upload. Parse and validate the document to confirm that the contact details entered match the uploaded file. Accepted formats: PDF, Word (.doc, .docx), Images (.jpg, .jpeg, .png)."
            },
            3: {
              label: "Upload Banking Information.pdf",
              description: "Upload your Banking Information.pdf document (PDF, Word, or Image formats accepted)",
              helpText: "The form should accept a Banking Information.pdf file upload. Parse and validate the document to confirm that the banking information entered match the uploaded file. Accepted formats: PDF, Word (.doc, .docx), Images (.jpg, .jpeg, .png)."
            },
            4: {
              label: "Upload Compliance & Certifications.pdf",
              description: "Upload your Compliance & Certifications.pdf document (PDF, Word, or Image formats accepted)",
              helpText: "The form should accept a Compliance & Certifications.pdf file upload. Parse and validate the document to confirm that the compliance & certificates details entered match the uploaded file. Accepted formats: PDF, Word (.doc, .docx), Images (.jpg, .jpeg, .png)."
            }
          };

          const config = uploadConfigs[step] || {
            label: "Upload Document",
            description: "Drag and drop your document here or click to browse",
            helpText: ""
          };

          return (
            <DragDropZone
              onFileSelect={(selectedFile: File | null) => {
                setFile(selectedFile);
                if (errors.file) {
                  setErrors((prev: any) => {
                    const newErrors = { ...prev };
                    delete newErrors.file;
                    return newErrors;
                  });
                }
              }}
              currentFile={file}
              label={config.label}
              description={config.description}
              helpText={config.helpText}
            />
          );
        })()}
        {errors.file && (
          <p className="mt-2 text-sm text-error-600 animate-slide-down">{errors.file}</p>
        )}
      </div>

      {/* Navigation Buttons */}
      <motion.div
        className="flex flex-col sm:flex-row justify-between items-center gap-4 pt-8 mt-8 border-t border-gray-200/50"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
      >
        <div className="flex gap-3 w-full sm:w-auto">
          {!isFirstStep && (
            <motion.div
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <Button
                type="button"
                variant="outline"
                onClick={onBack}
                disabled={loading || savingDraft}
                className="gap-2 w-full sm:w-auto"
              >
                <ArrowLeft className="w-4 h-4" />
                Back
              </Button>
            </motion.div>
          )}
          
          <motion.div
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Button
              type="button"
              variant="outline"
              onClick={() => onSaveDraft(formData)}
              disabled={loading || savingDraft || Object.keys(formData).length === 0}
              className="gap-2 border-brand-300 text-brand-700 hover:bg-brand-50 w-full sm:w-auto"
            >
              {savingDraft ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Saving...
                </>
              ) : (
                <>
                  <Save className="w-4 h-4" />
                  Save as Draft
                </>
              )}
            </Button>
          </motion.div>
        </div>
        
        <motion.div
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="w-full sm:w-auto"
        >
          <Button
            type="submit"
            disabled={loading || !file || savingDraft}
            className="gap-2 btn-gradient text-white shadow-lg hover:shadow-xl transition-all w-full sm:w-auto"
            size="lg"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Validating...
              </>
            ) : isLastStep ? (
              <>
                Submit for Review
                <motion.div
                  animate={{ rotate: [0, 10, -10, 0] }}
                  transition={{ duration: 0.5, repeat: Infinity, repeatDelay: 2 }}
                >
                  <CheckCircle2 className="w-4 h-4" />
                </motion.div>
              </>
            ) : (
              <>
                Save & Continue
                <motion.div
                  animate={{ x: [0, 5, 0] }}
                  transition={{ duration: 1, repeat: Infinity, repeatDelay: 1 }}
                >
                  <ArrowRight className="w-4 h-4" />
                </motion.div>
              </>
            )}
          </Button>
        </motion.div>
      </motion.div>
    </form>
  );
}

