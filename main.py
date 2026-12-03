
import json
import math
import urllib.request
import urllib.error

# Local Ollama API
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:1b"

# SIMULATED cloud-equivalent prices (USD per 1 million tokens)
INPUT_PRICE = 1.00
OUTPUT_PRICE = 3.00

# Demo budget
BUDGET = 0.00060
MAX_OUTPUT_TOKENS = 150

total_cost = 0.0

prompts = [
    "In two short sentences, explain what an AI agent is.",
    "In two short sentences, explain why AI agents need budgets.",
    "Give two short examples of AI agents."
]

for number, prompt in enumerate(prompts, start=1):

    # Estimate input tokens (rough approximation)
    estimated_input = max(1, math.ceil(len(prompt) / 3))

    # Reserve maximum possible cost before execution
    estimated_cost = (
        estimated_input * INPUT_PRICE
        + MAX_OUTPUT_TOKENS * OUTPUT_PRICE
    ) / 1_000_000

    remaining_budget = BUDGET - total_cost

    print(f"\n--- AI RUN #{number} ---")
    print(f"Remaining budget: ${remaining_budget:.8f}")
    print(f"Maximum estimated cost: ${estimated_cost:.8f}")

    # Check budget BEFORE calling the AI
    if estimated_cost > remaining_budget:
        print("\nBUDGET EXCEEDED!")
        print("Request blocked. AI execution stopped.")
        break

    # Prepare request
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "think": False,
        "stream": False,
        "options": {
            "num_predict": MAX_OUTPUT_TOKENS,
            "temperature": 0.3
        }
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as result:
            raw_response = result.read().decode("utf-8")

        try:
            # Normal single JSON response
            data = json.loads(raw_response)

        except json.JSONDecodeError:
            # Fallback: handle multiple JSON records
            chunks = [
                json.loads(line)
                for line in raw_response.splitlines()
                if line.strip()
            ]

            data = chunks[-1].copy()
            data["message"] = {
                "content": "".join(
                    chunk.get("message", {}).get("content", "")
                    for chunk in chunks
                )
            }

    except (urllib.error.URLError, TimeoutError) as error:
        print("Could not contact Ollama:", error)
        break

    except (json.JSONDecodeError, KeyError) as error:
        print("Invalid response from Ollama:", error)
        break

    # Get actual token usage
    input_tokens = data.get("prompt_eval_count", 0)
    output_tokens = data.get("eval_count", 0)

    # Calculate simulated cost
    run_cost = (
        input_tokens * INPUT_PRICE
        + output_tokens * OUTPUT_PRICE
    ) / 1_000_000

    total_cost += run_cost

    print("\nAI RESPONSE:")
    print(data.get("message", {}).get("content", "(No answer returned)"))

    print("\nTOKEN USAGE:")
    print("Input tokens:", input_tokens)
    print("Output tokens:", output_tokens)
    print("Total tokens:", input_tokens + output_tokens)

    print(f"Run cost: ${run_cost:.8f}")
    print(f"Total cost: ${total_cost:.8f}")

print("\n--- FINAL REPORT ---")
print(f"Total spending: ${total_cost:.8f}")
print(f"Budget:         ${BUDGET:.8f}")
print(f"Remaining:      ${max(0, BUDGET - total_cost):.8f}")

print("\nNote: Costs are simulated, not actual Ollama charges.")
