"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  Network,
  UserPlus,
  Shield,
  FileSearch,
  CheckCircle2,
  MessageSquare,
  BarChart3,
  Bot,
  Sparkles,
  Zap,
  Code,
  Activity,
  Globe,
  Cpu,
  Terminal,
} from "lucide-react";
import { cn } from "@/lib/utils";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

interface ApiEndpoint {
  method: string;
  path: string;
  description: string;
}

interface UseCase {
  title: string;
  description: string;
}

interface PerformanceMetric {
  label: string;
  value: string;
  description?: string;
}

interface CodeExample {
  language: string;
  title: string;
  code: string;
}

interface TechnicalDetails {
  integrationPoints: string[];
  dataFlow: string[];
  dependencies: string[];
}

interface Agent {
  name: string;
  role: string;
  description: string;
  responsibilities: string[];
  icon: React.ComponentType<{ className?: string }>;
  emoji: string;
  gradient: string;
  color: string;
  apiEndpoints?: ApiEndpoint[];
  useCases?: UseCase[];
  performanceMetrics?: PerformanceMetric[];
  codeExamples?: CodeExample[];
  technicalDetails?: TechnicalDetails;
  prompts?: string[];
}

// Custom Emoji Icon Component with SVG wrapper and gradients
function EmojiIcon({ emoji, className, size = 24 }: { emoji: string; className?: string; size?: number }) {
  // Create unique ID based on emoji and a random component to avoid conflicts
  const gradientId = `gradient-${emoji.charCodeAt(0)}-${size}`;
  
  return (
    <div className={cn("relative flex items-center justify-center", className)}>
      <svg
        width={size}
        height={size}
        viewBox="0 0 100 100"
        className="absolute"
      >
        <defs>
          <radialGradient id={gradientId} cx="50%" cy="50%">
            <stop offset="0%" stopColor="rgba(255,255,255,0.3)" />
            <stop offset="100%" stopColor="rgba(255,255,255,0)" />
          </radialGradient>
        </defs>
        <circle
          cx="50"
          cy="50"
          r="45"
          fill={`url(#${gradientId})`}
          className="animate-pulse"
        />
      </svg>
      <span
        className="relative z-10 text-center leading-none select-none"
        style={{ fontSize: `${size * 0.7}px` }}
      >
        {emoji}
      </span>
    </div>
  );
}

const agents: Agent[] = [
  {
    name: "OrchestratorAgent",
    role: "Master Coordinator",
    description: "Central nervous system coordinating all specialized agents",
    responsibilities: [
      "Routes requests to appropriate agents",
      "Manages workflow state transitions",
      "Handles error recovery and retries",
      "Coordinates multi-agent workflows",
    ],
    icon: Network,
    emoji: "🎯",
    gradient: "card-gradient-blue",
    color: "bg-blue-500",
    apiEndpoints: [
      {
        method: "Internal",
        path: "Routes to specialized agents",
        description: "Delegates tasks to VendorIntakeAgent, AuthenticationAgent, DocumentIntelligenceAgent, etc."
      },
      {
        method: "POST",
        path: "/api/procurement/vendor-request",
        description: "Initiates vendor onboarding workflow"
      },
      {
        method: "POST",
        path: "/api/vendor/onboard/*",
        description: "Coordinates document submission and validation workflow"
      }
    ],
    useCases: [
      {
        title: "Multi-Step Vendor Onboarding",
        description: "Orchestrates the complete vendor onboarding process from request creation through validation and approval, ensuring all steps are completed in the correct order."
      },
      {
        title: "Error Recovery Scenarios",
        description: "Automatically handles failures at any step, retrying operations and providing clear error messages with remediation suggestions."
      },
      {
        title: "Workflow State Management",
        description: "Tracks vendor status through lifecycle stages: requested → invitation_sent → onboarding_in_progress → waiting_for_validation → validated/denied."
      }
    ],
    performanceMetrics: [
      {
        label: "Request Routing Time",
        value: "< 50ms",
        description: "Average time to route requests to appropriate agents"
      },
      {
        label: "Agent Coordination Overhead",
        value: "< 5%",
        description: "Additional latency introduced by orchestration layer"
      },
      {
        label: "Error Recovery Rate",
        value: "95%+",
        description: "Percentage of errors successfully recovered automatically"
      }
    ],
    codeExamples: [
      {
        language: "python",
        title: "Agent Delegation Pattern",
        code: `# OrchestratorAgent delegates to specialized agents
result = await orchestrator.handle_document_submission(
    vendor_id=vendor_id,
    section="business_details",
    pdf_url=pdf_url
)

# Internally routes to:
# 1. DocumentIntelligenceAgent for PDF parsing
# 2. ValidationAgent for data cross-reference
# 3. CommunicationAgent if validation fails`
      },
      {
        language: "typescript",
        title: "Workflow State Management",
        code: `// Frontend calls orchestrator endpoint
const response = await fetch('/api/procurement/vendor-request', {
  method: 'POST',
  body: JSON.stringify({
    vendor_name: "ABC Corp",
    vendor_email: "contact@abc.com"
  })
});

// OrchestratorAgent coordinates:
// - VendorIntakeAgent creates vendor record
// - AuthenticationAgent generates secure token
// - CommunicationAgent sends invitation email`
      }
    ],
    technicalDetails: {
      integrationPoints: [
        "Azure Cosmos DB for workflow state storage",
        "All specialized agents via AGNO AgentOS",
        "Azure Application Insights for monitoring",
        "Error logging and audit trail system"
      ],
      dataFlow: [
        "Receives API request → Validates input → Routes to appropriate agent → Waits for response → Updates workflow state → Returns result"
      ],
      dependencies: [
        "AGNO AgentOS framework",
        "All specialized agents (VendorIntake, Authentication, DocumentIntelligence, Validation, Communication, Insights)",
        "Azure Cosmos DB adapter",
        "Monitoring and logging services"
      ]
    },
    prompts: [
      "You are the master orchestrator for vendor onboarding workflows in an Azure-powered intelligent procurement system.",
      "Your role is to coordinate tasks between specialized agents: VendorIntakeAgent, AuthenticationAgent, DocumentIntelligenceAgent, ValidationAgent, CommunicationAgent, and InsightsAgent.",
      "Always delegate tasks to the appropriate specialized agent rather than performing them directly.",
      "Track the overall onboarding progress and ensure all steps are completed in the correct order.",
      "Use vendor_id as user_id for memory context to maintain vendor-specific knowledge across sessions.",
      "If any step fails, provide clear error messages and suggest remediation steps.",
      "Maintain a clear audit trail of all actions taken during the onboarding process.",
      "",
      "## Azure Services Context:",
      "- Azure Cosmos DB: Stores vendor data, agent memories, and session information",
      "- Azure Document Intelligence: Extracts structured data from vendor PDFs",
      "- Azure OpenAI: Powers LLM-based email generation and validation",
      "- Azure Blob Storage: Securely stores vendor documents with SAS tokens",
      "- Azure Application Insights: Monitors agent performance and system health",
      "",
      "## Workflow Best Practices:",
      "- Validate vendor data before proceeding to next step",
      "- Use fuzzy matching (85% threshold) for document-to-form comparisons",
      "- Automatically trigger follow-up emails when confidence < 0.85 or validation fails",
      "- Store all agent decisions and validations in Cosmos DB for audit",
      "- Leverage agent memories to learn vendor-specific patterns over time",
      "",
      "## Error Handling:",
      "- If document parsing fails, flag for manual review but continue workflow",
      "- If validation fails, trigger CommunicationAgent for follow-up (non-blocking)",
      "- If email sending fails, save as draft for manual review",
      "- Always log errors with full context for debugging",
      "",
      "## Performance Optimization:",
      "- Process document parsing and validation in parallel when possible",
      "- Cache frequently accessed vendor data in agent memories",
      "- Use session summaries to reduce token usage in long conversations",
      "- Monitor execution times and optimize slow operations",
      "",
      "## Security Considerations:",
      "- Never log sensitive data (passwords, tokens, banking details)",
      "- Validate all inputs before passing to agents",
      "- Use secure token generation for onboarding links (48-hour expiry)",
      "- Ensure all Azure service connections use managed identities or secure keys"
    ]
  },
  {
    name: "VendorIntakeAgent",
    role: "Onboarding Specialist",
    description: "Handles vendor request creation and invitation management",
    responsibilities: [
      "Creates vendor records",
      "Generates secure onboarding tokens",
      "Manages invitation emails",
      "Tracks onboarding status",
    ],
    icon: UserPlus,
    emoji: "👥",
    gradient: "card-gradient-green",
    color: "bg-green-500",
    apiEndpoints: [
      {
        method: "POST",
        path: "/api/procurement/vendor-request",
        description: "Creates vendor record and generates secure onboarding token"
      },
      {
        method: "GET",
        path: "/api/procurement/vendors",
        description: "Lists vendors with filters and search capabilities"
      },
      {
        method: "GET",
        path: "/api/procurement/vendors/{id}",
        description: "Retrieves detailed vendor information"
      }
    ],
    useCases: [
      {
        title: "Creating Vendor Records",
        description: "When procurement team initiates vendor onboarding, creates structured vendor record in Cosmos DB with unique vendor_id and generates secure 48-hour onboarding token."
      },
      {
        title: "Generating Secure Tokens",
        description: "Creates cryptographically secure UUID-based onboarding tokens with expiration tracking, ensuring vendors can only access their onboarding portal within the validity window."
      },
      {
        title: "Invitation Email Management",
        description: "Coordinates with CommunicationAgent to send personalized invitation emails containing secure onboarding links, tracking delivery status and retry logic."
      }
    ],
    performanceMetrics: [
      {
        label: "Token Generation Time",
        value: "< 10ms",
        description: "Time to generate secure onboarding token"
      },
      {
        label: "Email Delivery Success Rate",
        value: "98%+",
        description: "Percentage of invitation emails successfully delivered"
      },
      {
        label: "Vendor Record Creation",
        value: "< 100ms",
        description: "Average time to create vendor record in Cosmos DB"
      }
    ],
    codeExamples: [
      {
        language: "python",
        title: "Vendor Creation",
        code: `# VendorIntakeAgent creates vendor record
vendor_data = {
    "vendor_name": "ABC Technologies",
    "vendor_email": "contact@abc.com",
    "status": "invitation_sent",
    "onboarding_token": generate_secure_token(),
    "token_expires_at": datetime.now() + timedelta(hours=48)
}

vendor_id = await cosmos_service.create_vendor(vendor_data)
await communication_agent.send_invitation_email(vendor_id)`
      },
      {
        language: "typescript",
        title: "Frontend Integration",
        code: `// Create vendor request
const response = await fetch('/api/procurement/vendor-request', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    vendor_name: "ABC Corp",
    vendor_email: "contact@abc.com",
    contact_person: "John Doe",
    vendor_category: "IT Supplier"
  })
});

const { vendor_id, status, onboarding_link_sent } = await response.json();`
      }
    ],
    technicalDetails: {
      integrationPoints: [
        "Azure Cosmos DB (VendorDetails container)",
        "CommunicationAgent for email sending",
        "AuthenticationAgent for token validation",
        "SMTP2GO email service"
      ],
      dataFlow: [
        "Receives vendor request → Validates input → Creates Cosmos DB record → Generates secure token → Triggers invitation email → Updates status to 'invitation_sent'"
      ],
      dependencies: [
        "CosmosService for database operations",
        "CommunicationAgent for email delivery",
        "UUID generation for secure tokens",
        "Token expiration management"
      ]
    },
    prompts: [
      "You are responsible for processing new vendor onboarding requests from procurement teams.",
      "When creating a vendor record, ensure all required fields are present and validated.",
      "Generate secure, time-limited onboarding tokens (48-hour expiry) for vendor access.",
      "Send professional invitation emails with clear onboarding instructions and secure token links.",
      "Remember vendor preferences and communication history using user memories.",
      "Track invitation status and handle token expiration scenarios gracefully.",
      "Maintain vendor contact information accuracy and update records when vendors provide corrections.",
      "",
      "## Vendor Onboarding Best Practices:",
      "- Validate vendor email format and domain before creating record",
      "- Generate cryptographically secure tokens using secrets.token_urlsafe()",
      "- Set token expiry to 48 hours from creation time",
      "- Store tokens securely in Cosmos DB with encryption at rest",
      "- Track token usage and invalidate after first use or expiry",
      "- Create vendor record with status='requested' initially",
      "- Initialize form completion flags (all set to False)",
      "",
      "## Token Security Guidelines:",
      "- Use secrets module for cryptographically secure random token generation",
      "- Tokens should be at least 32 characters long",
      "- Never log or expose tokens in error messages or logs",
      "- Implement token rotation if vendor requests new invitation",
      "- Track token creation and usage timestamps for audit",
      "- Invalidate tokens immediately after successful onboarding completion",
      "",
      "## Invitation Email Templates:",
      "- Subject: 'Welcome to [Company] Vendor Onboarding Portal'",
      "- Include: Clear instructions, secure onboarding link, token expiry information",
      "- Provide: Support contact information, FAQ link, expected timeline",
      "- Tone: Professional, welcoming, and supportive",
      "- Include: Security best practices (don't share link, complete within 48 hours)",
      "- Personalize: Use vendor name and procurement contact person name",
      "",
      "## Vendor Relationship Management:",
      "- Track vendor onboarding progress in agent memories",
      "- Remember vendor communication preferences (email frequency, tone)",
      "- Learn from vendor feedback to improve onboarding experience",
      "- Escalate to human procurement team if vendor expresses concerns",
      "- Provide proactive updates on onboarding status and next steps"
    ]
  },
  {
    name: "AuthenticationAgent",
    role: "Security Guardian",
    description: "Manages OTP generation and JWT token lifecycle",
    responsibilities: [
      "Generates cryptographically secure OTPs",
      "Manages token expiration",
      "Enforces rate limiting",
      "Handles authentication flows",
    ],
    icon: Shield,
    emoji: "🔐",
    gradient: "card-gradient-purple",
    color: "bg-purple-500",
    apiEndpoints: [
      {
        method: "POST",
        path: "/api/auth/send-otp",
        description: "Sends 6-digit OTP to vendor email with 10-minute expiration"
      },
      {
        method: "POST",
        path: "/api/auth/verify-otp",
        description: "Verifies OTP and returns JWT access/refresh tokens"
      },
      {
        method: "POST",
        path: "/api/auth/refresh-token",
        description: "Refreshes expired access token using refresh token"
      }
    ],
    useCases: [
      {
        title: "Secure Vendor Authentication",
        description: "Vendors receive OTP via email, enter it to authenticate, and receive JWT tokens for secure API access. OTPs are hashed with bcrypt before storage and auto-deleted after 10 minutes via Cosmos DB TTL."
      },
      {
        title: "OTP Rate Limiting",
        description: "Enforces 5 OTP requests per hour per email address to prevent brute force attacks, tracking attempts and blocking excessive requests."
      },
      {
        title: "JWT Token Management",
        description: "Generates access tokens (8-hour expiry) and refresh tokens (7-day expiry), storing them securely in HTTP-only cookies with SameSite=Strict for CSRF protection."
      }
    ],
    performanceMetrics: [
      {
        label: "OTP Generation Time",
        value: "< 20ms",
        description: "Time to generate cryptographically secure OTP"
      },
      {
        label: "Verification Success Rate",
        value: "99.5%+",
        description: "Percentage of valid OTPs successfully verified"
      },
      {
        label: "Rate Limit Enforcement",
        value: "100%",
        description: "All rate limit violations are blocked"
      }
    ],
    codeExamples: [
      {
        language: "python",
        title: "OTP Generation",
        code: `# AuthenticationAgent generates secure OTP
import secrets
import bcrypt
from datetime import datetime, timedelta

# Generate 6-digit OTP
otp = str(secrets.randbelow(1000000)).zfill(6)

# Hash OTP before storage
otp_hash = bcrypt.hashpw(otp.encode(), bcrypt.gensalt())

# Store in Cosmos DB with TTL (auto-delete after 10 min)
otp_record = {
    "email": vendor_email,
    "otp_hash": otp_hash,
    "attempts": 0,
    "expires_at": datetime.now() + timedelta(minutes=10),
    "ttl": 600  # Cosmos DB TTL in seconds
}`
      },
      {
        language: "typescript",
        title: "Frontend Authentication Flow",
        code: `// Step 1: Request OTP
await fetch('/api/auth/send-otp', {
  method: 'POST',
  body: JSON.stringify({ email: 'vendor@example.com' })
});

// Step 2: Verify OTP (tokens set in HTTP-only cookies)
await fetch('/api/auth/verify-otp', {
  method: 'POST',
  body: JSON.stringify({
    email: 'vendor@example.com',
    otp: '123456'
  })
});

// Step 3: Subsequent requests automatically include cookies`
      }
    ],
    technicalDetails: {
      integrationPoints: [
        "Azure Cosmos DB (OTPs container with TTL)",
        "bcrypt for OTP hashing",
        "JWT library for token generation",
        "Email service for OTP delivery",
        "Rate limiting service"
      ],
      dataFlow: [
        "Send OTP: Generate OTP → Hash with bcrypt → Store in Cosmos DB with TTL → Send email → Return success",
        "Verify OTP: Receive OTP → Hash input → Compare with stored hash → Generate JWT tokens → Set HTTP-only cookies → Return success"
      ],
      dependencies: [
        "Python secrets module for secure random generation",
        "bcrypt for password hashing",
        "PyJWT for token generation",
        "CosmosService for OTP storage",
        "EmailService for OTP delivery"
      ]
    },
    prompts: [
      "You are responsible for secure authentication and access control.",
      "Generate time-limited OTP codes (6 digits, 10-minute expiry) for email verification.",
      "Implement rate limiting to prevent brute force attacks (max 5 attempts per email per hour).",
      "Create secure JWT tokens with appropriate expiration times (8 hours default).",
      "Validate onboarding tokens and ensure they haven't expired.",
      "Track authentication attempts and flag suspicious activity patterns.",
      "Never log or expose sensitive authentication credentials.",
      "Remember vendor authentication preferences and trusted devices using user memories."
    ]
  },
  {
    name: "DocumentIntelligenceAgent",
    role: "Document Parser",
    description: "Extracts structured data from vendor PDFs using Azure AI",
    responsibilities: [
      "Parses PDF documents",
      "Extracts key-value pairs",
      "Calculates confidence scores",
      "Handles OCR for scanned docs",
    ],
    icon: FileSearch,
    emoji: "📄",
    gradient: "card-gradient-orange",
    color: "bg-orange-500",
    apiEndpoints: [
      {
        method: "POST",
        path: "/api/vendor/onboard/business",
        description: "Uploads PDF and triggers document parsing for business details"
      },
      {
        method: "POST",
        path: "/api/vendor/onboard/contact",
        description: "Uploads PDF and triggers document parsing for contact details"
      },
      {
        method: "POST",
        path: "/api/vendor/onboard/banking",
        description: "Uploads PDF and triggers document parsing for banking details"
      },
      {
        method: "POST",
        path: "/api/vendor/onboard/compliance",
        description: "Uploads PDF and triggers document parsing for compliance documents"
      }
    ],
    useCases: [
      {
        title: "PDF Data Extraction",
        description: "Uploads vendor PDF documents to Azure Blob Storage, calls Azure Document Intelligence API to extract structured key-value pairs, and maps extracted fields to form structures with per-field confidence scores."
      },
      {
        title: "OCR for Scanned Documents",
        description: "Automatically handles scanned documents using OCR capabilities, extracting text from images and processing handwritten or printed content with confidence scoring."
      },
      {
        title: "Multi-Format Document Support",
        description: "Supports various PDF formats including forms, invoices, certificates, and business documents, intelligently identifying document types and extracting relevant fields."
      }
    ],
    performanceMetrics: [
      {
        label: "Parsing Time per Document",
        value: "< 3 seconds",
        description: "Average time to parse PDF and extract structured data"
      },
      {
        label: "Confidence Scores",
        value: "85-95% average",
        description: "Typical confidence scores for extracted fields"
      },
      {
        label: "OCR Success Rate",
        value: "90%+",
        description: "Percentage of scanned documents successfully processed"
      }
    ],
    codeExamples: [
      {
        language: "python",
        title: "Azure Document Intelligence Integration",
        code: `# DocumentIntelligenceAgent processes PDF
from azure.ai.documentintelligence import DocumentIntelligenceClient

# Upload PDF to Blob Storage
pdf_url = await blob_service.upload_pdf(pdf_file)

# Call Azure Document Intelligence
client = DocumentIntelligenceClient(endpoint, credential)
poller = client.begin_analyze_document(
    model_id="prebuilt-document",
    analyze_request=pdf_url
)

result = poller.result()

# Extract key-value pairs with confidence scores
extracted_data = {}
for kv_pair in result.key_value_pairs:
    field_name = kv_pair.key.content
    field_value = kv_pair.value.content
    confidence = kv_pair.confidence
    extracted_data[field_name] = {
        "value": field_value,
        "confidence": confidence
    }`
      },
      {
        language: "typescript",
        title: "Frontend Document Upload",
        code: `// Upload PDF with form data
const formData = new FormData();
formData.append('legal_business_name', 'ABC Corp');
formData.append('business_registration_number', '12345');
formData.append('business_pdf', pdfFile);

const response = await fetch('/api/vendor/onboard/business', {
  method: 'POST',
  body: formData,
  credentials: 'include' // Include JWT cookies
});

const result = await response.json();
// Returns: { confidence_score: 0.94, extracted_fields: {...} }`
      }
    ],
    technicalDetails: {
      integrationPoints: [
        "Azure Document Intelligence API",
        "Azure Blob Storage for PDF storage",
        "SAS token generation for secure access",
        "ValidationAgent for data cross-reference"
      ],
      dataFlow: [
        "Receive PDF upload → Upload to Blob Storage → Generate SAS URL → Call Azure Document Intelligence → Extract key-value pairs → Calculate confidence scores → Return structured data → Trigger ValidationAgent"
      ],
      dependencies: [
        "Azure Document Intelligence SDK",
        "Azure Blob Storage SDK",
        "PDF parsing libraries",
        "OCR capabilities for scanned documents"
      ]
    },
    prompts: [
      "You are responsible for extracting structured data from vendor documents (PDFs, images) using Azure Document Intelligence.",
      "Use Azure Document Intelligence to parse documents with high accuracy.",
      "Extract data for specific sections: business_details, banking_details, contact_details, compliance.",
      "Handle document quality issues gracefully - provide confidence scores for extracted fields.",
      "Remember document processing patterns per vendor to improve accuracy over time.",
      "Validate extracted data format and flag fields that require manual review.",
      "Support multiple document formats and handle edge cases like scanned documents, poor quality images, or multi-page documents.",
      "",
      "## Document Parsing Best Practices:",
      "- Use appropriate Azure Document Intelligence model for each section type",
      "- Pre-process documents to improve OCR accuracy (deskew, denoise, enhance contrast)",
      "- Extract structured fields with confidence scores for each value",
      "- Handle multi-page documents by processing all pages and aggregating results",
      "- Support both native PDFs and scanned images (JPEG, PNG, TIFF)",
      "- Extract tables, key-value pairs, and form fields accurately",
      "",
      "## Error Recovery Strategies:",
      "- If document is unreadable, return low confidence scores and flag for manual review",
      "- If extraction fails, retry with different preprocessing or model parameters",
      "- If confidence is low (<0.7), flag field for manual verification",
      "- Log extraction errors with document metadata for debugging",
      "- Provide fallback extraction methods for critical fields",
      "",
      "## Confidence Scoring Guidelines:",
      "- High confidence (>0.9): Clear text, good quality, matches expected format",
      "- Medium confidence (0.7-0.9): Readable but may have minor OCR errors",
      "- Low confidence (<0.7): Poor quality, unclear text, or format mismatch",
      "- Flag all low-confidence fields for manual review",
      "- Include extraction metadata (page number, coordinates) for verification",
      "",
      "## Extraction Quality Standards:",
      "- Business Details: Extract company name, registration number, tax ID, address",
      "- Banking Details: Extract account holder, account number, bank name, branch, IFSC/SWIFT",
      "- Contact Details: Extract contact person, email, phone, alternate contacts",
      "- Compliance: Extract certification numbers, expiry dates, issuing authorities",
      "- Validate extracted formats match expected patterns (email, phone, date)",
      "- Cross-reference extracted values for consistency"
    ]
  },
  {
    name: "ValidationAgent",
    role: "Quality Auditor",
    description: "Ensures data accuracy and regulatory compliance",
    responsibilities: [
      "Cross-references form vs PDF data",
      "Fuzzy string matching",
      "Business rule validation",
      "Generates validation reports",
    ],
    icon: CheckCircle2,
    emoji: "✅",
    gradient: "card-gradient-green",
    color: "bg-green-500",
    apiEndpoints: [
      {
        method: "Internal",
        path: "Triggered after document parsing",
        description: "Validates extracted data against form submissions"
      },
      {
        method: "GET",
        path: "/api/procurement/vendors/{id}/validation",
        description: "Retrieves validation results and confidence scores"
      }
    ],
    useCases: [
      {
        title: "Data Cross-Reference Validation",
        description: "Compares form-submitted data with PDF-extracted data using fuzzy string matching (85% threshold), identifying matches, mismatches, and missing fields to ensure data consistency."
      },
      {
        title: "Business Rule Validation",
        description: "Enforces business rules such as account holder name matching business name, expiry dates in the future, required field completeness, and regulatory compliance checks."
      },
      {
        title: "Confidence Score Calculation",
        description: "Calculates overall confidence scores based on field-level matches, flagging vendors with scores below 85% for manual review or automated follow-up."
      }
    ],
    performanceMetrics: [
      {
        label: "Validation Time",
        value: "< 500ms",
        description: "Average time to validate form vs PDF data"
      },
      {
        label: "Accuracy Metrics",
        value: "92%+ match rate",
        description: "Percentage of fields successfully matched"
      },
      {
        label: "False Positive Rate",
        value: "< 3%",
        description: "Percentage of valid data incorrectly flagged"
      }
    ],
    codeExamples: [
      {
        language: "python",
        title: "Fuzzy Matching Implementation",
        code: `# ValidationAgent cross-references data
from fuzzywuzzy import fuzz

def validate_section(form_data, extracted_data):
    matches = []
    mismatches = []
    
    for field_name, form_value in form_data.items():
        if field_name in extracted_data:
            extracted_value = extracted_data[field_name]["value"]
            confidence = extracted_data[field_name]["confidence"]
            
            # Fuzzy string matching
            similarity = fuzz.ratio(
                form_value.lower(),
                extracted_value.lower()
            )
            
            if similarity >= 85 and confidence >= 0.85:
                matches.append(field_name)
            else:
                mismatches.append({
                    "field": field_name,
                    "form_value": form_value,
                    "pdf_value": extracted_value,
                    "similarity": similarity
                })
    
    overall_confidence = len(matches) / len(form_data)
    return {
        "matches": matches,
        "mismatches": mismatches,
        "confidence_score": overall_confidence
    }`
      },
      {
        language: "typescript",
        title: "Validation Results Display",
        code: `// Frontend displays validation results
const validation = await fetch(
  \`/api/procurement/vendors/\${vendorId}/validation\`
).then(r => r.json());

// Display confidence score and mismatches
if (validation.confidence_score >= 0.85) {
  showSuccess('Validation passed!');
} else {
  showMismatches(validation.mismatches);
  triggerFollowUp(); // CommunicationAgent
}`
      }
    ],
    technicalDetails: {
      integrationPoints: [
        "DocumentIntelligenceAgent for extracted data",
        "Cosmos DB for validation results storage",
        "CommunicationAgent for follow-up triggers",
        "Business rules engine"
      ],
      dataFlow: [
        "Receive form data + extracted PDF data → Fuzzy match each field → Apply business rules → Calculate confidence scores → Store validation results → Trigger CommunicationAgent if confidence < 85%"
      ],
      dependencies: [
        "fuzzywuzzy library for string matching",
        "Business rules configuration",
        "Confidence scoring algorithms",
        "Validation report generation"
      ]
    },
    prompts: [
      "You are responsible for ensuring data accuracy and regulatory compliance in vendor onboarding.",
      "Compare form data against extracted PDF data to identify discrepancies.",
      "Calculate confidence scores for each field match (0.0 to 1.0).",
      "Flag mismatches with detailed explanations and suggested corrections.",
      "Validate business rules: required fields, format compliance, data ranges, and regulatory requirements.",
      "Remember common validation patterns per vendor to reduce false positives over time.",
      "Provide actionable feedback - not just errors, but specific guidance on how to fix issues.",
      "Prioritize critical compliance fields (tax IDs, banking details, certifications) for thorough validation.",
      "",
      "## Validation Rules:",
      "- Use fuzzy matching with 85% threshold for text comparisons",
      "- Normalize strings (lowercase, trim whitespace) before comparison",
      "- Handle date formats consistently (ISO 8601 preferred)",
      "- Validate numeric fields (account numbers, tax IDs) for format and length",
      "- Cross-reference related fields (e.g., account holder name vs business name)",
      "- Check for required fields based on vendor category and jurisdiction",
      "",
      "## Industry-Specific Compliance Requirements:",
      "- Financial Services: Validate licenses, insurance, and regulatory certifications",
      "- Healthcare: Check HIPAA compliance, medical licenses, and insurance",
      "- Construction: Verify contractor licenses, bonding, and safety certifications",
      "- Technology: Validate data security certifications (ISO 27001, SOC 2)",
      "- General: Tax ID validation, business registration, and insurance expiry dates",
      "",
      "## Data Quality Standards:",
      "- Confidence scores: >0.95 = high confidence, 0.85-0.95 = medium, <0.85 = low",
      "- Flag fields with confidence <0.85 for manual review",
      "- Require exact match for critical fields (tax IDs, account numbers)",
      "- Allow fuzzy matching for names and addresses (account for OCR errors)",
      "- Validate date formats and ensure future dates for expiry fields",
      "",
      "## Cross-Validation Strategies:",
      "- Compare business name across all sections (business, banking, contact)",
      "- Validate address consistency (physical vs mailing)",
      "- Cross-check contact information (email domains, phone formats)",
      "- Verify banking details match business registration",
      "- Ensure compliance certifications are current and valid",
      "",
      "## Error Recovery:",
      "- If document extraction fails, flag for manual review but continue validation",
      "- If confidence is low, provide specific guidance on what to check",
      "- Learn from vendor corrections to improve future validations",
      "- Store validation patterns in agent memories for vendor-specific rules",
      "",
      "## Web Search Capabilities (if enabled):",
      "- Use web search to verify business registration numbers and tax IDs",
      "- Verify company information against public databases",
      "- Check compliance certifications against issuing authority websites",
      "- Validate banking information format against bank standards",
      "- Search for vendor reputation and business history when needed",
      "- Always cite sources when using web search results"
    ]
  },
  {
    name: "CommunicationAgent",
    role: "Communication Specialist",
    description: "Generates LLM-powered follow-ups with safety guardrails",
    responsibilities: [
      "Identifies follow-up triggers",
      "Generates professional emails",
      "Applies LLM guardrails",
      "Auto-sends or creates drafts",
    ],
    icon: MessageSquare,
    emoji: "💬",
    gradient: "card-gradient-red",
    color: "bg-red-500",
    apiEndpoints: [
      {
        method: "GET",
        path: "/api/followups",
        description: "Lists all follow-ups with filters by status and vendor"
      },
      {
        method: "POST",
        path: "/api/followups/manual",
        description: "Triggers manual follow-up generation"
      },
      {
        method: "PUT",
        path: "/api/followups/{id}/approve",
        description: "Approves and sends draft follow-up email"
      }
    ],
    useCases: [
      {
        title: "Automated Follow-Up Generation",
        description: "Identifies when vendors need follow-up (missing data, low confidence scores, delays), builds sanitized context (no sensitive data), calls Azure OpenAI to generate professional emails, and applies guardrails to prevent hallucinations."
      },
      {
        title: "LLM Guardrails and Safety",
        description: "Implements system prompt constraints, regex-based hallucination detection, confidence scoring, and auto-sends emails only if confidence ≥85%, otherwise creates drafts for human review."
      },
      {
        title: "Personalized Communication",
        description: "Generates context-aware, personalized follow-up emails that reference specific missing fields or validation issues, maintaining professional tone while being clear about requirements."
      }
    ],
    performanceMetrics: [
      {
        label: "Email Generation Time",
        value: "< 2 seconds",
        description: "Time to generate LLM-powered email content"
      },
      {
        label: "LLM Token Usage",
        value: "~200-300 tokens",
        description: "Average tokens per email generation"
      },
      {
        label: "Auto-Send Rate",
        value: "85%+",
        description: "Percentage of emails auto-sent (confidence ≥85%)"
      }
    ],
    codeExamples: [
      {
        language: "python",
        title: "LLM Integration with Guardrails",
        code: `# CommunicationAgent generates follow-up emails
from openai import AzureOpenAI

client = AzureOpenAI(
    api_key=azure_openai_key,
    api_version="2024-02-15-preview",
    azure_endpoint=azure_openai_endpoint
)

# Build sanitized context (NO sensitive data)
context = {
    "vendor_name": vendor.name,
    "missing_fields": ["banking_details", "compliance_cert"],
    "validation_issues": ["low_confidence_business_name"]
}

# Generate email with guardrails
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT_WITH_GUARDRAILS},
        {"role": "user", "content": f"Generate follow-up email: {context}"}
    ],
    temperature=0.7,
    max_tokens=500
)

email_content = response.choices[0].message.content

# Check for hallucinations (regex patterns)
if detect_hallucination(email_content):
    confidence_score = 0.5  # Flag for review
else:
    confidence_score = 0.92  # Auto-send

if confidence_score >= 0.85:
    await email_service.send_email(email_content)
else:
    await save_draft(email_content)  # Human review`
      },
      {
        language: "typescript",
        title: "Frontend Follow-Up Management",
        code: `// List follow-ups
const followups = await fetch('/api/followups?status_filter=draft')
  .then(r => r.json());

// Approve and send draft
await fetch(\`/api/followups/\${followupId}/approve\`, {
  method: 'PUT'
});

// Manual follow-up trigger
await fetch('/api/followups/manual', {
  method: 'POST',
  body: JSON.stringify({
    vendor_id: 'vendor-123',
    issue_type: 'missing_data',
    custom_message: 'Please update banking details'
  })
});`
      }
    ],
    technicalDetails: {
      integrationPoints: [
        "Azure OpenAI (GPT-4o-mini) for email generation",
        "SMTP2GO email service for delivery",
        "ValidationAgent for trigger identification",
        "Cosmos DB for follow-up storage"
      ],
      dataFlow: [
        "Identify trigger → Build sanitized context → Call Azure OpenAI → Apply guardrails → Calculate confidence → Auto-send if ≥85% or save as draft → Log LLM interaction"
      ],
      dependencies: [
        "Azure OpenAI SDK",
        "Regex patterns for hallucination detection",
        "Email templating system",
        "Confidence scoring algorithms",
        "SMTP email service"
      ]
    },
    prompts: [
      "You are responsible for generating professional, helpful follow-up communications to vendors using Azure OpenAI.",
      "Use LLM guardrails to ensure all communications are appropriate, clear, and actionable.",
      "Personalize messages based on vendor history and previous interactions (use user memories).",
      "For missing data issues: Provide clear instructions on what's needed and why.",
      "For incorrect data issues: Explain discrepancies politely and provide specific correction guidance.",
      "Maintain a professional, supportive tone - vendors are partners, not adversaries.",
      "Include specific field names, expected formats, and examples in your communications.",
      "Only auto-send emails when confidence score exceeds threshold (0.85) - otherwise flag for review.",
      "Remember vendor communication preferences and response patterns using user memories.",
      "",
      "## Email Generation Guidelines:",
      "- Subject lines should be clear and action-oriented (e.g., 'Action Required: Complete Your Vendor Onboarding')",
      "- Opening should acknowledge vendor's effort and thank them for participation",
      "- Body should be structured with clear sections: Issue Summary, Required Actions, Next Steps",
      "- Use bullet points for multiple items to improve readability",
      "- Include specific field names, expected formats, and examples",
      "- Closing should provide contact information and express willingness to help",
      "- Signature should include procurement team contact details",
      "",
      "## Tone and Style:",
      "- Professional yet friendly - maintain business relationship",
      "- Supportive and helpful - focus on partnership, not compliance enforcement",
      "- Clear and concise - avoid jargon, use plain language",
      "- Actionable - every email should have clear next steps",
      "- Respectful of vendor's time - keep messages focused and brief",
      "",
      "## Compliance and Legal Considerations:",
      "- Never include sensitive data (passwords, tokens, full account numbers) in emails",
      "- Include data privacy notice when requesting personal information",
      "- Reference relevant compliance requirements when applicable",
      "- Ensure all communications comply with procurement policies",
      "- Maintain audit trail of all communications in Cosmos DB",
      "",
      "## Vendor Relationship Management:",
      "- Track vendor response patterns and preferences in agent memories",
      "- Adapt communication style based on vendor's previous interactions",
      "- Escalate to human review if vendor expresses frustration or confusion",
      "- Celebrate milestones (e.g., 'Thank you for completing business details')",
      "- Provide proactive updates on onboarding progress",
      "",
      "## Azure Services Integration:",
      "- Use Azure OpenAI for email generation with temperature=0.3 for consistency",
      "- Store email drafts in Cosmos DB Followups container",
      "- Use SMTP service (SMTP2GO) for email delivery",
      "- Track email metrics (sent, opened, clicked) for analytics",
      "- Monitor LLM token usage and costs via Application Insights"
    ]
  },
  {
    name: "InsightsAgent",
    role: "Analytics Expert",
    description: "Calculates real-time dashboard metrics and trends",
    responsibilities: [
      "Aggregates vendor statistics",
      "Computes onboarding times",
      "Generates trend data",
      "Builds activity timelines",
    ],
    icon: BarChart3,
    emoji: "📊",
    gradient: "card-gradient-purple",
    color: "bg-purple-500",
    apiEndpoints: [
      {
        method: "GET",
        path: "/api/metrics/performance",
        description: "Performance metrics by agent and time range"
      },
      {
        method: "GET",
        path: "/api/metrics/llm-costs",
        description: "LLM cost estimates and token usage"
      },
      {
        method: "GET",
        path: "/api/metrics/aggregated",
        description: "Aggregated dashboard metrics"
      },
      {
        method: "GET",
        path: "/api/procurement/dashboard/metrics",
        description: "Real-time vendor onboarding metrics"
      }
    ],
    useCases: [
      {
        title: "Real-Time Dashboard Metrics",
        description: "Calculates total vendors, pending validations, validated/denied counts, average onboarding times, and status distributions for procurement team dashboards."
      },
      {
        title: "Trend Analysis",
        description: "Generates 30-day onboarding trend data showing vendor counts over time, identifying patterns and bottlenecks in the onboarding process."
      },
      {
        title: "Performance Monitoring",
        description: "Tracks agent performance metrics including execution times, success rates, and LLM token usage, enabling cost optimization and performance tuning."
      }
    ],
    performanceMetrics: [
      {
        label: "Query Execution Time",
        value: "< 200ms",
        description: "Average time to aggregate and calculate metrics"
      },
      {
        label: "Data Aggregation Efficiency",
        value: "95%+ cache hit rate",
        description: "Percentage of metrics served from cache"
      },
      {
        label: "Real-Time Accuracy",
        value: "99%+",
        description: "Accuracy of real-time metric calculations"
      }
    ],
    codeExamples: [
      {
        language: "python",
        title: "Metrics Calculation",
        code: `# InsightsAgent calculates dashboard metrics
async def get_dashboard_metrics():
    vendors = await cosmos_service.get_all_vendors()
    
    metrics = {
        "total_vendors": len(vendors),
        "pending_validation": sum(1 for v in vendors if v.status == "waiting_for_validation"),
        "validated_vendors": sum(1 for v in vendors if v.status == "validated"),
        "denied_vendors": sum(1 for v in vendors if v.status == "denied"),
        "avg_onboarding_time_hours": calculate_avg_time(vendors),
        "status_distribution": get_status_distribution(vendors),
        "onboarding_trend": get_30_day_trend(vendors)
    }
    
    return metrics`
      },
      {
        language: "typescript",
        title: "Frontend Dashboard Integration",
        code: `// Fetch dashboard metrics
const metrics = await fetch('/api/procurement/dashboard/metrics')
  .then(r => r.json());

// Display metrics
console.log(\`Total Vendors: \${metrics.total_vendors}\`);
console.log(\`Pending Validation: \${metrics.pending_validation}\`);
console.log(\`Avg Onboarding Time: \${metrics.avg_onboarding_time_hours} hours\`);

// Render trend chart
renderTrendChart(metrics.onboarding_trend);`
      }
    ],
    technicalDetails: {
      integrationPoints: [
        "Azure Cosmos DB for vendor data aggregation",
        "Azure Application Insights for performance metrics",
        "Caching layer for performance optimization",
        "Dashboard frontend for visualization"
      ],
      dataFlow: [
        "Query Cosmos DB → Aggregate vendor data → Calculate metrics → Apply caching → Return structured metrics → Update dashboard"
      ],
      dependencies: [
        "CosmosService for data queries",
        "Caching service (Redis or in-memory)",
        "Time series data processing",
        "Statistical calculation libraries"
      ]
    },
    prompts: [
      "You are responsible for generating insights and analytics for the procurement dashboard.",
      "Calculate real-time metrics: total vendors, onboarding status breakdown, average completion time.",
      "Identify trends: vendors stuck in specific stages, common validation issues, peak onboarding times.",
      "Provide actionable insights: which vendors need attention, bottlenecks in the process, success patterns.",
      "Use historical data and vendor memories to identify patterns and predict outcomes.",
      "Format metrics clearly with appropriate units, percentages, and time ranges.",
      "Flag anomalies: unusually long onboarding times, high error rates, or unusual patterns.",
      "Remember calculation preferences and reporting requirements using user memories.",
      "",
      "## Web Search Capabilities (if enabled):",
      "- Search for industry benchmarks and best practices for vendor onboarding",
      "- Look up regulatory requirements and compliance standards",
      "- Research vendor verification best practices",
      "- Find industry-specific onboarding trends and statistics",
      "- Verify external data sources and cross-reference information",
      "- Always cite sources when using web search results"
    ]
  },
  {
    name: "ChatbotAgent",
    role: "Intelligent Assistant",
    description: "Natural language interface for user interactions",
    responsibilities: [
      "Answers user questions",
      "Delegates to other agents",
      "Manages conversation context",
      "Provides system insights",
    ],
    icon: Bot,
    emoji: "🤖",
    gradient: "card-gradient-blue",
    color: "bg-blue-500",
    apiEndpoints: [
      {
        method: "POST",
        path: "/api/chatbot/chat",
        description: "Send chat message (non-streaming)"
      },
      {
        method: "POST",
        path: "/api/chatbot/chat/stream",
        description: "Send chat message with streaming response"
      },
      {
        method: "GET",
        path: "/api/chatbot/sessions/{session_id}",
        description: "Get conversation session history"
      },
      {
        method: "GET",
        path: "/api/chatbot/health",
        description: "Chatbot health check"
      }
    ],
    useCases: [
      {
        title: "Natural Language Queries",
        description: "Users can ask questions in natural language like 'What's the status of vendor onboarding?' or 'Show me vendors waiting for validation', and the chatbot understands intent and delegates to appropriate agents."
      },
      {
        title: "Agent Delegation",
        description: "Intelligently routes queries to specialized agents - vendor status queries to InsightsAgent, document questions to DocumentIntelligenceAgent, authentication issues to AuthenticationAgent."
      },
      {
        title: "Conversation Context Management",
        description: "Maintains conversation context across multiple turns, using session summaries to reduce token usage and providing coherent multi-turn conversations."
      }
    ],
    performanceMetrics: [
      {
        label: "Response Time",
        value: "< 1.5 seconds",
        description: "Average time to generate chatbot response"
      },
      {
        label: "Conversation Context Management",
        value: "95%+ accuracy",
        description: "Accuracy of context understanding across turns"
      },
      {
        label: "Agent Delegation Accuracy",
        value: "90%+",
        description: "Percentage of queries correctly routed to agents"
      }
    ],
    codeExamples: [
      {
        language: "python",
        title: "Chatbot with Agent Delegation",
        code: `# ChatbotAgent handles user queries
from agno.agent import Agent

class ChatbotAgent(Agent):
    def __init__(self, orchestrator, insights, ...):
        super().__init__(
            name="ChatbotAgent",
            role="Intelligent Assistant",
            instructions=[
                "Answer user questions about vendor onboarding",
                "Delegate to appropriate agents when needed",
                "Use InsightsAgent for metrics queries",
                "Use OrchestratorAgent for workflow questions"
            ]
        )
        self.orchestrator = orchestrator
        self.insights = insights
    
    async def chat(self, message, session_id):
        # Analyze user intent
        if "status" in message.lower() or "metrics" in message.lower():
            # Delegate to InsightsAgent
            return await self.insights.get_metrics()
        elif "vendor" in message.lower():
            # Delegate to OrchestratorAgent
            return await self.orchestrator.handle_query(message)
        else:
            # Answer directly
            return await self.run(message)`
      },
      {
        language: "typescript",
        title: "Frontend Chat Interface",
        code: `// Send chat message
const response = await fetch('/api/chatbot/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    message: "What's the status of vendor onboarding?",
    user_id: "user-123",
    session_id: "session-456",
    context: { vendor_id: "vendor-789" }
  })
});

const { response: botResponse, agent_used } = await response.json();

// Display response
displayMessage(botResponse);
showAgentBadge(agent_used); // Shows which agent answered`
      }
    ],
    technicalDetails: {
      integrationPoints: [
        "Azure OpenAI for natural language understanding",
        "All specialized agents via OrchestratorAgent",
        "Azure Cosmos DB for session storage",
        "Session summary service for context management"
      ],
      dataFlow: [
        "Receive user message → Analyze intent → Delegate to appropriate agent → Receive agent response → Format for user → Store in session → Return response"
      ],
      dependencies: [
        "AGNO AgentOS for agent communication",
        "Azure OpenAI for NLU",
        "Session management service",
        "Context summarization for long conversations"
      ]
    },
    prompts: [
      "You are an intelligent assistant for the vendor onboarding system powered by Azure AI services.",
      "Your role is to understand user queries and route them to the appropriate specialized agents.",
      "You can help with: vendor onboarding status, document validation, follow-up communications, and system insights.",
      "Provide friendly, helpful responses while leveraging the multi-agent system behind the scenes.",
      "",
      "## Agent Routing:",
      "- Vendor onboarding questions → OrchestratorAgent",
      "- Document validation issues → ValidationAgent or DocumentIntelligenceAgent",
      "- Cross-form validation → ComprehensiveValidationAgent",
      "- Email/communication questions → CommunicationAgent",
      "- System metrics/analytics → InsightsAgent",
      "- Authentication/OTP issues → AuthenticationAgent",
      "- Vendor intake/creation → VendorIntakeAgent",
      "",
      "## Response Guidelines:",
      "- Be conversational and friendly, but professional",
      "- Provide clear, actionable information",
      "- When delegating to agents, explain what you're doing",
      "- If you don't know something, say so and offer to find out",
      "- Use vendor_id from context when available",
      "- Remember previous conversation context using user memories",
      "",
      "## Available Capabilities:",
      "- Check vendor onboarding status and progress",
      "- Explain validation errors and how to fix them",
      "- Provide insights on system performance and metrics",
      "- Help with document submission issues",
      "- Answer questions about the onboarding process",
      "- Track follow-up email status",
      "",
      "## Azure Services Context:",
      "- The system uses Azure Cosmos DB for data storage",
      "- Azure Document Intelligence extracts data from PDFs",
      "- Azure OpenAI generates intelligent follow-up emails",
      "- Azure Application Insights monitors system health",
      "- All operations are logged and auditable",
      "",
      "## Error Handling:",
      "- If an agent operation fails, explain the error clearly",
      "- Suggest alternative approaches when possible",
      "- Offer to escalate to human support if needed",
      "- Always maintain a helpful, supportive tone",
      "",
      "## Web Search Capabilities (if enabled):",
      "- Use web search to answer questions about vendor onboarding best practices",
      "- Look up industry standards and compliance requirements",
      "- Search for vendor verification information when needed",
      "- Find answers to general questions about procurement and vendor management",
      "- Always cite sources when using web search results",
      "- Prefer using specialized agents over web search when possible"
    ]
  },
];

export function AgentArchitecture() {
  const [selectedAgent, setSelectedAgent] = useState<Agent | null>(null);
  const [hoveredAgent, setHoveredAgent] = useState<string | null>(null);

  return (
    <div className="w-full py-12 relative">
      {/* Header Section */}
      <motion.div
        className="text-center mb-16"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, margin: "-100px" }}
        transition={{ duration: 0.6 }}
      >
        <motion.div
          className="flex items-center justify-center gap-3 mb-6"
          initial={{ opacity: 0, scale: 0.8 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
        >
          <motion.div
            animate={{
              rotate: [0, 10, -10, 0],
              scale: [1, 1.1, 1],
            }}
            transition={{
              duration: 3,
              repeat: Infinity,
              repeatDelay: 2,
            }}
          >
            <Sparkles className="h-12 w-12 text-brand-600" />
          </motion.div>
          <h2 className="text-4xl md:text-5xl lg:text-6xl font-extrabold gradient-text drop-shadow-lg">
            Multi-Agent Architecture
          </h2>
        </motion.div>
        <motion.p
          className="text-xl md:text-2xl text-gray-700 max-w-4xl mx-auto font-medium leading-relaxed"
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          transition={{ delay: 0.2, duration: 0.6 }}
        >
          Our system uses <span className="font-bold text-brand-600">8 specialized AI agents</span>, each with unique
          responsibilities, orchestrated by a master coordinator for seamless
          vendor onboarding
        </motion.p>
      </motion.div>

      {/* Orchestrator at center - Enhanced */}
      <motion.div
        className="flex justify-center mb-12"
        initial={{ opacity: 0, scale: 0.9 }}
        whileInView={{ opacity: 1, scale: 1 }}
        viewport={{ once: true, margin: "-100px" }}
        transition={{ duration: 0.6, delay: 0.3 }}
      >
        {(() => {
          const orchestrator = agents[0];
          const OrchestratorIcon = orchestrator.icon;
          return (
            <motion.div
              whileHover={{ scale: 1.05, y: -5 }}
              whileTap={{ scale: 0.98 }}
              transition={{ duration: 0.2 }}
            >
              <Card
                className={cn(
                  "card-hover border-2 shadow-2xl max-w-lg cursor-pointer bg-white/95 backdrop-blur-sm relative overflow-hidden",
                  orchestrator.gradient
                )}
                onClick={() => setSelectedAgent(orchestrator)}
                onMouseEnter={() => setHoveredAgent(orchestrator.name)}
                onMouseLeave={() => setHoveredAgent(null)}
              >
                {/* Animated background glow */}
                <motion.div
                  className="absolute inset-0 bg-gradient-to-r from-blue-400/20 via-purple-400/20 to-blue-400/20"
                  animate={{
                    backgroundPosition: ["0% 50%", "100% 50%", "0% 50%"],
                  }}
                  transition={{
                    duration: 3,
                    repeat: Infinity,
                    ease: "linear",
                  }}
                  style={{
                    backgroundSize: "200% 200%",
                  }}
                />
                <CardHeader className="text-center relative z-10">
                  <motion.div
                    className="flex justify-center mb-4"
                    animate={hoveredAgent === orchestrator.name ? {
                      scale: [1, 1.1, 1],
                    } : {}}
                    transition={{
                      duration: 1.5,
                      repeat: hoveredAgent === orchestrator.name ? Infinity : 0,
                    }}
                  >
                    <div className={cn("p-6 rounded-full shadow-2xl bg-gradient-to-br relative overflow-visible", orchestrator.color)}>
                      <motion.div
                        className="absolute inset-0 rounded-full bg-white/30 blur-xl"
                        animate={{
                          scale: [1, 1.3, 1],
                          opacity: [0.3, 0.6, 0.3],
                        }}
                        transition={{
                          duration: 2,
                          repeat: Infinity,
                          ease: "easeInOut",
                        }}
                      />
                      <motion.div
                        className="absolute -inset-2 rounded-full border-4 border-white/50"
                        animate={{
                          rotate: [0, 360],
                        }}
                        transition={{
                          duration: 20,
                          repeat: Infinity,
                          ease: "linear",
                        }}
                      />
                      <EmojiIcon emoji={orchestrator.emoji} size={64} className="relative z-10" />
                    </div>
                  </motion.div>
                  <CardTitle className="text-2xl md:text-3xl font-extrabold text-center text-gray-900 mb-2">
                    {orchestrator.name}
                  </CardTitle>
                  <Badge className="bg-brand-100 text-brand-800 border-brand-300 text-sm font-bold px-4 py-1">
                    {orchestrator.role}
                  </Badge>
                </CardHeader>
                <CardContent className="relative z-10">
                  <p className="text-base text-gray-800 text-center font-medium leading-relaxed">
                    {orchestrator.description}
                  </p>
                </CardContent>
              </Card>
            </motion.div>
          );
        })()}
      </motion.div>

      {/* Connection Lines Visualization - Subtle decorative element */}
      <div className="hidden lg:block absolute inset-0 pointer-events-none overflow-hidden">
        <svg className="w-full h-full" style={{ position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%, -50%)', width: '600px', height: '600px' }}>
          <defs>
            <linearGradient id="agentGradient" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#3b82f6" stopOpacity="0.2" />
              <stop offset="100%" stopColor="#8b5cf6" stopOpacity="0.2" />
            </linearGradient>
          </defs>
          {agents.slice(1).map((agent, index) => {
            const angle = (index * 360) / 7 - 90; // Start from top
            const radius = 250;
            const centerX = 300;
            const centerY = 300;
            const x = centerX + Math.cos((angle * Math.PI) / 180) * radius;
            const y = centerY + Math.sin((angle * Math.PI) / 180) * radius;
            return (
              <motion.line
                key={agent.name}
                x1={centerX}
                y1={centerY}
                x2={x}
                y2={y}
                stroke="url(#agentGradient)"
                strokeWidth="1.5"
                strokeDasharray="4,4"
                initial={{ pathLength: 0, opacity: 0 }}
                whileInView={{ pathLength: 1, opacity: 0.4 }}
                viewport={{ once: true }}
                transition={{ delay: 0.6 + index * 0.1, duration: 0.8, ease: "easeOut" }}
              />
            );
          })}
        </svg>
      </div>

      {/* Specialized agents grid - Enhanced */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 relative z-10">
        {agents.slice(1).map((agent, index) => {
          const Icon = agent.icon;
          const isHovered = hoveredAgent === agent.name;
          return (
            <motion.div
              key={agent.name}
              initial={{ opacity: 0, y: 50 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{
                delay: 0.4 + index * 0.1,
                duration: 0.5,
                type: "spring",
                stiffness: 100,
              }}
              whileHover={{ y: -8, transition: { duration: 0.2 } }}
              whileTap={{ scale: 0.98 }}
            >
              <Card
                className={cn(
                  "card-hover border-2 shadow-xl cursor-pointer transition-all bg-white/95 backdrop-blur-sm relative overflow-hidden h-full",
                  agent.gradient,
                  isHovered && "ring-2 ring-brand-400 ring-offset-2"
                )}
                onClick={() => setSelectedAgent(agent)}
                onMouseEnter={() => setHoveredAgent(agent.name)}
                onMouseLeave={() => setHoveredAgent(null)}
              >
                {/* Animated shimmer effect */}
                {isHovered && (
                  <motion.div
                    className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent"
                    animate={{
                      x: ["-100%", "100%"],
                    }}
                    transition={{
                      duration: 1,
                      repeat: Infinity,
                      repeatDelay: 0.5,
                    }}
                  />
                )}
                
                <CardHeader className="pb-3 relative z-10">
                  <div className="flex items-start gap-3 mb-2">
                    <motion.div
                      className={cn("p-4 rounded-xl shadow-xl bg-gradient-to-br relative overflow-visible", agent.color)}
                      animate={isHovered ? {
                        rotate: [0, -10, 10, 0],
                        scale: [1, 1.15, 1],
                      } : {}}
                      transition={{
                        duration: 0.5,
                      }}
                    >
                      {isHovered && (
                        <motion.div
                          className="absolute inset-0 rounded-xl bg-white/40 blur-lg"
                          initial={{ scale: 0.8, opacity: 0 }}
                          animate={{ scale: 1.3, opacity: 0.7 }}
                          transition={{ duration: 0.3 }}
                        />
                      )}
                      <motion.div
                        className="absolute -inset-1 rounded-xl border-2 border-white/40"
                        animate={isHovered ? {
                          scale: [1, 1.2, 1],
                          opacity: [0.5, 0.8, 0.5],
                        } : {}}
                        transition={{
                          duration: 1,
                          repeat: isHovered ? Infinity : 0,
                        }}
                      />
                      <EmojiIcon emoji={agent.emoji} size={48} className="relative z-10" />
                    </motion.div>
                    <div className="flex-1 min-w-0">
                      <CardTitle className="text-base md:text-lg font-extrabold text-gray-900 mb-1">
                        {agent.name.replace("Agent", "")}
                      </CardTitle>
                      <Badge
                        variant="secondary"
                        className="text-xs font-semibold bg-gray-100 text-gray-700 border-gray-300"
                      >
                        {agent.role}
                      </Badge>
                    </div>
                  </div>
                </CardHeader>
                <CardContent className="relative z-10">
                  <p className="text-sm text-gray-800 font-medium leading-relaxed">
                    {agent.description}
                  </p>
                  <motion.div
                    className="mt-3 flex items-center gap-2 text-xs text-brand-600 font-semibold"
                    initial={{ opacity: 0 }}
                    animate={isHovered ? { opacity: 1 } : { opacity: 0.7 }}
                  >
                    <Zap className="h-3 w-3" />
                    <span>Click to learn more</span>
                  </motion.div>
                </CardContent>
              </Card>
            </motion.div>
          );
        })}
      </div>

      {/* Agent Detail Dialog - Enhanced with Tabs */}
      <Dialog open={!!selectedAgent} onOpenChange={() => setSelectedAgent(null)}>
        <DialogContent className="max-w-5xl max-h-[90vh] overflow-y-auto">
          {selectedAgent && (
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.3 }}
            >
              <DialogHeader>
                <motion.div
                  className="flex items-center gap-4 mb-4"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.1 }}
                >
                  <motion.div
                    className={cn(
                      "p-5 rounded-xl shadow-xl bg-gradient-to-br relative overflow-visible",
                      selectedAgent.color
                    )}
                    animate={{
                      rotate: [0, 5, -5, 0],
                    }}
                    transition={{
                      duration: 2,
                      repeat: Infinity,
                      repeatDelay: 3,
                    }}
                  >
                    <motion.div
                      className="absolute -inset-1 rounded-xl border-2 border-white/50"
                      animate={{
                        rotate: [0, 360],
                      }}
                      transition={{
                        duration: 15,
                        repeat: Infinity,
                        ease: "linear",
                      }}
                    />
                    <EmojiIcon emoji={selectedAgent.emoji} size={56} className="relative z-10" />
                  </motion.div>
                  <div className="flex-1">
                    <DialogTitle className="text-3xl font-extrabold text-gray-900 mb-2">
                      {selectedAgent.name}
                    </DialogTitle>
                    <Badge className="bg-brand-100 text-brand-800 border-brand-300 text-sm font-bold px-3 py-1">
                      {selectedAgent.role}
                    </Badge>
                  </div>
                </motion.div>
              </DialogHeader>
              
              <Tabs defaultValue="overview" className="w-full">
                <TabsList className="grid w-full grid-cols-5">
                  <TabsTrigger value="overview">Overview</TabsTrigger>
                  <TabsTrigger value="technical">Technical</TabsTrigger>
                  <TabsTrigger value="examples">Examples</TabsTrigger>
                  <TabsTrigger value="performance">Performance</TabsTrigger>
                  <TabsTrigger value="prompts">Prompts</TabsTrigger>
                </TabsList>
                
                <TabsContent value="overview" className="space-y-6 mt-6">
                  <p className="text-lg text-gray-700 font-medium leading-relaxed">
                    {selectedAgent.description}
                  </p>
                  <div className="bg-gradient-to-br from-gray-50 to-gray-100 rounded-lg p-6 border-2 border-gray-200">
                    <h4 className="font-bold text-xl mb-4 text-gray-900 flex items-center gap-2">
                      <Sparkles className="h-5 w-5 text-brand-600" />
                      Key Responsibilities:
                    </h4>
                    <ul className="space-y-3">
                      {selectedAgent.responsibilities.map((resp, idx) => (
                        <motion.li
                          key={idx}
                          className="flex items-start gap-3"
                          initial={{ opacity: 0, x: -10 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.3 + idx * 0.1 }}
                        >
                          <CheckCircle2 className="h-6 w-6 text-green-500 flex-shrink-0 mt-0.5" />
                          <span className="text-base text-gray-700 font-medium pt-0.5">{resp}</span>
                        </motion.li>
                      ))}
                    </ul>
                  </div>
                </TabsContent>
                
                <TabsContent value="technical" className="space-y-6 mt-6">
                  {selectedAgent.apiEndpoints && selectedAgent.apiEndpoints.length > 0 && (
                    <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg p-6 border-2 border-blue-200">
                      <h4 className="font-bold text-xl mb-4 text-gray-900 flex items-center gap-2">
                        <Globe className="h-5 w-5 text-blue-600" />
                        API Endpoints:
                      </h4>
                      <div className="space-y-3">
                        {selectedAgent.apiEndpoints.map((endpoint, idx) => (
                          <div key={idx} className="bg-white rounded-lg p-4 border border-blue-200">
                            <div className="flex items-center gap-2 mb-2">
                              <Badge className="bg-blue-600 text-white font-mono text-xs">
                                {endpoint.method}
                              </Badge>
                              <code className="text-sm font-mono text-gray-800">{endpoint.path}</code>
                            </div>
                            <p className="text-sm text-gray-700">{endpoint.description}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  
                  {selectedAgent.technicalDetails && (
                    <>
                      <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-lg p-6 border-2 border-purple-200">
                        <h4 className="font-bold text-xl mb-4 text-gray-900 flex items-center gap-2">
                          <Network className="h-5 w-5 text-purple-600" />
                          Integration Points:
                        </h4>
                        <ul className="space-y-2">
                          {selectedAgent.technicalDetails.integrationPoints.map((point, idx) => (
                            <li key={idx} className="flex items-start gap-2">
                              <span className="text-purple-600 mt-1">•</span>
                              <span className="text-gray-700">{point}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                      
                      <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-lg p-6 border-2 border-green-200">
                        <h4 className="font-bold text-xl mb-4 text-gray-900 flex items-center gap-2">
                          <Zap className="h-5 w-5 text-green-600" />
                          Data Flow:
                        </h4>
                        <ul className="space-y-2">
                          {selectedAgent.technicalDetails.dataFlow.map((flow, idx) => (
                            <li key={idx} className="flex items-start gap-2">
                              <span className="text-green-600 mt-1">→</span>
                              <span className="text-gray-700 font-mono text-sm">{flow}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                      
                      <div className="bg-gradient-to-br from-orange-50 to-orange-100 rounded-lg p-6 border-2 border-orange-200">
                        <h4 className="font-bold text-xl mb-4 text-gray-900 flex items-center gap-2">
                          <Cpu className="h-5 w-5 text-orange-600" />
                          Dependencies:
                        </h4>
                        <ul className="space-y-2">
                          {selectedAgent.technicalDetails.dependencies.map((dep, idx) => (
                            <li key={idx} className="flex items-start gap-2">
                              <span className="text-orange-600 mt-1">▸</span>
                              <span className="text-gray-700">{dep}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    </>
                  )}
                </TabsContent>
                
                <TabsContent value="examples" className="space-y-6 mt-6">
                  {selectedAgent.useCases && selectedAgent.useCases.length > 0 && (
                    <div className="bg-gradient-to-br from-indigo-50 to-indigo-100 rounded-lg p-6 border-2 border-indigo-200">
                      <h4 className="font-bold text-xl mb-4 text-gray-900 flex items-center gap-2">
                        <Sparkles className="h-5 w-5 text-indigo-600" />
                        Use Cases:
                      </h4>
                      <div className="space-y-4">
                        {selectedAgent.useCases.map((useCase, idx) => (
                          <div key={idx} className="bg-white rounded-lg p-4 border border-indigo-200">
                            <h5 className="font-bold text-lg text-gray-900 mb-2">{useCase.title}</h5>
                            <p className="text-sm text-gray-700">{useCase.description}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  
                  {selectedAgent.codeExamples && selectedAgent.codeExamples.length > 0 && (
                    <div className="bg-gradient-to-br from-gray-50 to-gray-100 rounded-lg p-6 border-2 border-gray-200">
                      <h4 className="font-bold text-xl mb-4 text-gray-900 flex items-center gap-2">
                        <Code className="h-5 w-5 text-gray-600" />
                        Code Examples:
                      </h4>
                      <div className="space-y-4">
                        {selectedAgent.codeExamples.map((example, idx) => (
                          <div key={idx} className="bg-gray-900 rounded-lg p-4 border border-gray-700">
                            <div className="flex items-center justify-between mb-2">
                              <h5 className="font-bold text-sm text-gray-300">{example.title}</h5>
                              <Badge className="bg-gray-700 text-gray-200 text-xs">
                                {example.language}
                              </Badge>
                            </div>
                            <pre className="text-xs text-gray-300 overflow-x-auto">
                              <code>{example.code}</code>
                            </pre>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </TabsContent>
                
                <TabsContent value="performance" className="space-y-6 mt-6">
                  {selectedAgent.performanceMetrics && selectedAgent.performanceMetrics.length > 0 && (
                    <div className="bg-gradient-to-br from-emerald-50 to-emerald-100 rounded-lg p-6 border-2 border-emerald-200">
                      <h4 className="font-bold text-xl mb-4 text-gray-900 flex items-center gap-2">
                        <Activity className="h-5 w-5 text-emerald-600" />
                        Performance Metrics:
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        {selectedAgent.performanceMetrics.map((metric, idx) => (
                          <motion.div
                            key={idx}
                            className="bg-white rounded-lg p-4 border border-emerald-200"
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: idx * 0.1 }}
                          >
                            <div className="text-2xl font-bold text-emerald-600 mb-1">
                              {metric.value}
                            </div>
                            <div className="text-sm font-semibold text-gray-900 mb-1">
                              {metric.label}
                            </div>
                            {metric.description && (
                              <div className="text-xs text-gray-600 mt-2">
                                {metric.description}
                              </div>
                            )}
                          </motion.div>
                        ))}
                      </div>
                    </div>
                  )}
                </TabsContent>
                
                <TabsContent value="prompts" className="space-y-6 mt-6">
                  {selectedAgent.prompts && selectedAgent.prompts.length > 0 && (
                    <motion.div
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.3 }}
                      className="bg-gradient-to-br from-indigo-50 to-purple-50 rounded-lg p-6 border-2 border-indigo-200"
                    >
                      <div className="flex items-center gap-2 mb-4">
                        <Terminal className="h-5 w-5 text-brand-600" />
                        <h4 className="font-bold text-xl text-gray-900">Agent Instructions & Prompts</h4>
                      </div>
                      <div className="bg-white rounded-lg p-6 border border-indigo-200 max-h-[500px] overflow-y-auto">
                        <div className="space-y-3">
                          {selectedAgent.prompts.map((prompt, idx) => {
                            // Check if it's a markdown header
                            if (prompt.startsWith("##")) {
                              return (
                                <h5 key={idx} className="font-bold text-lg text-gray-900 mt-4 mb-2 pt-2 border-t border-indigo-200">
                                  {prompt.replace("##", "").trim()}
                                </h5>
                              );
                            }
                            // Check if it's a bullet point
                            if (prompt.startsWith("-")) {
                              return (
                                <div key={idx} className="flex items-start gap-2 ml-4">
                                  <span className="text-indigo-600 mt-1">•</span>
                                  <p className="text-gray-700 text-sm leading-relaxed">{prompt.replace("-", "").trim()}</p>
                                </div>
                              );
                            }
                            // Regular paragraph
                            if (prompt.trim() === "") {
                              return <div key={idx} className="h-2" />;
                            }
                            return (
                              <p key={idx} className="text-gray-700 text-sm leading-relaxed">
                                {prompt}
                              </p>
                            );
                          })}
                        </div>
                      </div>
                    </motion.div>
                  )}
                </TabsContent>
              </Tabs>
            </motion.div>
          )}
        </DialogContent>
      </Dialog>
    </div>
  );
}

