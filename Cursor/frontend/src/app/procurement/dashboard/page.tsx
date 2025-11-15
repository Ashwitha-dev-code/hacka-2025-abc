"use client";

import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import { Vendor, DashboardMetrics } from "@/types/vendor";
import Link from "next/link";

export default function ProcurementDashboard() {
  const { data: metrics, isLoading: metricsLoading } = useQuery<DashboardMetrics>({
    queryKey: ["dashboard-metrics"],
    queryFn: () => apiClient.getDashboardMetrics(),
    refetchInterval: 30000, // Refresh every 30 seconds
  });

  const { data: vendors, isLoading: vendorsLoading } = useQuery<Vendor[]>({
    queryKey: ["vendors"],
    queryFn: () => apiClient.listVendors(),
  });

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-900">
            Procurement Dashboard
          </h1>
          <Link
            href="/procurement/request-vendor"
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            + Request New Vendor
          </Link>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Metrics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6 mb-8">
          <MetricCard
            title="Total Vendors"
            value={metrics?.total_vendors || 0}
            loading={metricsLoading}
            color="blue"
          />
          <MetricCard
            title="Pending Validation"
            value={metrics?.pending_validation || 0}
            loading={metricsLoading}
            color="yellow"
          />
          <MetricCard
            title="Validated"
            value={metrics?.validated_vendors || 0}
            loading={metricsLoading}
            color="green"
          />
          <MetricCard
            title="Avg. Onboarding Time"
            value={`${metrics?.avg_onboarding_time_hours.toFixed(1) || 0}h`}
            loading={metricsLoading}
            color="purple"
          />
          <MetricCard
            title="Pending Follow-ups"
            value={metrics?.pending_followups || 0}
            loading={metricsLoading}
            color="red"
          />
        </div>

        {/* Vendor List */}
        <div className="bg-white rounded-lg shadow-md">
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-xl font-semibold text-gray-900">
              All Vendors
            </h2>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Vendor Name
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Email
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Progress
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Created
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {vendorsLoading ? (
                  <tr>
                    <td colSpan={6} className="px-6 py-12 text-center text-gray-500">
                      Loading vendors...
                    </td>
                  </tr>
                ) : vendors && vendors.length > 0 ? (
                  vendors.map((vendor) => (
                    <tr
                      key={vendor.id}
                      className="hover:bg-gray-50 cursor-pointer"
                      onClick={() =>
                        (window.location.href = `/procurement/vendor/${vendor.id}`)
                      }
                    >
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm font-medium text-gray-900">
                          {vendor.vendor_name}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm text-gray-500">
                          {vendor.vendor_email}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <StatusBadge status={vendor.status} />
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center">
                          <div className="w-full bg-gray-200 rounded-full h-2 mr-2">
                            <div
                              className="bg-blue-600 h-2 rounded-full"
                              style={{ width: `${vendor.progress_percentage}%` }}
                            />
                          </div>
                          <span className="text-sm text-gray-600">
                            {vendor.progress_percentage}%
                          </span>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {new Date(vendor.created_at).toLocaleDateString()}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        <Link
                          href={`/procurement/vendor/${vendor.id}`}
                          className="text-blue-600 hover:text-blue-900"
                          onClick={(e) => e.stopPropagation()}
                        >
                          View Details →
                        </Link>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={6} className="px-6 py-12 text-center text-gray-500">
                      No vendors found. Create your first vendor request!
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}

function MetricCard({
  title,
  value,
  loading,
  color,
}: {
  title: string;
  value: number | string;
  loading: boolean;
  color: string;
}) {
  const colorClasses: Record<string, string> = {
    blue: "bg-blue-50 text-blue-600",
    green: "bg-green-50 text-green-600",
    yellow: "bg-yellow-50 text-yellow-600",
    red: "bg-red-50 text-red-600",
    purple: "bg-purple-50 text-purple-600",
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h3 className="text-sm font-medium text-gray-600 mb-2">{title}</h3>
      {loading ? (
        <div className="h-8 bg-gray-200 rounded animate-pulse" />
      ) : (
        <p className="text-3xl font-bold text-gray-900">{value}</p>
      )}
    </div>
  );
}

function StatusBadge({ status }: { status: string }) {
  const statusConfig: Record<
    string,
    { color: string; label: string }
  > = {
    requested: { color: "bg-gray-100 text-gray-800", label: "Requested" },
    invitation_sent: {
      color: "bg-blue-100 text-blue-800",
      label: "Invitation Sent",
    },
    waiting_for_vendor_response: {
      color: "bg-yellow-100 text-yellow-800",
      label: "Waiting Response",
    },
    waiting_for_missing_data: {
      color: "bg-orange-100 text-orange-800",
      label: "Missing Data",
    },
    waiting_for_validation: {
      color: "bg-purple-100 text-purple-800",
      label: "Pending Review",
    },
    validated: { color: "bg-green-100 text-green-800", label: "Validated" },
    denied: { color: "bg-red-100 text-red-800", label: "Denied" },
    deleted: { color: "bg-gray-100 text-gray-500", label: "Deleted" },
  };

  const config = statusConfig[status] || statusConfig.requested;

  return (
    <span
      className={`px-3 py-1 text-xs font-semibold rounded-full ${config.color}`}
    >
      {config.label}
    </span>
  );
}

