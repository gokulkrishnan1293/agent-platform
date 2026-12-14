"""Aggregate the last 30 days once for the catalog and per step for the drawer."""

from datetime import timedelta

from sqlalchemy import distinct, func, select

from platform_db.models import Run, RunEvent, RunItem


def activity(db):
    usage = Run.usage
    since = Run.queued_at >= func.now() - timedelta(days=30)
    totals = (
        select(
            Run.agent_id,
            func.count(),
            func.sum(usage["tokens_in"].as_integer() + usage["tokens_out"].as_integer()),
            func.sum(usage["cost_usd"].as_float()),
            func.percentile_cont(0.5).within_group(usage["duration_ms"].as_integer()),
        )
        .where(since, Run.agent_id.is_not(None))
        .group_by(Run.agent_id)
    )
    items = dict(
        db.execute(select(Run.agent_id, func.count()).join(RunItem).where(since).group_by(Run.agent_id)).all()
    )
    return {
        agent: dict(runs=count, tokens=tokens or 0, cost=cost, items=items.get(agent, 0), p50_ms=ms)
        for agent, count, tokens, cost, ms in db.execute(totals)
    }


def step_counts(db, agent):
    return dict(
        db.execute(
            select(RunEvent.step_id, func.count(distinct(Run.id)))
            .join(Run)
            .where(
                Run.agent_id == agent.id,
                RunEvent.kind == "step_started",
                Run.queued_at >= func.now() - timedelta(days=30),
            )
            .group_by(RunEvent.step_id)
        ).all()
    )
