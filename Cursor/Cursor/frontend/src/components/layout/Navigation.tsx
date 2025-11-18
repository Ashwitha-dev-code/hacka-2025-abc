"use client";

import Link from "next/link";
import { Bell, User, Menu, LogOut, Settings, BarChart3 } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";

interface NavigationProps {
  userType?: "vendor" | "procurement";
  userName?: string;
  showNotifications?: boolean;
}

export default function Navigation({
  userType = "procurement",
  userName = "User",
  showNotifications = true,
}: NavigationProps) {
  const initials = userName
    .split(" ")
    .map((n) => n[0])
    .join("")
    .toUpperCase()
    .slice(0, 2);

  return (
    <nav className="bg-white border-b border-gray-200 sticky top-0 z-50 shadow-sm">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link href="/" className="flex items-center space-x-3 group">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-500 to-secondary-500 flex items-center justify-center shadow-lg group-hover:shadow-xl transition-all">
              <BarChart3 className="w-6 h-6 text-white" />
            </div>
            <div>
              <div className="text-xl font-bold gradient-text">
                VendorFlow
              </div>
              <div className="text-xs text-gray-500 -mt-1">
                {userType === "procurement" ? "Procurement Portal" : "Vendor Portal"}
              </div>
            </div>
          </Link>

          {/* Navigation links */}
          <div className="hidden md:flex items-center space-x-1">
            {userType === "procurement" ? (
              <>
                <Link href="/procurement/dashboard">
                  <Button variant="ghost" className="hover:bg-brand-50 hover:text-brand-700">
                    Dashboard
                  </Button>
                </Link>
                <Link href="/procurement/request-vendor">
                  <Button variant="ghost" className="hover:bg-brand-50 hover:text-brand-700">
                    New Vendor
                  </Button>
                </Link>
              </>
            ) : (
              <>
                <Link href="/vendor/onboard">
                  <Button variant="ghost" className="hover:bg-brand-50 hover:text-brand-700">
                    Onboarding
                  </Button>
                </Link>
              </>
            )}
          </div>

          {/* Right side actions */}
          <div className="flex items-center space-x-4">
            {/* Notifications */}
            {showNotifications && (
              <button className="relative p-2 rounded-lg hover:bg-gray-100 transition-colors group">
                <Bell className="w-5 h-5 text-gray-600 group-hover:text-brand-600 transition-colors" />
                <span className="absolute top-1 right-1 w-2 h-2 bg-error-500 rounded-full animate-pulse"></span>
              </button>
            )}

            {/* User menu */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" className="flex items-center space-x-3 hover:bg-gray-100">
                  <Avatar className="w-8 h-8 border-2 border-brand-500">
                    <AvatarFallback className="bg-gradient-to-br from-brand-500 to-secondary-500 text-white text-sm font-semibold">
                      {initials}
                    </AvatarFallback>
                  </Avatar>
                  <span className="hidden md:block font-medium text-gray-700">{userName}</span>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56">
                <DropdownMenuLabel>My Account</DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem className="cursor-pointer">
                  <User className="w-4 h-4 mr-2" />
                  Profile
                </DropdownMenuItem>
                <DropdownMenuItem className="cursor-pointer">
                  <Settings className="w-4 h-4 mr-2" />
                  Settings
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem className="cursor-pointer text-error-600">
                  <LogOut className="w-4 h-4 mr-2" />
                  Logout
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>

            {/* Mobile menu */}
            <Button variant="ghost" size="sm" className="md:hidden">
              <Menu className="w-6 h-6" />
            </Button>
          </div>
        </div>
      </div>
    </nav>
  );
}

