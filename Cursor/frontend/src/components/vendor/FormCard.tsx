"use client";

import { ReactNode } from "react";
import { motion } from "framer-motion";
import { Sparkles } from "lucide-react";

interface FormCardProps {
  children: ReactNode;
  title: string;
  description?: string;
  icon?: ReactNode;
  currentStep?: number;
  totalSteps?: number;
}

export default function FormCard({
  children,
  title,
  description,
  icon,
  currentStep,
  totalSteps,
}: FormCardProps) {
  const progressPercentage = currentStep && totalSteps 
    ? Math.round((currentStep / totalSteps) * 100) 
    : 0;

  return (
    <motion.div
      className="w-full max-w-4xl mx-auto"
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
    >
      <div className="glass rounded-2xl shadow-2xl p-6 md:p-8 lg:p-10 border-2 border-white/20 relative overflow-hidden">
        {/* Animated background gradient */}
        <motion.div
          className="absolute inset-0 bg-gradient-to-br from-brand-50/50 via-transparent to-secondary-50/50"
          animate={{
            backgroundPosition: ["0% 0%", "100% 100%"],
          }}
          transition={{
            duration: 10,
            repeat: Infinity,
            repeatType: "reverse",
          }}
          style={{
            backgroundSize: "200% 200%",
          }}
        />

        {/* Header */}
        <div className="mb-8 relative z-10">
          <div className="flex items-start gap-4 md:gap-6">
            {icon && (
              <motion.div
                className="flex-shrink-0 w-16 h-16 md:w-20 md:h-20 rounded-xl bg-gradient-to-br from-brand-500 to-secondary-500 flex items-center justify-center shadow-xl relative"
                initial={{ scale: 0, rotate: -180 }}
                animate={{ scale: 1, rotate: 0 }}
                transition={{ type: "spring", stiffness: 200, damping: 15 }}
                whileHover={{ scale: 1.05, rotate: 5 }}
              >
                {/* Animated glow */}
                <motion.div
                  className="absolute inset-0 rounded-xl bg-white/30 blur-lg"
                  animate={{
                    scale: [1, 1.2, 1],
                    opacity: [0.3, 0.6, 0.3],
                  }}
                  transition={{
                    duration: 2,
                    repeat: Infinity,
                    ease: "easeInOut",
                  }}
                />
                <div className="relative z-10 text-white">{icon}</div>
              </motion.div>
            )}
            <div className="flex-1 min-w-0">
              <motion.h2
                className="text-2xl md:text-3xl lg:text-4xl font-extrabold gradient-text mb-2"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 }}
              >
                {title}
              </motion.h2>
              {description && (
                <motion.p
                  className="text-gray-600 text-base md:text-lg font-medium mb-3"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: 0.3 }}
                >
                  {description}
                </motion.p>
              )}
              
              {/* Progress indicator */}
              {currentStep && totalSteps && (
                <motion.div
                  className="flex items-center gap-3 mt-4"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: 0.4 }}
                >
                  <div className="flex-1 h-2 bg-gray-200 rounded-full overflow-hidden">
                    <motion.div
                      className="h-full bg-gradient-to-r from-brand-500 to-secondary-500 rounded-full"
                      initial={{ width: 0 }}
                      animate={{ width: `${progressPercentage}%` }}
                      transition={{ duration: 0.8, ease: "easeOut" }}
                    />
                  </div>
                  <div className="flex items-center gap-2 text-sm font-bold text-brand-600">
                    <Sparkles className="h-4 w-4" />
                    <span>{progressPercentage}%</span>
                  </div>
                </motion.div>
              )}
            </div>
          </div>
        </div>

        {/* Form content */}
        <motion.div
          className="space-y-6 relative z-10"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
        >
          {children}
        </motion.div>
      </div>
    </motion.div>
  );
}

