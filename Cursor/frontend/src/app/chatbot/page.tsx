"use client";

import { ChatInterface } from "@/components/chatbot/ChatInterface";

export default function ChatbotPage() {
  return (
    <div className="container mx-auto h-screen flex flex-col py-4">
      <div className="mb-4">
        <h1 className="text-3xl font-bold">Intelligent Assistant</h1>
        <p className="text-muted-foreground">
          Ask me about vendor onboarding, validation issues, or system insights
        </p>
      </div>
      <div className="flex-1 border rounded-lg overflow-hidden">
        <ChatInterface />
      </div>
    </div>
  );
}

