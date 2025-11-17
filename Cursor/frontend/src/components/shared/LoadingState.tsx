"use client";

import { Loader2 } from "lucide-react";

interface LoadingStateProps {
  message?: string;
  size?: "sm" | "md" | "lg";
}

export default function LoadingState({
  message = "Loading...",
  size = "md",
}: LoadingStateProps) {
  const sizeClasses = {
    sm: "w-6 h-6",
    md: "w-10 h-10",
    lg: "w-16 h-16",
  };

  const textSizeClasses = {
    sm: "text-sm",
    md: "text-base",
    lg: "text-lg",
  };

  return (
    <div className="flex flex-col items-center justify-center py-12">
      <div className="relative">
        <div className={`${sizeClasses[size]} rounded-full bg-gradient-to-r from-brand-500 to-secondary-500 animate-spin`}>
          <div className="w-full h-full rounded-full border-4 border-t-transparent border-white"></div>
        </div>
        <div className="absolute inset-0 rounded-full bg-gradient-to-r from-brand-500 to-secondary-500 opacity-30 blur-lg animate-pulse"></div>
      </div>
      <p className={`mt-4 text-gray-600 font-medium ${textSizeClasses[size]} animate-pulse`}>
        {message}
      </p>
    </div>
  );
}

