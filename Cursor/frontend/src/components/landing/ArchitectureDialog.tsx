"use client";

import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { VisualArchitectureDiagram } from "./VisualArchitectureDiagram";
import { ExternalLink, BookOpen } from "lucide-react";

interface ArchitectureDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function ArchitectureDialog({ open, onOpenChange }: ArchitectureDialogProps) {
  const apiDocsUrl = process.env.NEXT_PUBLIC_API_BASE_URL 
    ? `${process.env.NEXT_PUBLIC_API_BASE_URL}/docs#/`
    : `${process.env.NEXT_PUBLIC_API_BASE_URL}/docs#/`;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-7xl max-h-[95vh] overflow-hidden flex flex-col">
        <DialogHeader>
          <DialogTitle className="text-2xl font-bold gradient-text flex items-center gap-2">
            <BookOpen className="h-6 w-6 text-brand-600" />
            System Architecture & API Documentation
          </DialogTitle>
          <DialogDescription className="text-base text-gray-600 mt-2">
            High-level overview of the Intelligent Vendor Onboarding Platform architecture,
            showing the flow from frontend through API layers, multi-agent system, services,
            and Azure cloud infrastructure.
          </DialogDescription>
        </DialogHeader>

        <div className="mt-4 flex-1 flex flex-col min-h-0">
          {/* Architecture Diagram */}
          <div className="w-full flex-1 min-h-0 mb-4">
            <VisualArchitectureDiagram />
          </div>

          {/* API Documentation Link */}
          <div className="flex flex-col sm:flex-row gap-3 items-center justify-between p-4 bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg border-2 border-blue-200 flex-shrink-0">
            <div className="flex-1">
              <h3 className="font-semibold text-gray-900 mb-1">Explore API Endpoints</h3>
              <p className="text-sm text-gray-600">
                View interactive API documentation with request/response examples, schemas, and test capabilities.
              </p>
            </div>
            <Button
              asChild
              className="bg-gradient-to-r from-brand-600 to-purple-600 hover:from-brand-700 hover:to-purple-700 text-white font-semibold"
            >
              <a
                href={apiDocsUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center gap-2"
              >
                <ExternalLink className="h-4 w-4" />
                Open API Docs
              </a>
            </Button>
          </div>

          {/* Architecture Layers Description */}
          <div className="grid md:grid-cols-2 gap-4 mt-4 flex-shrink-0 overflow-y-auto max-h-48">
            <div className="p-4 bg-blue-50 rounded-lg border border-blue-200">
              <h4 className="font-semibold text-blue-900 mb-2">Frontend & API Layer</h4>
              <p className="text-sm text-blue-800">
                Next.js 14 frontend with TypeScript connects to FastAPI backend through RESTful endpoints.
                All API routes are organized by domain (Auth, Procurement, Vendor, etc.).
              </p>
            </div>
            <div className="p-4 bg-pink-50 rounded-lg border border-pink-200">
              <h4 className="font-semibold text-pink-900 mb-2">Multi-Agent System</h4>
              <p className="text-sm text-pink-800">
                AGNO AgentOS orchestrates 8 specialized agents, each handling specific tasks
                (document parsing, validation, communication, insights) with intelligent coordination.
              </p>
            </div>
            <div className="p-4 bg-green-50 rounded-lg border border-green-200">
              <h4 className="font-semibold text-green-900 mb-2">Service Layer</h4>
              <p className="text-sm text-green-800">
                Backend services abstract Azure integrations, providing clean interfaces for
                database operations, file storage, AI processing, and email delivery.
              </p>
            </div>
            <div className="p-4 bg-yellow-50 rounded-lg border border-yellow-200">
              <h4 className="font-semibold text-yellow-900 mb-2">Azure Cloud Services</h4>
              <p className="text-sm text-yellow-800">
                Scalable cloud infrastructure: Cosmos DB for data, Blob Storage for files,
                Document Intelligence for PDF analysis, OpenAI for LLM capabilities, and SMTP for emails.
              </p>
            </div>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}

