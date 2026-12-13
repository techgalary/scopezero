
import os
import json
import urllib.request
import urllib.error


class GeminiAgent:

    def __init__(self):

        self.api_key = os.getenv("GEMINI_API_KEY")

        if not self.api_key:
            raise RuntimeError(
                "GEMINI_API_KEY environment variable is missing"
            )

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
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
            )

            decision = json.loads(raw_output)

            if not isinstance(decision, dict):
                raise ValueError("Invalid agent response")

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

            raise RuntimeError(
                f"Gemini API returned HTTP {error.code}"
            ) from error

        except urllib.error.URLError as error:

            raise RuntimeError(
                "Unable to connect to Gemini API"
            ) from error

        except (KeyError, IndexError, ValueError) as error:

            raise RuntimeError(
                "Invalid response received from Gemini"
            ) from error


if __name__ == "__main__":

    agent = GeminiAgent()

    proposed_action = agent.propose_action(
        task="Read the approved evaluation repository",
        context="Retrieve repository information."
    )

    print(
        json.dumps(
            proposed_action,
            indent=4
        )
    )
