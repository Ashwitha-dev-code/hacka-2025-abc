"use client";

import { useState, useRef, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { 
  ZoomIn, 
  ZoomOut, 
  RotateCcw, 
  Move,
  Database,
  Cloud,
  FileText,
  Brain,
  Mail,
  Shield,
  ShoppingCart,
  Users,
  FileCheck,
  MessageSquare,
  BarChart3,
  Settings,
  Code,
  Server,
  Zap
} from "lucide-react";
import { cn } from "@/lib/utils";

interface ServiceLogoProps {
  icon: React.ReactNode;
  name: string;
  color?: string;
}

function ServiceLogo({ icon, name, color = "text-blue-600" }: ServiceLogoProps) {
  return (
    <div className="flex flex-col items-center gap-2 p-3 bg-white rounded-lg border-2 border-gray-200 hover:border-blue-400 transition-all shadow-sm hover:shadow-md min-w-[100px]">
      <div className={cn("h-8 w-8", color)}>
        {icon}
      </div>
      <span className="text-xs font-medium text-gray-700 text-center leading-tight">
        {name}
      </span>
    </div>
  );
}

interface StageProps {
  number: number;
  title: string;
  description: string;
  services: Array<{ icon: React.ReactNode; name: string; color?: string }>;
  color: string;
  bgColor: string;
  borderColor: string;
}

function Stage({ number, title, description, services, color, bgColor, borderColor }: StageProps) {
  return (
    <div className={cn("relative p-6 rounded-xl border-2 shadow-lg", bgColor, borderColor)}>
      {/* Stage Number Badge */}
      <div className={cn("absolute -top-4 -left-4 w-12 h-12 rounded-full flex items-center justify-center text-white font-bold text-xl shadow-lg", color)}>
        {number}
      </div>
      
      <div className="mt-4">
        <h3 className="text-lg font-bold text-gray-900 mb-2">{title}</h3>
        <p className="text-sm text-gray-700 mb-4">{description}</p>
        
        {/* Services Grid */}
        <div className="grid grid-cols-2 gap-3 auto-rows-fr">
          {services.map((service, idx) => (
            <ServiceLogo
              key={idx}
              icon={service.icon}
              name={service.name}
              color={service.color}
            />
          ))}
        </div>
      </div>
    </div>
  );
}

export function VisualArchitectureDiagram() {
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const containerRef = useRef<HTMLDivElement>(null);
  const diagramRef = useRef<HTMLDivElement>(null);

  const minZoom = 0.5;
  const maxZoom = 3;
  const zoomStep = 0.1;

  const handleZoomIn = () => {
    setZoom((prev) => Math.min(prev + zoomStep, maxZoom));
  };

  const handleZoomOut = () => {
    setZoom((prev) => Math.max(prev - zoomStep, minZoom));
  };

  const handleReset = () => {
    setZoom(1);
    setPan({ x: 0, y: 0 });
  };

  // Mouse wheel zoom
  useEffect(() => {
    const handleWheel = (e: WheelEvent) => {
      if (e.ctrlKey || e.metaKey) {
        e.preventDefault();
        const delta = e.deltaY > 0 ? -zoomStep : zoomStep;
        setZoom((prev) => Math.max(minZoom, Math.min(maxZoom, prev + delta)));
      }
    };

    const container = containerRef.current;
    if (container) {
      container.addEventListener("wheel", handleWheel, { passive: false });
      return () => container.removeEventListener("wheel", handleWheel);
    }
  }, [zoomStep, minZoom, maxZoom]);

  // Pan/drag handlers
  const handleMouseDown = (e: React.MouseEvent) => {
    if (e.button === 0) { // Left mouse button
      setIsDragging(true);
      setDragStart({ x: e.clientX - pan.x, y: e.clientY - pan.y });
    }
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (isDragging) {
      setPan({
        x: e.clientX - dragStart.x,
        y: e.clientY - dragStart.y,
      });
    }
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  // Stages configuration
  const stages: StageProps[] = [
    {
      number: 1,
      title: "Frontend Layer",
      description: "Next.js 14 with TypeScript, React components, and modern UI",
      color: "bg-blue-600",
      bgColor: "bg-blue-50",
      borderColor: "border-blue-300",
      services: [
        { icon: <Code className="h-full w-full" />, name: "Next.js", color: "text-blue-600" },
        { icon: <Zap className="h-full w-full" />, name: "React", color: "text-cyan-600" },
      ],
    },
    {
      number: 2,
      title: "API Layer",
      description: "FastAPI RESTful endpoints organized by domain",
      color: "bg-green-600",
      bgColor: "bg-green-50",
      borderColor: "border-green-300",
      services: [
        { icon: <Server className="h-full w-full" />, name: "FastAPI", color: "text-green-600" },
        { icon: <Shield className="h-full w-full" />, name: "Auth Router", color: "text-red-600" },
        { icon: <ShoppingCart className="h-full w-full" />, name: "Procurement", color: "text-orange-600" },
        { icon: <Users className="h-full w-full" />, name: "Vendor Router", color: "text-purple-600" },
        { icon: <FileCheck className="h-full w-full" />, name: "Document Router", color: "text-indigo-600" },
        { icon: <MessageSquare className="h-full w-full" />, name: "Communication", color: "text-pink-600" },
      ],
    },
    {
      number: 3,
      title: "Multi-Agent System",
      description: "AGNO AgentOS orchestrating specialized AI agents",
      color: "bg-purple-600",
      bgColor: "bg-purple-50",
      borderColor: "border-purple-300",
      services: [
        { icon: <Brain className="h-full w-full" />, name: "Orchestrator", color: "text-purple-600" },
        { icon: <FileText className="h-full w-full" />, name: "Document Parser", color: "text-blue-600" },
        { icon: <FileCheck className="h-full w-full" />, name: "Validator", color: "text-green-600" },
        { icon: <MessageSquare className="h-full w-full" />, name: "Communicator", color: "text-pink-600" },
        { icon: <BarChart3 className="h-full w-full" />, name: "Insights Agent", color: "text-yellow-600" },
        { icon: <Settings className="h-full w-full" />, name: "Workflow Agent", color: "text-gray-600" },
      ],
    },
    {
      number: 4,
      title: "Backend Services",
      description: "Service layer abstracting Azure integrations",
      color: "bg-orange-600",
      bgColor: "bg-orange-50",
      borderColor: "border-orange-300",
      services: [
        { icon: <Database className="h-full w-full" />, name: "Cosmos DB Service", color: "text-blue-600" },
        { icon: <Cloud className="h-full w-full" />, name: "Blob Storage", color: "text-cyan-600" },
        { icon: <FileText className="h-full w-full" />, name: "Document Intelligence", color: "text-indigo-600" },
        { icon: <Brain className="h-full w-full" />, name: "OpenAI Service", color: "text-green-600" },
        { icon: <Mail className="h-full w-full" />, name: "SMTP2GO", color: "text-red-600" },
      ],
    },
    {
      number: 5,
      title: "Azure Cloud",
      description: "Scalable cloud infrastructure and services",
      color: "bg-cyan-600",
      bgColor: "bg-cyan-50",
      borderColor: "border-cyan-300",
      services: [
        { icon: <Database className="h-full w-full" />, name: "Azure Cosmos DB", color: "text-blue-600" },
        { icon: <Cloud className="h-full w-full" />, name: "Azure Blob Storage", color: "text-cyan-600" },
        { icon: <FileText className="h-full w-full" />, name: "Document Intelligence", color: "text-indigo-600" },
        { icon: <Brain className="h-full w-full" />, name: "Azure OpenAI", color: "text-green-600" },
        { icon: <Mail className="h-full w-full" />, name: "SMTP2GO", color: "text-red-600" },
      ],
    },
  ];

  return (
    <div className="w-full h-full flex flex-col">
      {/* Zoom Controls */}
      <div className="flex items-center justify-between mb-4 p-2 bg-gray-100 rounded-lg">
        <div className="flex items-center gap-2">
          <span className="text-sm font-medium text-gray-700">Zoom Controls:</span>
          <Button
            variant="outline"
            size="icon"
            onClick={handleZoomOut}
            disabled={zoom <= minZoom}
            className="h-8 w-8"
          >
            <ZoomOut className="h-4 w-4" />
          </Button>
          <span className="text-sm font-medium text-gray-700 min-w-[60px] text-center">
            {Math.round(zoom * 100)}%
          </span>
          <Button
            variant="outline"
            size="icon"
            onClick={handleZoomIn}
            disabled={zoom >= maxZoom}
            className="h-8 w-8"
          >
            <ZoomIn className="h-4 w-4" />
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleReset}
            className="ml-2 h-8"
          >
            <RotateCcw className="h-4 w-4 mr-1" />
            Reset
          </Button>
        </div>
        <div className="flex items-center gap-2 text-xs text-gray-600">
          <Move className="h-4 w-4" />
          <span>Drag to pan • Ctrl+Scroll to zoom</span>
        </div>
      </div>

      {/* Diagram Container */}
      <div
        ref={containerRef}
        className="flex-1 overflow-hidden border-2 border-gray-300 rounded-lg bg-gray-50 relative"
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
        style={{ cursor: isDragging ? "grabbing" : "grab" }}
      >
        <div
          ref={diagramRef}
          className="p-8"
          style={{
            transform: `translate(${pan.x}px, ${pan.y}px) scale(${zoom})`,
            transformOrigin: "top left",
            transition: isDragging ? "none" : "transform 0.1s ease-out",
            minWidth: "1800px",
          }}
        >
          {/* Stages Container */}
          <div className="flex gap-6 items-start">
            {stages.map((stage, idx) => (
              <div key={idx} className="flex flex-col items-center flex-shrink-0">
                <div className="w-[320px]">
                  <Stage {...stage} />
                </div>
                {/* Arrow between stages */}
                {idx < stages.length - 1 && (
                  <div className="flex items-center justify-center w-12 h-full mt-8 flex-shrink-0">
                    <div className="w-0 h-0 border-t-[16px] border-t-transparent border-l-[24px] border-l-blue-500 border-b-[16px] border-b-transparent"></div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

