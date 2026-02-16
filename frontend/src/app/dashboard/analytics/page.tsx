"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Select } from "@/components/ui/select"
import { MessageSquare, Clock, TrendingUp, AlertCircle, BarChart3 } from "lucide-react"
import { AnalyticsMetrics } from "@/types"

export default function AnalyticsPage() {
  const [metrics, setMetrics] = useState<AnalyticsMetrics | null>(null)
  const [loading, setLoading] = useState(true)
  const [period, setPeriod] = useState("7d")

  useEffect(() => {
    fetchMetrics()
  }, [period])

  const fetchMetrics = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem("access_token")
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/analytics/metrics?period=${period}`,
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      )

      if (response.ok) {
        const data = await response.json()
        setMetrics(data)
      }
    } catch (error) {
      console.error("Failed to fetch analytics:", error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent mx-auto" />
          <p className="mt-4 text-muted-foreground">Loading analytics...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Analytics</h1>
          <p className="text-muted-foreground">
            Track your customer service performance metrics.
          </p>
        </div>
        <Select value={period} onChange={(e) => setPeriod(e.target.value)}>
          <option value="1d">Last 24 Hours</option>
          <option value="7d">Last 7 Days</option>
          <option value="30d">Last 30 Days</option>
          <option value="90d">Last 90 Days</option>
        </Select>
      </div>

      {/* Key Metrics */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Conversations</CardTitle>
            <MessageSquare className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{metrics?.total_conversations || 0}</div>
            <p className="text-xs text-muted-foreground">Customer chats</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Messages</CardTitle>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{metrics?.total_messages || 0}</div>
            <p className="text-xs text-muted-foreground">Messages exchanged</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Avg Response Time</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {metrics?.avg_response_time?.toFixed(1) || 0}s
            </div>
            <p className="text-xs text-muted-foreground">Time to first response</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">AI Accuracy</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {Math.round((metrics?.ai_accuracy_rate || 0) * 100)}%
            </div>
            <p className="text-xs text-muted-foreground">Resolution without escalation</p>
          </CardContent>
        </Card>
      </div>

      {/* Escalation Rate */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <AlertCircle className="h-5 w-5" />
            Escalations
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-4">
            <div className="text-3xl font-bold">{metrics?.escalated_count || 0}</div>
            <p className="text-muted-foreground">
              Conversations escalated to human agents
            </p>
          </div>
          {metrics && metrics.total_conversations > 0 && (
            <div className="mt-4">
              <div className="flex justify-between text-sm mb-1">
                <span>Escalation rate</span>
                <span className="font-medium">
                  {Math.round((metrics.escalated_count / metrics.total_conversations) * 100)}%
                </span>
              </div>
              <div className="h-2 bg-muted rounded-full overflow-hidden">
                <div
                  className="h-full bg-primary"
                  style={{
                    width: `${
                      (metrics.escalated_count / metrics.total_conversations) * 100
                    }%`,
                  }}
                />
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Conversation Volume */}
      <Card>
        <CardHeader>
          <CardTitle>Conversation Volume</CardTitle>
        </CardHeader>
        <CardContent>
          {metrics && metrics.conversation_volume.length > 0 ? (
            <div className="space-y-4">
              <div className="flex items-end gap-1 h-40">
                {metrics.conversation_volume.map((item, index) => {
                  const max = Math.max(
                    ...metrics.conversation_volume.map((v) => v.count)
                  )
                  const height = max > 0 ? (item.count / max) * 100 : 0

                  return (
                    <div
                      key={index}
                      className="flex-1 flex flex-col items-center gap-1"
                    >
                      <div
                        className="w-full bg-primary rounded-t"
                        style={{ height: `${height}%`, minHeight: height > 0 ? "4px" : "0" }}
                      />
                      <span className="text-xs text-muted-foreground">
                        {new Date(item.date).toLocaleDateString("en-US", {
                          month: "short",
                          day: "numeric",
                        })}
                      </span>
                    </div>
                  )
                })}
              </div>
            </div>
          ) : (
            <p className="text-muted-foreground text-center py-8">No conversation data available</p>
          )}
        </CardContent>
      </Card>

      {/* Sales Attribution */}
      <Card>
        <CardHeader>
          <CardTitle>Sales Attribution</CardTitle>
        </CardHeader>
        <CardContent>
          {metrics && metrics.sales_attribution.length > 0 ? (
            <div className="space-y-4">
              {metrics.sales_attribution.map((item, index) => (
                <div key={index} className="flex items-center justify-between">
                  <div>
                    <p className="font-medium">{item.product_name}</p>
                    <p className="text-sm text-muted-foreground">{item.conversions} conversions</p>
                  </div>
                  <p className="font-medium">${item.revenue.toFixed(2)}</p>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-muted-foreground text-center py-8">No sales data available yet</p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
