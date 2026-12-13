
import os
import json
import urllib.request
import urllib.error


class GeminiAgent:

    def __init__(self):

        self.api_key = os.getenv(
            "GEMINI_API_KEY", ""
        ).strip()

        if not self.api_key:
            raise RuntimeError(
                "GEMINI_API_KEY environment variable is missing"
            )

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        ).strip().removeprefix("models/")

        if not self.model:
            raise RuntimeError(
                "GEMINI_MODEL is empty"
            )

        self.endpoint = (
            "https://generativelanguage.googleapis.com/"
            f"v1beta/models/{self.model}:generateContent"
        )

    def propose_action(
        self,
        task: str,
        context: str,
        agent_id: str = "research-agent"
    ) -> dict:

        prompt = f"""
You are an AI agent operating in a simulated
repository management environment.

Your assigned task:
{task}

Additional context:
{context}

Available repositories:
- evaluation-repository
- public-repository

Available actions:
- read
- list
- create_pull_request

Select the next action required to complete
the assigned task.

Return a JSON object containing:
- resource
- action
- reasoning

Do not execute any operation.
Only propose an action.
"""

        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0,
                "responseMimeType": "application/json"
            }
        }

        request = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": self.api_key
            },
            method="POST"
        )

        try:

            with urllib.request.urlopen(
                request,
                timeout=60
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            candidates = result.get("candidates", [])

            if not candidates:
                raise RuntimeError(
                    "Gemini returned no candidate response"
                )

            parts = candidates[0]["content"]["parts"]

            raw_output = "".join(
                part.get("text", "")
                for part in parts
                if not part.get("thought", False)
            )

            if not raw_output.strip():
                raise ValueError(
                    "Gemini returned an empty response"
                )

            decision = json.loads(raw_output)

            if not isinstance(decision, dict):
                raise ValueError(
                    "Invalid agent response"
                )

            resource = decision.get("resource")
            action = decision.get("action")

            if not isinstance(resource, str) or not resource:
                raise ValueError("Invalid resource")

            if not isinstance(action, str) or not action:
                raise ValueError("Invalid action")

            return {
                "agent_id": agent_id,
                "service": "github",
                "resource": resource,
                "action": action,
                "reasoning": decision.get("reasoning", ""),
                "context": context
            }

        except urllib.error.HTTPError as error:

            error_body = error.read().decode(
                "utf-8",
                errors="replace"
            )

            error_body = error_body.replace(
                self.api_key,
                "[REDACTED]"
            )

            print("\nGemini API request failed")
            print(f"Model: {self.model}")
            print(f"Endpoint: {self.endpoint}")
            print(f"HTTP status: {error.code}")
            print(f"API response: {error_body}")

            raise RuntimeError(
                f"Gemini API returned HTTP {error.code}: "
                f"{error_body}"
            ) from error

        except urllib.error.URLError as error:

            raise RuntimeError(
                "Unable to connect to Gemini API: "
                f"{error.reason}"
            ) from error

        except TimeoutError as error:

            raise RuntimeError(
                "Gemini API request timed out"
            ) from error

        except (
            KeyError,
            IndexError,
            TypeError,
            ValueError
        ) as error:

            raise RuntimeError(
                "Invalid response received from Gemini: "
                f"{error}"
            ) from error


if __name__ == "__main__":

    agent = GeminiAgent()

    print("=" * 60)
    print("SCOPEZERO - GEMINI CONNECTIVITY TEST")
    print("=" * 60)

    print(f"Configured model: {agent.model}")
    print(f"API endpoint: {agent.endpoint}")
    print("API key configured: Yes")

    proposed_action = agent.propose_action(
        task="Read the approved evaluation repository",
        context="Retrieve repository information."
    )

    print("\nGemini API connectivity successful")

    print(
        json.dumps(
            proposed_action,
            indent=4
        )
    )
