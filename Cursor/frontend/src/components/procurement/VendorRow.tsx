"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Vendor, VendorDetails } from "@/types/vendor";
import { apiClient } from "@/lib/api-client";
import VendorDetailsPanel from "@/components/procurement/VendorDetailsPanel";

interface VendorRowProps {
  vendor: Vendor;
}

export default function VendorRow({ vendor }: VendorRowProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  // Load details only when expanded
  const { data: details, isLoading: detailsLoading } = useQuery<VendorDetails>({
    queryKey: ["vendor-details", vendor.id],
    queryFn: () => apiClient.getVendorDetails(vendor.id),
    enabled: isExpanded, // Only fetch when expanded
  });

  const handleRowClick = () => {
    setIsExpanded(!isExpanded);
  };

  const getStatusConfig = (status: string) => {
    const configs: Record<string, { color: string; label: string }> = {
      requested: { color: "bg-gray-100 text-gray-800", label: "Requested" },
      invitation_sent: { color: "bg-blue-100 text-blue-800", label: "Invitation Sent" },
      waiting_for_vendor_response: { color: "bg-yellow-100 text-yellow-800", label: "Waiting Response" },
      waiting_for_missing_data: { color: "bg-orange-100 text-orange-800", label: "Missing Data" },
      waiting_for_validation: { color: "bg-purple-100 text-purple-800", label: "Pending Review" },
      onboarding_complete: { color: "bg-cyan-100 text-cyan-800", label: "Onboarding Complete" },
      validated: { color: "bg-green-100 text-green-800", label: "Validated" },
      denied: { color: "bg-red-100 text-red-800", label: "Denied" },
      deleted: { color: "bg-gray-100 text-gray-500", label: "Deleted" },
    };
    return configs[status] || configs.requested;
  };

  const statusConfig = getStatusConfig(vendor.status);

  return (
    <>
      <tr
        className="hover:bg-gray-50 cursor-pointer transition-colors"
        onClick={handleRowClick}
      >
        <td className="px-6 py-4 whitespace-nowrap">
          <div className="flex items-center">
            <svg
              className={`w-5 h-5 mr-2 transition-transform ${
                isExpanded ? "rotate-90" : ""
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
            <div className="text-sm font-medium text-gray-900">
              {vendor.vendor_name}
            </div>
          </div>
        </td>
        <td className="px-6 py-4 whitespace-nowrap">
          <div className="text-sm text-gray-500">{vendor.vendor_email}</div>
        </td>
        <td className="px-6 py-4 whitespace-nowrap">
          <span
            className={`px-3 py-1 text-xs font-semibold rounded-full ${statusConfig.color}`}
          >
            {statusConfig.label}
          </span>
        </td>
        <td className="px-6 py-4 whitespace-nowrap">
          <div className="flex items-center">
            <div className="w-full bg-gray-200 rounded-full h-2 mr-2" style={{ width: "100px" }}>
              <div
                className="bg-blue-600 h-2 rounded-full transition-all"
                style={{ width: `${vendor.progress_percentage}%` }}
              />
            </div>
            <span className="text-sm text-gray-600 ml-2">
              {vendor.progress_percentage}%
            </span>
          </div>
        </td>
        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
          {new Date(vendor.created_at).toLocaleDateString()}
        </td>
        <td className="px-6 py-4 whitespace-nowrap text-sm">
          <button
            onClick={(e) => {
              e.stopPropagation();
              setIsExpanded(!isExpanded);
            }}
            className="text-blue-600 hover:text-blue-900 font-medium"
          >
            {isExpanded ? "Hide Details ↑" : "View Details →"}
          </button>
        </td>
      </tr>

      {isExpanded && (
        <tr>
          <td colSpan={6} className="px-0 py-0 bg-gray-50">
            {detailsLoading ? (
              <div className="flex items-center justify-center py-12">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                <span className="ml-3 text-gray-600">Loading vendor details...</span>
              </div>
            ) : details ? (
              <VendorDetailsPanel details={details} />
            ) : (
              <div className="py-8 px-6 text-center text-gray-500">
                Failed to load vendor details
              </div>
            )}
          </td>
        </tr>
      )}
    </>
  );
}

