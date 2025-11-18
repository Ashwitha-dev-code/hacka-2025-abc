"use client";

import React, { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { motion, useInView, useScroll, useTransform } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { WorkflowDiagram } from "@/components/landing/WorkflowDiagram";
import { AgentArchitecture } from "@/components/landing/AgentArchitecture";
import { Differentiators } from "@/components/landing/Differentiators";
import { ArchitectureOverview } from "@/components/landing/ArchitectureOverview";
import { TechStack } from "@/components/landing/TechStack";
import { ArchitectureDialog } from "@/components/landing/ArchitectureDialog";
import {
  FileText,
  MessageSquare,
  BarChart3,
  Shield,
  Network,
  Bot,
  ArrowRight,
  Sparkles,
  Zap,
  CheckCircle2,
  Building2,
  LogIn,
  ChevronDown,
} from "lucide-react";

// Section wrapper with scroll animation
function SectionWrapper({ children }: { children: React.ReactNode }) {
  const ref = useRef(null);
  const isInView = useInView(ref, { once: true, margin: "-100px" });

  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 50 }}
      animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 50 }}
      transition={{ duration: 0.6 }}
    >
      {children}
    </motion.div>
  );
}

// Animated counter component
function AnimatedCounter({ value, suffix = "" }: { value: number | string; suffix?: string }) {
  const [count, setCount] = useState(0);
  const ref = useRef(null);
  const isInView = useInView(ref, { once: true, margin: "-100px" });

  useEffect(() => {
    if (isInView && typeof value === "number") {
      const duration = 2000;
      const steps = 60;
      const increment = value / steps;
      const stepDuration = duration / steps;

      let current = 0;
      const timer = setInterval(() => {
        current += increment;
        if (current >= value) {
          setCount(value);
          clearInterval(timer);
        } else {
          setCount(Math.floor(current));
        }
      }, stepDuration);

      return () => clearInterval(timer);
    } else if (isInView && typeof value === "string") {
      setCount(value as any);
    }
  }, [isInView, value]);

  return <span ref={ref}>{count}{suffix}</span>;
}

// Floating particle component
function FloatingParticle({ delay = 0, duration = 20, size = 200, color = "blue" }: { delay?: number; duration?: number; size?: number; color?: string }) {
  const colorClasses = {
    blue: "bg-blue-200/20",
    purple: "bg-purple-200/20",
    pink: "bg-pink-200/20",
  };

  return (
    <motion.div
      className={`absolute ${colorClasses[color as keyof typeof colorClasses]} rounded-full blur-3xl`}
      style={{ width: size, height: size }}
      animate={{
        y: [0, -30, 0],
        x: [0, 20, 0],
        scale: [1, 1.1, 1],
      }}
      transition={{
        duration,
        delay,
        repeat: Infinity,
        ease: "easeInOut",
      }}
    />
  );
}

export default function Home() {
  const heroRef = useRef(null);
  const { scrollYProgress } = useScroll();
  const y = useTransform(scrollYProgress, [0, 1], [0, -50]);
  const opacity = useTransform(scrollYProgress, [0, 0.5], [1, 0]);
  const [architectureDialogOpen, setArchitectureDialogOpen] = useState(false);


  return (
    <main className="min-h-screen bg-gradient-hero">
      {/* Hero Section */}
      <motion.section
        ref={heroRef}
        className="relative overflow-hidden min-h-[90vh] flex items-center"
        style={{ y, opacity }}
      >
        {/* Animated gradient background */}
        <motion.div
          className="absolute inset-0 bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50"
          animate={{
            backgroundPosition: ["0% 0%", "100% 100%"],
          }}
          transition={{
            duration: 20,
            repeat: Infinity,
            repeatType: "reverse",
          }}
        />
        <motion.div
          className="absolute inset-0 bg-[radial-gradient(circle_at_30%_20%,rgba(14,165,233,0.15),transparent_50%)]"
          animate={{
            scale: [1, 1.2, 1],
            opacity: [0.15, 0.25, 0.15],
          }}
          transition={{
            duration: 8,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />
        <motion.div
          className="absolute inset-0 bg-[radial-gradient(circle_at_70%_80%,rgba(139,92,246,0.15),transparent_50%)]"
          animate={{
            scale: [1, 1.3, 1],
            opacity: [0.15, 0.25, 0.15],
          }}
          transition={{
            duration: 10,
            repeat: Infinity,
            ease: "easeInOut",
            delay: 1,
          }}
        />
        
        {/* Enhanced floating particles */}
        <div className="absolute inset-0 overflow-hidden">
          <FloatingParticle delay={0} duration={15} size={288} color="blue" />
          <FloatingParticle delay={2} duration={18} size={384} color="purple" />
          <FloatingParticle delay={4} duration={20} size={256} color="pink" />
        </div>

        <div className="container mx-auto px-4 py-24 relative z-10">
          <div className="max-w-5xl mx-auto text-center">
            <motion.div
              className="flex items-center justify-center gap-2 mb-8"
              initial={{ opacity: 0, y: -20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
            >
              <motion.div
                className="relative"
                animate={{
                  rotate: [0, 10, -10, 0],
                }}
                transition={{
                  duration: 3,
                  repeat: Infinity,
                  repeatDelay: 2,
                }}
              >
                <Sparkles className="h-10 w-10 text-brand-600" />
                <motion.div
                  className="absolute inset-0 bg-brand-600/20 blur-xl"
                  animate={{
                    scale: [1, 1.5, 1],
                    opacity: [0.2, 0.5, 0.2],
                  }}
                  transition={{
                    duration: 2,
                    repeat: Infinity,
                    ease: "easeInOut",
                  }}
                />
              </motion.div>
              <motion.div
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.2, duration: 0.5 }}
              >
                <Badge className="bg-white/90 backdrop-blur-sm text-brand-800 border-2 border-brand-300 px-6 py-2 text-sm font-semibold shadow-lg">
                  Multi-Agent AI System
                </Badge>
              </motion.div>
            </motion.div>
            <motion.h1
              className="text-6xl md:text-7xl lg:text-8xl font-extrabold gradient-text mb-8 leading-tight drop-shadow-lg"
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.3 }}
            >
              Intelligent Vendor
              <br />
              <motion.span
                className="bg-gradient-to-r from-brand-600 via-purple-600 to-pink-600 bg-clip-text text-transparent"
                animate={{
                  backgroundPosition: ["0% 50%", "100% 50%", "0% 50%"],
                }}
                transition={{
                  duration: 5,
                  repeat: Infinity,
                  ease: "linear",
                }}
                style={{
                  backgroundSize: "200% 200%",
                }}
              >
                Onboarding Platform
              </motion.span>
            </motion.h1>
            <motion.p
              className="text-2xl md:text-3xl text-gray-800 mb-6 font-bold drop-shadow-sm"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.5 }}
            >
              Powered by <AnimatedCounter value={8} /> Specialized AI Agents
            </motion.p>
            <motion.p
              className="text-xl md:text-2xl text-gray-700 mb-12 max-w-3xl mx-auto leading-relaxed font-medium"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.7 }}
            >
              Transform vendor onboarding with automated document validation,
              intelligent follow-ups, and real-time insights. Our multi-agent
              architecture ensures accuracy, speed, and compliance.
            </motion.p>

            {/* Key Metrics */}
            <motion.div
              className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-16 max-w-5xl mx-auto"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.9, duration: 0.6 }}
            >
              {[
                { value: 8, label: "AI Agents", sublabel: "Specialized", color: "blue", gradient: "from-blue-600 to-blue-800" },
                { value: "90%+", label: "Accuracy", sublabel: "Validation", color: "green", gradient: "from-green-600 to-green-800" },
                { value: "3x", label: "Faster", sublabel: "Processing", color: "purple", gradient: "from-purple-600 to-purple-800" },
                { value: "100%", label: "Automated", sublabel: "Workflow", color: "orange", gradient: "from-orange-600 to-orange-800" },
              ].map((metric, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 30, scale: 0.9 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  transition={{
                    delay: 1 + index * 0.1,
                    duration: 0.5,
                    type: "spring",
                    stiffness: 100,
                  }}
                  whileHover={{
                    scale: 1.05,
                    y: -5,
                    transition: { duration: 0.2 },
                  }}
                >
                  <Card className={`card-gradient-${metric.color} border-2 shadow-xl bg-white/80 backdrop-blur-sm`}>
                    <CardContent className="pt-6 pb-6">
                      <motion.div
                        className={`text-4xl md:text-5xl font-extrabold bg-gradient-to-r ${metric.gradient} bg-clip-text text-transparent mb-2`}
                        initial={{ scale: 0 }}
                        animate={{ scale: 1 }}
                        transition={{
                          delay: 1.2 + index * 0.1,
                          type: "spring",
                          stiffness: 200,
                        }}
                      >
                        {typeof metric.value === "number" ? (
                          <AnimatedCounter value={metric.value} />
                        ) : (
                          metric.value
                        )}
                      </motion.div>
                      <p className="text-sm md:text-base text-gray-800 font-bold">
                        {metric.label}
                      </p>
                      <p className="text-xs text-gray-600 mt-1">{metric.sublabel}</p>
                    </CardContent>
                  </Card>
                </motion.div>
              ))}
            </motion.div>

            {/* CTAs */}
            <motion.div
              className="flex flex-col sm:flex-row gap-4 justify-center items-center"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 1.4, duration: 0.6 }}
            >
              <motion.div
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <DropdownMenu>
                  <DropdownMenuTrigger asChild>
                    <Button
                      size="lg"
                      className="btn-gradient text-lg px-8 py-6 h-auto relative overflow-hidden group"
                    >
                      <motion.span
                        className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent"
                        animate={{
                          x: ["-100%", "100%"],
                        }}
                        transition={{
                          duration: 2,
                          repeat: Infinity,
                          repeatDelay: 1,
                        }}
                      />
                      <span className="relative z-10 flex items-center">
                        Get Started
                        <motion.div
                          animate={{ y: [0, 3, 0] }}
                          transition={{
                            duration: 1.5,
                            repeat: Infinity,
                            ease: "easeInOut",
                          }}
                        >
                          <ChevronDown className="ml-2 h-5 w-5" />
                        </motion.div>
                      </span>
                    </Button>
                  </DropdownMenuTrigger>
                  <DropdownMenuContent align="center" className="w-56">
                    <DropdownMenuItem asChild>
                      <Link
                        href="/auth/admin/login"
                        className="flex items-center cursor-pointer"
                      >
                        <Building2 className="mr-2 h-4 w-4" />
                        <span>Admin Login</span>
                      </Link>
                    </DropdownMenuItem>
                    <DropdownMenuSeparator />
                    <DropdownMenuItem asChild>
                      <Link
                        href="/auth/vendor/login"
                        className="flex items-center cursor-pointer"
                      >
                        <LogIn className="mr-2 h-4 w-4" />
                        <span>Vendor Login</span>
                      </Link>
                    </DropdownMenuItem>
                  </DropdownMenuContent>
                </DropdownMenu>
              </motion.div>
              <motion.div
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Link href="/chatbot">
                  <Button
                    size="lg"
                    variant="outline"
                    className="border-2 text-lg px-8 py-6 h-auto hover:bg-blue-50"
                  >
                    Try Chatbot
                    <motion.div
                      animate={{ rotate: [0, 10, -10, 0] }}
                      transition={{
                        duration: 2,
                        repeat: Infinity,
                        ease: "easeInOut",
                      }}
                    >
                      <Bot className="ml-2 h-5 w-5" />
                    </motion.div>
                  </Button>
                </Link>
              </motion.div>
              <motion.div
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Button
                  size="lg"
                  variant="outline"
                  className="border-2 text-lg px-8 py-6 h-auto hover:bg-purple-50"
                  onClick={() => setArchitectureDialogOpen(true)}
                >
                  View Architecture
                  <motion.div
                    animate={{ rotate: [0, 5, -5, 0] }}
                    transition={{
                      duration: 2,
                      repeat: Infinity,
                      ease: "easeInOut",
                    }}
                  >
                    <Network className="ml-2 h-5 w-5" />
                  </motion.div>
                </Button>
              </motion.div>
            </motion.div>

            {/* Architecture Dialog */}
            <ArchitectureDialog
              open={architectureDialogOpen}
              onOpenChange={setArchitectureDialogOpen}
            />
          </div>
        </div>
      </motion.section>

      {/* How It Works Section */}
      <SectionWrapper>
        <section className="py-20 bg-white relative">
          <div className="absolute inset-0 bg-gradient-to-b from-transparent via-blue-50/30 to-transparent"></div>
          <div className="container mx-auto px-4 relative z-10">
            <WorkflowDiagram />
          </div>
        </section>
      </SectionWrapper>

      {/* Multi-Agent Architecture Section */}
      <SectionWrapper>
        <section className="py-20 bg-gradient-hero relative">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_50%,rgba(14,165,233,0.1),transparent_50%)]"></div>
          <div className="container mx-auto px-4 relative z-10">
            <AgentArchitecture />
          </div>
        </section>
      </SectionWrapper>

      {/* What Makes It Different Section */}
      <SectionWrapper>
        <section className="py-20 bg-white relative">
          <div className="absolute inset-0 bg-gradient-to-b from-transparent via-purple-50/20 to-transparent"></div>
          <div className="container mx-auto px-4 relative z-10">
            <Differentiators />
          </div>
        </section>
      </SectionWrapper>

      {/* Architecture Overview Section */}
      <SectionWrapper>
        <section className="py-20 bg-gradient-hero relative">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_80%_50%,rgba(139,92,246,0.1),transparent_50%)]"></div>
          <div className="container mx-auto px-4 relative z-10">
            <ArchitectureOverview />
          </div>
        </section>
      </SectionWrapper>

      {/* Technology Stack Section */}
      <SectionWrapper>
        <section className="py-20 bg-white relative">
          <div className="absolute inset-0 bg-gradient-to-b from-transparent via-indigo-50/20 to-transparent"></div>
          <div className="container mx-auto px-4 relative z-10">
            <TechStack />
          </div>
        </section>
      </SectionWrapper>

      {/* Enhanced Features Section */}
      <SectionWrapper>
        <section className="py-20 bg-gradient-hero relative">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(14,165,233,0.08),transparent_70%)]"></div>
          <div className="container mx-auto px-4 relative z-10">
            <motion.div
              className="text-center mb-16"
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-100px" }}
              transition={{ duration: 0.6 }}
            >
              <h2 className="text-4xl md:text-5xl font-extrabold gradient-text mb-6 drop-shadow-sm">
                Powerful Features
              </h2>
              <p className="text-xl md:text-2xl text-gray-700 max-w-3xl mx-auto font-medium">
                Each feature powered by specialized AI agents working in harmony
              </p>
            </motion.div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
              {[
                {
                  icon: FileText,
                  title: "AI Document Validation",
                  badge: "DocumentIntelligenceAgent + ValidationAgent",
                  description: "Automated PDF parsing and cross-reference validation using Azure Document Intelligence with 90%+ accuracy",
                  feature: "Real-time confidence scoring",
                  color: "blue",
                  gradient: "from-blue-500 to-blue-600",
                  badgeColor: "bg-blue-100 text-blue-800 border-blue-300",
                },
                {
                  icon: MessageSquare,
                  title: "Smart Follow-ups",
                  badge: "CommunicationAgent",
                  description: "LLM-powered email generation with guardrails to prevent hallucinations. Auto-sends when confidence ≥85%",
                  feature: "Safety-first AI communication",
                  color: "red",
                  gradient: "from-red-500 to-red-600",
                  badgeColor: "bg-red-100 text-red-800 border-red-300",
                },
                {
                  icon: BarChart3,
                  title: "Real-time Tracking",
                  badge: "InsightsAgent",
                  description: "Live dashboard metrics, onboarding time analytics, and activity timelines updated in real-time",
                  feature: "30-day trend analysis",
                  color: "purple",
                  gradient: "from-purple-500 to-purple-600",
                  badgeColor: "bg-purple-100 text-purple-800 border-purple-300",
                },
                {
                  icon: Shield,
                  title: "Secure Authentication",
                  badge: "AuthenticationAgent",
                  description: "Cryptographically secure OTP generation with rate limiting and JWT token management",
                  feature: "Auto-expiring OTPs (TTL)",
                  color: "purple",
                  gradient: "from-purple-500 to-purple-600",
                  badgeColor: "bg-purple-100 text-purple-800 border-purple-300",
                },
                {
                  icon: Network,
                  title: "Multi-Agent Orchestration",
                  badge: "OrchestratorAgent",
                  description: "Intelligent routing and coordination of specialized agents with automatic error recovery and retry logic",
                  feature: "Zero manual intervention",
                  color: "blue",
                  gradient: "from-blue-500 to-blue-600",
                  badgeColor: "bg-blue-100 text-blue-800 border-blue-300",
                },
                {
                  icon: Bot,
                  title: "Natural Language Chatbot",
                  badge: "ChatbotAgent",
                  description: "Interactive chatbot that understands queries and delegates to appropriate agents with conversation memory",
                  feature: "Session summaries enabled",
                  color: "blue",
                  gradient: "from-blue-500 to-blue-600",
                  badgeColor: "bg-blue-100 text-blue-800 border-blue-300",
                },
              ].map((feature, index) => {
                const IconComponent = feature.icon;
                return (
                  <motion.div
                    key={index}
                    initial={{ opacity: 0, y: 50 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true, margin: "-50px" }}
                    transition={{
                      delay: index * 0.1,
                      duration: 0.5,
                      type: "spring",
                      stiffness: 100,
                    }}
                    whileHover={{
                      y: -8,
                      transition: { duration: 0.2 },
                    }}
                  >
                    <Card className={`card-hover border-2 shadow-xl card-gradient-${feature.color} bg-white/90 backdrop-blur-sm`}>
                      <CardContent className="pt-6">
                        <div className="flex items-center gap-3 mb-4">
                          <motion.div
                            className={`p-3 rounded-lg bg-gradient-to-br ${feature.gradient} shadow-lg`}
                            whileHover={{ rotate: [0, -10, 10, 0] }}
                            transition={{ duration: 0.5 }}
                          >
                            <IconComponent className="h-6 w-6 text-white" />
                          </motion.div>
                          <div>
                            <h3 className="font-bold text-lg text-gray-900">{feature.title}</h3>
                            <Badge variant="secondary" className={`text-xs mt-1 ${feature.badgeColor}`}>
                              {feature.badge}
                            </Badge>
                          </div>
                        </div>
                        <p className="text-sm text-gray-800 mb-4 font-medium">
                          {feature.description}
                        </p>
                        <div className="flex items-center gap-2 text-xs text-gray-700 font-medium">
                          <motion.div
                            animate={{ scale: [1, 1.2, 1] }}
                            transition={{
                              duration: 2,
                              repeat: Infinity,
                              delay: index * 0.3,
                            }}
                          >
                            <CheckCircle2 className="h-4 w-4 text-green-600" />
                          </motion.div>
                          <span>{feature.feature}</span>
                        </div>
                      </CardContent>
                    </Card>
                  </motion.div>
                );
              })}
            </div>
          </div>
        </section>
      </SectionWrapper>


      {/* Final CTA Section */}
      <SectionWrapper>
        <section className="relative py-24 overflow-hidden">
          {/* Animated gradient background */}
          <motion.div
            className="absolute inset-0 bg-gradient-to-br from-brand-600 via-purple-600 to-pink-600"
            animate={{
              backgroundPosition: ["0% 0%", "100% 100%"],
            }}
            transition={{
              duration: 15,
              repeat: Infinity,
              repeatType: "reverse",
            }}
            style={{
              backgroundSize: "200% 200%",
            }}
          />
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(255,255,255,0.1),transparent_70%)]"></div>
          <div className="absolute inset-0 bg-black/10"></div>
          
          {/* Enhanced animated background elements */}
          <div className="absolute top-0 left-0 w-full h-full overflow-hidden">
            <FloatingParticle delay={0} duration={12} size={384} color="blue" />
            <FloatingParticle delay={3} duration={15} size={384} color="purple" />
          </div>

          <div className="container mx-auto px-4 relative z-10">
            <motion.div
              className="max-w-4xl mx-auto text-center"
              initial={{ opacity: 0, y: 50 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-100px" }}
              transition={{ duration: 0.8 }}
            >
              <motion.div
                className="mb-8"
                animate={{
                  rotate: [0, 10, -10, 0],
                  scale: [1, 1.1, 1],
                }}
                transition={{
                  duration: 4,
                  repeat: Infinity,
                  ease: "easeInOut",
                }}
              >
                <Sparkles className="h-12 w-12 text-white mx-auto mb-4" />
              </motion.div>
              <motion.h2
                className="text-4xl md:text-6xl font-extrabold text-white mb-6 drop-shadow-lg"
                initial={{ opacity: 0, scale: 0.9 }}
                whileInView={{ opacity: 1, scale: 1 }}
                viewport={{ once: true }}
                transition={{ delay: 0.2, duration: 0.6 }}
              >
                Ready to Transform
                <br />
                <motion.span
                  className="bg-gradient-to-r from-white via-blue-100 to-purple-100 bg-clip-text text-transparent"
                  animate={{
                    backgroundPosition: ["0% 50%", "100% 50%", "0% 50%"],
                  }}
                  transition={{
                    duration: 5,
                    repeat: Infinity,
                    ease: "linear",
                  }}
                  style={{
                    backgroundSize: "200% 200%",
                  }}
                >
                  Vendor Onboarding?
                </motion.span>
              </motion.h2>
              <motion.p
                className="text-xl md:text-2xl mb-10 text-white/95 font-medium drop-shadow-md"
                initial={{ opacity: 0 }}
                whileInView={{ opacity: 1 }}
                viewport={{ once: true }}
                transition={{ delay: 0.4, duration: 0.6 }}
              >
                Experience the power of multi-agent AI architecture. Get started
                today and see the difference.
              </motion.p>
              <motion.div
                className="flex flex-col sm:flex-row gap-4 justify-center"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: 0.6, duration: 0.6 }}
              >
                <motion.div
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  <DropdownMenu>
                    <DropdownMenuTrigger asChild>
                      <Button
                        size="lg"
                        className="bg-white text-brand-600 hover:bg-gray-50 text-lg px-10 py-7 h-auto shadow-2xl font-bold relative overflow-hidden group"
                      >
                        <motion.span
                          className="absolute inset-0 bg-gradient-to-r from-transparent via-white/30 to-transparent"
                          animate={{
                            x: ["-100%", "100%"],
                          }}
                          transition={{
                            duration: 2,
                            repeat: Infinity,
                            repeatDelay: 1,
                          }}
                        />
                        <span className="relative z-10 flex items-center">
                          Start Onboarding
                          <motion.div
                            animate={{ y: [0, 3, 0] }}
                            transition={{
                              duration: 1.5,
                              repeat: Infinity,
                              ease: "easeInOut",
                            }}
                          >
                            <ChevronDown className="ml-2 h-5 w-5" />
                          </motion.div>
                        </span>
                      </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="center" className="w-56">
                      <DropdownMenuItem asChild>
                        <Link
                          href="/auth/admin/login"
                          className="flex items-center cursor-pointer"
                        >
                          <Building2 className="mr-2 h-4 w-4" />
                          <span>Admin Login</span>
                        </Link>
                      </DropdownMenuItem>
                      <DropdownMenuSeparator />
                      <DropdownMenuItem asChild>
                        <Link
                          href="/auth/vendor/login"
                          className="flex items-center cursor-pointer"
                        >
                          <LogIn className="mr-2 h-4 w-4" />
                          <span>Vendor Login</span>
                        </Link>
                      </DropdownMenuItem>
                    </DropdownMenuContent>
                  </DropdownMenu>
                </motion.div>
                <motion.div
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  <Link href="/chatbot">
                    <Button
                      size="lg"
                      className="bg-white/10 backdrop-blur-sm border-2 border-white/30 text-white hover:bg-white/20 text-lg px-10 py-7 h-auto font-bold"
                    >
                      Try Chatbot
                      <motion.div
                        animate={{ rotate: [0, 10, -10, 0] }}
                        transition={{
                          duration: 2,
                          repeat: Infinity,
                          ease: "easeInOut",
                        }}
                      >
                        <Bot className="ml-2 h-5 w-5" />
                      </motion.div>
                    </Button>
                  </Link>
                </motion.div>
                <motion.div
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  <Button
                    size="lg"
                    className="bg-white/10 backdrop-blur-sm border-2 border-white/30 text-white hover:bg-white/20 text-lg px-10 py-7 h-auto font-bold"
                    onClick={() => setArchitectureDialogOpen(true)}
                  >
                    View Architecture
                    <motion.div
                      animate={{ rotate: [0, 5, -5, 0] }}
                      transition={{
                        duration: 2,
                        repeat: Infinity,
                        ease: "easeInOut",
                      }}
                    >
                      <Network className="ml-2 h-5 w-5" />
                    </motion.div>
                  </Button>
                </motion.div>
              </motion.div>
            </motion.div>
          </div>
        </section>
      </SectionWrapper>
    </main>
  );
}
