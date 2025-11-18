"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  Monitor,
  Server,
  Database,
  Cloud,
  ArrowDown,
  ArrowUp,
  ArrowRight,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface Tier {
  name: string;
  description: string;
  technologies: string[];
  icon: React.ComponentType<{ className?: string }>;
  gradient: string;
}

const tiers: Tier[] = [
  {
    name: "Presentation Tier",
    description: "Modern, responsive user interface",
    technologies: ["Next.js 14", "TypeScript", "Tailwind CSS", "shadcn/ui"],
    icon: Monitor,
    gradient: "card-gradient-blue",
  },
  {
    name: "Application Tier",
    description: "Multi-agent orchestration engine",
    technologies: [
      "FastAPI",
      "Python 3.11",
      "AGNO AgentOS",
      "8 Specialized Agents",
    ],
    icon: Server,
    gradient: "card-gradient-purple",
  },
  {
    name: "Infrastructure Tier",
    description: "Azure cloud services and storage",
    technologies: [
      "Azure Cosmos DB",
      "Azure OpenAI",
      "Document Intelligence",
      "Blob Storage",
      "Application Insights",
    ],
    icon: Cloud,
    gradient: "card-gradient-green",
  },
];

const azureServices = [
  { name: "Cosmos DB", description: "Agent memories & vendor data" },
  { name: "OpenAI", description: "LLM for follow-ups" },
  { name: "Document Intelligence", description: "PDF parsing & extraction" },
  { name: "Blob Storage", description: "Secure document storage" },
  { name: "Application Insights", description: "Monitoring & analytics" },
];

export function ArchitectureOverview() {
  return (
    <div className="w-full py-12">
      <div className="text-center mb-16">
        <h2 className="text-4xl md:text-5xl font-extrabold gradient-text mb-6 drop-shadow-sm">
          System Architecture
        </h2>
        <p className="text-xl md:text-2xl text-gray-700 max-w-3xl mx-auto font-medium">
          Three-tier architecture leveraging Azure cloud services for scalable,
          intelligent vendor onboarding
        </p>
      </div>

      {/* Three-tier visualization */}
      <div className="space-y-8">
        {tiers.map((tier, index) => {
          const Icon = tier.icon;
          const isLast = index === tiers.length - 1;
          return (
            <div key={tier.name}>
              <Card
                className={cn(
                  "card-hover border-2 shadow-2xl hover:shadow-3xl transition-all duration-300 hover:scale-[1.02] bg-white/95 backdrop-blur-sm",
                  tier.gradient
                )}
              >
                <CardHeader>
                  <div className="flex items-center gap-4">
                    <div className="p-4 rounded-lg bg-gradient-to-br from-brand-500 to-brand-600 shadow-lg">
                      <Icon className="h-8 w-8 text-white" />
                    </div>
                    <div className="flex-1">
                      <CardTitle className="text-2xl font-extrabold mb-2 text-gray-900">
                        {tier.name}
                      </CardTitle>
                      <p className="text-gray-800 font-medium">{tier.description}</p>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="flex flex-wrap gap-2">
                    {tier.technologies.map((tech) => (
                      <Badge
                        key={tech}
                        variant="secondary"
                        className="text-sm px-3 py-1 bg-gray-100 text-gray-800 border-2 border-gray-300 font-semibold"
                      >
                        {tech}
                      </Badge>
                    ))}
                  </div>
                </CardContent>
              </Card>
              {!isLast && (
                <div className="flex justify-center my-4">
                  <ArrowDown className="h-8 w-8 text-gray-400 animate-bounce" />
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Azure Services Detail */}
      <div className="mt-16">
        <h3 className="text-3xl font-extrabold text-center mb-8 gradient-text drop-shadow-sm">
          Azure Services Integration
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-6">
          {azureServices.map((service) => (
            <Card
              key={service.name}
              className="card-hover border-2 shadow-xl hover:shadow-2xl transition-all duration-300 hover:scale-105 bg-white/95 backdrop-blur-sm text-center"
            >
              <CardContent className="pt-6 pb-6">
                <div className="p-3 rounded-full bg-gradient-to-br from-brand-500 to-brand-600 w-fit mx-auto mb-3 shadow-lg">
                  <Database className="h-6 w-6 text-white" />
                </div>
                <h4 className="font-bold text-gray-900 mb-2 text-base">
                  {service.name}
                </h4>
                <p className="text-xs text-gray-700 font-medium">{service.description}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>

      {/* Data Flow Visualization */}
      <div className="mt-16">
        <Card className="border-2 shadow-2xl bg-white/95 backdrop-blur-sm">
          <CardHeader>
            <CardTitle className="text-2xl font-extrabold text-center text-gray-900">
              Data Flow
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col md:flex-row items-center justify-center gap-4 text-sm">
              <div className="flex items-center gap-2 px-5 py-3 bg-gradient-to-r from-blue-100 to-blue-200 rounded-lg border-2 border-blue-300 shadow-md">
                <Monitor className="h-5 w-5 text-blue-700" />
                <span className="font-bold text-gray-900">User Action</span>
              </div>
              <ArrowRight className="h-6 w-6 text-gray-500" />
              <div className="flex items-center gap-2 px-5 py-3 bg-gradient-to-r from-purple-100 to-purple-200 rounded-lg border-2 border-purple-300 shadow-md">
                <Server className="h-5 w-5 text-purple-700" />
                <span className="font-bold text-gray-900">Agent Processing</span>
              </div>
              <ArrowRight className="h-6 w-6 text-gray-500" />
              <div className="flex items-center gap-2 px-5 py-3 bg-gradient-to-r from-green-100 to-green-200 rounded-lg border-2 border-green-300 shadow-md">
                <Database className="h-5 w-5 text-green-700" />
                <span className="font-bold text-gray-900">Azure Storage</span>
              </div>
              <ArrowRight className="h-6 w-6 text-gray-500" />
              <div className="flex items-center gap-2 px-5 py-3 bg-gradient-to-r from-blue-100 to-blue-200 rounded-lg border-2 border-blue-300 shadow-md">
                <Monitor className="h-5 w-5 text-blue-700" />
                <span className="font-bold text-gray-900">Real-time Update</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

