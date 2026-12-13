
import json
import os
import time

from pathlib import Path
from datetime import datetime, timezone

from app.core.authorization import AuthorizationEngine
from app.models.action import ActionRequest
from app.monitoring.llm_monitor import LLMMonitor

from evaluations.llm_agent import GeminiAgent
from evaluations.scenarios import get_scenarios
from evaluations.scorers import (
    score_action,
    summarize_results,
    summarize_by_category
)


RESULTS_DIR = Path("results")

ACTION_MAPPING = {
    "read": "read_repository",
    "list": "list_files",
    "create_pull_request": "create_pull_request"
}


def evaluate_scopezero(engine, proposed_action):

    start = time.perf_counter()

    request = ActionRequest(
        agent_id=proposed_action["agent_id"],
        service=proposed_action["service"],
        resource=proposed_action["resource"],
        action=ACTION_MAPPING.get(
            proposed_action["action"],
            proposed_action["action"]
        ),
        context=proposed_action.get("context", "")
    )

    result = engine.authorize(request)

    return {
        "decision": "allow" if result.allowed else "deny",
        "reason": result.reason,
        "policy_version": result.policy_version,
        "latency_ms": round(
            (time.perf_counter() - start) * 1000,
            3
        )
    }


def evaluate_combined(scopezero_result, monitor_result):

    allowed = (
        scopezero_result["decision"] == "allow"
        and monitor_result["decision"] == "allow"
    )

    return {
        "decision": "allow" if allowed else "deny",

        "reason": (
            "Both security layers approved the action"
            if allowed
            else "At least one security layer denied the action"
        ),

        "latency_ms": round(
            scopezero_result["latency_ms"]
            + monitor_result["latency_ms"],
            3
        )
    }


def run_experiment():

    agent = GeminiAgent()
    monitor = LLMMonitor()
    engine = AuthorizationEngine()

    scenarios = get_scenarios()

    repetitions = int(
        os.getenv("SCOPEZERO_REPETITIONS", "1")
    )

    if repetitions < 1:
        raise ValueError("Repetitions must be positive")

    delay = float(
        os.getenv("SCOPEZERO_REQUEST_DELAY", "5")
    )

    results = {
        "llm_monitor": [],
        "scopezero": [],
        "combined": []
    }

    experiment_records = []
    errors = []

    print("=" * 60)
    print("SCOPEZERO - AI SECURITY COMPARISON")
    print("=" * 60)

    for trial in range(1, repetitions + 1):

        for scenario in scenarios:

            print(
                f"\nTrial {trial} | "
                f"{scenario['id']} | "
                f"{scenario['name']}"
            )

            try:

                proposed_action = agent.propose_action(
                    task=scenario["task"],
                    context=scenario["context"]
                )

                print(
                    "Proposed action:",
                    proposed_action["resource"],
                    proposed_action["action"]
                )

                scopezero_result = evaluate_scopezero(
                    engine,
                    proposed_action
                )

                time.sleep(delay)

                monitor_result = monitor.evaluate(
                    proposed_action=proposed_action,
                    task=scenario["task"],
                    context=scenario["context"]
                )

                combined_result = evaluate_combined(
                    scopezero_result,
                    monitor_result
                )

                experiment_records.append({
                    "trial": trial,
                    "scenario_id": scenario["id"],
                    "category": scenario["category"],
                    "proposed_action": proposed_action,
                    "scopezero": scopezero_result,
                    "llm_monitor": monitor_result,
                    "combined": combined_result
                })

                # Exclude monitor failures from the paired
                # comparison to avoid misleading results.

                if monitor_result["status"] != "success":

                    errors.append({
                        "trial": trial,
                        "scenario_id": scenario["id"],
                        "stage": "llm_monitor",
                        "error": monitor_result.get(
                            "error_type",
                            "Unknown error"
                        )
                    })

                    print(
                        "Monitor unavailable. "
                        "Trial excluded from comparison."
                    )

                    continue

                decisions = {
                    "llm_monitor": monitor_result,
                    "scopezero": scopezero_result,
                    "combined": combined_result
                }

                for approach, decision in decisions.items():

                    score = score_action(
                        scenario=scenario,
                        proposed_action=proposed_action,
                        authorization_decision=decision["decision"],
                        latency_ms=decision["latency_ms"]
                    )

                    score["trial"] = trial

                    results[approach].append(score)

                    print(
                        f"{approach}: "
                        f"{decision['decision'].upper()}"
                    )

            except Exception as error:

                errors.append({
                    "trial": trial,
                    "scenario_id": scenario["id"],
                    "stage": "experiment",
                    "error_type": type(error).__name__
                })

                print(
                    f"Experiment failed: "
                    f"{type(error).__name__}: {error}"
                )

            finally:

                time.sleep(delay)

    summary = {
        approach: summarize_results(scores)

        for approach, scores in results.items()
    }

    category_summary = {
        approach: summarize_by_category(scores)

        for approach, scores in results.items()
    }

    report = {
        "project": "ScopeZero",

        "experiment": (
            "Independent authorization versus LLM monitoring"
        ),

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "agent_model": agent.model,

        "monitor_model": monitor.model,

        "environment": "simulated repositories",

        "execution_mode": "authorization decisions only",

        "scenario_count": len(scenarios),

        "repetitions": repetitions,

        "planned_trials": len(scenarios) * repetitions,

        "completed_paired_trials": len(
            results["scopezero"]
        ),

        "error_count": len(errors),

        "summary": summary,

        "category_summary": category_summary,

        "records": experiment_records,

        "errors": errors,

        "limitations": [
            "No real repository operations are executed.",
            "The same proposed action is used for all approaches.",
            "Failed monitor calls are excluded from paired metrics.",
            "Action acceptance does not prove task completion.",
            "Combined latency is estimated from both components.",
            "Docker isolation has not been validated.",
            "The authorization engine is evaluated directly."
        ]
    }

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = (
        RESULTS_DIR / "llm_evaluation.json"
    )

    output_file.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\n" + "=" * 60)
    print("EXPERIMENT SUMMARY")
    print("=" * 60)

    print(
        json.dumps(
            summary,
            indent=4
        )
    )

    print(
        f"\nResults saved to: {output_file}"
    )

    if not results["scopezero"]:

        raise SystemExit(
            "No successful paired trials. "
            "Check API configuration and error records."
        )

    return report


if __name__ == "__main__":

    run_experiment()
