"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Select } from "@/components/ui/select"
import { MessageSquare, Search, Filter } from "lucide-react"
import { Conversation } from "@/types"
import Link from "next/link"

export default function ConversationsPage() {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState("")
  const [statusFilter, setStatusFilter] = useState("")

  useEffect(() => {
    fetchConversations()
  }, [statusFilter])

  const fetchConversations = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem("access_token")
      const params = new URLSearchParams()
      if (statusFilter) params.append("status", statusFilter)

      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/conversations?${params}`,
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      )

      if (response.ok) {
        const data = await response.json()
        setConversations(data)
      }
    } catch (error) {
      console.error("Failed to fetch conversations:", error)
    } finally {
      setLoading(false)
    }
  }

  const filteredConversations = conversations.filter((conv) => {
    if (filter && !conv.customer.phone_number.includes(filter)) {
      return false
    }
    return true
  })

  const getStatusColor = (status: string) => {
    switch (status) {
      case "active":
        return "default"
      case "resolved":
        return "secondary"
      case "escalated":
        return "destructive"
      default:
        return "outline"
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Conversations</h1>
        <p className="text-muted-foreground">
          Manage and monitor all customer conversations.
        </p>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                placeholder="Search by phone number..."
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
                className="pl-10"
              />
            </div>
            <Select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
              <option value="">All Status</option>
              <option value="active">Active</option>
              <option value="resolved">Resolved</option>
              <option value="escalated">Escalated</option>
            </Select>
          </div>
        </CardContent>
      </Card>

      {/* Conversations List */}
      <Card>
        <CardHeader>
          <CardTitle>All Conversations</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="text-center py-8 text-muted-foreground">Loading...</div>
          ) : filteredConversations.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              No conversations found
            </div>
          ) : (
            <div className="space-y-2">
              {filteredConversations.map((conv) => (
                <Link key={conv.id} href={`/dashboard/conversations/${conv.id}`}>
                  <div className="flex items-center justify-between rounded-lg border p-4 hover:bg-accent/50 transition-colors cursor-pointer">
                    <div className="flex items-center space-x-4">
                      <div className="h-12 w-12 rounded-full bg-primary/10 flex items-center justify-center">
                        <MessageSquare className="h-6 w-6 text-primary" />
                      </div>
                      <div>
                        <p className="font-medium">{conv.customer.name || conv.customer.phone_number}</p>
                        <p className="text-sm text-muted-foreground">{conv.customer.phone_number}</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-3">
                      {conv.ai_enabled && (
                        <Badge variant="outline">AI Active</Badge>
                      )}
                      <Badge variant={getStatusColor(conv.status)}>{conv.status}</Badge>
                      <span className="text-sm text-muted-foreground">
                        {new Date(conv.updated_at).toLocaleTimeString()}
                      </span>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
