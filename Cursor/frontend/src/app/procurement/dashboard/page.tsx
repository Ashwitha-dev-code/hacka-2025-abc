"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import { Vendor, DashboardMetrics, VendorStatus } from "@/types/vendor";
import Link from "next/link";
import VendorRow from "@/components/procurement/VendorRow";
import PaginationControls from "@/components/procurement/PaginationControls";

export default function ProcurementDashboard() {
  // Pagination state
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);

  // Filter state
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");

  // Metrics query
  const { data: metrics, isLoading: metricsLoading } = useQuery<DashboardMetrics>({
    queryKey: ["dashboard-metrics"],
    queryFn: () => apiClient.getDashboardMetrics(),
    refetchInterval: 30000, // Refresh every 30 seconds
  });

  // Vendors query with pagination and filters
  const skip = (currentPage - 1) * pageSize;
  const { data: vendors, isLoading: vendorsLoading } = useQuery<Vendor[]>({
    queryKey: ["vendors", currentPage, pageSize, searchQuery, statusFilter, categoryFilter],
    queryFn: () =>
      apiClient.listVendors({
        skip,
        limit: pageSize,
        search: searchQuery || undefined,
        status_filter: statusFilter || undefined,
        category_filter: categoryFilter || undefined,
      }),
    placeholderData: (previousData) => previousData, // Keep previous data while fetching new page
  });

  // Calculate total pages (estimate based on page size)
  // TODO: Backend should return total count for accurate pagination
  const totalVendors = vendors?.length || 0;
  const totalPages = Math.max(1, Math.ceil((metrics?.total_vendors || totalVendors) / pageSize));

  // Handle page change
  const handlePageChange = (page: number) => {
    setCurrentPage(page);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  // Handle page size change
  const handlePageSizeChange = (size: number) => {
    setPageSize(size);
    setCurrentPage(1); // Reset to first page
  };

  // Handle search
  const handleSearch = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSearchQuery(e.target.value);
    setCurrentPage(1); // Reset to first page
  };

  // Handle status filter
  const handleStatusFilter = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setStatusFilter(e.target.value);
    setCurrentPage(1); // Reset to first page
  };

  // Handle category filter
  const handleCategoryFilter = (e: React.ChangeEvent<HTMLInputElement>) => {
    setCategoryFilter(e.target.value);
    setCurrentPage(1); // Reset to first page
  };

  const statusOptions: VendorStatus[] = [
    "requested",
    "invitation_sent",
    "waiting_for_vendor_response",
    "waiting_for_missing_data",
    "waiting_for_validation",
    "onboarding_complete",
    "validated",
    "denied",
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-10 shadow-sm">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-900">
            Procurement Dashboard
          </h1>
          <Link
            href="/procurement/request-vendor"
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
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

        {/* Search and Filters */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">
            Search & Filters
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Search */}
            <div>
              <label
                htmlFor="search"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Search
              </label>
              <input
                id="search"
                type="text"
                placeholder="Search by name or email..."
                value={searchQuery}
                onChange={handleSearch}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
              />
            </div>

            {/* Status Filter */}
            <div>
              <label
                htmlFor="status"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Status
              </label>
              <select
                id="status"
                value={statusFilter}
                onChange={handleStatusFilter}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
              >
                <option value="">All Statuses</option>
                {statusOptions.map((status) => (
                  <option key={status} value={status}>
                    {status.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}
                  </option>
                ))}
              </select>
            </div>

            {/* Category Filter */}
            <div>
              <label
                htmlFor="category"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Category
              </label>
              <input
                id="category"
                type="text"
                placeholder="Filter by category..."
                value={categoryFilter}
                onChange={handleCategoryFilter}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
              />
            </div>
          </div>

          {/* Active Filters */}
          {(searchQuery || statusFilter || categoryFilter) && (
            <div className="mt-4 pt-4 border-t border-gray-200">
              <div className="flex items-center space-x-2">
                <span className="text-sm text-gray-600">Active filters:</span>
                {searchQuery && (
                  <span className="px-3 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                    Search: {searchQuery}
                  </span>
                )}
                {statusFilter && (
                  <span className="px-3 py-1 bg-purple-100 text-purple-800 text-xs rounded-full">
                    Status: {statusFilter.replace(/_/g, " ")}
                  </span>
                )}
                {categoryFilter && (
                  <span className="px-3 py-1 bg-green-100 text-green-800 text-xs rounded-full">
                    Category: {categoryFilter}
                  </span>
                )}
                <button
                  onClick={() => {
                    setSearchQuery("");
                    setStatusFilter("");
                    setCategoryFilter("");
                    setCurrentPage(1);
                  }}
                  className="text-sm text-red-600 hover:text-red-900 font-medium"
                >
                  Clear All
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Vendor List */}
        <div className="bg-white rounded-lg shadow-md overflow-hidden">
          <div className="p-6 border-b border-gray-200">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-semibold text-gray-900">
                All Vendors
              </h2>
              <div className="text-sm text-gray-600">
                Page {currentPage} of {totalPages}
              </div>
            </div>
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
                      <div className="flex items-center justify-center">
                        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                        <span className="ml-3">Loading vendors...</span>
                      </div>
                    </td>
                  </tr>
                ) : vendors && vendors.length > 0 ? (
                  vendors.map((vendor) => (
                    <VendorRow key={vendor.id} vendor={vendor} />
                  ))
                ) : (
                  <tr>
                    <td colSpan={6} className="px-6 py-12 text-center">
                      <div className="text-gray-500">
                        {searchQuery || statusFilter || categoryFilter ? (
                          <>
                            <p className="text-lg font-medium mb-2">
                              No vendors found matching your filters
                            </p>
                            <button
                              onClick={() => {
                                setSearchQuery("");
                                setStatusFilter("");
                                setCategoryFilter("");
                                setCurrentPage(1);
                              }}
                              className="text-blue-600 hover:text-blue-900 font-medium"
                            >
                              Clear filters
                            </button>
                          </>
                        ) : (
                          <p>No vendors found. Create your first vendor request!</p>
                        )}
                      </div>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          {vendors && vendors.length > 0 && (
            <PaginationControls
              currentPage={currentPage}
              totalPages={totalPages}
              pageSize={pageSize}
              totalItems={metrics?.total_vendors || totalVendors}
              onPageChange={handlePageChange}
              onPageSizeChange={handlePageSizeChange}
            />
          )}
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
    blue: "bg-blue-50 text-blue-600 border-blue-200",
    green: "bg-green-50 text-green-600 border-green-200",
    yellow: "bg-yellow-50 text-yellow-600 border-yellow-200",
    red: "bg-red-50 text-red-600 border-red-200",
    purple: "bg-purple-50 text-purple-600 border-purple-200",
  };

  return (
    <div className={`rounded-lg shadow-md p-6 border-2 transition-all hover:shadow-lg ${colorClasses[color]}`}>
      <h3 className="text-sm font-medium text-gray-700 mb-2">{title}</h3>
      {loading ? (
        <div className="h-10 bg-gray-200 rounded animate-pulse" />
      ) : (
        <p className="text-3xl font-bold">{value}</p>
      )}
    </div>
  );
}
