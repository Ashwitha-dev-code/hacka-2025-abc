"use client";

import { useState } from "react";
import { FormSectionData } from "@/types/vendor";

interface FormSectionAccordionProps {
  section: FormSectionData;
  title: string;
}

export default function FormSectionAccordion({
  section,
  title,
}: FormSectionAccordionProps) {
  const [isOpen, setIsOpen] = useState(true);

  const formatFieldName = (field: string): string => {
    return field
      .replace(/_/g, " ")
      .replace(/\b\w/g, (char) => char.toUpperCase());
  };

  const formatFieldValue = (value: any): string => {
    if (value === null || value === undefined) return "N/A";
    if (typeof value === "boolean") return value ? "Yes" : "No";
    if (typeof value === "object") return JSON.stringify(value, null, 2);
    return String(value);
  };

  // Filter out metadata fields
  const displayFields = Object.entries(section.form_data).filter(
    ([key]) =>
      !["document_url", "completed_at", "validation_results"].includes(key)
  );

  const validationStatus = section.validation_results?.validation_passed
    ? "passed"
    : "review";
  const confidenceScore = section.confidence_score || 0;

  return (
    <div className="border border-gray-200 rounded-lg mb-4 overflow-hidden">
      {/* Accordion Header */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full px-6 py-4 bg-white hover:bg-gray-50 flex items-center justify-between transition-colors"
      >
        <div className="flex items-center space-x-3">
          <svg
            className={`w-5 h-5 text-gray-600 transition-transform ${
              isOpen ? "rotate-90" : ""
            }`}
            fill="none"
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth="2"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path d="M9 5l7 7-7 7"></path>
          </svg>
          <h4 className="text-lg font-semibold text-gray-900">{title}</h4>
          {section.document_url && (
            <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">
              ✓ Document Uploaded
            </span>
          )}
        </div>
        <div className="flex items-center space-x-3">
          {confidenceScore > 0 && (
            <span className="text-sm text-gray-600">
              Confidence: {(confidenceScore * 100).toFixed(0)}%
            </span>
          )}
          <span
            className={`text-xs px-3 py-1 rounded-full font-semibold ${
              validationStatus === "passed"
                ? "bg-green-100 text-green-800"
                : "bg-yellow-100 text-yellow-800"
            }`}
          >
            {validationStatus === "passed" ? "Validated" : "Pending Review"}
          </span>
        </div>
      </button>

      {/* Accordion Content */}
      {isOpen && (
        <div className="px-6 py-4 bg-gray-50 border-t border-gray-200">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {displayFields.map(([field, value]) => (
              <div key={field} className="bg-white p-3 rounded border border-gray-200">
                <div className="text-xs font-semibold text-gray-600 uppercase mb-1">
                  {formatFieldName(field)}
                </div>
                <div className="text-sm text-gray-900">
                  {formatFieldValue(value)}
                </div>
              </div>
            ))}
          </div>

          {/* Document Link */}
          {section.document_url && (() => {
            // Detect file type from URL
            const getFileType = (url: string): { type: string; icon: string } => {
              const lowerUrl = url.toLowerCase();
              if (lowerUrl.includes('.pdf') || lowerUrl.includes('pdf')) {
                return { type: 'PDF', icon: '📄' };
              } else if (lowerUrl.includes('.doc') || lowerUrl.includes('word')) {
                return { type: 'Word', icon: '📝' };
              } else if (lowerUrl.includes('.jpg') || lowerUrl.includes('.jpeg') || lowerUrl.includes('image/jpeg')) {
                return { type: 'Image (JPG)', icon: '🖼️' };
              } else if (lowerUrl.includes('.png') || lowerUrl.includes('image/png')) {
                return { type: 'Image (PNG)', icon: '🖼️' };
              }
              return { type: 'Document', icon: '📄' };
            };
            
            const fileInfo = getFileType(section.document_url);
            
            return (
              <div className="mt-4 pt-4 border-t border-gray-200">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-lg">{fileInfo.icon}</span>
                  <span className="text-xs text-gray-600 font-medium">
                    {fileInfo.type} Document
                  </span>
                </div>
                <a
                  href={section.document_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-2 text-sm text-blue-600 hover:text-blue-900 font-medium transition-colors"
                >
                  <span>View Uploaded Document</span>
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                  </svg>
                </a>
              </div>
            );
          })()}

          {/* Validation Details */}
          {section.validation_results && (
            <div className="mt-4 pt-4 border-t border-gray-200">
              <h5 className="text-sm font-semibold text-gray-700 mb-2">
                Validation Results
              </h5>
              {section.validation_results.mismatches &&
                section.validation_results.mismatches.length > 0 && (
                  <div className="bg-yellow-50 border border-yellow-200 rounded p-3 mb-2">
                    <div className="text-xs font-semibold text-yellow-800 mb-1">
                      Mismatches Detected
                    </div>
                    <ul className="text-xs text-yellow-700 space-y-1">
                      {section.validation_results.mismatches.map(
                        (mismatch: any, idx: number) => (
                          <li key={idx}>
                            <strong>{formatFieldName(mismatch.field)}:</strong>{" "}
                            Form: "{mismatch.form_value}" vs Document: "
                            {mismatch.document_value}"
                          </li>
                        )
                      )}
                    </ul>
                  </div>
                )}
              {section.validation_results.matching_fields &&
                section.validation_results.matching_fields.length > 0 && (
                  <div className="text-xs text-green-700">
                    ✓ {section.validation_results.matching_fields.length} fields
                    validated successfully
                  </div>
                )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

