"use client";

import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { Upload, File, X, CheckCircle } from "lucide-react";
import { Button } from "@/components/ui/button";

interface DragDropZoneProps {
  onFileSelect: (file: File) => void;
  currentFile?: File | null;
  accept?: Record<string, string[]>;
  maxSize?: number;
  label?: string;
  description?: string;
  helpText?: string;
}

// Default accepted file types: PDF, Word documents, and Images
const DEFAULT_ACCEPT = {
  "application/pdf": [".pdf"],
  "application/msword": [".doc"],
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
  "image/jpeg": [".jpg", ".jpeg"],
  "image/png": [".png"],
};

export default function DragDropZone({
  onFileSelect,
  currentFile,
  accept = DEFAULT_ACCEPT,
  maxSize = 10 * 1024 * 1024, // 10MB default (increased for images)
  label = "Upload Document",
  description = "Drag and drop or click to browse",
  helpText,
}: DragDropZoneProps) {
  const [uploadError, setUploadError] = useState<string | null>(null);

  const onDrop = useCallback(
    (acceptedFiles: File[], rejectedFiles: any[]) => {
      setUploadError(null);

      if (rejectedFiles.length > 0) {
        const error = rejectedFiles[0].errors[0];
        if (error.code === "file-too-large") {
          setUploadError(`File too large. Maximum size is ${(maxSize / 1024 / 1024).toFixed(0)}MB`);
        } else if (error.code === "file-invalid-type") {
          setUploadError("Invalid file type. Accepted formats: PDF, Word (.doc, .docx), Images (.jpg, .jpeg, .png)");
        } else {
          setUploadError(error.message);
        }
        return;
      }

      if (acceptedFiles.length > 0) {
        onFileSelect(acceptedFiles[0]);
      }
    },
    [onFileSelect, maxSize]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept,
    maxSize,
    multiple: false,
  });

  const handleRemove = () => {
    onFileSelect(null as any);
    setUploadError(null);
  };

  return (
    <div className="w-full">
      <label className="block text-sm font-semibold text-gray-700 mb-3">
        {label}
      </label>

      {!currentFile ? (
        <div
          {...getRootProps()}
          className={`
            relative border-2 border-dashed rounded-xl p-12
            transition-all duration-300 ease-out cursor-pointer
            ${
              isDragActive
                ? "border-brand-500 bg-brand-50 scale-105"
                : uploadError
                ? "border-error-500 bg-error-50"
                : "border-gray-300 hover:border-brand-400 hover:bg-brand-50/50"
            }
          `}
        >
          <input {...getInputProps()} />
          <div className="flex flex-col items-center justify-center text-center">
            <div
              className={`
                w-20 h-20 rounded-full flex items-center justify-center mb-4
                transition-all duration-300
                ${
                  isDragActive
                    ? "bg-gradient-to-br from-brand-500 to-secondary-500 animate-bounce-subtle"
                    : uploadError
                    ? "bg-error-100"
                    : "bg-gray-100"
                }
              `}
            >
              <Upload
                className={`w-10 h-10 ${
                  isDragActive ? "text-white" : uploadError ? "text-error-600" : "text-gray-400"
                }`}
              />
            </div>
            <p className="text-lg font-semibold text-gray-700 mb-2">
              {isDragActive ? "Drop your file here" : description}
            </p>
            {helpText && (
              <p className="text-sm text-gray-600 mb-2 px-4">
                {helpText}
              </p>
            )}
            <p className="text-sm text-gray-500 mb-4">
              <strong>Multiple file formats supported:</strong> PDF, Word (.doc, .docx), Images (.jpg, .jpeg, .png) • Max size: {(maxSize / 1024 / 1024).toFixed(0)}MB
            </p>
            <Button
              type="button"
              variant="outline"
              className="btn-gradient text-white border-none"
            >
              Browse Files
            </Button>
            {uploadError && (
              <div className="mt-4 text-sm text-error-600 font-medium animate-slide-down">
                {uploadError}
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="border-2 border-success-500 bg-success-50 rounded-xl p-6 animate-scale-in">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="w-14 h-14 rounded-lg bg-gradient-to-br from-success-500 to-success-600 flex items-center justify-center shadow-lg">
                <File className="w-7 h-7 text-white" />
              </div>
              <div>
                <div className="flex items-center space-x-2">
                  <p className="font-semibold text-gray-900">{currentFile.name}</p>
                  <CheckCircle className="w-5 h-5 text-success-600" />
                </div>
                <p className="text-sm text-gray-600">
                  {(currentFile.size / 1024 / 1024).toFixed(2)} MB
                </p>
              </div>
            </div>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={handleRemove}
              className="text-error-600 hover:text-error-700 hover:bg-error-50"
            >
              <X className="w-5 h-5" />
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}

