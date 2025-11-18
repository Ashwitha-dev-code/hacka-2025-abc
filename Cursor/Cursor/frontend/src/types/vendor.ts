/**
 * Type definitions for vendor-related data structures
 */

export type VendorStatus =
  | "requested"
  | "invitation_sent"
  | "waiting_for_vendor_response"
  | "waiting_for_missing_data"
  | "waiting_for_validation"
  | "onboarding_complete"
  | "validated"
  | "denied"
  | "deleted";

export interface Vendor {
  id: string;
  vendor_name: string;
  vendor_email: string;
  status: VendorStatus;
  created_at: string;
  updated_at: string;
  
  // Progress
  business_details_completed: boolean;
  contact_details_completed: boolean;
  banking_details_completed: boolean;
  compliance_completed: boolean;
  progress_percentage: number;
  
  // Optional fields
  contact_person?: string;
  vendor_category?: string;
  overall_confidence_score?: number;
}

export interface BusinessDetails {
  legal_business_name: string;
  business_registration_number: string;
  business_type: "Sole Proprietorship" | "LLC" | "Corporation" | "Partnership";
  year_established: number;
  business_address: string;
  number_of_employees?: number;
  industry_sector: string;
}

export interface ContactDetails {
  primary_contact_name: string;
  job_title: string;
  email_address: string;
  phone_number: string;
  secondary_contact_name?: string;
  secondary_contact_email?: string;
  website?: string;
}

export interface BankingDetails {
  bank_name: string;
  account_holder_name: string;
  account_number: string;
  account_type: "Checking" | "Savings" | "Business";
  routing_swift_code: string;
  iban?: string;
  payment_terms: string;
  currency: string;
}

export interface ComplianceDetails {
  tax_identification_number: string;
  business_license_number: string;
  license_expiry_date: string;
  insurance_provider: string;
  insurance_policy_number: string;
  insurance_expiry_date: string;
  industry_certifications?: string;
}

export interface ValidationResult {
  field: string;
  form_value: string;
  extracted_value?: string;
  confidence: number;
  match_score: number;
  status: "match" | "mismatch" | "not_found_in_document";
}

export interface DashboardMetrics {
  total_vendors: number;
  pending_validation: number;
  validated_vendors: number;
  denied_vendors: number;
  avg_onboarding_time_hours: number;
  pending_followups: number;
  status_distribution: Record<string, number>;
  onboarding_trend: Array<{ date: string; count: number }>;
}

export interface ActivityEvent {
  timestamp: string;
  actor: string;
  action: string;
  type: string;
  followup_id?: string;
}

export interface FormSectionData {
  section_name: string;
  form_data: any;
  validation_results?: any;
  document_url?: string;
  completed_at?: string;
  confidence_score?: number;
}

export interface ValidationIssue {
  issue_type: string;
  field?: string;
  message: string;
  severity: string;
  suggested_fix?: string;
}

export interface ComprehensiveValidation {
  validation_passed: boolean;
  overall_confidence: number;
  cross_form_issues: ValidationIssue[];
  business_rule_issues: ValidationIssue[];
  completeness_issues: ValidationIssue[];
  quality_issues: ValidationIssue[];
  total_issues: number;
  critical_issues: number;
  warnings: number;
  checks_performed: Record<string, boolean>;
  validated_at: string;
}

export interface ActivityTimelineItem {
  event: string;
  description: string;
  timestamp: string;
  user?: string;
  metadata?: any;
}

export interface VendorDetails {
  vendor_id: string;
  vendor_name: string;
  vendor_email: string;
  status: VendorStatus;
  business_details?: FormSectionData;
  contact_details?: FormSectionData;
  banking_details?: FormSectionData;
  compliance_details?: FormSectionData;
  comprehensive_validation?: ComprehensiveValidation;
  activity_timeline: ActivityTimelineItem[];
  validation_results: any[];
  onboarding_started_at?: string;
  onboarding_completed_at?: string;
  created_at: string;
  updated_at: string;
  all_forms_completed: boolean;
  progress_percentage: number;
  contact_person?: string;
  vendor_category?: string;
  overall_confidence_score?: number;
  validated_at?: string;
  validated_by?: string;
}

export interface PaginationMeta {
  total: number;
  page: number;
  limit: number;
  totalPages: number;
}

