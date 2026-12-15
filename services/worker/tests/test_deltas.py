from types import SimpleNamespace

from platform_worker import deltas


def _work(mode: str, parent: str | None = None) -> SimpleNamespace:
    return SimpleNamespace(mode=mode, run_id="run_child", parent_run_id=parent)


def test_eval_runs_send_no_deltas():
    assert deltas.make_publish(object(), _work("eval")) is None


def test_a_child_run_sends_on_its_own_and_its_parents_channel():
    publish = deltas.make_publish("engine", _work("application", "run_parent"))
    assert publish is not None
    assert publish.args == ("engine", ["run_child", "run_parent"])
    assert deltas.make_publish("engine", _work("playground")).args == ("engine", ["run_child"])
