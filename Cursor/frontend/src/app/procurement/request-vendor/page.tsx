"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api-client";
import { useToast } from "@/hooks/use-toast";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Textarea } from "@/components/ui/textarea";
import { Building2, Mail, User, Phone, Tag, FileText, ArrowLeft, Send } from "lucide-react";
import Link from "next/link";

export default function RequestVendorPage() {
  const router = useRouter();
  const { toast } = useToast();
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
      const result = await apiClient.createVendorRequest({
        vendor_name: formData.vendor_name,
        vendor_email: formData.vendor_email,
        contact_person: formData.contact_person,
        contact_phone: formData.contact_number,
        category: formData.vendor_category,
        notes: formData.remarks,
      });

      // Check if email was sent successfully
      if (result.onboarding_link_sent) {
        // Email sent successfully
        toast({
          title: "Vendor request created",
          description: `Invitation email sent to ${formData.vendor_email}`,
        });
        router.push("/procurement/dashboard");
      } else {
        // Vendor created but email failed - show onboarding link
        const onboardingLink = result.onboarding_link;
        const emailError = result.email_error || "Email sending failed";
        
        // Copy link to clipboard automatically
        if (navigator.clipboard && onboardingLink) {
          await navigator.clipboard.writeText(onboardingLink);
        }
        
        toast({
          title: "Vendor created, but email failed",
          description: `Onboarding link copied to clipboard. Please send it manually: ${emailError}`,
          variant: "destructive",
        });
        router.push("/procurement/dashboard");
      }
    } catch (err: any) {
      // Extract detailed error information
      const errorStatus = err.response?.status;
      const errorData = err.response?.data;
      const rawErrorDetail = err.response?.data?.detail || err.message || "Failed to create vendor request";
      
      // Format error detail - handle both string and array of validation errors
      let errorDetail: string;
      if (Array.isArray(rawErrorDetail)) {
        // FastAPI validation errors come as array of objects
        errorDetail = rawErrorDetail
          .map((error: any) => {
            if (typeof error === "string") {
              return error;
            }
            // Format validation error object: {type, loc, msg, input, ctx}
            const field = Array.isArray(error.loc) ? error.loc.slice(1).join(".") : "field";
            const message = error.msg || "Validation error";
            return `${field}: ${message}`;
          })
          .join("\n");
      } else if (typeof rawErrorDetail === "object" && rawErrorDetail !== null) {
        // Single error object
        const field = Array.isArray(rawErrorDetail.loc) ? rawErrorDetail.loc.slice(1).join(".") : "field";
        const message = rawErrorDetail.msg || "Validation error";
        errorDetail = `${field}: ${message}`;
      } else {
        errorDetail = String(rawErrorDetail);
      }
      
      console.error("Vendor creation error:", {
        status: errorStatus,
        detail: errorDetail,
        rawDetail: rawErrorDetail,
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
        
        // Copy link to clipboard automatically
        if (navigator.clipboard) {
          await navigator.clipboard.writeText(onboardingLink);
        }
        
        toast({
          title: "Vendor created, but email failed",
          description: `Onboarding link copied to clipboard. Error: ${errorDetail}`,
          variant: "destructive",
        });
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
          // Handle HTTP status codes
          if (errorStatus === 422) {
            // Validation errors - already formatted above
            displayError = `Validation errors:\n${errorDetail}`;
          } else if (errorDetail.includes("AGNO runtime not initialized")) {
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
    <div className="min-h-screen bg-gradient-hero py-12">
      <div className="container mx-auto px-4 max-w-3xl">
        {/* Header with gradient */}
        <div className="mb-8">
          <Link href="/procurement/dashboard">
            <Button variant="ghost" className="mb-4 text-brand-600 hover:text-brand-700">
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to Dashboard
            </Button>
          </Link>
          <h1 className="text-4xl font-bold gradient-text mb-2">
            Request New Vendor
          </h1>
          <p className="text-gray-600 text-lg">
            Fill in the vendor details to send an onboarding invitation
          </p>
        </div>

        <Card className="border-2 shadow-xl bg-gradient-card">
          <CardHeader className="bg-gradient-to-r from-white to-blue-50/50 border-b-2">
            <CardTitle className="text-2xl font-bold flex items-center gap-2">
              <Building2 className="h-6 w-6 text-brand-600" />
              Vendor Information
            </CardTitle>
            <CardDescription className="text-base">
              Provide vendor details to initiate the onboarding process
            </CardDescription>
          </CardHeader>
          <CardContent className="p-8">
            {error && (
              <Alert variant="destructive" className="mb-6 border-2">
                <AlertDescription className="whitespace-pre-line">{error}</AlertDescription>
              </Alert>
            )}

            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Vendor Name */}
              <div className="space-y-2">
                <Label htmlFor="vendor_name" className="text-sm font-semibold flex items-center gap-2">
                  <Building2 className="h-4 w-4 text-brand-600" />
                  Vendor Name <span className="text-red-500">*</span>
                </Label>
                <Input
                  type="text"
                  id="vendor_name"
                  name="vendor_name"
                  value={formData.vendor_name}
                  onChange={handleChange}
                  required
                  className="border-2 focus:border-brand-500 focus:ring-brand-500 h-11"
                  placeholder="ABC Technologies Pvt. Ltd."
                />
              </div>

              {/* Vendor Email */}
              <div className="space-y-2">
                <Label htmlFor="vendor_email" className="text-sm font-semibold flex items-center gap-2">
                  <Mail className="h-4 w-4 text-brand-600" />
                  Vendor Email <span className="text-red-500">*</span>
                </Label>
                <Input
                  type="email"
                  id="vendor_email"
                  name="vendor_email"
                  value={formData.vendor_email}
                  onChange={handleChange}
                  required
                  className="border-2 focus:border-brand-500 focus:ring-brand-500 h-11"
                  placeholder="vendor@abc.com"
                />
                <p className="text-xs text-gray-500 flex items-center gap-1">
                  <Mail className="h-3 w-3" />
                  Onboarding invitation will be sent to this email
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Contact Person */}
                <div className="space-y-2">
                  <Label htmlFor="contact_person" className="text-sm font-semibold flex items-center gap-2">
                    <User className="h-4 w-4 text-brand-600" />
                    Contact Person
                  </Label>
                  <Input
                    type="text"
                    id="contact_person"
                    name="contact_person"
                    value={formData.contact_person}
                    onChange={handleChange}
                    className="border-2 focus:border-brand-500 focus:ring-brand-500 h-11"
                    placeholder="John Doe"
                  />
                </div>

                {/* Contact Number */}
                <div className="space-y-2">
                  <Label htmlFor="contact_number" className="text-sm font-semibold flex items-center gap-2">
                    <Phone className="h-4 w-4 text-brand-600" />
                    Contact Number
                  </Label>
                  <Input
                    type="tel"
                    id="contact_number"
                    name="contact_number"
                    value={formData.contact_number}
                    onChange={handleChange}
                    className="border-2 focus:border-brand-500 focus:ring-brand-500 h-11"
                    placeholder="+91 9876543210"
                  />
                </div>
              </div>

              {/* Vendor Category */}
              <div className="space-y-2">
                <Label htmlFor="vendor_category" className="text-sm font-semibold flex items-center gap-2">
                  <Tag className="h-4 w-4 text-brand-600" />
                  Vendor Category
                </Label>
                <Select value={formData.vendor_category} onValueChange={(value) => setFormData({ ...formData, vendor_category: value })}>
                  <SelectTrigger className="border-2 focus:border-brand-500 h-11">
                    <SelectValue placeholder="Select category..." />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="IT Supplier">IT Supplier</SelectItem>
                    <SelectItem value="Logistics">Logistics</SelectItem>
                    <SelectItem value="Office Supplies">Office Supplies</SelectItem>
                    <SelectItem value="Consulting">Consulting</SelectItem>
                    <SelectItem value="Manufacturing">Manufacturing</SelectItem>
                    <SelectItem value="Other">Other</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              {/* Remarks */}
              <div className="space-y-2">
                <Label htmlFor="remarks" className="text-sm font-semibold flex items-center gap-2">
                  <FileText className="h-4 w-4 text-brand-600" />
                  Remarks
                </Label>
                <Textarea
                  id="remarks"
                  name="remarks"
                  value={formData.remarks}
                  onChange={handleChange}
                  rows={4}
                  className="border-2 focus:border-brand-500 focus:ring-brand-500 resize-none"
                  placeholder="Additional notes or special requirements..."
                />
              </div>

              {/* Action Buttons */}
              <div className="flex gap-4 pt-6 border-t-2">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => router.back()}
                  className="flex-1 border-2 h-12 text-base font-semibold"
                >
                  <ArrowLeft className="h-4 w-4 mr-2" />
                  Cancel
                </Button>
                <Button
                  type="submit"
                  disabled={loading}
                  className="flex-1 btn-gradient h-12 text-base font-semibold"
                >
                  {loading ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                      Sending...
                    </>
                  ) : (
                    <>
                      <Send className="h-4 w-4 mr-2" />
                      Send Invitation
                    </>
                  )}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

