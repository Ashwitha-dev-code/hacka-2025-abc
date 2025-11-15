"use client";

import { ComprehensiveValidation } from "@/types/vendor";

interface ValidationSummaryProps {
  validation?: ComprehensiveValidation;
}

export default function ValidationSummary({
  validation,
}: ValidationSummaryProps) {
  if (!validation) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
        <p className="text-sm text-gray-500">
          No comprehensive validation available yet
        </p>
      </div>
    );
  }

  const confidencePercentage = (validation.overall_confidence * 100).toFixed(1);
  const isPassed = validation.validation_passed;

  const getStatusColor = () => {
    if (isPassed) return "bg-green-50 border-green-200";
    if (validation.critical_issues > 0) return "bg-red-50 border-red-200";
    return "bg-yellow-50 border-yellow-200";
  };

  const getStatusIcon = () => {
    if (isPassed) return "✓";
    if (validation.critical_issues > 0) return "✕";
    return "⚠";
  };

  const allIssues = [
    ...validation.cross_form_issues,
    ...validation.business_rule_issues,
    ...validation.completeness_issues,
    ...validation.quality_issues,
  ];

  return (
    <div className={`border rounded-lg p-6 ${getStatusColor()}`}>
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h4 className="text-lg font-semibold text-gray-900 flex items-center">
          <span className="text-2xl mr-2">{getStatusIcon()}</span>
          Comprehensive Validation
        </h4>
        <div className="text-right">
          <div className="text-sm text-gray-600">Confidence Score</div>
          <div className="text-2xl font-bold text-gray-900">
            {confidencePercentage}%
          </div>
        </div>
      </div>

      {/* Status Summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
        <div className="bg-white rounded p-3 border border-gray-200">
          <div className="text-xs text-gray-600 mb-1">Status</div>
          <div
            className={`text-sm font-semibold ${
              isPassed ? "text-green-700" : "text-yellow-700"
            }`}
          >
            {isPassed ? "PASSED" : "REQUIRES REVIEW"}
          </div>
        </div>
        <div className="bg-white rounded p-3 border border-gray-200">
          <div className="text-xs text-gray-600 mb-1">Total Issues</div>
          <div className="text-sm font-semibold text-gray-900">
            {validation.total_issues}
          </div>
        </div>
        <div className="bg-white rounded p-3 border border-gray-200">
          <div className="text-xs text-gray-600 mb-1">Critical</div>
          <div className="text-sm font-semibold text-red-700">
            {validation.critical_issues}
          </div>
        </div>
        <div className="bg-white rounded p-3 border border-gray-200">
          <div className="text-xs text-gray-600 mb-1">Warnings</div>
          <div className="text-sm font-semibold text-yellow-700">
            {validation.warnings}
          </div>
        </div>
      </div>

      {/* Issues Breakdown */}
      {allIssues.length > 0 && (
        <div className="bg-white rounded-lg p-4 border border-gray-200">
          <h5 className="text-sm font-semibold text-gray-900 mb-3">
            Issues Detected
          </h5>
          <div className="space-y-2 max-h-60 overflow-y-auto">
            {allIssues.map((issue, idx) => (
              <div
                key={idx}
                className={`p-3 rounded border ${
                  issue.severity === "error"
                    ? "bg-red-50 border-red-200"
                    : issue.severity === "warning"
                    ? "bg-yellow-50 border-yellow-200"
                    : "bg-blue-50 border-blue-200"
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="text-xs font-semibold text-gray-700 mb-1">
                      {issue.issue_type.replace(/_/g, " ").toUpperCase()}
                      {issue.field && ` - ${issue.field}`}
                    </div>
                    <div className="text-sm text-gray-800">{issue.message}</div>
                    {issue.suggested_fix && (
                      <div className="text-xs text-gray-600 mt-1 italic">
                        💡 {issue.suggested_fix}
                      </div>
                    )}
                  </div>
                  <span
                    className={`ml-2 px-2 py-1 text-xs font-semibold rounded ${
                      issue.severity === "error"
                        ? "bg-red-200 text-red-800"
                        : issue.severity === "warning"
                        ? "bg-yellow-200 text-yellow-800"
                        : "bg-blue-200 text-blue-800"
                    }`}
                  >
                    {issue.severity.toUpperCase()}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Validation Checks */}
      {Object.keys(validation.checks_performed).length > 0 && (
        <div className="mt-4 bg-white rounded-lg p-4 border border-gray-200">
          <h5 className="text-sm font-semibold text-gray-900 mb-3">
            Validation Checks Performed
          </h5>
          <div className="grid grid-cols-2 gap-2">
            {Object.entries(validation.checks_performed).map(([check, passed]) => (
              <div key={check} className="flex items-center space-x-2">
                <span className={passed ? "text-green-600" : "text-red-600"}>
                  {passed ? "✓" : "✕"}
                </span>
                <span className="text-sm text-gray-700">
                  {formatFieldName(check)}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Timestamp */}
      <div className="mt-4 text-xs text-gray-500 text-right">
        Validated at: {new Date(validation.validated_at).toLocaleString()}
      </div>
    </div>
  );
}

function formatFieldName(field: string): string {
  return field
    .replace(/_/g, " ")
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

