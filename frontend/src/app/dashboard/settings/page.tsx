"use client"

import { useState, useEffect } from "react"
import { useAuth } from "@/hooks/use-auth"
import { api } from "@/lib/api"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { AlertCircle, CheckCircle2, ExternalLink, Copy, Check } from "lucide-react"

export default function SettingsPage() {
  const { business, refreshBusiness } = useAuth()
  const [loading, setLoading] = useState(false)
  const [saved, setSaved] = useState(false)
  const [copied, setCopied] = useState(false)

  // WhatsApp settings
  const [phoneNumber, setPhoneNumber] = useState("")
  const [phoneNumberId, setPhoneNumberId] = useState("")
  const [accessToken, setAccessToken] = useState("")
  const [webhookUrl, setWebhookUrl] = useState("")

  // Business settings
  const [businessName, setBusinessName] = useState("")

  useEffect(() => {
    if (business) {
      setBusinessName(business.name || "")
      setPhoneNumber(business.whatsapp_number || "")
      setPhoneNumberId(business.whatsapp_phone_number_id || "")
      setAccessToken(business.whatsapp_access_token || "")
      setWebhookUrl(business.webhook_verify_token || "")

      // Set webhook URL for display
      if (typeof window !== "undefined") {
        const apiUrl = window.location.hostname === "localhost"
          ? "https://your-ngrok-url.ngrok.io" // User needs to replace this
          : `${window.location.protocol}//api.webhooks/whatsapp`
        setWebhookUrl(apiUrl)
      }
    }
  }, [business])

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const saveBusinessSettings = async () => {
    setLoading(true)
    setSaved(false)
    try {
      await api.patch("/business", { name: businessName })
      await refreshBusiness()
      setSaved(true)
      setTimeout(() => setSaved(false), 3000)
    } catch (error) {
      console.error("Failed to save business settings:", error)
    } finally {
      setLoading(false)
    }
  }

  const saveWhatsAppSettings = async () => {
    setLoading(true)
    setSaved(false)
    try {
      await api.patch("/business", {
        whatsapp_number: phoneNumber,
        whatsapp_phone_number_id: phoneNumberId,
        whatsapp_access_token: accessToken,
      })
      await refreshBusiness()
      setSaved(true)
      setTimeout(() => setSaved(false), 3000)
    } catch (error) {
      console.error("Failed to save WhatsApp settings:", error)
    } finally {
      setLoading(false)
    }
  }

  const webhookUrlDisplay = typeof window !== "undefined"
    ? (window.location.hostname === "localhost"
        ? "https://your-ngrok-url.ngrok.io/api/webhooks/whatsapp"
        : `${window.location.protocol}//${window.location.host}/api/webhooks/whatsapp`)
    : ""

  const isWhatsAppConfigured = phoneNumber && phoneNumberId && accessToken

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Settings</h1>
        <p className="text-muted-foreground">Manage your business settings and integrations</p>
      </div>

      <Tabs defaultValue="whatsapp" className="space-y-4">
        <TabsList>
          <TabsTrigger value="whatsapp">WhatsApp</TabsTrigger>
          <TabsTrigger value="business">Business</TabsTrigger>
        </TabsList>

        {/* WhatsApp Integration */}
        <TabsContent value="whatsapp" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>WhatsApp Business API</CardTitle>
              <CardDescription>
                Connect your WhatsApp Business account to enable AI-powered customer conversations
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Setup Instructions */}
              <div className="rounded-lg bg-muted p-4 space-y-3">
                <h3 className="font-semibold flex items-center gap-2">
                  <AlertCircle className="h-4 w-4" />
                  Setup Instructions
                </h3>
                <ol className="list-decimal list-inside space-y-2 text-sm">
                  <li>Go to <a href="https://developers.facebook.com" target="_blank" rel="noopener noreferrer" className="text-primary underline flex items-center gap-1">developers.facebook.com <ExternalLink className="h-3 w-3" /></a></li>
                  <li>Create a Meta App and select "WhatsApp"</li>
                  <li>Copy your <strong>Phone Number ID</strong> from WhatsApp dashboard</li>
                  <li>Generate a <strong>Temporary Access Token</strong> (never share this!)</li>
                  <li>Configure your webhook URL: <code className="bg-background px-1 py-0.5 rounded text-xs">{webhookUrlDisplay}</code></li>
                  <li>Subscribe to <code className="bg-background px-1 py-0.5 rounded text-xs">messages</code> webhook field</li>
                  <li>Click "Verify and Save" below</li>
                </ol>
              </div>

              {/* Status */}
              <div className={`flex items-center gap-2 rounded-lg p-3 ${isWhatsAppConfigured ? "bg-green-500/10 text-green-600" : "bg-yellow-500/10 text-yellow-600"}`}>
                {isWhatsAppConfigured ? (
                  <>
                    <CheckCircle2 className="h-5 w-5" />
                    <span className="font-medium">WhatsApp is configured and ready</span>
                  </>
                ) : (
                  <>
                    <AlertCircle className="h-5 w-5" />
                    <span className="font-medium">WhatsApp needs configuration</span>
                  </>
                )}
              </div>

              {/* Form */}
              <div className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="phoneNumber">WhatsApp Business Phone Number</Label>
                  <Input
                    id="phoneNumber"
                    placeholder="+1234567890"
                    value={phoneNumber}
                    onChange={(e) => setPhoneNumber(e.target.value)}
                  />
                  <p className="text-xs text-muted-foreground">Your WhatsApp Business number with country code</p>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="phoneNumberId">Phone Number ID</Label>
                  <Input
                    id="phoneNumberId"
                    placeholder="From Meta WhatsApp dashboard"
                    value={phoneNumberId}
                    onChange={(e) => setPhoneNumberId(e.target.value)}
                  />
                  <p className="text-xs text-muted-foreground">Found in WhatsApp &gt; Phone numbers &gt; Setup</p>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="accessToken">Access Token</Label>
                  <Input
                    id="accessToken"
                    type="password"
                    placeholder="Your WhatsApp API access token"
                    value={accessToken}
                    onChange={(e) => setAccessToken(e.target.value)}
                  />
                  <p className="text-xs text-muted-foreground">
                    Generate in WhatsApp &gt; API Setup &gt; Temporary Access Token
                  </p>
                </div>

                {/* Webhook URL Display */}
                <div className="space-y-2">
                  <Label>Webhook URL (for Meta configuration)</Label>
                  <div className="flex gap-2">
                    <Input
                      value={webhookUrlDisplay}
                      readOnly
                      className="bg-muted"
                    />
                    <Button
                      variant="outline"
                      size="icon"
                      onClick={() => copyToClipboard(webhookUrlDisplay)}
                    >
                      {copied ? <Check className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
                    </Button>
                  </div>
                  <p className="text-xs text-muted-foreground">
                    Add this URL in Meta dashboard with verify token: <code className="bg-background px-1 py-0.5 rounded">agentwave_verify</code>
                  </p>
                </div>

                {/* Save Button */}
                <div className="flex gap-2">
                  <Button onClick={saveWhatsAppSettings} disabled={loading}>
                    {loading ? "Saving..." : saved ? "Saved!" : "Save WhatsApp Settings"}
                  </Button>
                  {isWhatsAppConfigured && (
                    <Button variant="outline" asChild>
                      <a
                        href={`https://wa.me/${phoneNumber?.replace(/\+/g, "")}`}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        Test WhatsApp
                      </a>
                    </Button>
                  )}
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Test Message Card */}
          {isWhatsAppConfigured && (
            <Card>
              <CardHeader>
                <CardTitle>Send Test Message</CardTitle>
                <CardDescription>
                  Send a test message to verify your integration is working
                </CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground mb-4">
                  Send a message to your WhatsApp Business number from your personal phone.
                  The AI agent should respond automatically if configured.
                </p>
                <Button variant="outline" asChild>
                  <a
                    href={`https://wa.me/${phoneNumber?.replace(/\+/g, "")}?text=Hello`}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    Open WhatsApp Chat
                  </a>
                </Button>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Business Settings */}
        <TabsContent value="business" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Business Information</CardTitle>
              <CardDescription>
                Update your business details
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="businessName">Business Name</Label>
                <Input
                  id="businessName"
                  value={businessName}
                  onChange={(e) => setBusinessName(e.target.value)}
                />
              </div>

              <Button onClick={saveBusinessSettings} disabled={loading}>
                {loading ? "Saving..." : saved ? "Saved!" : "Save Changes"}
              </Button>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}
