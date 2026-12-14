"""Invalid variants of the workflow run and application examples."""

from .mutation import Mutation, change

APPLICATION_VARIANTS: dict[str, tuple[str, Mutation]] = {
    "workflow_run_with_tool": ("run-workflow", change("tool", to={"name": "read_page", "version": "1.0.0"})),
    "workflow_run_no_case_key": ("run-workflow", change("case_key")),
    "workflow_run_no_application_version": ("run-workflow", change("application_version")),
    "workflow_run_not_application_mode": ("run-workflow", change("mode", to="playground")),
    "workflow_run_with_parent": (
        "run-workflow",
        change("parent_run_id", to="run_01JF8Z6R0A1B2C3D4E5F6G7H8J"),
    ),
    "workflow_child_bad_status": ("run-workflow", change("children", 0, "status", to="done")),
    "tool_test_with_application_version": ("run-tool-test", change("application_version", to="0.1.0")),
    "app_step_agent_and_tool": (
        "application-appeal",
        change("steps", 0, "tool", to={"name": "t", "version": "1"}),
    ),
    "app_agent_step_no_agent": ("application-appeal", change("steps", 0, "agent")),
    "app_agent_as_name_only": ("application-appeal", change("steps", 0, "agent", to="reader")),
    "app_agent_major_only": ("application-appeal", change("steps", 0, "agent", "version", to="1")),
    "app_agent_bad_name": ("application-appeal", change("steps", 0, "agent", "name", to="Reader")),
    "app_step_memory_frozen": ("application-appeal", change("steps", 0, "memory_mode", to="frozen")),
    "app_tool_step_with_memory": (
        "application-appeal",
        change(
            "steps",
            0,
            to={"id": "t", "type": "tool", "tool": {"name": "t", "version": "1"}, "memory_mode": "on"},
        ),
    ),
    "app_step_bad_type": ("application-appeal", change("steps", 0, "type", to="flow")),
    "app_after_twice": ("application-appeal", change("steps", 1, "after", to=["read", "read"])),
    "app_after_bad_id": ("application-appeal", change("steps", 1, "after", to=["Read"])),
    "app_step_skill": ("application-appeal", change("steps", 0, "skill", to={"name": "a", "version": 1})),
    "app_output_empty": ("application-appeal", change("output", to={})),
    "app_output_literal": ("application-appeal", change("output", "services", to="services")),
    "app_no_steps": ("application-appeal", change("steps", to=[])),
    "app_no_input_schema": ("application-appeal", change("input_schema")),
    "app_agents_map": ("application-appeal", change("agents", to={})),
}
