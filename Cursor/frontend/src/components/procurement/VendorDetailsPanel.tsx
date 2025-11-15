"use client";

import { VendorDetails } from "@/types/vendor";
import FormSectionAccordion from "./FormSectionAccordion";
import ValidationSummary from "./ValidationSummary";
import ActivityTimeline from "./ActivityTimeline";

interface VendorDetailsPanelProps {
  details: VendorDetails;
}

export default function VendorDetailsPanel({
  details,
}: VendorDetailsPanelProps) {
  return (
    <div className="p-6">
      {/* Vendor Metadata */}
      <div className="bg-white border border-gray-200 rounded-lg p-6 mb-6">
        <h3 className="text-xl font-bold text-gray-900 mb-4">
          Vendor Information
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <div className="text-xs text-gray-600 uppercase font-semibold mb-1">
              Vendor ID
            </div>
            <div className="text-sm text-gray-900">{details.vendor_id}</div>
          </div>
          <div>
            <div className="text-xs text-gray-600 uppercase font-semibold mb-1">
              Contact Person
            </div>
            <div className="text-sm text-gray-900">
              {details.contact_person || "N/A"}
            </div>
          </div>
          <div>
            <div className="text-xs text-gray-600 uppercase font-semibold mb-1">
              Category
            </div>
            <div className="text-sm text-gray-900">
              {details.vendor_category || "N/A"}
            </div>
          </div>
          <div>
            <div className="text-xs text-gray-600 uppercase font-semibold mb-1">
              Onboarding Started
            </div>
            <div className="text-sm text-gray-900">
              {details.onboarding_started_at
                ? new Date(details.onboarding_started_at).toLocaleString()
                : "N/A"}
            </div>
          </div>
          <div>
            <div className="text-xs text-gray-600 uppercase font-semibold mb-1">
              Onboarding Completed
            </div>
            <div className="text-sm text-gray-900">
              {details.onboarding_completed_at
                ? new Date(details.onboarding_completed_at).toLocaleString()
                : "Not completed"}
            </div>
          </div>
          <div>
            <div className="text-xs text-gray-600 uppercase font-semibold mb-1">
              Overall Confidence
            </div>
            <div className="text-sm text-gray-900">
              {details.overall_confidence_score
                ? `${(details.overall_confidence_score * 100).toFixed(1)}%`
                : "N/A"}
            </div>
          </div>
        </div>

        {/* Validation Status */}
        {details.validated_at && (
          <div className="mt-4 pt-4 border-t border-gray-200">
            <div className="flex items-center space-x-4">
              <span className="text-sm text-green-700 font-semibold">
                ✓ Validated
              </span>
              <span className="text-sm text-gray-600">
                on {new Date(details.validated_at).toLocaleString()}
              </span>
              {details.validated_by && (
                <span className="text-sm text-gray-600">
                  by {details.validated_by}
                </span>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Comprehensive Validation */}
      {details.comprehensive_validation && (
        <div className="mb-6">
          <ValidationSummary validation={details.comprehensive_validation} />
        </div>
      )}

      {/* Form Sections */}
      <div className="mb-6">
        <h3 className="text-xl font-bold text-gray-900 mb-4">
          Form Submissions
        </h3>
        <div className="space-y-3">
          {details.business_details && (
            <FormSectionAccordion
              section={details.business_details}
              title="Business Details"
            />
          )}
          {details.contact_details && (
            <FormSectionAccordion
              section={details.contact_details}
              title="Contact Information"
            />
          )}
          {details.banking_details && (
            <FormSectionAccordion
              section={details.banking_details}
              title="Banking & Payment"
            />
          )}
          {details.compliance_details && (
            <FormSectionAccordion
              section={details.compliance_details}
              title="Compliance & Certifications"
            />
          )}
        </div>
      </div>

      {/* Activity Timeline */}
      {details.activity_timeline && details.activity_timeline.length > 0 && (
        <div className="mb-6">
          <ActivityTimeline timeline={details.activity_timeline} />
        </div>
      )}

      {/* Section Validation Results */}
      {details.validation_results && details.validation_results.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h4 className="text-lg font-semibold text-gray-900 mb-4">
            Section Validation History
          </h4>
          <div className="space-y-3 max-h-80 overflow-y-auto">
            {details.validation_results.map((validation, idx) => (
              <div
                key={idx}
                className="bg-gray-50 border border-gray-200 rounded p-4"
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="text-sm font-semibold text-gray-900">
                    {validation.section
                      ?.replace(/_/g, " ")
                      .replace(/\b\w/g, (c: string) => c.toUpperCase())}
                  </div>
                  <div className="text-xs text-gray-500">
                    {new Date(validation.created_at).toLocaleString()}
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div>
                    <span className="text-gray-600">Confidence:</span>{" "}
                    <span className="font-semibold">
                      {(validation.overall_confidence * 100).toFixed(1)}%
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-600">Status:</span>{" "}
                    <span
                      className={`font-semibold ${
                        validation.validation_passed
                          ? "text-green-700"
                          : "text-yellow-700"
                      }`}
                    >
                      {validation.validation_passed ? "Passed" : "Review Required"}
                    </span>
                  </div>
                </div>
                {validation.mismatches && validation.mismatches.length > 0 && (
                  <div className="mt-2 text-xs text-red-700">
                    {validation.mismatches.length} mismatch(es) detected
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

