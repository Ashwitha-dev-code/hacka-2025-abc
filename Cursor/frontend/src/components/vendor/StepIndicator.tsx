"use client";

import { Check, Building2, Users, CreditCard, Shield } from "lucide-react";
import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

interface Step {
  number: number;
  title: string;
  description: string;
  icon?: React.ComponentType<{ className?: string }>;
}

interface StepIndicatorProps {
  steps: Step[];
  currentStep: number;
}

const stepIcons = [Building2, Users, CreditCard, Shield];

export default function StepIndicator({ steps, currentStep }: StepIndicatorProps) {
  const progressPercentage = ((currentStep - 1) / (steps.length - 1)) * 100;

  return (
    <div className="w-full py-8 md:py-12">
      {/* Desktop Layout */}
      <div className="hidden md:flex items-center justify-between relative">
        {/* Animated Progress bar background */}
        <div className="absolute top-7 left-0 right-0 h-1.5 bg-gray-200/50 rounded-full -z-10">
          <motion.div
            className="h-full bg-gradient-to-r from-brand-500 via-brand-600 to-secondary-500 rounded-full shadow-lg"
            initial={{ width: 0 }}
            animate={{ width: `${progressPercentage}%` }}
            transition={{ duration: 0.8, ease: "easeOut" }}
          />
        </div>

        {steps.map((step, index) => {
          const isCompleted = currentStep > step.number;
          const isCurrent = currentStep === step.number;
          const isUpcoming = currentStep < step.number;
          const StepIcon = step.icon || stepIcons[index] || Building2;

          return (
            <motion.div
              key={step.number}
              className="flex flex-col items-center relative flex-1"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1, duration: 0.5 }}
            >
              {/* Step circle with enhanced design */}
              <motion.div
                className={cn(
                  "w-14 h-14 rounded-full flex items-center justify-center border-2 relative z-10",
                  isCompleted
                    ? "bg-gradient-to-br from-brand-500 to-secondary-500 border-transparent shadow-xl"
                    : isCurrent
                    ? "bg-white border-brand-500 shadow-2xl"
                    : "bg-white border-gray-300 shadow-sm"
                )}
                animate={{
                  scale: isCurrent ? [1, 1.1, 1] : isCompleted ? 1.05 : 1,
                }}
                transition={{
                  duration: isCurrent ? 2 : 0.3,
                  repeat: isCurrent ? Infinity : 0,
                  repeatDelay: 1,
                }}
                whileHover={!isUpcoming ? { scale: 1.1 } : {}}
              >
                {/* Animated glow effect for current step */}
                {isCurrent && (
                  <motion.div
                    className="absolute inset-0 rounded-full bg-brand-500/30 blur-xl"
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
                )}

                {/* Icon or Checkmark */}
                {isCompleted ? (
                  <motion.div
                    initial={{ scale: 0, rotate: -180 }}
                    animate={{ scale: 1, rotate: 0 }}
                    transition={{ type: "spring", stiffness: 200, damping: 15 }}
                  >
                    <Check className="w-7 h-7 text-white" />
                  </motion.div>
                ) : (
                  <motion.div
                    animate={isCurrent ? { rotate: [0, 5, -5, 0] } : {}}
                    transition={{
                      duration: 2,
                      repeat: isCurrent ? Infinity : 0,
                      repeatDelay: 2,
                    }}
                  >
                    {isCurrent ? (
                      <StepIcon className={cn("w-7 h-7 text-brand-600")} />
                    ) : (
                      <span
                        className={cn(
                          "text-lg font-bold",
                          isCurrent ? "text-brand-600" : "text-gray-400"
                        )}
                      >
                        {step.number}
                      </span>
                    )}
                  </motion.div>
                )}
              </motion.div>

              {/* Step text with enhanced styling */}
              <motion.div
                className="absolute top-20 text-center w-36 md:w-40"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: index * 0.1 + 0.3 }}
              >
                <motion.div
                  className={cn(
                    "text-sm md:text-base font-bold mb-1.5 transition-colors",
                    isCurrent
                      ? "text-brand-600"
                      : isCompleted
                      ? "text-brand-700"
                      : "text-gray-400"
                  )}
                  animate={isCurrent ? { scale: [1, 1.05, 1] } : {}}
                  transition={{
                    duration: 2,
                    repeat: isCurrent ? Infinity : 0,
                    repeatDelay: 1,
                  }}
                >
                  {step.title}
                </motion.div>
                <div
                  className={cn(
                    "text-xs md:text-sm px-2 transition-colors",
                    isCurrent
                      ? "text-brand-500 font-medium"
                      : isCompleted
                      ? "text-gray-600"
                      : "text-gray-500"
                  )}
                >
                  {step.description}
                </div>
              </motion.div>
            </motion.div>
          );
        })}
      </div>

      {/* Mobile Layout - Vertical */}
      <div className="md:hidden space-y-6">
        {steps.map((step, index) => {
          const isCompleted = currentStep > step.number;
          const isCurrent = currentStep === step.number;
          const isUpcoming = currentStep < step.number;
          const StepIcon = step.icon || stepIcons[index] || Building2;

          return (
            <motion.div
              key={step.number}
              className="flex items-center gap-4 relative"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.1, duration: 0.5 }}
            >
              {/* Connection line */}
              {index > 0 && (
                <div className="absolute left-7 top-0 bottom-0 w-0.5 bg-gray-200 -z-10">
                  {isCompleted && (
                    <motion.div
                      className="w-full bg-gradient-to-b from-brand-500 to-secondary-500"
                      initial={{ height: 0 }}
                      animate={{ height: "100%" }}
                      transition={{ duration: 0.5 }}
                    />
                  )}
                </div>
              )}

              {/* Step circle */}
              <motion.div
                className={cn(
                  "w-14 h-14 rounded-full flex items-center justify-center border-2 relative z-10 flex-shrink-0",
                  isCompleted
                    ? "bg-gradient-to-br from-brand-500 to-secondary-500 border-transparent shadow-lg"
                    : isCurrent
                    ? "bg-white border-brand-500 shadow-xl"
                    : "bg-white border-gray-300"
                )}
                animate={{
                  scale: isCurrent ? [1, 1.05, 1] : 1,
                }}
                transition={{
                  duration: 2,
                  repeat: isCurrent ? Infinity : 0,
                }}
              >
                {isCompleted ? (
                  <Check className="w-7 h-7 text-white" />
                ) : isCurrent ? (
                  <StepIcon className="w-7 h-7 text-brand-600" />
                ) : (
                  <span className="text-lg font-bold text-gray-400">{step.number}</span>
                )}
              </motion.div>

              {/* Step text */}
              <div className="flex-1">
                <div
                  className={cn(
                    "text-base font-bold mb-1",
                    isCurrent
                      ? "text-brand-600"
                      : isCompleted
                      ? "text-brand-700"
                      : "text-gray-400"
                  )}
                >
                  {step.title}
                </div>
                <div
                  className={cn(
                    "text-sm",
                    isCurrent ? "text-brand-500" : "text-gray-500"
                  )}
                >
                  {step.description}
                </div>
              </div>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}

