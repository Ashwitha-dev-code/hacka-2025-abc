"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  CheckCircle2,
  XCircle,
  Sparkles,
  Zap,
  Shield,
  Clock,
  Database,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface Differentiator {
  feature: string;
  traditional: string;
  multiAgent: string;
  icon: React.ComponentType<{ className?: string }>;
  benefit: string;
}

const differentiators: Differentiator[] = [
  {
    feature: "AI Architecture",
    traditional: "Single AI model handling all tasks",
    multiAgent: "8 specialized agents with unique expertise",
    icon: Sparkles,
    benefit: "Better accuracy and specialized handling",
  },
  {
    feature: "Workflow Management",
    traditional: "Manual coordination and routing",
    multiAgent: "Automated orchestration by OrchestratorAgent",
    icon: Zap,
    benefit: "Zero manual intervention required",
  },
  {
    feature: "AI Safety",
    traditional: "Unconstrained AI outputs",
    multiAgent: "LLM guardrails with confidence thresholds",
    icon: Shield,
    benefit: "Prevents hallucinations and errors",
  },
  {
    feature: "Processing Speed",
    traditional: "Batch processing with delays",
    multiAgent: "Real-time validation and instant feedback",
    icon: Clock,
    benefit: "90% faster onboarding times",
  },
  {
    feature: "Context & Memory",
    traditional: "Stateless, no learning from history",
    multiAgent: "Memory-enabled agents with session summaries",
    icon: Database,
    benefit: "Improves over time with vendor patterns",
  },
];

export function Differentiators() {
  return (
    <div className="w-full py-12">
      <div className="text-center mb-16">
        <h2 className="text-4xl md:text-5xl font-extrabold gradient-text mb-6 drop-shadow-sm">
          What Makes Us Different
        </h2>
        <p className="text-xl md:text-2xl text-gray-700 max-w-3xl mx-auto font-medium">
          Compare our multi-agent system with traditional vendor onboarding
          solutions
        </p>
      </div>

      <div className="space-y-6">
        {differentiators.map((diff, index) => {
          const Icon = diff.icon;
          return (
            <Card
              key={index}
              className="card-hover border-2 shadow-xl hover:shadow-2xl transition-all duration-300 bg-white/95 backdrop-blur-sm"
            >
              <CardHeader>
                <div className="flex items-center gap-3 mb-4">
                  <div className="p-3 rounded-lg bg-gradient-to-br from-brand-500 to-secondary shadow-lg">
                    <Icon className="h-6 w-6 text-white" />
                  </div>
                  <CardTitle className="text-xl font-extrabold text-gray-900">
                    {diff.feature}
                  </CardTitle>
                </div>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-6">
                  {/* Traditional */}
                  <div className="space-y-3 p-4 bg-red-50/50 rounded-lg border border-red-100">
                    <div className="flex items-center gap-2">
                      <XCircle className="h-5 w-5 text-red-600" />
                      <h4 className="font-bold text-gray-900">
                        Traditional Systems
                      </h4>
                    </div>
                    <p className="text-sm text-gray-800 pl-7 font-medium">
                      {diff.traditional}
                    </p>
                  </div>

                  {/* Multi-Agent */}
                  <div className="space-y-3 p-4 bg-green-50/50 rounded-lg border border-green-100">
                    <div className="flex items-center gap-2">
                      <CheckCircle2 className="h-5 w-5 text-green-600" />
                      <h4 className="font-bold text-gray-900">
                        Our Multi-Agent System
                      </h4>
                    </div>
                    <p className="text-sm text-gray-900 pl-7 font-bold">
                      {diff.multiAgent}
                    </p>
                    <Badge
                      variant="default"
                      className="ml-7 bg-green-200 text-green-900 border-2 border-green-400 font-semibold"
                    >
                      {diff.benefit}
                    </Badge>
                  </div>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Key Stats */}
      <div className="mt-16 grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card className="card-gradient-blue border-2 shadow-xl text-center hover:shadow-2xl transition-all duration-300 hover:scale-105 bg-white/90 backdrop-blur-sm">
          <CardContent className="pt-8 pb-8">
            <div className="text-5xl font-extrabold bg-gradient-to-r from-blue-600 to-blue-800 bg-clip-text text-transparent mb-3">
              8
            </div>
            <p className="text-base text-gray-800 font-bold">
              Specialized AI Agents
            </p>
            <p className="text-xs text-gray-600 mt-1">Working in harmony</p>
          </CardContent>
        </Card>
        <Card className="card-gradient-green border-2 shadow-xl text-center hover:shadow-2xl transition-all duration-300 hover:scale-105 bg-white/90 backdrop-blur-sm">
          <CardContent className="pt-8 pb-8">
            <div className="text-5xl font-extrabold bg-gradient-to-r from-green-600 to-green-800 bg-clip-text text-transparent mb-3">
              90%+
            </div>
            <p className="text-base text-gray-800 font-bold">
              Validation Accuracy
            </p>
            <p className="text-xs text-gray-600 mt-1">AI-powered precision</p>
          </CardContent>
        </Card>
        <Card className="card-gradient-purple border-2 shadow-xl text-center hover:shadow-2xl transition-all duration-300 hover:scale-105 bg-white/90 backdrop-blur-sm">
          <CardContent className="pt-8 pb-8">
            <div className="text-5xl font-extrabold bg-gradient-to-r from-purple-600 to-purple-800 bg-clip-text text-transparent mb-3">
              3x
            </div>
            <p className="text-base text-gray-800 font-bold">
              Faster Processing
            </p>
            <p className="text-xs text-gray-600 mt-1">Real-time validation</p>
          </CardContent>
        </Card>
        <Card className="card-gradient-orange border-2 shadow-xl text-center hover:shadow-2xl transition-all duration-300 hover:scale-105 bg-white/90 backdrop-blur-sm">
          <CardContent className="pt-8 pb-8">
            <div className="text-5xl font-extrabold bg-gradient-to-r from-orange-600 to-orange-800 bg-clip-text text-transparent mb-3">
              100%
            </div>
            <p className="text-base text-gray-800 font-bold">
              Automated Workflow
            </p>
            <p className="text-xs text-gray-600 mt-1">Zero manual steps</p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

