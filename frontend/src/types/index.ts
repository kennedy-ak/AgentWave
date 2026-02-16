// Core types for AgentWave frontend

export interface User {
  id: string;
  email: string;
  name: string;
  role: 'admin' | 'agent' | 'viewer';
  business_id: string;
  created_at: string;
}

export interface Business {
  id: string;
  name: string;
  whatsapp_number: string;
  stripe_account_id?: string;
  created_at: string;
}

export interface Customer {
  id: string;
  phone_number: string;
  name?: string;
  email?: string;
  business_id: string;
  created_at: string;
  last_contact?: string;
}

export interface Message {
  id: string;
  conversation_id: string;
  content: string;
  sender: 'customer' | 'agent' | 'human';
  sent_by: string;
  created_at: string;
  metadata?: Record<string, any>;
}

export interface Conversation {
  id: string;
  customer: Customer;
  business_id: string;
  status: 'active' | 'resolved' | 'escalated';
  ai_enabled: boolean;
  created_at: string;
  updated_at: string;
  last_message_at?: string;
  messages?: Message[];
}

export interface Product {
  id: string;
  business_id: string;
  name: string;
  description?: string;
  price: number;
  category?: string;
  sku?: string;
  stock: number;
  image_url?: string;
  created_at: string;
  updated_at: string;
}

export interface Order {
  id: string;
  business_id: string;
  customer_id: string;
  total_amount: number;
  status: 'pending' | 'confirmed' | 'shipped' | 'delivered' | 'cancelled' | 'refunded';
  items: OrderItem[];
  shipping_address?: string;
  created_at: string;
  updated_at: string;
}

export interface OrderItem {
  id: string;
  product_id: string;
  product_name: string;
  quantity: number;
  price: number;
}

export interface Refund {
  id: string;
  order_id: string;
  amount: number;
  reason?: string;
  status: 'pending' | 'approved' | 'rejected' | 'processed';
  created_at: string;
  processed_at?: string;
}

export interface KnowledgeBaseItem {
  id: string;
  business_id: string;
  title: string;
  content: string;
  category?: string;
  pinecone_id?: string;
  synced_at?: string;
  created_at: string;
  updated_at: string;
}

export interface AnalyticsMetrics {
  period: string;
  total_conversations: number;
  total_messages: number;
  avg_response_time: number;
  ai_accuracy_rate: number;
  escalated_count: number;
  sales_attribution: {
    product_id: string;
    product_name: string;
    conversions: number;
    revenue: number;
  }[];
  conversation_volume: {
    date: string;
    count: number;
  }[];
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
  business: Business;
}

export interface SendMessageRequest {
  content: string;
  take_control?: boolean;
}

// WebSocket event types
export type WSEventType =
  | 'new_message'
  | 'conversation_updated'
  | 'conversation_created'
  | 'customer_typing'
  | 'agent_joined'
  | 'agent_left';

export interface WSMessage {
  type: WSEventType;
  data: any;
  conversation_id?: string;
}
