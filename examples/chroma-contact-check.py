"""Exercise ChromaPages public intake migrations against disposable PostgreSQL."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
from tempfile import TemporaryDirectory

REVISION = "192486e7b9cd8abf175983ad677fb2f44952e8e2"
MIGRATIONS = (
    "supabase/migrations/20261206221547_contact_intake.sql",
    "supabase/migrations/20261207035338_hostinger_contact_intake.sql",
    "supabase/migrations/20261210043424_staff_receipt_lookup.sql",
)
RPC = "public.chroma_contact_hostinger(jsonb)"


def exercise(checkout, postgres_bin):
    migrations = [
        subprocess.check_output(
            ["git", "-C", str(checkout), "show", f"{REVISION}:{path}"],
            text=True,
            timeout=30,
        )
        for path in MIGRATIONS
    ]
    env = {k: v for k, v in os.environ.items() if not k.startswith("PG")}
    with TemporaryDirectory(prefix="chroma-intake-") as directory:
        root = Path(directory)
        data = root / "data"
        postgres = [str(postgres_bin / "pg_ctl"), "-D", str(data)]
        subprocess.run(
            [
                str(postgres_bin / "initdb"), "-D", str(data), "-U", "postgres",
                "--auth=trust", "--no-locale", "--encoding=UTF8",
            ],
            env=env,
            check=True,
            capture_output=True,
            timeout=20,
        )
        subprocess.run(
            postgres + [
                "-l", str(root / "postgres.log"),
                "-o", f"-c listen_addresses='' -c unix_socket_directories={shlex.quote(directory)}",
                "-w", "start",
            ],
            env=env,
            check=True,
            capture_output=True,
            timeout=20,
        )
        try:
            psql = [
                str(postgres_bin / "psql"), "-X", "-qAt",
                "--set=ON_ERROR_STOP=1", "-h", directory, "-p", "5432",
                "-U", "postgres", "-d", "postgres",
            ]

            def query(sql, **variables):
                args = [f"--set={key}={value}" for key, value in variables.items()]
                return subprocess.run(
                    psql + args, input=sql, env=env, text=True,
                    check=True, capture_output=True, timeout=20,
                ).stdout.strip()

            query(
                "CREATE ROLE anon; CREATE ROLE authenticated; "
                "CREATE ROLE service_role BYPASSRLS;"
            )
            for migration in migrations:
                query(migration)

            assert query(
                f"SELECT has_function_privilege('anon', '{RPC}', 'EXECUTE'), "
                f"has_function_privilege('authenticated', '{RPC}', 'EXECUTE'), "
                f"has_function_privilege('service_role', '{RPC}', 'EXECUTE');"
            ) == "f|f|t"
            assert json.loads(query(
                "SET ROLE service_role; SELECT public.chroma_contact_hostinger(NULL);"
            )) == {"result": "ready"}
            assert query(
                "SELECT has_function_privilege('anon', 'public.chroma_staff_find_receipt(text)', 'EXECUTE'), "
                "has_function_privilege('authenticated', 'public.chroma_staff_find_receipt(text)', 'EXECUTE'), "
                "has_function_privilege('service_role', 'public.chroma_staff_find_receipt(text)', 'EXECUTE');"
            ) == "f|f|t"
            print("PASS readiness, intake and lookup grants")

            def submit(payload):
                return json.loads(query(
                    "SET ROLE service_role; "
                    "SELECT public.chroma_contact_hostinger(:'payload'::jsonb);",
                    payload=json.dumps(payload),
                ))

            def submission(kind):
                prospect = kind == "prospect"
                return {
                    "keyHash": hashlib.sha256(f"fixture-{kind}".encode()).hexdigest(),
                    "requestType": kind,
                    "name": "Fictional Contact",
                    "email": "contact@example.invalid",
                    "company": "Example Studio" if prospect else "",
                    "projectType": "unsure" if prospect else "",
                    "budgetRange": "flexible" if prospect else "",
                    "message": f"Fictional message for the {kind} path.",
                    "queueOpenBot": True,
                }

            for kind in ("prospect", "client", "question"):
                payload = submission(kind)
                first = submit(payload)
                assert first["result"] == "saved"
                assert first["request"]["reference"].startswith("REQ-")
                assert first["request"]["requestType"] == kind
                assert first["request"]["message"] == payload["message"]
                assert all(first["request"][field] == payload[field]
                           for field in ("company", "projectType", "budgetRange"))
                assert submit(payload) == first
                assert query(
                    "SELECT count(*) FROM chroma_intake.requests "
                    "WHERE submission_key_hash=:'key';",
                    key=payload["keyHash"],
                ) == "1"
                lookup = json.loads(query(
                    "SET ROLE service_role; SELECT public.chroma_staff_find_receipt(:'reference');",
                    reference=first["request"]["reference"],
                ))
                assert lookup == first["request"]
                print(f"PASS {kind} saves, replays and looks up one receipt")

            changed = {**submission("client"), "message": "A different message."}
            receipt = submit(changed)["request"]
            assert receipt["message"] == submission("client")["message"]
            assert receipt["message"] != changed["message"]
            print("PASS changed retry preserves the original payload for conflict detection")

            concurrent = {
                **submission("question"), "keyHash": hashlib.sha256(b"concurrent").hexdigest(),
            }
            with ThreadPoolExecutor(max_workers=2) as pool:
                first, second = list(pool.map(submit, [concurrent, concurrent]))
            assert first == second and first["result"] == "saved"
            assert query(
                "SELECT count(*) FROM chroma_intake.requests WHERE submission_key_hash=:'key';",
                key=concurrent["keyHash"],
            ) == "1"
            print("PASS concurrent retries save one receipt")

            assert query("SELECT count(*) FROM chroma_intake.openbot_events;") == "0"
            print("PASS contact capture leaves the notification queue empty")

        finally:
            subprocess.run(
                postgres + ["-m", "fast", "-w", "stop"],
                env=env, check=True, capture_output=True, timeout=20,
            )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("checkout", type=Path, help="Local ChromaWeb checkout containing the pinned revision")
    cli.add_argument("--postgres-bin", type=Path, help="Directory containing initdb, pg_ctl and psql")
    args = cli.parse_args()
    binaries = args.postgres_bin or Path(
        subprocess.check_output(["pg_config", "--bindir"], text=True).strip()
    )
    exercise(args.checkout, binaries)
