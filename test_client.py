"""
Simple API client for testing the OpenAI Agent Framework.
Use this to test endpoints without curl.
"""

import asyncio
import aiohttp
import json
from typing import Dict, Any


class AgentFrameworkClient:
    """Client for testing the Agent Framework API"""
    
    def __init__(self, base_url: str = "http://localhost:8080"):
        self.base_url = base_url
    
    async def health_check(self) -> Dict[str, Any]:
        """Check server health"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.base_url}/health") as resp:
                return await resp.json()
    
    async def chat(self, message: str) -> Dict[str, Any]:
        """Send a chat message"""
        payload = {"message": message}
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.base_url}/api/chat",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as resp:
                return await resp.json()
    
    async def research(self, query: str) -> Dict[str, Any]:
        """Conduct research"""
        payload = {"query": query}
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.base_url}/api/research",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as resp:
                return await resp.json()


async def main():
    """Test the API"""
    client = AgentFrameworkClient()
    
    print("=" * 60)
    print("OpenAI Agent Framework - API Test Client")
    print("=" * 60)
    
    # Test health check
    print("\n1️⃣  Testing Health Check...")
    try:
        response = await client.health_check()
        print(f"✅ Health: {json.dumps(response, indent=2)}")
    except Exception as e:
        print(f"❌ Error: {e}")
        return
    
    # Test chat
    print("\n2️⃣  Testing Chat Endpoint...")
    try:
        response = await client.chat("What is machine learning?")
        print(f"✅ Chat Response:")
        print(f"   Response: {response.get('response', '')[:100]}...")
        print(f"   Trace ID: {response.get('trace_id')}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test research
    print("\n3️⃣  Testing Research Endpoint...")
    print("   (This may take a while...)")
    try:
        response = await client.research("Recent advances in AI")
        print(f"✅ Research Response:")
        print(f"   Status: {response.get('status')}")
        print(f"   Trace ID: {response.get('trace_id')}")
        report = response.get('report', '')
        print(f"   Report Preview: {report[:200]}...")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("Test Complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
