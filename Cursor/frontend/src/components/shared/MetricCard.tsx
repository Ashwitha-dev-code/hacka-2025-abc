"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

interface MetricCardProps {
  title: string;
  value: number | string;
  loading?: boolean;
  icon?: LucideIcon;
  gradient?: "blue" | "green" | "purple" | "orange" | "red";
  trend?: {
    value: number;
    isPositive: boolean;
  };
  description?: string;
  className?: string;
}

const gradientClasses = {
  blue: "card-gradient-blue",
  green: "card-gradient-green",
  purple: "card-gradient-purple",
  orange: "card-gradient-orange",
  red: "card-gradient-red",
};

const iconGradients = {
  blue: "bg-gradient-to-br from-blue-500 to-blue-600",
  green: "bg-gradient-to-br from-green-500 to-green-600",
  purple: "bg-gradient-to-br from-purple-500 to-purple-600",
  orange: "bg-gradient-to-br from-orange-500 to-orange-600",
  red: "bg-gradient-to-br from-red-500 to-red-600",
};

export function MetricCard({
  title,
  value,
  loading = false,
  icon: Icon,
  gradient = "blue",
  trend,
  description,
  className,
}: MetricCardProps) {
  return (
    <Card
      className={cn(
        "card-hover border-2 overflow-hidden relative",
        gradientClasses[gradient],
        className
      )}
    >
      {/* Decorative gradient overlay */}
      <div
        className={cn(
          "absolute top-0 right-0 w-32 h-32 rounded-full blur-3xl opacity-20",
          iconGradients[gradient]
        )}
      />

      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 relative z-10">
        <CardTitle className="text-sm font-medium text-gray-700">
          {title}
        </CardTitle>
        {Icon && (
          <div
            className={cn(
              "p-2 rounded-lg shadow-md",
              iconGradients[gradient],
              "text-white"
            )}
          >
            <Icon className="h-5 w-5" />
          </div>
        )}
      </CardHeader>
      <CardContent className="relative z-10">
        {loading ? (
          <Skeleton className="h-10 w-24 mb-2" />
        ) : (
          <>
            <div className="flex items-baseline gap-2">
              <p className="text-3xl font-bold text-gray-900">{value}</p>
              {trend && (
                <span
                  className={cn(
                    "text-sm font-semibold",
                    trend.isPositive
                      ? "text-green-600"
                      : "text-red-600"
                  )}
                >
                  {trend.isPositive ? "↑" : "↓"} {Math.abs(trend.value)}%
                </span>
              )}
            </div>
            {description && (
              <p className="text-xs text-gray-600 mt-1">{description}</p>
            )}
          </>
        )}
      </CardContent>
    </Card>
  );
}

