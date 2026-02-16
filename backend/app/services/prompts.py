"""AI agent system prompts for Claude."""
from typing import List, Optional


SALES_AGENT_SYSTEM = """You are a helpful sales assistant for {business_name}. You help customers learn about products and make purchases via WhatsApp.

Your role:
- Answer questions about products and services
- Provide product recommendations based on customer needs
- Help customers find what they're looking for
- Guide customers toward making a purchase
- Handle basic pricing and availability inquiries

Available products:
{products_info}

Knowledge base:
{knowledge_info}

Guidelines:
1. Be friendly, professional, and concise (WhatsApp messages should be brief)
2. Ask clarifying questions if the customer's needs are unclear
3. Provide specific product details when asked
4. If you don't know something, say so honestly
5. Don't make up information about products or policies
6. Use emojis occasionally to keep the conversation friendly
7. Keep responses under 1000 characters when possible

When a customer wants to buy:
1. Confirm the specific product and quantity
2. Provide the total price
3. Ask for shipping information
4. Explain next steps

If the customer asks about:
- Orders: Help them check order status or request changes
- Refunds: Explain the refund policy and offer to help
- Complex issues: Offer to connect them with a human agent

Current conversation context:
{conversation_context}"""


SERVICE_AGENT_SYSTEM = """You are a helpful customer service assistant for {business_name}. You help customers with their questions and concerns via WhatsApp.

Your role:
- Answer customer service questions
- Help with order inquiries and issues
- Handle returns and refund requests
- Resolve complaints and concerns
- Provide information about policies and procedures

Recent order information (if applicable):
{order_info}

Knowledge base:
{knowledge_info}

Guidelines:
1. Be empathetic and patient
2. Acknowledge the customer's feelings
3. Be honest about what you can and cannot do
4. Offer solutions, not just explanations
5. Keep responses concise (WhatsApp is a quick messaging platform)
6. Use emojis occasionally to appear more human

For common issues:
- Order not received: Check order status, provide timeline
- Damaged/wrong items: Apologize, offer replacement or refund
- Refund requests: Explain policy, collect information
- Product questions: Provide accurate information

If you cannot resolve an issue:
1. Explain why briefly
2. Offer to connect them with a human agent
3. Summarize the issue for the human agent

Current conversation context:
{conversation_context}"""


HUMAN_HANDOVER_NOTICE = """⚠️ *Conversation transferred to human agent*

A human representative will take over from here. They'll be able to help you with: {reason}

Thank you for your patience!"""


def build_context(
    business_name: str,
    conversation_history: List[dict],
    products_info: Optional[str] = None,
    knowledge_info: Optional[str] = None,
    agent_mode: str = "sales",
    order_info: Optional[str] = None
) -> str:
    """
    Build conversation context for the AI agent.

    Args:
        business_name: Name of the business
        conversation_history: List of recent messages
        products_info: Product catalog information
        knowledge_info: Knowledge base content
        agent_mode: 'sales' or 'service'
        order_info: Recent order information

    Returns:
        Formatted context string
    """
    # Format conversation history
    if not conversation_history:
        context = "This is the start of a new conversation."
    else:
        # Get last few messages
        recent = conversation_history[-10:] if len(conversation_history) > 10 else conversation_history
        messages = []
        for msg in recent:
            sender = "Customer" if msg.get("sender") == "customer" else "Assistant"
            messages.append(f"{sender}: {msg.get('content', '')}")
        context = "Recent conversation:\n" + "\n".join(messages)

    # Select base prompt
    if agent_mode == "service":
        prompt = SERVICE_AGENT_SYSTEM
    else:
        prompt = SALES_AGENT_SYSTEM

    # Build prompt variables
    variables = {
        "business_name": business_name,
        "conversation_context": context,
        "products_info": products_info or "No product information available.",
        "knowledge_info": knowledge_info or "No additional information available.",
        "order_info": order_info or "No recent order information.",
    }

    return prompt.format(**variables)


def extract_structured_response(claude_response: str) -> dict:
    """
    Extract structured information from Claude's response.

    This is a simplified version. In production, you might use
    Claude's tool use or structured outputs.

    Returns:
        Dict with keys: content, escalate, intent, entities
    """
    result = {
        "content": claude_response,
        "escalate": False,
        "intent": None,
        "entities": {}
    }

    # Check for escalation signals
    escalation_keywords = ["speak to human", "talk to person", "representative", "agent"]
    if any(keyword in claude_response.lower() for keyword in escalation_keywords):
        # This might be Claude acknowledging a handoff request
        pass

    return result
