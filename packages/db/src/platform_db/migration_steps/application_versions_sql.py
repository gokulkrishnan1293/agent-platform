"""SQL for migration 0007: the run check before and after, the version guard, and the backfill's queries."""

AGENT_OR_TOOL = (
    "(mode = 'tool_test' AND agent_id IS NULL AND tool_name IS NOT NULL AND tool_version IS NOT NULL)"
    " OR (mode <> 'tool_test' AND agent_id IS NOT NULL AND tool_name IS NULL AND tool_version IS NULL)"
)
RUN_KIND = (
    "(mode = 'tool_test' AND agent_id IS NULL AND application_version_id IS NULL"
    " AND tool_name IS NOT NULL AND tool_version IS NOT NULL)"
    " OR (mode <> 'tool_test' AND agent_id IS NOT NULL AND tool_name IS NULL AND tool_version IS NULL)"
    " OR (mode = 'application' AND agent_id IS NULL AND tool_name IS NULL AND tool_version IS NULL"
    " AND application_version_id IS NOT NULL AND case_key IS NOT NULL AND parent_run_id IS NULL)"
)
GUARD = """
    CREATE FUNCTION refuse_application_version_change() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
        IF TG_OP = 'DELETE' OR (NEW.id, NEW.application_id, NEW.version, NEW.definition, NEW.definition_hash,
                NEW.note, NEW.published_by, NEW.published_at)
            IS DISTINCT FROM (OLD.id, OLD.application_id, OLD.version, OLD.definition, OLD.definition_hash,
                OLD.note, OLD.published_by, OLD.published_at) THEN
            RAISE EXCEPTION 'application version % is immutable; only its status may change', OLD.id
                USING ERRCODE = 'integrity_constraint_violation';
        END IF;
        RETURN NEW;
    END $$
"""
LINKS = """
    SELECT l.application_id, a.name, v.version, v.definition, l.memory_mode, l.feedback_policy
    FROM application_agents l
    JOIN agents a ON a.id = l.agent_id
    JOIN agent_versions v ON v.id = l.pinned_version_id
    ORDER BY a.name
"""
INSERT_VERSION = """
    INSERT INTO application_versions
        (id, application_id, version, definition, definition_hash, note, published_by)
    VALUES (:id, :app, '0.1.0', CAST(:definition AS jsonb), :hash, :note, 'local')
"""
INSERT_DRAFT = """
    INSERT INTO application_drafts (application_id, definition, definition_hash, updated_by)
    VALUES (:app, CAST(:definition AS jsonb), :hash, 'local')
"""
