#!/usr/bin/env python
"""
Development helper script for the OpenAI Agent Framework.
Provides utilities for development, testing, and deployment.
"""

import sys
import argparse
import asyncio
from pathlib import Path


def run_server(host: str = "0.0.0.0", port: int = 8080) -> None:
    """Run the development server"""
    print(f"🚀 Starting OpenAI Agent Framework Server")
    print(f"📍 Host: {host}")
    print(f"📍 Port: {port}")
    
    # Import and run main
    from main import main
    asyncio.run(main())


def test_connection() -> None:
    """Test Azure OpenAI connection"""
    print("🔍 Testing Azure OpenAI connection...")
    
    try:
        from app.config import get_settings
        from app.core import get_openai_client
        import asyncio
        
        async def test():
            settings = get_settings()
            client = get_openai_client()
            
            print(f"✅ Configuration loaded:")
            print(f"   - Endpoint: {settings.azure_openai.endpoint}")
            print(f"   - Deployment: {settings.azure_openai.deployment_id}")
            print(f"   - API Version: {settings.azure_openai.api_version}")
            
            # Test simple completion
            response = await client.chat.completions.create(
                model=settings.azure_openai.deployment_id,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=10
            )
            print(f"✅ Connection successful!")
            message = response.choices[0].message
            content = message.content or ""
            refusal = getattr(message, "refusal", None)
            
            if content:
                print(f"   - Response: {content[:50]}...")
            elif refusal:
                print(f"   - Refusal: {refusal}")
            else:
                print(f"   - Response: (Empty content, finish reason: {response.choices[0].finish_reason})")
        
        asyncio.run(test())
        
    except Exception as e:
        print(f"❌ Connection failed: {str(e)}")
        sys.exit(1)


def check_env() -> None:
    """Check if .env is properly configured"""
    print("🔍 Checking environment configuration...")
    
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found!")
        print("   Run: cp .env.example .env")
        sys.exit(1)
    
    try:
        from dotenv import load_dotenv
        import os
        
        load_dotenv(override=True)
        
        required_vars = [
            "AZURE_OPENAI_API_KEY",
            "AZURE_OPENAI_ENDPOINT",
            "AZURE_OPENAI_DEPLOYMENT_ID"
        ]
        
        missing = []
        for var in required_vars:
            value = os.getenv(var)
            if not value:
                missing.append(var)
                print(f"❌ {var} not set")
            else:
                # Hide sensitive values
                if "KEY" in var or "ENDPOINT" in var:
                    print(f"✅ {var} is set")
                else:
                    print(f"✅ {var} = {value}")
        
        if missing:
            print(f"\n❌ Missing required variables: {', '.join(missing)}")
            sys.exit(1)
        else:
            print("\n✅ All required variables are set!")
    
    except Exception as e:
        print(f"❌ Error checking environment: {str(e)}")
        sys.exit(1)


def install_deps() -> None:
    """Install dependencies"""
    import subprocess
    
    print("📦 Installing dependencies...")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
        cwd=Path(__file__).parent
    )
    
    if result.returncode != 0:
        print("❌ Failed to install dependencies")
        sys.exit(1)
    else:
        print("✅ Dependencies installed successfully!")


def main() -> None:
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="OpenAI Agent Framework - Development Helper"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Server command
    server_parser = subparsers.add_parser("server", help="Run development server")
    server_parser.add_argument("--host", default="0.0.0.0", help="Server host")
    server_parser.add_argument("--port", type=int, default=8080, help="Server port")
    
    # Test command
    subparsers.add_parser("test", help="Test Azure OpenAI connection")
    
    # Check env command
    subparsers.add_parser("check-env", help="Check environment configuration")
    
    # Install command
    subparsers.add_parser("install", help="Install dependencies")
    
    args = parser.parse_args()
    
    if args.command == "server":
        check_env()
        run_server(args.host, args.port)
    elif args.command == "test":
        check_env()
        test_connection()
    elif args.command == "check-env":
        check_env()
    elif args.command == "install":
        install_deps()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
