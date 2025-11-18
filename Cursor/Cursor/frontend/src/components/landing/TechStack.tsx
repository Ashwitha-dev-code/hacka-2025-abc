"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  Code,
  Server,
  Brain,
  Database,
  HardDrive,
  BarChart3,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface TechCategory {
  name: string;
  icon: React.ComponentType<{ className?: string }>;
  technologies: { name: string; description: string }[];
  gradient: string;
}

const techCategories: TechCategory[] = [
  {
    name: "Frontend",
    icon: Code,
    technologies: [
      { name: "Next.js 14", description: "React framework with App Router" },
      { name: "TypeScript", description: "Type-safe JavaScript" },
      { name: "Tailwind CSS", description: "Utility-first styling" },
      { name: "shadcn/ui", description: "Beautiful component library" },
    ],
    gradient: "card-gradient-blue",
  },
  {
    name: "Backend",
    icon: Server,
    technologies: [
      { name: "FastAPI", description: "High-performance Python framework" },
      { name: "Python 3.11", description: "Modern Python runtime" },
      { name: "AGNO AgentOS", description: "Multi-agent orchestration" },
      { name: "Pydantic", description: "Data validation" },
    ],
    gradient: "card-gradient-purple",
  },
  {
    name: "AI/ML",
    icon: Brain,
    technologies: [
      { name: "Azure OpenAI", description: "GPT-4o for LLM tasks" },
      {
        name: "Document Intelligence",
        description: "PDF parsing & extraction",
      },
      { name: "LLM Guardrails", description: "Safety & validation" },
    ],
    gradient: "card-gradient-orange",
  },
  {
    name: "Database",
    icon: Database,
    technologies: [
      { name: "Azure Cosmos DB", description: "NoSQL with MongoDB API" },
      { name: "TTL Support", description: "Auto-expiring OTPs" },
      { name: "Global Distribution", description: "Low-latency worldwide" },
    ],
    gradient: "card-gradient-green",
  },
  {
    name: "Storage",
    icon: HardDrive,
    technologies: [
      { name: "Azure Blob Storage", description: "Document storage" },
      { name: "SAS Tokens", description: "Secure temporary access" },
      { name: "Geo-redundant", description: "High availability" },
    ],
    gradient: "card-gradient-red",
  },
  {
    name: "Monitoring",
    icon: BarChart3,
    technologies: [
      {
        name: "Application Insights",
        description: "Performance monitoring",
      },
      { name: "OpenTelemetry", description: "Distributed tracing" },
      { name: "Prometheus", description: "Metrics collection" },
    ],
    gradient: "card-gradient-purple",
  },
];

export function TechStack() {
  return (
    <div className="w-full py-12">
      <div className="text-center mb-16">
        <h2 className="text-4xl md:text-5xl font-extrabold gradient-text mb-6 drop-shadow-sm">
          Technology Stack
        </h2>
        <p className="text-xl md:text-2xl text-gray-700 max-w-3xl mx-auto font-medium">
          Built with modern, enterprise-grade technologies for reliability and
          scalability
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {techCategories.map((category) => {
          const Icon = category.icon;
          return (
            <Card
              key={category.name}
              className={cn(
                "card-hover border-2 shadow-xl hover:shadow-2xl transition-all duration-300 hover:scale-105 bg-white/95 backdrop-blur-sm",
                category.gradient
              )}
            >
              <CardHeader>
                <div className="flex items-center gap-3 mb-4">
                  <div className="p-3 rounded-lg bg-gradient-to-br from-brand-500 to-brand-600 shadow-lg">
                    <Icon className="h-6 w-6 text-white" />
                  </div>
                  <CardTitle className="text-xl font-extrabold text-gray-900">
                    {category.name}
                  </CardTitle>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {category.technologies.map((tech) => (
                    <div
                      key={tech.name}
                      className="p-3 bg-gray-50 rounded-lg border-2 border-gray-200 hover:border-brand-300 transition-colors"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div className="flex-1">
                          <h4 className="font-bold text-sm text-gray-900 mb-1">
                            {tech.name}
                          </h4>
                          <p className="text-xs text-gray-700 font-medium">
                            {tech.description}
                          </p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>
    </div>
  );
}

