"use client";

import { useEffect, useRef, useState } from "react";

export function ArchitectureDiagram() {
  const diagramRef = useRef<HTMLDivElement>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const isMountedRef = useRef(true);

  useEffect(() => {
    isMountedRef.current = true;
    if (!diagramRef.current) return;

    let timer: NodeJS.Timeout | null = null;

    // Dynamically import mermaid to avoid SSR issues
    const loadMermaid = async () => {
      if (!isMountedRef.current) return;
      
      try {
        const mermaidModule = await import("mermaid");
        const mermaidInstance = mermaidModule.default;
        
        // Initialize Mermaid
        mermaidInstance.initialize({
          startOnLoad: false,
          theme: "default",
          themeVariables: {
            primaryColor: "#3b82f6",
            primaryTextColor: "#fff",
            primaryBorderColor: "#2563eb",
            lineColor: "#64748b",
            secondaryColor: "#8b5cf6",
            tertiaryColor: "#ec4899",
            background: "#ffffff",
            mainBkg: "#f8fafc",
            secondBkg: "#e2e8f0",
            textColor: "#1e293b",
            edgeLabelBackground: "#ffffff",
            clusterBkg: "#f1f5f9",
            clusterBorder: "#cbd5e1",
            defaultLinkColor: "#64748b",
            titleColor: "#1e293b",
            actorBorder: "#3b82f6",
            actorBkg: "#dbeafe",
            actorTextColor: "#1e293b",
            actorLineColor: "#3b82f6",
            signalColor: "#64748b",
            signalTextColor: "#1e293b",
            labelBoxBkgColor: "#dbeafe",
            labelBoxBorderColor: "#3b82f6",
            labelTextColor: "#1e293b",
            loopTextColor: "#1e293b",
            noteBorderColor: "#8b5cf6",
            noteBkgColor: "#ede9fe",
            noteTextColor: "#1e293b",
            activationBorderColor: "#3b82f6",
            activationBkgColor: "#dbeafe",
            sequenceNumberColor: "#ffffff",
          },
          flowchart: {
            useMaxWidth: true,
            htmlLabels: false,
            curve: "basis",
            padding: 20,
          },
        });

        // Define the Mermaid diagram - Step-by-Step Block Diagram
        const diagramDefinition = `
graph LR
    %% Stage 1: Frontend Layer
    subgraph Stage1["Stage 1: Frontend Layer - Next.js 14"]
        direction TB
        S1_1["1.1 Procurement Dashboard"]
        S1_2["1.2 Vendor Portal"]
        S1_3["1.3 Chatbot Interface"]
    end

    %% Stage 2: API Layer
    subgraph Stage2["Stage 2: API Layer - FastAPI Routers"]
        direction TB
        S2_1["2.1 Auth Router /api/auth"]
        S2_2["2.2 Procurement Router /api/procurement"]
        S2_3["2.3 Vendor Router /api/vendor"]
        S2_4["2.4 Follow-ups Router /api/followups"]
        S2_5["2.5 Chatbot Router /api/chatbot"]
        S2_6["2.6 Metrics Router /api/metrics"]
    end

    %% Stage 3: Agent System
    subgraph Stage3["Stage 3: AGNO Multi-Agent System"]
        direction TB
        S3_1["3.1 OrchestratorAgent - Master Coordinator"]
        S3_2["3.2 VendorIntakeAgent - Request Handling"]
        S3_3["3.3 AuthenticationAgent - OTP & JWT"]
        S3_4["3.4 DocumentIntelligenceAgent - PDF Parsing"]
        S3_5["3.5 ValidationAgent - Data Cross-Reference"]
        S3_6["3.6 CommunicationAgent - LLM Follow-ups"]
        S3_7["3.7 InsightsAgent - Dashboard Metrics"]
        S3_8["3.8 ChatbotAgent - NLU & Delegation"]
    end

    %% Stage 4: Backend Services
    subgraph Stage4["Stage 4: Backend Services"]
        direction TB
        S4_1["4.1 CosmosService - Database Operations"]
        S4_2["4.2 BlobStorageService - File Storage"]
        S4_3["4.3 DocumentIntelligenceService - Azure Doc Intel"]
        S4_4["4.4 EmailService - SMTP Communication"]
        S4_5["4.5 OpenAIService - LLM Generation"]
    end

    %% Stage 5: Azure Cloud Services
    subgraph Stage5["Stage 5: Azure Cloud Services"]
        direction TB
        S5_1["5.1 Azure Cosmos DB - MongoDB API"]
        S5_2["5.2 Azure Blob Storage - Document Storage"]
        S5_3["5.3 Azure Document Intelligence - PDF Analysis"]
        S5_4["5.4 Azure OpenAI - GPT-4o-mini"]
        S5_5["5.5 SMTP2GO - Email Delivery"]
    end

    %% Sequential Flow: Stage 1 -> Stage 2 -> Stage 3 -> Stage 4 -> Stage 5
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5

    %% Internal Stage 1 connections
    S1_1 --> S1_2
    S1_2 --> S1_3

    %% Internal Stage 2 connections
    S2_1 --> S2_2
    S2_2 --> S2_3
    S2_3 --> S2_4
    S2_4 --> S2_5
    S2_5 --> S2_6

    %% Internal Stage 3 connections
    S3_1 --> S3_2
    S3_2 --> S3_3
    S3_3 --> S3_4
    S3_4 --> S3_5
    S3_5 --> S3_6
    S3_6 --> S3_7
    S3_7 --> S3_8

    %% Internal Stage 4 connections
    S4_1 --> S4_2
    S4_2 --> S4_3
    S4_3 --> S4_4
    S4_4 --> S4_5

    %% Internal Stage 5 connections
    S5_1 --> S5_2
    S5_2 --> S5_3
    S5_3 --> S5_4
    S5_4 --> S5_5

    %% Styling
    classDef stage1Style fill:#dbeafe,stroke:#3b82f6,stroke-width:3px,color:#1e293b
    classDef stage2Style fill:#ede9fe,stroke:#8b5cf6,stroke-width:3px,color:#1e293b
    classDef stage3Style fill:#fce7f3,stroke:#ec4899,stroke-width:3px,color:#1e293b
    classDef stage4Style fill:#dcfce7,stroke:#22c55e,stroke-width:3px,color:#1e293b
    classDef stage5Style fill:#fef3c7,stroke:#f59e0b,stroke-width:3px,color:#1e293b

    class S1_1,S1_2,S1_3 stage1Style
    class S2_1,S2_2,S2_3,S2_4,S2_5,S2_6 stage2Style
    class S3_1,S3_2,S3_3,S3_4,S3_5,S3_6,S3_7,S3_8 stage3Style
    class S4_1,S4_2,S4_3,S4_4,S4_5 stage4Style
    class S5_1,S5_2,S5_3,S5_4,S5_5 stage5Style
`;

        // Render the diagram
        const renderDiagram = async () => {
          if (!diagramRef.current || !isMountedRef.current) return;

          try {
            if (isMountedRef.current) {
              setIsLoading(true);
              setError(null);
            }
            
            // Clear any existing content safely
            if (diagramRef.current && isMountedRef.current) {
              // Remove all child nodes safely
              while (diagramRef.current.firstChild) {
                diagramRef.current.removeChild(diagramRef.current.firstChild);
              }
            }
            
            if (!isMountedRef.current) return;
            
            // Create a unique ID for this diagram instance
            const diagramId = `architecture-diagram-${Date.now()}`;
            const { svg } = await mermaidInstance.render(diagramId, diagramDefinition);
            
            if (diagramRef.current && isMountedRef.current) {
              // Use dangerouslySetInnerHTML approach but through direct DOM manipulation
              // to avoid React reconciliation issues
              const parser = new DOMParser();
              const svgDoc = parser.parseFromString(svg, 'image/svg+xml');
              const svgElement = svgDoc.documentElement;
              
              // Clear container first
              diagramRef.current.textContent = '';
              
              // Append the SVG element
              diagramRef.current.appendChild(svgElement);
              
              if (isMountedRef.current) {
                setIsLoading(false);
              }
            }
          } catch (err) {
            console.error("Error rendering Mermaid diagram:", err);
            if (isMountedRef.current) {
              setError("Failed to render diagram. Please try refreshing the page.");
              setIsLoading(false);
            }
          }
        };

        // Small delay to ensure DOM is ready
        timer = setTimeout(() => {
          if (isMountedRef.current) {
            renderDiagram();
          }
        }, 100);
      } catch (err) {
        console.error("Error loading Mermaid:", err);
        setError("Failed to load diagram library. Please refresh the page.");
        setIsLoading(false);
      }
    };

    loadMermaid();

    return () => {
      isMountedRef.current = false;
      
      if (timer) {
        clearTimeout(timer);
      }
      
      // Clean up the diagram container safely
      if (diagramRef.current) {
        try {
          // Remove all child nodes safely
          while (diagramRef.current.firstChild) {
            diagramRef.current.removeChild(diagramRef.current.firstChild);
          }
        } catch (err) {
          // Ignore errors during cleanup
          console.warn("Error during diagram cleanup:", err);
        }
      }
    };
  }, []);

  return (
    <div className="w-full overflow-auto bg-white rounded-lg p-4 border-2 border-gray-200">
      {isLoading && !error && (
        <div className="flex justify-center items-center min-h-[600px]">
          <div className="text-gray-500">Loading diagram...</div>
        </div>
      )}
      {error && (
        <div className="flex justify-center items-center min-h-[600px]">
          <div className="text-red-500 p-4">{error}</div>
        </div>
      )}
      <div 
        ref={diagramRef} 
        className="mermaid-container flex justify-center items-center min-h-[600px]"
        style={{ display: isLoading || error ? 'none' : 'flex' }}
      />
    </div>
  );
}

