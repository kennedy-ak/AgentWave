"use client"

import { useState, useEffect } from "react"
import { useParams, useRouter } from "next/navigation"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"
import { ScrollArea } from "@/components/ui/scroll-area"
import { MessageSquare, Send, User, Bot, ArrowLeft, ToggleLeft, ToggleRight } from "lucide-react"
import { Message, Conversation } from "@/types"
import { useWebSocket } from "@/hooks/use-websocket"
import Link from "next/link"

export default function ConversationDetailPage() {
  const params = useParams()
  const router = useRouter()
  const conversationId = params.id as string

  const [conversation, setConversation] = useState<Conversation | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [loading, setLoading] = useState(true)
  const [messageInput, setMessageInput] = useState("")
  const [sending, setSending] = useState(false)

  const { isConnected, subscribeToConversation } = useWebSocket(conversationId, {
    onMessage: (wsMessage) => {
      if (wsMessage.type === "new_message" || wsMessage.type === "conversation_updated") {
        fetchMessages()
        fetchConversation()
      }
    },
  })

  useEffect(() => {
    if (conversationId) {
      fetchConversation()
      fetchMessages()
    }
  }, [conversationId])

  const fetchConversation = async () => {
    try {
      const token = localStorage.getItem("access_token")
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/conversations/${conversationId}`,
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      )

      if (response.ok) {
        const data = await response.json()
        setConversation(data)
      }
    } catch (error) {
      console.error("Failed to fetch conversation:", error)
    }
  }

  const fetchMessages = async () => {
    try {
      const token = localStorage.getItem("access_token")
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/conversations/${conversationId}/messages`,
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      )

      if (response.ok) {
        const data = await response.json()
        setMessages(data)
      }
    } catch (error) {
      console.error("Failed to fetch messages:", error)
    } finally {
      setLoading(false)
    }
  }

  const handleSendMessage = async () => {
    if (!messageInput.trim() || sending) return

    setSending(true)
    try {
      const token = localStorage.getItem("access_token")
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/conversations/${conversationId}/messages`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            content: messageInput,
          }),
        }
      )

      if (response.ok) {
        setMessageInput("")
        fetchMessages()
      }
    } catch (error) {
      console.error("Failed to send message:", error)
    } finally {
      setSending(false)
    }
  }

  const handleToggleAI = async () => {
    if (!conversation) return

    try {
      const token = localStorage.getItem("access_token")
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/conversations/${conversationId}`,
        {
          method: "PATCH",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            ai_enabled: !conversation.ai_enabled,
          }),
        }
      )

      if (response.ok) {
        fetchConversation()
      }
    } catch (error) {
      console.error("Failed to toggle AI:", error)
    }
  }

  const handleTakeControl = async () => {
    if (!conversation) return

    try {
      const token = localStorage.getItem("access_token")
      await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/conversations/${conversationId}/messages`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            content: messageInput || "Taking over this conversation.",
            take_control: true,
          }),
        }
      )

      setMessageInput("")
      fetchConversation()
    } catch (error) {
      console.error("Failed to take control:", error)
    }
  }

  const getSenderIcon = (sender: string) => {
    switch (sender) {
      case "customer":
        return <User className="h-4 w-4" />
      case "agent":
        return <Bot className="h-4 w-4" />
      case "human":
        return <User className="h-4 w-4" />
      default:
        return <MessageSquare className="h-4 w-4" />
    }
  }

  const getSenderLabel = (sender: string) => {
    switch (sender) {
      case "customer":
        return "Customer"
      case "agent":
        return "AI Agent"
      case "human":
        return "You"
      default:
        return sender
    }
  }

  const getAlignment = (sender: string) => {
    return sender === "customer" ? "start" : "end"
  }

  const getBubbleClass = (sender: string) => {
    return sender === "customer"
      ? "bg-muted"
      : sender === "agent"
      ? "bg-primary/10"
      : "bg-primary text-primary-foreground"
  }

  return (
    <div className="h-[calc(100vh-8rem)] flex gap-4">
      {/* Messages Panel */}
      <Card className="flex-1 flex flex-col">
        <CardHeader className="border-b">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Link href="/dashboard/conversations">
                <Button variant="ghost" size="icon">
                  <ArrowLeft className="h-5 w-5" />
                </Button>
              </Link>
              <div>
                <CardTitle>
                  {conversation?.customer.name || conversation?.customer.phone_number}
                </CardTitle>
                <p className="text-sm text-muted-foreground">
                  {conversation?.customer.phone_number}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Badge variant={conversation?.status === "active" ? "default" : "secondary"}>
                {conversation?.status}
              </Badge>
              <Button
                variant="outline"
                size="sm"
                onClick={handleToggleAI}
                className="gap-2"
              >
                {conversation?.ai_enabled ? (
                  <>
                    <ToggleRight className="h-4 w-4" />
                    AI On
                  </>
                ) : (
                  <>
                    <ToggleLeft className="h-4 w-4" />
                    AI Off
                  </>
                )}
              </Button>
            </div>
          </div>
        </CardHeader>

        <ScrollArea className="flex-1 p-4">
          {loading ? (
            <div className="flex items-center justify-center h-full text-muted-foreground">
              Loading messages...
            </div>
          ) : messages.length === 0 ? (
            <div className="flex items-center justify-center h-full text-muted-foreground">
              No messages yet
            </div>
          ) : (
            <div className="space-y-4">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex ${getAlignment(message.sender) === "end" ? "justify-end" : "justify-start"}`}
                >
                  <div className={`flex gap-2 max-w-[80%] ${getAlignment(message.sender) === "end" ? "flex-row-reverse" : ""}`}>
                    <div className="h-8 w-8 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                      {getSenderIcon(message.sender)}
                    </div>
                    <div className={`${getAlignment(message.sender) === "end" ? "text-right" : ""}`}>
                      <p className="text-xs text-muted-foreground mb-1">
                        {getSenderLabel(message.sender)}
                      </p>
                      <div className={`rounded-lg p-3 ${getBubbleClass(message.sender)}`}>
                        <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                      </div>
                      <p className="text-xs text-muted-foreground mt-1">
                        {new Date(message.created_at).toLocaleTimeString()}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </ScrollArea>

        <div className="border-t p-4">
          <div className="flex gap-2">
            <Textarea
              placeholder="Type a message..."
              value={messageInput}
              onChange={(e) => setMessageInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault()
                  handleSendMessage()
                }
              }}
              className="flex-1 min-h-[60px] max-h-[120px]"
            />
            <div className="flex flex-col gap-2">
              <Button onClick={handleSendMessage} disabled={sending || !messageInput.trim()}>
                <Send className="h-4 w-4" />
              </Button>
              <Button
                variant="outline"
                onClick={handleTakeControl}
                disabled={!conversation?.ai_enabled}
                title="Take control from AI"
              >
                <User className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>
      </Card>
    </div>
  )
}
