from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date, datetime


@dataclass
class Experiment:
    id: int
    title: str
    pact_text: str
    prediction: str
    cadence_kind: str
    target_count: int | None
    started_on: date
    planned_end_on: date
    created_at: datetime


@dataclass
class Checkin:
    id: int
    experiment_id: int
    happened_on: date
    did_it: bool
    energy: int
    minutes: int | None
    note: str | None
    created_at: datetime


@dataclass
class Verdict:
    id: int
    experiment_id: int
    decision: str
    reflection_internal: str | None
    reflection_external: str | None
    prediction_note: str | None
    created_at: datetime


def create_experiment(
    db: sqlite3.Connection,
    title: str,
    pact_text: str,
    prediction: str,
    cadence_kind: str,
    target_count: int | None,
    started_on: date,
    planned_end_on: date,
) -> int:
    cur = db.execute(
        """
        insert into experiment
            (title, pact_text, prediction, cadence_kind, target_count, started_on, planned_end_on)
        values (?, ?, ?, ?, ?, ?, ?)
        """,
        (title, pact_text, prediction, cadence_kind, target_count, started_on, planned_end_on),
    )
    db.commit()
    return cur.lastrowid


def get_experiments(db: sqlite3.Connection) -> list[Experiment]:
    rows = db.execute("select * from experiment order by created_at desc")
    return [Experiment(**dict(r)) for r in rows]


def get_experiment(db: sqlite3.Connection, experiment_id: int) -> Experiment | None:
    row = db.execute("select * from experiment where id = ?", (experiment_id,)).fetchone()
    return Experiment(**dict(row)) if row else None


def create_checkin(
    db: sqlite3.Connection,
    experiment_id: int,
    happened_on: date,
    did_it: bool,
    energy: int,
    minutes: int | None,
    note: str | None,
) -> int:
    cur = db.execute(
        """
        insert into checkin
            (experiment_id, happened_on, did_it, energy, minutes, note)
        values (?, ?, ?, ?, ?, ?)
        """,
        (experiment_id, happened_on, did_it, energy, minutes, note),
    )
    db.commit()
    return cur.lastrowid


def get_checkins(db: sqlite3.Connection, experiment_id: int) -> list[Checkin]:
    rows = db.execute(
        "select * from checkin where experiment_id = ? order by happened_on desc, created_at desc",
        (experiment_id,),
    )
    return [Checkin(**dict(r)) for r in rows]


def create_verdict(
    db: sqlite3.Connection,
    experiment_id: int,
    decision: str,
    reflection_internal: str | None,
    reflection_external: str | None,
    prediction_note: str | None,
) -> int:
    cur = db.execute(
        """
        insert into verdict
            (experiment_id, decision, reflection_internal, reflection_external, prediction_note)
        values (?, ?, ?, ?, ?)
        """,
        (experiment_id, decision, reflection_internal, reflection_external, prediction_note),
    )
    db.commit()
    return cur.lastrowid


def get_verdict(db: sqlite3.Connection, experiment_id: int) -> Verdict | None:
    row = db.execute(
        "select * from verdict where experiment_id = ? order by created_at desc limit 1",
        (experiment_id,),
    ).fetchone()
    return Verdict(**dict(row)) if row else None
