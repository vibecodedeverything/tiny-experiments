create table if not exists experiment (
    id integer primary key,
    title text not null,
    pact_text text not null,
    prediction text not null,
    cadence_kind text not null,       -- 'daily' | 'weekly'
    target_count integer,             -- null when daily
    started_on date not null,
    planned_end_on date not null,
    created_at timestamp not null default (datetime('now', 'localtime'))
);

create table if not exists checkin (
    id integer primary key,
    experiment_id integer not null references experiment(id),
    happened_on date not null,
    did_it boolean not null,
    energy integer not null,
    minutes integer,
    note text,
    created_at timestamp not null default (datetime('now', 'localtime'))
);

create table if not exists verdict (
    id integer primary key,
    experiment_id integer not null references experiment(id),
    decision text not null,           -- 'persist' | 'pivot' | 'pause'
    reflection_internal text,         -- what you noticed in yourself
    reflection_external text,         -- what you noticed around you / from others
    prediction_note text,             -- how wrong past-you was
    created_at timestamp not null default (datetime('now', 'localtime'))
);
