"use client";

import { ReactNode } from "react";
import { Button } from "@/components/ui/button";
import { Package } from "lucide-react";

interface EmptyStateProps {
  icon?: ReactNode;
  title: string;
  description: string;
  action?: {
    label: string;
    onClick: () => void;
  };
}

export default function EmptyState({
  icon,
  title,
  description,
  action,
}: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-16 px-4 animate-fade-in">
      {/* Icon */}
      <div className="w-24 h-24 rounded-full bg-gradient-to-br from-gray-100 to-gray-200 flex items-center justify-center mb-6 animate-float">
        {icon || <Package className="w-12 h-12 text-gray-400" />}
      </div>

      {/* Title */}
      <h3 className="text-2xl font-bold text-gray-900 mb-3">{title}</h3>

      {/* Description */}
      <p className="text-gray-600 text-center max-w-md mb-8">{description}</p>

      {/* Action */}
      {action && (
        <Button
          onClick={action.onClick}
          className="btn-gradient text-white shadow-lg hover:shadow-xl transition-all"
        >
          {action.label}
        </Button>
      )}
    </div>
  );
}

