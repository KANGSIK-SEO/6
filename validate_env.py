#!/usr/bin/env python3
"""Validation script for Azure Art Authentication Agent configuration.

Checks .env file and Azure connectivity.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

SAMPLE_IMAGE_URL = (
    "https://upload.wikimedia.org/wikipedia/commons/6/6d/"
    "Good_Food_Display_-_NCI_Visuals_Online.jpg"
)


def _print_section(title):
    """Print a section title between two lines."""
    print("\n" + "-" * 80)
    print(title)
    print("-" * 80)


def _mask(key):
    """Show only the first and last 10 characters of a key."""
    return key[:10] + "***" + key[-10:]


def _check_vision_settings(endpoint, key):
    """Report the Azure Vision settings; return False if one is missing."""
    if not endpoint:
        print("❌ AZURE_VISION_ENDPOINT: NOT SET")
        return False
    print(f"✅ AZURE_VISION_ENDPOINT: {endpoint}")

    if not key:
        print("❌ AZURE_VISION_KEY: NOT SET")
        return False
    print(f"✅ AZURE_VISION_KEY: {_mask(key)}")
    return True


def _report_foundry_settings():
    """Report the optional Microsoft Foundry settings."""
    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
    key = os.getenv("FOUNDRY_API_KEY")

    if endpoint and key:
        print(f"✅ FOUNDRY_PROJECT_ENDPOINT: {endpoint}")
        print(f"✅ FOUNDRY_API_KEY: {_mask(key)}")
        print("🎯 Foundry is configured - LLM expert opinions will be enabled")
    else:
        print("⚠️  Foundry not fully configured (optional)")
        print("   → Expert opinion generation will use simulation mode")


def _report_response(response):
    """Explain the API response; return True only for status 200."""
    if response.status_code == 200:
        print("✅ Azure Vision API is RESPONDING")
        result = response.json()
        print(f"  Response: {result.get('colors', 'Data received')}")
        print("  Connection status: SUCCESS ✓")
        return True
    if response.status_code == 401:
        print("❌ Authentication failed - invalid API key")
        print(f"   Status: {response.status_code}")
        print("   Check AZURE_VISION_KEY is correct")
    elif response.status_code == 404:
        print("❌ Endpoint not found")
        print(f"   Status: {response.status_code}")
        print("   Check AZURE_VISION_ENDPOINT is correct")
    else:
        print(f"❌ Unexpected response: {response.status_code}")
        print(f"   Body: {response.text[:200]}")
    return False


def _test_vision_api(endpoint, key):
    """Send one sample image to Azure Vision and report the outcome."""
    try:
        import httpx

        headers = {
            "Ocp-Apim-Subscription-Key": key,
            "Content-Type": "application/json",
        }

        # Use Azure Vision Analyze endpoint
        url = f"{endpoint.rstrip('/')}/vision/v3.2/analyze"

        # Test with correct visual features for v3.2
        params = {"visualFeatures": "color,objects,tags,description"}

        print(f"📡 Attempting connection to: {url}")
        print("   Testing with sample image URL...")

        with httpx.Client() as client:
            response = client.post(
                url,
                json={"url": SAMPLE_IMAGE_URL},
                headers=headers,
                params=params,
                timeout=10,
            )
            return _report_response(response)

    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        print("   This could be due to network issues or invalid endpoint")
        return False


def validate_env():
    """Validate environment configuration."""
    print("\n" + "=" * 80)
    print("🔍 ART AUTHENTICATION AGENT - ENV VALIDATION")
    print("=" * 80 + "\n")

    env_path = Path(".env")
    if not env_path.exists():
        print("❌ .env file not found!")
        return False

    print(f"✅ .env file found at: {env_path.absolute()}")
    load_dotenv()

    _print_section("📸 AZURE VISION CONFIGURATION")
    vision_endpoint = os.getenv("AZURE_VISION_ENDPOINT")
    vision_key = os.getenv("AZURE_VISION_KEY")
    if not _check_vision_settings(vision_endpoint, vision_key):
        return False

    region = os.getenv("AZURE_REGION", "eastus")
    print(f"✅ AZURE_REGION: {region}")

    _print_section("🤖 MICROSOFT FOUNDRY CONFIGURATION (Optional)")
    _report_foundry_settings()

    _print_section("🔗 TESTING AZURE CONNECTIVITY")
    if not _test_vision_api(vision_endpoint, vision_key):
        return False

    # Summary
    print("\n" + "=" * 80)
    print("✅ VALIDATION COMPLETE - ALL CHECKS PASSED")
    print("=" * 80)
    print("\n🎯 Environment is configured correctly!")
    print(
        "✨ Art Authentication Agent is ready to use Real Azure Vision API\n"
    )

    return True


if __name__ == "__main__":
    success = validate_env()
    sys.exit(0 if success else 1)
