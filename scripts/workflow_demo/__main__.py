"""The slice 8 check through the API, on a private stack: `uv run python -m scripts.workflow_demo`.
The UI part (build in Build, open the run in the inspector, Run and Rename) is checked by hand."""

from scripts.workflow_demo import build, checks
from scripts.workflow_demo.stack import private_stack


def main() -> None:
    with private_stack() as (api, stack):
        worker = stack.worker()
        build.agents(api)
        print("PASS parallel workflow:")
        document = checks.parallel_run(api)
        print("PASS", checks.feedback_lands(api))
        print("PASS", checks.rollback(api, document))
        print("PASS", checks.killed_worker(api, stack, worker))
    print("slice 8 check passed")


if __name__ == "__main__":
    main()
