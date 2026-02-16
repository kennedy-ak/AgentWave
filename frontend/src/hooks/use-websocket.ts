"use client"

import { useEffect, useRef, useState } from "react"
import { WSMessage, WSEventType } from "@/types"

interface UseWebSocketOptions {
  onMessage?: (message: WSMessage) => void
  onConnect?: () => void
  onDisconnect?: () => void
  autoReconnect?: boolean
  reconnectInterval?: number
}

export function useWebSocket(conversationId?: string, options: UseWebSocketOptions = {}) {
  const {
    onMessage,
    onConnect,
    onDisconnect,
    autoReconnect = true,
    reconnectInterval = 3000,
  } = options

  const [isConnected, setIsConnected] = useState(false)
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectTimeoutRef = useRef<NodeJS.Timeout>()

  const connect = () => {
    const token = localStorage.getItem("access_token")
    if (!token) {
      console.error("No access token found")
      return
    }

    const wsUrl = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000"
    const url = new URL(`${wsUrl}/ws/conversations`)
    url.searchParams.set("token", token)
    if (conversationId) {
      url.searchParams.set("conversation_id", conversationId)
    }

    try {
      const ws = new WebSocket(url.toString())

      ws.onopen = () => {
        console.log("WebSocket connected")
        setIsConnected(true)
        onConnect?.connect()
      }

      ws.onmessage = (event) => {
        try {
          const message: WSMessage = JSON.parse(event.data)
          onMessage?.(message)
        } catch (error) {
          console.error("Failed to parse WebSocket message:", error)
        }
      }

      ws.onclose = () => {
        console.log("WebSocket disconnected")
        setIsConnected(false)
        wsRef.current = null
        onDisconnect?.()

        if (autoReconnect) {
          reconnectTimeoutRef.current = setTimeout(() => {
            console.log("Attempting to reconnect...")
            connect()
          }, reconnectInterval)
        }
      }

      ws.onerror = (error) => {
        console.error("WebSocket error:", error)
      }

      wsRef.current = ws
    } catch (error) {
      console.error("Failed to create WebSocket connection:", error)
    }
  }

  const disconnect = () => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current)
    }
    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }
    setIsConnected(false)
  }

  const send = (message: any) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message))
    }
  }

  const subscribeToConversation = (convId: string) => {
    send({
      type: "subscribe",
      conversation_id: convId,
    })
  }

  useEffect(() => {
    connect()

    return () => {
      disconnect()
    }
  }, [conversationId])

  return {
    isConnected,
    send,
    subscribeToConversation,
    connect,
    disconnect,
  }
}
