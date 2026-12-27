-- AccessPath Astana, schema v1 (PostgreSQL 16 + PostGIS 3.4).
-- NULL in an accessibility column always means UNKNOWN. It never means "accessible".
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TYPE user_role           AS ENUM ('contributor', 'moderator', 'maintainer');
CREATE TYPE verification_status AS ENUM ('unverified', 'verified', 'disputed');
CREATE TYPE report_status       AS ENUM ('pending', 'confirmed', 'rejected', 'resolved', 'stale');

CREATE TABLE app_user (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email         text NOT NULL UNIQUE,
    password_hash text NOT NULL,
    role          user_role NOT NULL DEFAULT 'contributor',
    created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE pilot_area (
    id          int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    version     text NOT NULL UNIQUE,
    geom        geometry(Polygon, 4326) NOT NULL CHECK (ST_IsValid(geom)),
    approved_on date
);

CREATE TABLE graph_import (
    id          int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source      text NOT NULL,              -- file or extract name with its date
    checksum    text NOT NULL,
    imported_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE node (
    import_id int REFERENCES graph_import ON DELETE CASCADE,
    id        bigint,                       -- OSM node id
    geom      geometry(Point, 4326) NOT NULL,
    PRIMARY KEY (import_id, id)
);
CREATE INDEX node_geom_idx ON node USING gist (geom);

CREATE TABLE edge (
    import_id    int,
    id           text,                      -- stable: way id, segment number, direction
    source       bigint NOT NULL,
    target       bigint NOT NULL,
    length_m     double precision NOT NULL CHECK (length_m > 0),
    steps        boolean,
    kerb_m       double precision CHECK (kerb_m >= 0),
    kerb_unknown boolean NOT NULL,
    incline_pct  double precision,
    width_m      double precision CHECK (width_m > 0),
    surface      text,
    PRIMARY KEY (import_id, id),
    FOREIGN KEY (import_id, source) REFERENCES node ON DELETE CASCADE,
    FOREIGN KEY (import_id, target) REFERENCES node ON DELETE CASCADE
);

CREATE TABLE place (                        -- accessible-location catalogue (FR-16, FR-17)
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name         text NOT NULL,
    category     text NOT NULL,
    geom         geometry(Point, 4326) NOT NULL,
    source       text NOT NULL,
    published    boolean NOT NULL DEFAULT false
);
CREATE INDEX place_geom_idx ON place USING gist (geom);

CREATE TABLE observation (                  -- field audit, kept apart from imported OSM data
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    edge_id      text,                      -- edge.id without import, survives a re-import
    place_id     bigint REFERENCES place,
    attribute    text NOT NULL,
    value        text,                      -- NULL: looked at, but could not be measured
    unit         text,
    method       text NOT NULL,
    observer_id  bigint NOT NULL REFERENCES app_user,
    observed_at  timestamptz NOT NULL,
    status       verification_status NOT NULL DEFAULT 'unverified',
    verified_by  bigint REFERENCES app_user,
    verified_at  timestamptz,
    CHECK (num_nonnulls(edge_id, place_id) = 1),
    CHECK (verified_by IS DISTINCT FROM observer_id OR verified_by IS NULL)  -- independent recheck
);

CREATE TABLE mobility_profile (
    id      text,
    version text,
    limits  jsonb NOT NULL,
    weights jsonb NOT NULL,
    PRIMARY KEY (id, version)
);

CREATE TABLE barrier_report (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    contributor_id  bigint NOT NULL REFERENCES app_user,
    idempotency_key uuid NOT NULL,
    kind            text NOT NULL,
    description     text NOT NULL DEFAULT '',
    geom            geometry(Point, 4326) NOT NULL,
    impassable      boolean NOT NULL DEFAULT false,
    temporary       boolean NOT NULL DEFAULT true,
    status          report_status NOT NULL DEFAULT 'pending',
    version         int NOT NULL DEFAULT 1,   -- optimistic lock for moderators
    observed_at     timestamptz NOT NULL,
    created_at      timestamptz NOT NULL DEFAULT now(),
    UNIQUE (contributor_id, idempotency_key)
);

CREATE TABLE report_edge (                  -- which directed edges the barrier affects
    report_id bigint REFERENCES barrier_report ON DELETE CASCADE,
    edge_id   text,
    PRIMARY KEY (report_id, edge_id)
);

CREATE TABLE photo (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id     bigint NOT NULL REFERENCES barrier_report ON DELETE CASCADE,
    storage_key   text NOT NULL UNIQUE,
    media_type    text NOT NULL CHECK (media_type IN ('image/jpeg', 'image/png')),
    size_bytes    int NOT NULL CHECK (size_bytes BETWEEN 1 AND 5242880),
    exif_removed  boolean NOT NULL CHECK (exif_removed)
);

CREATE TABLE moderation_action (            -- audit log
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    report_id    bigint NOT NULL REFERENCES barrier_report,
    moderator_id bigint NOT NULL REFERENCES app_user,
    old_status   report_status NOT NULL,
    new_status   report_status NOT NULL,
    reason       text NOT NULL CHECK (length(reason) > 0),
    acted_at     timestamptz NOT NULL DEFAULT now()
);

-- Only confirmed or stale impassable reports close an edge. A stale closure stays closed
-- until a moderator rechecks it (FR-12). Pending reports never change routing (FR-11).
CREATE VIEW active_closure AS
SELECT DISTINCT e.import_id, e.id AS edge_id
FROM barrier_report r
JOIN report_edge re ON re.report_id = r.id
JOIN edge e ON e.id = re.edge_id
WHERE r.impassable AND r.status IN ('confirmed', 'stale');
