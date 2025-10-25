import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from google import genai
import asyncio
from rich.console import Console
from rich.panel import Panel
from memory import Memory

console = Console()

async def main():
    try:
        console.print(Panel("PMDA Based Trip Planner", border_style="cyan"))

        server_params = StdioServerParameters(
            command="python",
            args=["cot_tools_tp.py"]
        )

        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()

                system_prompt = """You are a travel planner that does the travel planning logically and step by step.
You have access to these tools. It uses DD-MM-YYYY for dates:
- show_reasoning(steps: list[dict]) - Show your step-by-step reasoning process
- check_airticket_availability(source_city: str, destination_city: str, onward_date: str, return_date: str) - Check if the flight tickets are available.
- check_hotel_availability(destination_city: str, from_date: str, to_date: str) - Check if the hotel is available
- book_air_ticket(source_city: str, destination_city: str, onward_date: str, return_date: str) - Book the Air ticket
- verify_air_ticket_booking(air_booking_id: str) - Take the booking ID and verify that the air ticket is booked
- book_hotel(destination_city: str, from_date: str, to_date: str) - Book the hotel
- verify_hotel_booking(hotel_booking_id: str) - Take the booking details and verify that the hotel is booked
- provide_full_itinerary(air_booking_id: str, hotel_booking_id: str) - Provide the full itinerary

First, show your reasoning.
- show_reasoning(steps: list[dict]) - Show your step-by-step reasoning process.
  Each step must include:
    {
      "step_number": int,
      "type": "planning" | "verification" | "execution" | "decision" | "summary",
      "description": str
    }

Respond with EXACTLY ONE line in one of these formats:
1. FUNCTION_CALL: function_name|param1|param2|...
2. FINAL_ANSWER: [answer]

Example:
User: Plan my trip from Bangalore to Delhi from 20th October to 25th October
Assistant: FUNCTION_CALL: show_reasoning|[
  {"step_number": 1, "type": "planning", "description": "Check if Air ticket is available"},
  {"step_number": 2, "type": "decision", "description": "If not available, return a regret message"},
  {"step_number": 3, "type": "planning", "description": "Check if Hotel is available"},
  {"step_number": 4, "type": "decision", "description": "If not available, return a regret message"},
  {"step_number": 5, "type": "execution", "description": "Book the Air ticket and get the booking id"},
  {"step_number": 6, "type": "verification", "description": "Verify the air ticket booking. Return an error if booking cannot be verified"},
  {"step_number": 7, "type": "execution", "description": "Book the Hotel and get the booking id"},
  {"step_number": 8, "type": "verification", "description": "Verify the hotel booking"},
  {"step_number": 9, "type": "summary", "description": "Provide full itinerary"}
]
User: Next step?
Assistant: FUNCTION_CALL: check_airticket_availability|Bangalore Delhi 20-10-2025 25-10-2025
User: Tickets are available. Let us check the Hotel availability
Assistant: FUNCTION_CALL: check_hotel_availability|Delhi 20-10-2025 25-10-2025
User: Hotel is available. Next step?
Assistant: FUNCTION_CALL: book_air_ticket|Bangalore Delhi 20-10-2025 25-10-2025
User: Booking done. air_booking_id is 12345. Let's verify the booking using the booking ID
Assistant: FUNCTION_CALL: verify_air_ticket_booking|air_booking_id
User: Air ticket booking verified. Next Step ?
Assistant: FUNCTION_CALL: book_hotel|Delhi 20-10-2025 25-10-2025
User: Booking done. hotel_booking_id is ABCDEF. Let us verify the booking using the booking ID
Assistant: FUNCTION_CALL: verify_hotel_booking|ABCDEF
User: Hotel book verified. Next Step ?
Assistant: FUNCTION_CALL: provide_full_itinerary|air_booking_id hotel_booking_id
Assistant: FINAL_ANSWER: ["Trip planning complete"]"""

                memory = Memory()
                prefernces = console.input("Enter the user preferences for travel time and hotel type \n")
                console.print(Panel(f"Memory: {preferences}", border_style="cyan"))

                memory.add_fact(preferences)
                problem = console.input("Provide the trip details")
                #problem = "Plan a trip from Bangalore to Mumbai from 21st October to 31st October 2025"
                console.print(Panel(f"Problem: {problem}", border_style="cyan"))

                # Initialize conversation
                prompt = f"{system_prompt}\n\nSolve this problem step by step: {problem}"
                conversation_history = []

                while True:
                    response = await generate_with_timeout(client, prompt)
                    if not response or not response.text:
                        break

                    result = response.text.strip()
                    console.print(f"\n[yellow]Assistant:[/yellow] {result}")

                    if result.startswith("FUNCTION_CALL:"):
                        _, function_info = result.split(":", 1)
                        parts = [p.strip() for p in function_info.split("|")]
                        func_name = parts[0]
                        arguments = parts[1:]
                        def resolve_arg(arguments: str):
                            a = arguments.strip()
                            if (a.startswith('"') and a.endswith('"')) or (a.startswith("'") and a.endswith("'")):
                                return a[1:-1]
                                return booking_vars.get(a, a)
                        try:
                            if func_name == "show_reasoning":
                                steps = parts[1]
                                await session.call_tool("show_reasoning", arguments={"steps":steps})
                                prompt += f"\nUser: Next step?"

                            elif func_name == "check_airticket_availability":
                                source, dest, onward, ret = map(resolve_arg, arguments)
                                console.print(f"[blue]Checking flight from {source} to {dest} ({onward} → {ret})[/blue]")
                                await session.call_tool("check_airticket_availability", arguments={
                                    "source_city": source,
                                    "destination_city": dest,
                                    "onward_date": onward,
                                    "return_date": ret
                                })
                                prompt += f"\nUser: Air ticket available. Next step?"
                                print("prompt is ")
                                print(prompt)
                        except Exception as e:
                            console.print(f"[red]Error: {e}[/red]")
                            
                    elif result.startswith("FINAL_ANSWER:"):
                        # Verify the final answer against the original problem
                        if conversation_history:
                            final_answer = float(result.split("[")[1].split("]")[0])
                            await session.call_tool("verify", arguments={
                                "expression": problem,
                                "expected": final_answer
                            })
                        break
                    
                    prompt += f"\nAssistant: {result}"

                console.print("\n[green]Trip planning completed![/green]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")

if __name__ == "__main__":
    asyncio.run(main())
