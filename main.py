from datetime import date
from typing import Optional

from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

import db
import queries

app = FastAPI()
templates = Jinja2Templates(directory="templates")

_setup_conn = db.connect()
db.init_db(_setup_conn)
_setup_conn.close()


def get_db():
    conn = db.connect()
    try:
        yield conn
    finally:
        conn.close()


def days_remaining(experiment: queries.Experiment) -> int:
    return (experiment.planned_end_on - date.today()).days


def status(experiment: queries.Experiment, verdict: Optional[queries.Verdict]) -> str:
    if verdict is not None:
        return "closed"
    return "overdue" if days_remaining(experiment) < 0 else "active"


@app.get("/")
def home(request: Request, conn=Depends(get_db)):
    experiments = queries.get_experiments(conn)
    rows = []
    for e in experiments:
        verdict = queries.get_verdict(conn, e.id)
        rows.append(
            {
                "experiment": e,
                "days_remaining": days_remaining(e),
                "status": status(e, verdict),
                "verdict": verdict,
            }
        )
    return templates.TemplateResponse(
        "index.html", {"request": request, "rows": rows}
    )


@app.get("/experiments/new")
def new_experiment_form(request: Request):
    return templates.TemplateResponse(
        "new_experiment.html", {"request": request, "today": date.today().isoformat()}
    )


@app.post("/experiments")
def create_experiment(
    title: str = Form(...),
    pact_text: str = Form(...),
    prediction: str = Form(...),
    cadence_kind: str = Form(...),
    target_count: Optional[int] = Form(None),
    started_on: date = Form(...),
    planned_end_on: date = Form(...),
    conn=Depends(get_db),
):
    experiment_id = queries.create_experiment(
        conn,
        title=title,
        pact_text=pact_text,
        prediction=prediction,
        cadence_kind=cadence_kind,
        target_count=target_count if cadence_kind == "weekly" else None,
        started_on=started_on,
        planned_end_on=planned_end_on,
    )
    return RedirectResponse(f"/experiments/{experiment_id}", status_code=303)


@app.get("/experiments/{experiment_id}")
def show_experiment(request: Request, experiment_id: int, conn=Depends(get_db)):
    experiment = queries.get_experiment(conn, experiment_id)
    checkins = queries.get_checkins(conn, experiment_id)
    verdict = queries.get_verdict(conn, experiment_id)
    return templates.TemplateResponse(
        "experiment.html",
        {
            "request": request,
            "experiment": experiment,
            "days_remaining": days_remaining(experiment),
            "status": status(experiment, verdict),
            "checkins": checkins,
            "verdict": verdict,
            "today": date.today().isoformat(),
        },
    )


@app.post("/experiments/{experiment_id}/checkins")
def create_checkin(
    experiment_id: int,
    happened_on: date = Form(...),
    did_it: bool = Form(False),
    energy: int = Form(...),
    minutes: Optional[int] = Form(None),
    note: Optional[str] = Form(None),
    conn=Depends(get_db),
):
    queries.create_checkin(
        conn,
        experiment_id=experiment_id,
        happened_on=happened_on,
        did_it=did_it,
        energy=energy,
        minutes=minutes,
        note=note,
    )
    return RedirectResponse(f"/experiments/{experiment_id}", status_code=303)


@app.post("/experiments/{experiment_id}/verdict")
def create_verdict(
    experiment_id: int,
    decision: str = Form(...),
    reflection_internal: Optional[str] = Form(None),
    reflection_external: Optional[str] = Form(None),
    prediction_note: Optional[str] = Form(None),
    conn=Depends(get_db),
):
    queries.create_verdict(
        conn,
        experiment_id=experiment_id,
        decision=decision,
        reflection_internal=reflection_internal,
        reflection_external=reflection_external,
        prediction_note=prediction_note,
    )
    return RedirectResponse(f"/experiments/{experiment_id}", status_code=303)
