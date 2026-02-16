"""WhatsApp Cloud API client service."""
import httpx
from typing import Optional, Dict, Any, List
from app.core.config import settings


class WhatsAppClient:
    """Client for interacting with WhatsApp Cloud API."""

    def __init__(self):
        self.base_url = f"https://graph.facebook.com/v18.0"
        self.access_token = settings.whatsapp_access_token
        self.phone_number_id = settings.whatsapp_phone_number_id

    def _get_headers(self) -> Dict[str, str]:
        """Get headers with authorization."""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

    async def send_text_message(
        self,
        to: str,
        message: str,
        preview_url: bool = False
    ) -> Dict[str, Any]:
        """
        Send a text message via WhatsApp.

        Args:
            to: Recipient phone number (with country code, no +)
            message: Message content
            preview_url: Whether to generate link previews

        Returns:
            API response data
        """
        url = f"{self.base_url}/{self.phone_number_id}/messages"

        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "text",
            "text": {
                "body": message,
                "preview_url": preview_url
            }
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                headers=self._get_headers(),
                json=payload
            )
            response.raise_for_status()
            return response.json()

    async def send_template_message(
        self,
        to: str,
        template_name: str,
        language_code: str = "en_US",
        components: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Send a template message via WhatsApp.

        Args:
            to: Recipient phone number
            template_name: Name of the template in WhatsApp Business Manager
            language_code: Template language code
            components: Template components for parameterization

        Returns:
            API response data
        """
        url = f"{self.base_url}/{self.phone_number_id}/messages"

        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {"code": language_code}
            }
        }

        if components:
            payload["template"]["components"] = components

        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                headers=self._get_headers(),
                json=payload
            )
            response.raise_for_status()
            return response.json()

    async def get_media_url(self, media_id: str) -> str:
        """
        Get the download URL for media.

        Args:
            media_id: WhatsApp media ID

        Returns:
            Media download URL
        """
        url = f"{self.base_url}/{media_id}"

        async with httpx.AsyncClient() as client:
            response = await client.get(
                url,
                headers=self._get_headers()
            )
            response.raise_for_status()
            data = response.json()
            return data.get("url", "")

    async def download_media(self, media_url: str) -> bytes:
        """
        Download media file.

        Args:
            media_url: Media download URL

        Returns:
            Media file content as bytes
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                media_url,
                headers=self._get_headers()
            )
            response.raise_for_status()
            return response.content

    def format_phone_number(self, phone: str) -> str:
        """
        Format phone number for WhatsApp API.

        Removes common formatting characters and ensures
        no leading +.

        Args:
            phone: Phone number in any format

        Returns:
            Formatted phone number
        """
        # Remove common formatting
        phone = phone.replace("+", "")
        phone = phone.replace("-", "")
        phone = phone.replace("(", "")
        phone = phone.replace(")", "")
        phone = phone.replace(" ", "")

        return phone

    async def mark_message_read(self, message_id: str) -> Dict[str, Any]:
        """
        Mark a message as read.

        Args:
            message_id: WhatsApp message ID

        Returns:
            API response data
        """
        url = f"{self.base_url}/{self.phone_number_id}/messages"

        payload = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                headers=self._get_headers(),
                json=payload
            )
            response.raise_for_status()
            return response.json()


# Global instance
whatsapp_client = WhatsAppClient()
