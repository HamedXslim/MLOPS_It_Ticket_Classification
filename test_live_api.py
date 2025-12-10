"""Test the live API with multiple tickets"""
import requests
import json
from colorama import init, Fore, Style

init()

API_URL = "http://localhost:8000/predict"

test_tickets = [
    "My computer won't start and screen is black",
    "I need access to the shared network drive",
    "Can you help me with payroll questions?",
    "Request admin rights to install software",
    "Printer not working properly",
    "Need to submit vacation request",
    "Storage space is full on my drive",
    "My email is not syncing"
]

print(f"\n{Fore.CYAN}{'='*60}")
print("🚀 Testing Live API")
print(f"{'='*60}{Style.RESET_ALL}\n")

for i, ticket in enumerate(test_tickets, 1):
    try:
        response = requests.post(
            API_URL,
            json={"text": ticket},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            confidence = result['confidence'] * 100
            
            print(f"{Fore.YELLOW}Test {i}: {ticket}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}  → {result['prediction']} ({confidence:.1f}% confidence){Style.RESET_ALL}")
            
            # Show top 3 predictions
            if 'top_predictions' in result:
                print(f"{Fore.CYAN}  Top 3:", end="")
                for pred in result['top_predictions'][:3]:
                    print(f" {pred['category']} ({pred['confidence']*100:.1f}%)", end=" |")
                print(f"{Style.RESET_ALL}\n")
            else:
                print()
        else:
            print(f"{Fore.RED}❌ Error {response.status_code}: {response.text}{Style.RESET_ALL}\n")
            
    except requests.exceptions.ConnectionError:
        print(f"{Fore.RED}❌ Connection failed - API server not running!{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}Start server with: python -m uvicorn api:app --host 0.0.0.0 --port 8000{Style.RESET_ALL}\n")
        break
    except Exception as e:
        print(f"{Fore.RED}❌ Error: {str(e)}{Style.RESET_ALL}\n")

print(f"{Fore.CYAN}{'='*60}")
print("✅ Testing Complete!")
print(f"{'='*60}{Style.RESET_ALL}\n")
