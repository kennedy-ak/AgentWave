"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { RotateCcw, CheckCircle, XCircle } from "lucide-react"
import { Refund } from "@/types"

export default function RefundsPage() {
  const [refunds, setRefunds] = useState<Refund[]>([])
  const [loading, setLoading] = useState(true)
  const [rejectModal, setRejectModal] = useState<{ open: boolean; refundId: string; reason: string }>({
    open: false,
    refundId: "",
    reason: "",
  })

  useEffect(() => {
    fetchRefunds()
  }, [])

  const fetchRefunds = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem("access_token")
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/refunds`, {
        headers: { Authorization: `Bearer ${token}` },
      })

      if (response.ok) {
        const data = await response.json()
        setRefunds(data)
      }
    } catch (error) {
      console.error("Failed to fetch refunds:", error)
    } finally {
      setLoading(false)
    }
  }

  const handleApprove = async (refundId: string) => {
    const token = localStorage.getItem("access_token")
    try {
      await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/refunds/${refundId}/approve`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
      })
      fetchRefunds()
    } catch (error) {
      console.error("Failed to approve refund:", error)
    }
  }

  const handleReject = async () => {
    if (!rejectModal.reason) return

    const token = localStorage.getItem("access_token")
    try {
      await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/refunds/${rejectModal.refundId}/reject`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ reason: rejectModal.reason }),
      })
      setRejectModal({ open: false, refundId: "", reason: "" })
      fetchRefunds()
    } catch (error) {
      console.error("Failed to reject refund:", error)
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case "pending":
        return "secondary"
      case "approved":
        return "default"
      case "rejected":
        return "destructive"
      case "processed":
        return "default"
      default:
        return "outline"
    }
  }

  const pendingCount = refunds.filter((r) => r.status === "pending").length

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Refunds</h1>
        <p className="text-muted-foreground">
          Process and manage refund requests.
          {pendingCount > 0 && ` (${pendingCount} pending)`}
        </p>
      </div>

      {/* Refunds List */}
      <Card>
        <CardHeader>
          <CardTitle>All Refund Requests</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="text-center py-8 text-muted-foreground">Loading...</div>
          ) : refunds.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">No refund requests</div>
          ) : (
            <div className="space-y-4">
              {refunds.map((refund) => (
                <div key={refund.id} className="rounded-lg border p-4 space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-4">
                      <div className="h-12 w-12 rounded-full bg-primary/10 flex items-center justify-center">
                        <RotateCcw className="h-6 w-6 text-primary" />
                      </div>
                      <div>
                        <p className="font-medium">Refund #{refund.id.slice(-8)}</p>
                        <p className="text-sm text-muted-foreground">
                          Order #{refund.order_id.slice(-8)}
                        </p>
                      </div>
                    </div>
                    <Badge variant={getStatusColor(refund.status)}>{refund.status}</Badge>
                  </div>

                  <div className="border-t pt-4">
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Amount</span>
                      <span className="font-medium">${refund.amount.toFixed(2)}</span>
                    </div>
                    {refund.reason && (
                      <div className="flex justify-between mt-2">
                        <span className="text-muted-foreground">Reason</span>
                        <span>{refund.reason}</span>
                      </div>
                    )}
                    <div className="flex justify-between mt-2">
                      <span className="text-muted-foreground">Requested</span>
                      <span>{new Date(refund.created_at).toLocaleString()}</span>
                    </div>
                    {refund.rejection_reason && (
                      <div className="flex justify-between mt-2">
                        <span className="text-muted-foreground">Rejection Reason</span>
                        <span className="text-destructive">{refund.rejection_reason}</span>
                      </div>
                    )}
                  </div>

                  {refund.status === "pending" && (
                    <div className="flex items-center gap-2 pt-2 border-t">
                      <Button
                        size="sm"
                        variant="default"
                        onClick={() => handleApprove(refund.id)}
                        className="flex-1"
                      >
                        <CheckCircle className="h-4 w-4 mr-1" />
                        Approve
                      </Button>
                      <Button
                        size="sm"
                        variant="destructive"
                        onClick={() =>
                          setRejectModal({ open: true, refundId: refund.id, reason: "" })
                        }
                        className="flex-1"
                      >
                        <XCircle className="h-4 w-4 mr-1" />
                        Reject
                      </Button>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Reject Modal */}
      {rejectModal.open && (
        <div className="fixed inset-0 bg-background/80 flex items-center justify-center z-50">
          <Card className="w-full max-w-md">
            <CardHeader>
              <CardTitle>Reject Refund Request</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="reason">Reason for Rejection</Label>
                <Input
                  id="reason"
                  value={rejectModal.reason}
                  onChange={(e) =>
                    setRejectModal({ ...rejectModal, reason: e.target.value })
                  }
                  placeholder="Enter reason..."
                />
              </div>
              <div className="flex justify-end gap-2 pt-4">
                <Button
                  variant="outline"
                  onClick={() =>
                    setRejectModal({ open: false, refundId: "", reason: "" })
                  }
                >
                  Cancel
                </Button>
                <Button
                  variant="destructive"
                  onClick={handleReject}
                  disabled={!rejectModal.reason}
                >
                  Reject Refund
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
