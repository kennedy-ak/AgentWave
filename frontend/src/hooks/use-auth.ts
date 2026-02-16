"use client"

import { useEffect, useState } from "react"
import { User, Business } from "@/types"

export function useAuth() {
  const [user, setUser] = useState<User | null>(null)
  const [business, setBusiness] = useState<Business | null>(null)
  const [loading, setLoading] = useState(true)
  const [isAuthenticated, setIsAuthenticated] = useState(false)

  useEffect(() => {
    const checkAuth = async () => {
      const token = localStorage.getItem("access_token")

      if (!token) {
        setLoading(false)
        return
      }

      try {
        // Fetch user data
        const userResponse = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/auth/me`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        })

        if (!userResponse.ok) {
          throw new Error("Failed to fetch user")
        }

        const userData = await userResponse.json()
        setUser(userData)

        // Fetch business data
        const businessResponse = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/auth/me/business`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        })

        if (businessResponse.ok) {
          const businessData = await businessResponse.json()
          setBusiness(businessData)
        }

        setIsAuthenticated(true)
      } catch (error) {
        console.error("Auth check failed:", error)
        localStorage.removeItem("access_token")
        setIsAuthenticated(false)
      } finally {
        setLoading(false)
      }
    }

    checkAuth()
  }, [])

  const logout = () => {
    localStorage.removeItem("access_token")
    setUser(null)
    setBusiness(null)
    setIsAuthenticated(false)
    window.location.href = "/login"
  }

  const refreshBusiness = async () => {
    const token = localStorage.getItem("access_token")
    if (!token) return

    try {
      const businessResponse = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/auth/me/business`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      if (businessResponse.ok) {
        const businessData = await businessResponse.json()
        setBusiness(businessData)
      }
    } catch (error) {
      console.error("Failed to refresh business:", error)
    }
  }

  return {
    user,
    business,
    loading,
    isAuthenticated,
    logout,
    refreshBusiness,
  }
}
