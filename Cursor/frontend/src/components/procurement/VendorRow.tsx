"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Vendor, VendorDetails } from "@/types/vendor";
import { apiClient } from "@/lib/api-client";
import VendorDetailsPanel from "@/components/procurement/VendorDetailsPanel";
import { TableRow, TableCell } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { ChevronRight, Eye, EyeOff } from "lucide-react";
import { cn } from "@/lib/utils";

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

  const getStatusVariant = (status: string): "default" | "secondary" | "destructive" | "outline" => {
    const variants: Record<string, "default" | "secondary" | "destructive" | "outline"> = {
      requested: "outline",
      invitation_sent: "default",
      waiting_for_vendor_response: "secondary",
      waiting_for_missing_data: "secondary",
      waiting_for_validation: "secondary",
      onboarding_complete: "default",
      validated: "default",
      denied: "destructive",
      deleted: "outline",
    };
    return variants[status] || "outline";
  };

  const getStatusLabel = (status: string): string => {
    const labels: Record<string, string> = {
      requested: "Requested",
      invitation_sent: "Invitation Sent",
      waiting_for_vendor_response: "Waiting Response",
      waiting_for_missing_data: "Missing Data",
      waiting_for_validation: "Pending Review",
      onboarding_complete: "Onboarding Complete",
      validated: "Validated",
      denied: "Denied",
      deleted: "Deleted",
    };
    return labels[status] || "Unknown";
  };

  const getStatusColor = (status: string): string => {
    const colors: Record<string, string> = {
      requested: "bg-gray-100 text-gray-800 border-gray-300",
      invitation_sent: "bg-blue-100 text-blue-800 border-blue-300",
      waiting_for_vendor_response: "bg-yellow-100 text-yellow-800 border-yellow-300",
      waiting_for_missing_data: "bg-orange-100 text-orange-800 border-orange-300",
      waiting_for_validation: "bg-purple-100 text-purple-800 border-purple-300",
      onboarding_complete: "bg-cyan-100 text-cyan-800 border-cyan-300",
      validated: "bg-green-100 text-green-800 border-green-300",
      denied: "bg-red-100 text-red-800 border-red-300",
      deleted: "bg-gray-100 text-gray-500 border-gray-300",
    };
    return colors[status] || colors.requested;
  };

  return (
    <>
      <TableRow
        className="hover:bg-gradient-to-r hover:from-blue-50/50 hover:to-indigo-50/50 cursor-pointer transition-all group"
        onClick={handleRowClick}
      >
        <TableCell className="font-medium">
          <div className="flex items-center gap-2">
            <ChevronRight
              className={cn(
                "h-4 w-4 text-gray-400 transition-transform duration-200",
                isExpanded && "rotate-90"
              )}
            />
            <span className="text-sm font-semibold text-gray-900 group-hover:text-brand-600 transition-colors">
              {vendor.vendor_name}
            </span>
          </div>
        </TableCell>
        <TableCell>
          <div className="text-sm text-gray-600">{vendor.vendor_email}</div>
        </TableCell>
        <TableCell>
          <Badge
            variant={getStatusVariant(vendor.status)}
            className={cn("border", getStatusColor(vendor.status))}
          >
            {getStatusLabel(vendor.status)}
          </Badge>
        </TableCell>
        <TableCell>
          <div className="flex items-center gap-3 min-w-[120px]">
            <Progress value={vendor.progress_percentage} className="flex-1 h-2" />
            <span className="text-sm font-medium text-gray-700 min-w-[40px]">
              {vendor.progress_percentage}%
            </span>
          </div>
        </TableCell>
        <TableCell className="text-sm text-gray-600">
          {new Date(vendor.created_at).toLocaleDateString()}
        </TableCell>
        <TableCell>
          <Button
            variant="ghost"
            size="sm"
            onClick={(e) => {
              e.stopPropagation();
              setIsExpanded(!isExpanded);
            }}
            className="text-brand-600 hover:text-brand-700 hover:bg-brand-50"
          >
            {isExpanded ? (
              <>
                <EyeOff className="h-4 w-4 mr-1" />
                Hide
              </>
            ) : (
              <>
                <Eye className="h-4 w-4 mr-1" />
                View
              </>
            )}
          </Button>
        </TableCell>
      </TableRow>

      {isExpanded && (
        <TableRow>
          <TableCell colSpan={6} className="p-0 bg-gradient-to-br from-gray-50 to-blue-50/30">
            {detailsLoading ? (
              <div className="flex items-center justify-center py-12 gap-3">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand-600"></div>
                <span className="text-gray-600 font-medium">Loading vendor details...</span>
              </div>
            ) : details ? (
              <VendorDetailsPanel details={details} />
            ) : (
              <div className="py-8 px-6 text-center text-gray-500">
                Failed to load vendor details
              </div>
            )}
          </TableCell>
        </TableRow>
      )}
    </>
  );
}

