"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import { Vendor, DashboardMetrics, VendorStatus } from "@/types/vendor";
import Link from "next/link";
import VendorRow from "@/components/procurement/VendorRow";
import PaginationControls from "@/components/procurement/PaginationControls";
import { useToast } from "@/hooks/use-toast";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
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
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { MetricCard } from "@/components/shared/MetricCard";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Users,
  Clock,
  CheckCircle2,
  AlertCircle,
  FileText,
  Search,
  Filter,
  Download,
  Plus,
  Loader2,
} from "lucide-react";

export default function ProcurementDashboard() {
  const router = useRouter();
  const { toast } = useToast();
  const [isCheckingAuth, setIsCheckingAuth] = useState(true);
  
  // Pagination state
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);

  // Filter state
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [exportingPDF, setExportingPDF] = useState(false);

  // Authentication check on mount
  useEffect(() => {
    const checkAuth = async () => {
      setIsCheckingAuth(true);
      
      // Verify authentication with backend (cookies are HttpOnly, so we can't read them client-side)
      // The API call will automatically include cookies if they exist
      try {
        const isAuth = await apiClient.checkAuthStatus();
        if (!isAuth) {
          router.push("/auth/admin/login");
          return;
        }
        
        // If authenticated, try to get user type from token if available
        // Note: HttpOnly cookies can't be read, but we can infer from API response
        // For now, rely on backend to enforce access control
      } catch (error: any) {
        // If check fails (401 or network error), redirect to admin login
        if (error.response?.status === 401 || !error.response) {
          router.push("/auth/admin/login");
          return;
        }
        // For other errors, still redirect to be safe
        router.push("/auth/admin/login");
        return;
      }

      setIsCheckingAuth(false);
    };

    checkAuth();
  }, [router]);

  // Metrics query - disabled while checking auth
  const { data: metrics, isLoading: metricsLoading } = useQuery<DashboardMetrics>({
    queryKey: ["dashboard-metrics"],
    queryFn: () => apiClient.getDashboardMetrics(),
    refetchInterval: 30000, // Refresh every 30 seconds
    enabled: !isCheckingAuth, // Only fetch when auth check is complete
  });

  // Vendors query with pagination and filters - disabled while checking auth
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
    enabled: !isCheckingAuth, // Only fetch when auth check is complete
  });

  // Show loading state while checking authentication
  if (isCheckingAuth) {
    return (
      <div className="min-h-screen bg-gradient-hero flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="h-12 w-12 animate-spin text-brand-600 mx-auto mb-4" />
          <p className="text-gray-600">Verifying authentication...</p>
        </div>
      </div>
    );
  }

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

  const handleExportPDF = async () => {
    setExportingPDF(true);
    try {
      await apiClient.exportVendorsPDF();
      toast({
        title: "Export successful",
        description: "Vendor list PDF has been downloaded.",
      });
    } catch (err: any) {
      toast({
        title: "Export failed",
        description: err.response?.data?.detail || "Failed to export PDF. Please try again.",
        variant: "destructive",
      });
    } finally {
      setExportingPDF(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-hero">
      {/* Header with gradient */}
      <header className="bg-gradient-to-r from-white via-blue-50 to-indigo-50 border-b border-blue-200/50 sticky top-0 z-10 shadow-lg backdrop-blur-sm">
        <div className="container mx-auto px-4 py-6 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold gradient-text mb-1">
              Admin Dashboard
            </h1>
            <p className="text-sm text-gray-600">
              Admin-only dashboard for managing vendor onboarding
            </p>
          </div>
          <div className="flex gap-3">
            <Button
              onClick={handleExportPDF}
              disabled={exportingPDF}
              variant="outline"
              className="border-2 hover:bg-blue-50 transition-all"
            >
              <Download className="h-4 w-4 mr-2" />
              {exportingPDF ? "Exporting..." : "Export PDF"}
            </Button>
            <Link href="/procurement/request-vendor">
              <Button className="btn-gradient shadow-lg hover:shadow-xl">
                <Plus className="h-4 w-4 mr-2" />
                Request New Vendor
              </Button>
            </Link>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Metrics Cards with gradients */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6 mb-8">
          <MetricCard
            title="Total Vendors"
            value={metrics?.total_vendors || 0}
            loading={metricsLoading}
            gradient="blue"
            icon={Users}
            description="All registered vendors"
          />
          <MetricCard
            title="Pending Validation"
            value={metrics?.pending_validation || 0}
            loading={metricsLoading}
            gradient="orange"
            icon={AlertCircle}
            description="Awaiting review"
          />
          <MetricCard
            title="Validated"
            value={metrics?.validated_vendors || 0}
            loading={metricsLoading}
            gradient="green"
            icon={CheckCircle2}
            description="Approved vendors"
          />
          <MetricCard
            title="Avg. Onboarding Time"
            value={`${metrics?.avg_onboarding_time_hours.toFixed(1) || 0}h`}
            loading={metricsLoading}
            gradient="purple"
            icon={Clock}
            description="Average processing time"
          />
          <MetricCard
            title="Pending Follow-ups"
            value={metrics?.pending_followups || 0}
            loading={metricsLoading}
            gradient="red"
            icon={FileText}
            description="Requires attention"
          />
        </div>

        {/* Search and Filters with gradient card */}
        <Card className="mb-6 border-2 shadow-xl bg-gradient-card">
          <CardHeader className="pb-4">
            <div className="flex items-center gap-2">
              <Filter className="h-5 w-5 text-brand-600" />
              <CardTitle className="text-xl font-semibold">Search & Filters</CardTitle>
            </div>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {/* Search */}
              <div className="space-y-2">
                <Label htmlFor="search" className="text-sm font-medium flex items-center gap-2">
                  <Search className="h-4 w-4" />
                  Search
                </Label>
                <Input
                  id="search"
                  type="text"
                  placeholder="Search by name or email..."
                  value={searchQuery}
                  onChange={handleSearch}
                  className="border-2 focus:border-brand-500 focus:ring-brand-500 transition-all"
                />
              </div>

              {/* Status Filter */}
              <div className="space-y-2">
                <Label htmlFor="status" className="text-sm font-medium flex items-center gap-2">
                  <Filter className="h-4 w-4" />
                  Status
                </Label>
                <Select value={statusFilter || undefined} onValueChange={(value) => {
                  setStatusFilter(value || "");
                  setCurrentPage(1);
                }}>
                  <SelectTrigger className="border-2 focus:border-brand-500">
                    <SelectValue placeholder="All Statuses" />
                  </SelectTrigger>
                  <SelectContent>
                    {statusOptions.map((status) => (
                      <SelectItem key={status} value={status}>
                        {status.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Category Filter */}
              <div className="space-y-2">
                <Label htmlFor="category" className="text-sm font-medium">
                  Category
                </Label>
                <Input
                  id="category"
                  type="text"
                  placeholder="Filter by category..."
                  value={categoryFilter}
                  onChange={handleCategoryFilter}
                  className="border-2 focus:border-brand-500 focus:ring-brand-500 transition-all"
                />
              </div>
            </div>

            {/* Active Filters */}
            {(searchQuery || statusFilter || categoryFilter) && (
              <div className="mt-6 pt-4 border-t border-gray-200">
                <div className="flex items-center flex-wrap gap-2">
                  <span className="text-sm font-medium text-gray-700">Active filters:</span>
                  {searchQuery && (
                    <Badge variant="info" className="px-3 py-1">
                      Search: {searchQuery}
                    </Badge>
                  )}
                  {statusFilter && (
                    <Badge variant="secondary" className="px-3 py-1">
                      Status: {statusFilter.replace(/_/g, " ")}
                    </Badge>
                  )}
                  {categoryFilter && (
                    <Badge variant="default" className="px-3 py-1 bg-green-100 text-green-800 border-green-200">
                      Category: {categoryFilter}
                    </Badge>
                  )}
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => {
                      setSearchQuery("");
                      setStatusFilter("");
                      setCategoryFilter("");
                      setCurrentPage(1);
                    }}
                    className="text-red-600 hover:text-red-900 hover:bg-red-50"
                  >
                    Clear All
                  </Button>
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Vendor List with shadcn Table */}
        <Card className="border-2 shadow-xl bg-gradient-card overflow-hidden">
          <CardHeader className="bg-gradient-to-r from-white to-gray-50 border-b-2">
            <div className="flex justify-between items-center">
              <CardTitle className="text-2xl font-bold gradient-text">
                All Vendors
              </CardTitle>
              <Badge variant="outline" className="text-sm font-medium">
                Page {currentPage} of {totalPages}
              </Badge>
            </div>
          </CardHeader>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow className="bg-gradient-to-r from-gray-50 to-gray-100 hover:bg-gray-100">
                    <TableHead className="font-semibold text-gray-700">Vendor Name</TableHead>
                    <TableHead className="font-semibold text-gray-700">Email</TableHead>
                    <TableHead className="font-semibold text-gray-700">Status</TableHead>
                    <TableHead className="font-semibold text-gray-700">Progress</TableHead>
                    <TableHead className="font-semibold text-gray-700">Created</TableHead>
                    <TableHead className="font-semibold text-gray-700">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {vendorsLoading ? (
                    <TableRow>
                      <TableCell colSpan={6} className="h-64">
                        <div className="flex items-center justify-center gap-3">
                          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand-600"></div>
                          <span className="text-gray-600">Loading vendors...</span>
                        </div>
                      </TableCell>
                    </TableRow>
                  ) : vendors && vendors.length > 0 ? (
                    vendors.map((vendor) => (
                      <VendorRow key={vendor.id} vendor={vendor} />
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={6} className="h-64 text-center">
                        <div className="flex flex-col items-center justify-center gap-4">
                          <Users className="h-12 w-12 text-gray-400" />
                          <div className="text-gray-500">
                            {searchQuery || statusFilter || categoryFilter ? (
                              <>
                                <p className="text-lg font-medium mb-2">
                                  No vendors found matching your filters
                                </p>
                                <Button
                                  variant="outline"
                                  onClick={() => {
                                    setSearchQuery("");
                                    setStatusFilter("");
                                    setCategoryFilter("");
                                    setCurrentPage(1);
                                  }}
                                  className="mt-2"
                                >
                                  Clear filters
                                </Button>
                              </>
                            ) : (
                              <>
                                <p className="text-lg font-medium mb-2">
                                  No vendors found
                                </p>
                                <p className="text-sm mb-4">
                                  Create your first vendor request to get started!
                                </p>
                                <Link href="/procurement/request-vendor">
                                  <Button className="btn-gradient">
                                    <Plus className="h-4 w-4 mr-2" />
                                    Request New Vendor
                                  </Button>
                                </Link>
                              </>
                            )}
                          </div>
                        </div>
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </div>

            {/* Pagination */}
            {vendors && vendors.length > 0 && (
              <div className="border-t-2 bg-gradient-to-r from-gray-50 to-white p-4">
                <PaginationControls
                  currentPage={currentPage}
                  totalPages={totalPages}
                  pageSize={pageSize}
                  totalItems={metrics?.total_vendors || totalVendors}
                  onPageChange={handlePageChange}
                  onPageSizeChange={handlePageSizeChange}
                />
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
