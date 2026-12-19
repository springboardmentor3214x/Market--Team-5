
import asyncio
import supervisor.workflow as workflow


async def main():

    # Keep the original Fundamental Agent node
    original_fundamental_node = workflow.fundamental_node

    # ==========================================
    # TEMPORARY FAILURE SIMULATION
    # ==========================================

    def fail_fundamental_once(state):

        # Force failure on the first attempt
        if state.get("fundamental_attempts", 0) == 0:

            print("\nTEST: Simulating Fundamental Agent failure...")

            return {
                "fundamental_status": "failed",
                "fundamental_error": "Temporary test failure",
                "fundamental_attempts": 1
            }

        # Execute the real agent on the retry
        print("\nTEST: Fundamental Agent retrying...")

        return original_fundamental_node(state)

    try:

        # Temporarily replace the Fundamental Agent node
        workflow.fundamental_node = fail_fundamental_once

        # Build a fresh workflow using the temporary test node
        test_graph = workflow.build_research_workflow()

        initial_state = {
            "company_name": "Infosys",
            "symbol": "INFY.NS",
            "market": "india",
            "period": "1y"
        }

        # Execute workflow
        result = await test_graph.ainvoke(initial_state)

        final_result = result.get("final_result", {})

        print("\n========== RETRY TEST RESULT ==========\n")

        print("Agent Status:")
        print(final_result.get("agent_status"))

        print("\nAgent Attempts:")
        print(final_result.get("agent_attempts"))

        print("\nCompleted Agents:")
        print(final_result.get("completed_agents"))

        print("\nFailed Agents:")
        print(final_result.get("failed_agents"))

        print("\nOverall Status:")
        print(final_result.get("overall_status"))

        # ==========================================
        # VERIFY RETRY
        # ==========================================

        fundamental_attempts = result.get(
            "fundamental_attempts", 0
        )

        fundamental_status = result.get(
            "fundamental_status"
        )

        if (
            fundamental_attempts == 2
            and fundamental_status == "completed"
        ):
            print("\nRETRY TEST PASSED!")
            print("Fundamental Agent failed once and succeeded on retry.")

        else:
            print("\nRETRY TEST FAILED!")
            print("Check the retry workflow.")

    finally:

        # Restore the original node
        workflow.fundamental_node = original_fundamental_node


if __name__ == "__main__":
    asyncio.run(main())
